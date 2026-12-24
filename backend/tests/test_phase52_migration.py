"""Offline and mocked transaction tests; never a real Neo4j restore claim."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from scripts import phase52_migrate as m
from scripts.phase52_candidate import CandidateRepository, load_candidate, BASE, CANDIDATE
from scripts.faq_knowledge_p0 import OfflineRepo
from services.knowledge_applicability import applicability
from services.knowledge_serialization import canonical, node_properties
from services.knowledge_service import _safe_evidence, KnowledgeRetrievalService
from services.neo4j_service import Neo4jKnowledgeRepository, EVIDENCE_CYPHER, TOPICS_CYPHER


def baseline():
    data = json.loads(BASE.read_text(encoding='utf-8'))
    schema = [{'name': 'test_' + label, 'type': 'UNIQUENESS', 'entityType': 'NODE',
               'labelsOrTypes': [label], 'properties': ['id']} for label in m.LABELS]
    return m.normalized({**m.projection(data), 'target': {'id': 'ISOLATED_FAKE_ID', 'name': 'neo4j', 'endpoint_sha256': m.digest('fake')},
                         'constraints': schema, 'indexes': [{'name': 'fixture', 'state': 'ONLINE'}], 'batches': []})


class Result:
    def consume(self):
        pass


class Transaction:
    def __init__(self, store, fail_at=None, commit_unknown=None):
        self.store = store
        self.graph = deepcopy(store)
        self.fail_at = fail_at
        self.commit_unknown = commit_unknown
        self.writes = 0
        self.rolled_back = False
    def run(self, query, **params):
        self.writes += 1
        if self.writes == self.fail_at:
            raise RuntimeError('synthetic write failure')
        if '_phase52_lock' in query:
            return Result()
        if query.startswith('CREATE (n:'):
            label = query.split(':')[1].split(')')[0]
            self.graph['nodes'].append({'key': label + ':' + params['props']['id'], 'labels': [label], 'props': deepcopy(params['props'])})
        elif query.startswith('CREATE (m:'):
            self.graph['batches'].append({'labels': ['KnowledgeMigration'], 'props': deepcopy(params['props'])})
        elif 'CREATE (a)-[r:' in query:
            al = query.split('MATCH (a:')[1].split(' ')[0]
            bl = query.split('(b:')[1].split(' ')[0]
            kind = query.split('CREATE (a)-[r:')[1].split(']')[0]
            self.graph['edges'].append(m.edge(al + ':' + params['a'], kind, bl + ':' + params['b'], deepcopy(params['props'])))
        elif 'SET n.aliases' in query:
            next(n for n in self.graph['nodes'] if n['key'] == 'Topic:' + params['id'])['props']['aliases'] = deepcopy(params['aliases'])
        elif 'DELETE r' in query:
            al = query.split('MATCH (a:')[1].split(' ')[0]
            bl = query.split('(b:')[1].split(' ')[0]
            kind = query.split('-[r:')[1].split(']')[0]
            self.graph['edges'] = [r for r in self.graph['edges'] if not
                (r['a'] == al+':'+params['a'] and r['b'] == bl+':'+params['b'] and r['type'] == kind
                 and r['props'].get('batch_id') == params['batch'] and r['props'].get('candidate_sha256') == params['hash'])]
        elif 'DELETE n' in query:
            label = query.split('MATCH (n:')[1].split(')')[0]
            keys = {label + ':' + id for id in params['ids']}
            if any(e['a'] in keys or e['b'] in keys for e in self.graph['edges']):
                raise RuntimeError('Cannot delete linked node')
            self.graph['nodes'] = [n for n in self.graph['nodes'] if n['key'] not in keys]
        elif "SET m.state = 'ROLLED_BACK'" in query:
            self.graph['batches'][0]['props']['state'] = 'ROLLED_BACK'
        else:
            raise AssertionError('Unexpected write query')
        return Result()
    def commit(self):
        if self.commit_unknown != 'before':
            self.store.clear(); self.store.update(m.normalized(self.graph))
        if self.commit_unknown:
            raise OSError('synthetic lost commit acknowledgement')
    def rollback(self):
        self.rolled_back = True
    def close(self):
        pass


class Session:
    def __init__(self, store, **kw):
        self.store, self.kw, self.transactions = store, kw, []
    def begin_transaction(self, **kwargs):
        tx = Transaction(self.store, **self.kw); self.transactions.append(tx)
        return tx


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.base = baseline()
        self.plan = m.make_plan(self.base, 'phase52-c1-fixture', m.file_hash(CANDIDATE))
        guard = patch.object(m, 'read_snapshot', side_effect=lambda tx, _: m.normalized(tx.graph))
        guard.start(); self.addCleanup(guard.stop)
        for target in ('socket.socket.connect', 'socket.socket.connect_ex', 'dotenv.load_dotenv'):
            guard = patch(target, side_effect=AssertionError('No network or dotenv'))
            guard.start(); self.addCleanup(guard.stop)

    def test_inventory_and_offline_plan_zero_writes(self):
        self.assertEqual(self.plan['inventory'], {'nodes': 20, 'edges': 32})
        self.assertEqual(self.base, baseline())
        self.assertEqual(m.classify(self.base, self.plan), 'NOT_APPLIED')
        with patch.object(sys, 'argv', ['phase52_migrate.py']), patch('builtins.print'):
            self.assertEqual(m.main(), 0)

    def test_candidate_hash_and_candidate_object_mismatch(self):
        with self.assertRaises(m.MigrationError):
            m.make_plan(self.base, 'phase52-c1-fixture', 'wrong')
        _, c = load_candidate(); c['facts'][0]['text'] += ' drift'
        with self.assertRaises(m.MigrationError):
            m.make_plan(self.base, 'phase52-c1-fixture', m.file_hash(CANDIDATE), c)

    def test_preconditions_reject_drift_collision_reference_alias_schema_target(self):
        for kind in ('property', 'collision', 'source', 'topic', 'edge', 'alias', 'constraint', 'index', 'target', 'journal'):
            with self.subTest(kind=kind):
                d = deepcopy(self.base)
                if kind == 'property': d['nodes'][0]['props']['text'] = 'drift'
                if kind == 'collision': d['nodes'].append(deepcopy(self.plan['additions']['nodes'][0]))
                if kind in ('source', 'topic'): d['nodes'] = [n for n in d['nodes'] if n['labels'] != [kind.title()]]
                if kind == 'edge': d['edges'].pop()
                if kind == 'alias': next(n for n in d['nodes'] if n['key'] == 'Topic:risk_factors')['props']['aliases'] = []
                if kind == 'constraint': d['constraints'] = []
                if kind == 'index': d['indexes'][0]['state'] = 'POPULATING'
                if kind == 'target': d['target']['id'] = ''
                if kind == 'journal': d['batches'] = [{'props': {}}]
                with self.assertRaises(m.MigrationError):
                    m.make_plan(m.normalized(d), 'phase52-c1-fixture', m.file_hash(CANDIDATE))

    def test_atomic_failure_at_each_operation(self):
        # Lock + 20 node + 32 edge + alias + journal operations.
        for point in range(1, 56):
            with self.subTest(point=point):
                store = deepcopy(self.base); session = Session(store, fail_at=point)
                with self.assertRaises(RuntimeError): m.execute(session, 'fake', self.plan, 'apply')
                self.assertEqual(store, self.base)
                self.assertTrue(session.transactions[0].rolled_back)

    def test_apply_replay_verify_rollback_exact_and_reused_sources(self):
        store = deepcopy(self.base); session = Session(store)
        for mode, state in [('apply', 'APPLIED_EXACT'), ('apply', 'APPLIED_EXACT'), ('verify', 'APPLIED_EXACT'),
                            ('rollback', 'ROLLED_BACK_EXACT'), ('rollback', 'ROLLED_BACK_EXACT')]:
            self.assertEqual(m.execute(session, 'fake', self.plan, mode), state)
        self.assertEqual(store['nodes'], self.base['nodes'])
        self.assertEqual(store['edges'], self.base['edges'])
        self.assertEqual(store['constraints'], self.base['constraints'])
        self.assertEqual(store['batches'][0]['props']['state'], 'ROLLED_BACK')
        for reused in ('niddk-testing', 'cdc-risk'):
            self.assertTrue(any(n['key'] == 'Source:' + reused for n in store['nodes']))

    def test_rollback_atomic_failure_at_each_operation(self):
        # Anchor + 32 edge deletes + 3 node-label deletes + alias + marker.
        for point in range(1, 39):
            with self.subTest(point=point):
                store = deepcopy(self.plan['post']); before = deepcopy(store)
                session = Session(store, fail_at=point)
                with self.assertRaises(RuntimeError): m.execute(session, 'fake', self.plan, 'rollback')
                self.assertEqual(store, before)
                self.assertTrue(session.transactions[0].rolled_back)

    def test_unknown_commit_reconciles_both_outcomes_without_retry(self):
        for outcome, state in [('before', 'NOT_APPLIED'), ('after', 'APPLIED_EXACT')]:
            store = deepcopy(self.base); session = Session(store, commit_unknown=outcome)
            with self.assertRaises(m.UnknownCommitOutcome): m.execute(session, 'fake', self.plan, 'apply')
            self.assertEqual(len(session.transactions), 1)
            self.assertEqual(m.execute(Session(store), 'fake', self.plan, 'verify'), state)

    def test_rollback_unknown_commit_reconciliation(self):
        for outcome, state in [('before', 'APPLIED_EXACT'), ('after', 'ROLLED_BACK_EXACT')]:
            store = deepcopy(self.plan['post'])
            with self.assertRaises(m.UnknownCommitOutcome):
                m.execute(Session(store, commit_unknown=outcome), 'fake', self.plan, 'rollback')
            self.assertEqual(m.execute(Session(store), 'fake', self.plan, 'verify'), state)

    def test_rollback_rejects_drift_ownership_external_dependency(self):
        for kind in ('ownership', 'edge', 'fact', 'alias', 'journal', 'version', 'target'):
            with self.subTest(kind=kind):
                store = deepcopy(self.plan['post'])
                if kind == 'ownership': store['nodes'][-1]['props']['batch_id'] = 'foreign'
                if kind == 'edge': store['edges'].append(m.edge('Fact:f52-lab-rpg', 'EXTERNAL', 'Topic:diabetes'))
                if kind == 'fact': store['nodes'][0]['props']['text'] = 'drift'
                if kind == 'alias': next(n for n in store['nodes'] if n['key'] == 'Topic:risk_factors')['props']['aliases'] = []
                if kind == 'journal': store['batches'][0]['props']['candidate_sha256'] = 'foreign'
                if kind == 'version': store['batches'][0]['props']['dataset_version'] = 'foreign'
                if kind == 'target': store['target']['id'] = 'foreign'
                before = deepcopy(store)
                with self.assertRaises(m.MigrationError): m.execute(Session(store), 'fake', self.plan, 'rollback')
                self.assertEqual(store, before)

    def test_partial_state_and_batch_collision_rejected(self):
        store = deepcopy(self.plan['post']); store['edges'].pop()
        with self.assertRaises(m.MigrationError): m.classify(store, self.plan)
        other = m.make_plan(self.base, 'phase52-other', m.file_hash(CANDIDATE))
        with self.assertRaises(m.MigrationError): m.classify(self.plan['post'], other)

    def test_mutation_requires_explicit_guards_before_driver(self):
        with patch.object(sys, 'argv', ['tool', '--mode', 'apply']), patch('sys.stderr'):
            with self.assertRaises(SystemExit): m.main()
        with patch.object(sys, 'argv', ['tool', '--mode', 'apply', '--output', __file__]), patch('sys.stderr'):
            with self.assertRaises(SystemExit): m.main()

    def test_cli_approval_hashes_and_execute_guards_before_connections(self):
        real_hash, real_read = m.file_hash, Path.read_text
        args = ['tool', '--snapshot', 'virtual-snapshot.json', '--batch-id', self.plan['batch_id'],
                '--approved-candidate-sha256', real_hash(CANDIDATE), '--approved-baseline-sha256', real_hash(BASE),
                '--approved-export-sha256', 'EXPORT', '--expected-target-sha256', m.digest(self.base['target']),
                '--manifest', 'virtual-manifest.json', '--approved-manifest-sha256', 'MANIFEST']
        def read(path, *a, **kw):
            if path.name == 'virtual-manifest.json':
                return canonical(self.plan)
            return canonical(self.base) if path.name == 'virtual-snapshot.json' else real_read(path, *a, **kw)
        def file_hash(path):
            return {'virtual-snapshot.json':'EXPORT', 'virtual-manifest.json':'MANIFEST'}.get(str(path)) or real_hash(path)
        with patch.object(Path, 'read_text', read), patch.object(m, 'file_hash', side_effect=file_hash):
            with patch.object(sys, 'argv', args + ['--mode', 'plan']), patch('builtins.print'):
                self.assertEqual(m.main(), 0)
            for mode in ('apply', 'rollback'):
                for flags in ([], ['--execute'], ['--exclusive-maintenance']):
                    with patch.object(sys, 'argv', args + ['--mode', mode, '--online'] + flags), patch('sys.stderr'):
                        with self.assertRaises(SystemExit): m.main()
            for flag in ('--approved-baseline-sha256', '--approved-export-sha256', '--expected-target-sha256', '--approved-manifest-sha256'):
                invalid = args[:]; invalid[invalid.index(flag)+1] = 'WRONG'
                with patch.object(sys, 'argv', invalid + ['--mode', 'plan']):
                    with self.assertRaises(m.MigrationError): m.main()

    def test_manifest_compares_all_operations_and_images(self):
        for field in ('batch_id', 'candidate_sha256', 'additions', 'aliases', 'baseline', 'post', 'rolled_back', 'journal'):
            with self.subTest(field=field):
                altered = deepcopy(self.plan); altered[field] = 'tampered'
                with patch.object(m, 'file_hash', return_value='HASH'), patch.object(Path, 'read_text', return_value=canonical(altered)):
                    with self.assertRaises(m.MigrationError): m.validate_manifest(self.plan, 'fixture', 'HASH')
        with patch.object(m, 'file_hash', return_value='HASH'), patch.object(Path, 'read_text', return_value=canonical(self.plan)):
            m.validate_manifest(self.plan, 'fixture', 'HASH')
            with self.assertRaises(m.MigrationError): m.validate_manifest(self.plan, 'fixture', 'WRONG')

    def test_missing_manifest_blocks_all_online_batch_modes_before_connection(self):
        for mode in ('apply', 'rollback', 'verify'):
            with patch.object(sys, 'argv', ['tool', '--mode', mode, '--online', '--execute', '--exclusive-maintenance']), patch('sys.stderr'):
                with self.assertRaises(SystemExit): m.main()
        for flags in (['--manifest', 'fixture'], ['--approved-manifest-sha256', 'HASH'],
                      ['--manifest', 'fixture', '--approved-manifest-sha256', 'HASH']):
            with patch.object(sys, 'argv', ['tool', *flags]), patch('sys.stderr'):
                with self.assertRaises(SystemExit): m.main()


class ApplicabilityHardeningTests(unittest.TestCase):
    def setUp(self):
        _, c = load_candidate()
        self.facts = {f['id']: f for f in c['facts']}
    def check(self, fid, context):
        return applicability(self.facts[fid]['knowledge']['conditions'], context)
    def test_bmi_population_boundaries_and_unknown(self):
        ctx = {'age': 50, 'symptomatic': False, 'pregnant': False, 'known_diabetes': False}
        for bmi, asian, expected in [(None, None, 'UNKNOWN'), (22.9, None, 'EXCLUDED'), (23, None, 'UNKNOWN'),
                (24.9, None, 'UNKNOWN'), (23, True, 'MATCH'), (23, False, 'EXCLUDED'), (25, None, 'MATCH')]:
            with self.subTest(bmi=bmi, asian=asian):
                self.assertEqual(self.check('f52-screen-uspstf', {**ctx, 'bmi': bmi, 'asian_american': asian}), expected)
    def test_age_pregnancy_status_and_interval(self):
        ctx = {'bmi': 25, 'symptomatic': False, 'pregnant': False, 'known_diabetes': False}
        for age in (20, 34, 35, 60, 70, 71, 80):
            self.assertEqual(self.check('f52-screen-uspstf', {**ctx, 'age': age}), 'MATCH' if 35 <= age <= 70 else 'EXCLUDED')
        for key in ('pregnant', 'known_diabetes', 'symptomatic'):
            for value, expected in [(None, 'UNKNOWN'), (True, 'EXCLUDED'), (False, 'MATCH')]:
                self.assertEqual(self.check('f52-screen-uspstf', {**ctx, 'age': 50, key: value}), expected)
        self.assertEqual(self.check('f52-screen-interval', {**ctx, 'age': 50}), 'UNKNOWN')
        self.assertEqual(self.check('f52-screen-interval', {**ctx, 'age': 50, 'normal_prior_test': False}), 'EXCLUDED')
        self.assertEqual(self.check('f52-screen-interval', {**ctx, 'age': 50, 'normal_prior_test': True}), 'MATCH')
        self.assertEqual(self.check('f52-risk-bmi', {'age': 19}), 'EXCLUDED')
        self.assertEqual(self.check('f52-risk-bmi', {'age': 20}), 'MATCH')
    def test_rpg_classic_crisis_three_valued_or(self):
        for classic in (None, False, True):
            for crisis in (None, False, True):
                ctx = {'pregnant': False, 'classic_hyperglycemia_symptoms': classic, 'hyperglycemic_crisis': crisis}
                expected = 'MATCH' if True in (classic, crisis) else 'EXCLUDED' if classic is False and crisis is False else 'UNKNOWN'
                self.assertEqual(self.check('f52-lab-rpg', ctx), expected)
        for any_symptom in (None, False, True):
            self.assertEqual(self.check('f52-lab-rpg', {'pregnant': False, 'symptomatic': any_symptom}), 'UNKNOWN')
        self.assertEqual(self.check('f52-lab-rpg', {'pregnant': True, 'hyperglycemic_crisis': True}), 'EXCLUDED')
        self.assertEqual(self.check('f52-lab-rpg', {'hyperglycemic_crisis': True}), 'UNKNOWN')
    def test_invalid_types_never_match(self):
        for value in (float('nan'), float('inf'), '50', True):
            self.assertEqual(applicability({'age_min': 35}, {'age': value}), 'UNKNOWN')
        self.assertEqual(applicability({'pregnant': False}, {'pregnant': 0}), 'UNKNOWN')


class RepositoryParityTests(unittest.TestCase):
    def test_serialization_and_all_repository_retrieval_contracts(self):
        merged, candidate = load_candidate()
        offline = OfflineRepo(merged); overlay = CandidateRepository(data=merged)
        graph = m.projection(merged, candidate['source_verifications'])
        nodes = {n['key']: n['props'] for n in graph['nodes']}
        repo = Neo4jKnowledgeRepository.__new__(Neo4jKnowledgeRepository)
        def read(query, params=None):
            if query == TOPICS_CYPHER:
                return [n['props'] for n in graph['nodes'] if n['labels'] == ['Topic']]
            if query == EVIDENCE_CYPHER:
                from services.knowledge_serialization import evidence_row
                result = []
                for topic in params['topic_ids']:
                    for fact in sorted((f for f in merged['facts'] if f['topic_id'] == topic), key=lambda f:f['id'])[:params['limit']]:
                        result.append(evidence_row(nodes['Topic:'+topic], nodes['Fact:'+fact['id']], nodes['Source:'+fact['source_id']]))
                return result
            return [{'version': candidate['version']}]
        repo._read = read
        for topics in (['diagnostic_context'], ['risk_factors', 'screening'], ['symptoms'], ['a1c']):
            expected = offline.evidence_for_topics(topics, 24)
            self.assertEqual(expected, overlay.evidence_for_topics(topics, 24))
            self.assertEqual(expected, repo.evidence_for_topics(topics, 24))
        for question, ctx in [('Tiểu đường type 2 là gì?', {}), ('Sàng lọc', {'needs':['age_screening'],'patient':{'age':35}}),
                ('Glucose ngẫu nhiên', {'patient':{'symptomatic':True}}), ('Ngưỡng HbA1c', {}), ('Khi nào xét nghiệm lại', {})]:
            answers = [KnowledgeRetrievalService(r).query(question, context=ctx) for r in (offline, overlay, repo)]
            self.assertEqual(answers[0], answers[1]); self.assertEqual(answers[0], answers[2])
            self.assertEqual(answers[0]['knowledge_version'], candidate['version'])
        for fact in candidate['facts']:
            raw = next(r for r in offline.evidence_for_topics([fact['topic_id']],48) if r['fact_id']==fact['id'])
            evidence = _safe_evidence(raw)
            self.assertEqual(evidence['knowledge'], fact['knowledge'])
            self.assertEqual(evidence['source']['verification'], candidate['source_verifications'][fact['source_id']])
            self.assertEqual(json.loads(nodes['Fact:'+fact['id']]['knowledge_json']), fact['knowledge'])

    def test_malformed_or_missing_metadata_fail_closed_and_seed_guard(self):
        from scripts.build_kg_seed import generate
        merged, _ = load_candidate()
        with self.assertRaises(ValueError): generate(merged)
        self.assertTrue(generate(json.loads(BASE.read_text(encoding='utf-8'))))
        raw = CandidateRepository().evidence_for_topics(['diagnostic_context'],48)[0]
        for key, value in [('knowledge_json', None), ('knowledge_json','{'), ('source_version',''), ('source_locator',''),
                           ('source_verification_json','{}'), ('source_retrieved_at','')]:
            with self.subTest(key=key):
                damaged={**raw,key:value,'batch_id':'fixture'}
                self.assertIsNone(_safe_evidence(damaged))
        merged['facts'][-1]['knowledge']['conditions']={'unknown_field':True}
        with self.assertRaises(ValueError): node_properties('Fact',merged['facts'][-1],merged['source_verifications'])

    def test_legacy_parity_and_version_marker_consistency(self):
        data=json.loads(BASE.read_text(encoding='utf-8'))
        offline, overlay=OfflineRepo(data), CandidateRepository(False)
        self.assertEqual(offline.evidence_for_topics(['testing','risk_factors'],24),overlay.evidence_for_topics(['testing','risk_factors'],24))
        self.assertEqual(offline.knowledge_version(),data['version'])
        repo=Neo4jKnowledgeRepository.__new__(Neo4jKnowledgeRepository)
        for records, expected in [([],data['version']),([{'version':'candidate'}],'candidate')]:
            repo._read=lambda *args: records
            self.assertEqual(repo.knowledge_version(),expected)
        for records in ([{'version':''}],[{'version':'a'},{'version':'b'}]):
            repo._read=lambda *args: records
            with self.assertRaises(RuntimeError): repo.knowledge_version()
        for marker, owned in [([], [{'version':'orphan'}]), ([{'version':'v1'}], []),
                              ([{'version':'v1'}], [{'version':'v2'}])]:
            repo._read=lambda query: owned if query.startswith('MATCH (n)') else marker
            with self.assertRaises(RuntimeError): repo.knowledge_version()


if __name__ == '__main__':
    unittest.main()
