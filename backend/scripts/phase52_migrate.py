"""Dedicated additive migration. Default offline plan; explicit transactions, no retry.

Never run apply/rollback against Aura during Phase 5.2C.1.
Export contains public KG only, NOT a full database backup or tested restore.
"""
from copy import deepcopy
from hashlib import sha256
import argparse
import json
import logging
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
from scripts.phase52_candidate import BASE, CANDIDATE, load_candidate
from services.knowledge_serialization import canonical, node_properties

LABELS = ('Topic', 'Fact', 'Source')
RELATIONS = ('HAS_FACT', 'SUPPORTED_BY', 'RELATED_TO')
QUERIES = {
    'identity': 'CALL db.info() YIELD id, name RETURN id, name',
    'nodes': 'MATCH (n) WHERE n:Topic OR n:Fact OR n:Source RETURN labels(n) AS labels, properties(n) AS props',
    # Include EVERY touching edge, including external dependencies, no private node properties.
    'edges': '''MATCH (a)-[r]->(b) WHERE a:Topic OR a:Fact OR a:Source OR b:Topic OR b:Fact OR b:Source
        RETURN labels(a) AS a_labels, a.id AS a_id, labels(b) AS b_labels, b.id AS b_id,
               type(r) AS type, properties(r) AS props''',
    'constraints': 'SHOW CONSTRAINTS YIELD name, type, entityType, labelsOrTypes, properties RETURN name, type, entityType, labelsOrTypes, properties',
    'indexes': 'SHOW INDEXES YIELD name, type, entityType, labelsOrTypes, properties, state RETURN name, type, entityType, labelsOrTypes, properties, state',
    'batches': 'MATCH (m:KnowledgeMigration) RETURN labels(m) AS labels, properties(m) AS props',
    'batch_dependencies': 'MATCH (m:KnowledgeMigration)-[r]-() RETURN count(r) AS count',
}


class MigrationError(ValueError):
    pass


class UnknownCommitOutcome(RuntimeError):
    pass


def digest(value):
    return sha256(canonical(value).encode('utf-8')).hexdigest()


def file_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def ordered(rows):
    return sorted(rows, key=canonical)


def normalized(snapshot):
    result = deepcopy(snapshot)
    for key in ('nodes', 'edges', 'constraints', 'indexes', 'batches'):
        result[key] = ordered(result.get(key, []))
    return result


def edge(a, kind, b, props=None):
    return {'a': a, 'type': kind, 'b': b, 'props': props or {}}


def projection(data, reviews=None):
    nodes = [{'key': kind + ':' + r['id'], 'labels': [kind], 'props': node_properties(kind, r, reviews)}
             for kind, group in zip(LABELS, ('topics', 'facts', 'sources')) for r in data[group]]
    edges = []
    for f in data['facts']:
        edges += [edge('Topic:' + f['topic_id'], 'HAS_FACT', 'Fact:' + f['id']),
                  edge('Fact:' + f['id'], 'SUPPORTED_BY', 'Source:' + f['source_id'])]
    edges += [edge('Topic:' + r['from_topic'], r['type'], 'Topic:' + r['to_topic']) for r in data['relations']]
    return {'nodes': ordered(nodes), 'edges': ordered(edges)}


def read_snapshot(tx, endpoint):
    rows = {key: [r.data() for r in tx.run(query)] for key, query in QUERIES.items()}
    if len(rows['identity']) != 1:
        raise MigrationError('Database identity unavailable')
    def key(labels, identifier):
        labels = sorted(labels)
        if len(labels) != 1 or labels[0] not in LABELS or not isinstance(identifier, str):
            raise MigrationError('Unexpected labels or external dependency')
        return labels[0] + ':' + identifier
    result = {'target': {'endpoint_sha256': digest(endpoint), **rows['identity'][0]},
              'nodes': [{'key': key(r['labels'], r['props'].get('id')), 'labels': sorted(r['labels']), 'props': r['props']} for r in rows['nodes']],
              'edges': [edge(key(r['a_labels'], r['a_id']), r['type'], key(r['b_labels'], r['b_id']), r['props']) for r in rows['edges']],
              'constraints': rows['constraints'], 'indexes': rows['indexes'], 'batches': rows['batches']}
    if rows['batch_dependencies'] != [{'count': 0}]:
        raise MigrationError('Migration journal has external dependencies')
    if any(r['labels'] != ['KnowledgeMigration'] for r in result['batches']):
        raise MigrationError('Invalid journal labels')
    return normalized(result)


def validate_baseline(snapshot, base):
    expected = projection(base)
    if any(snapshot.get(k) != expected[k] for k in ('nodes', 'edges')):
        raise MigrationError('Baseline drift, collision, missing reference or alias preimage mismatch')
    if snapshot.get('batches'):
        raise MigrationError('Baseline must have no migration journal')
    target = snapshot.get('target', {})
    if not all(target.get(k) for k in ('id', 'name', 'endpoint_sha256')):
        raise MigrationError('Verified target identity required')
    for label in LABELS:
        if not any(r['type'] in ('UNIQUENESS', 'NODE_PROPERTY_UNIQUENESS') and r['labelsOrTypes'] == [label]
                   and r['properties'] == ['id'] and r['entityType'] == 'NODE' for r in snapshot['constraints']):
            raise MigrationError('Required existing uniqueness constraint missing')
    if not snapshot['indexes'] or any(r['state'] != 'ONLINE' for r in snapshot['indexes']):
        raise MigrationError('Schema indexes not ready')


def make_plan(snapshot, batch_id, approved_hash, candidate=None):
    base = json.loads(BASE.read_text(encoding='utf-8'))
    merged, candidate = load_candidate(candidate=candidate)
    if digest(candidate) != digest(json.loads(CANDIDATE.read_text(encoding='utf-8'))):
        raise MigrationError('Candidate does not match approved file')
    if approved_hash != file_hash(CANDIDATE):
        raise MigrationError('Approved candidate hash mismatch')
    if not re.fullmatch(r'phase52-[a-zA-Z0-9_-]{1,64}', batch_id):
        raise MigrationError('Explicit Phase52 batch identity required')
    validate_baseline(snapshot, base)
    snapshot = normalized(snapshot)
    owned = {'batch_id': batch_id, 'candidate_sha256': approved_hash, 'dataset_version': candidate['version']}
    additions = projection(candidate, candidate['source_verifications'])
    for node in additions['nodes']:
        node['props'].update(owned)
    for rel in additions['edges']:
        rel['props'].update(owned)
    post = deepcopy(snapshot)
    post['nodes'] += additions['nodes']; post['edges'] += additions['edges']
    aliases = []
    for topic_id, extra in candidate['alias_additions'].items():
        node = next(n for n in post['nodes'] if n['key'] == 'Topic:' + topic_id)
        old = node['props']['aliases']
        new = list(dict.fromkeys(old + extra))
        aliases.append({'id': topic_id, 'before': old, 'after': new})
        node['props']['aliases'] = new
    post = normalized(post)
    journal = {**owned, 'id': batch_id, 'base_version': base['version'], 'base_sha256': file_hash(BASE),
               'pre_sha256': digest(snapshot), 'post_graph_sha256': digest(post),
               'target_sha256': digest(snapshot['target']), 'alias_preimage_json': canonical(aliases), 'state': 'APPLIED'}
    post['batches'] = [{'labels': ['KnowledgeMigration'], 'props': journal}]
    restored = deepcopy(snapshot)
    restored['batches'] = [{'labels': ['KnowledgeMigration'], 'props': {**journal, 'state': 'ROLLED_BACK'}}]
    return {'batch_id': batch_id, 'candidate_sha256': approved_hash, 'base_sha256': file_hash(BASE),
            'baseline': snapshot, 'post': normalized(post), 'rolled_back': normalized(restored),
            'additions': additions, 'aliases': aliases, 'journal': journal,
            'inventory': {k: len(v) for k, v in additions.items()},
            'dataset_version': candidate['version'], 'counts': {k: len(merged[k]) for k in ('topics', 'facts', 'sources')}}


def classify(actual, plan):
    actual = normalized(actual)
    for name, key in [('NOT_APPLIED', 'baseline'), ('APPLIED_EXACT', 'post'), ('ROLLED_BACK_EXACT', 'rolled_back')]:
        if actual == plan[key]:
            return name
    raise MigrationError('Drift, batch ID collision, ownership failure, partial state or external dependency; reconcile manually')


def validate_manifest(plan, path, approved_hash):
    """Bind the regenerated operations AND images to the exact reviewed artifact."""
    if not path or not approved_hash or file_hash(path) != approved_hash:
        raise MigrationError('Approved manifest required; manifest hash mismatch')
    reviewed = json.loads(Path(path).read_text(encoding='utf-8'))
    if reviewed != plan:
        raise MigrationError('Reviewed manifest operations/images differ from validated plan')


def write_apply(tx, plan):
    for node in plan['additions']['nodes']:
        # Labels are fixed allowlist constants, never candidate input.
        label = node['labels'][0]
        if label not in LABELS:
            raise MigrationError('Invalid label')
        tx.run('CREATE (n:' + label + ') SET n = $props', props=node['props']).consume()
    for rel in plan['additions']['edges']:
        al, aid = rel['a'].split(':', 1); bl, bid = rel['b'].split(':', 1)
        if al not in LABELS or bl not in LABELS or rel['type'] not in RELATIONS:
            raise MigrationError('Invalid relationship')
        tx.run('MATCH (a:' + al + ' {id:$a}), (b:' + bl + ' {id:$b}) CREATE (a)-[r:' + rel['type'] + ']->(b) SET r = $props',
               a=aid, b=bid, props=rel['props']).consume()
    for alias in plan['aliases']:
        tx.run('MATCH (n:Topic {id:$id}) SET n.aliases = $aliases', id=alias['id'], aliases=alias['after']).consume()
    tx.run('CREATE (m:KnowledgeMigration) SET m = $props', props=plan['journal']).consume()


def write_rollback(tx, plan):
    # Exact full postimage was checked in the same explicit transaction.
    for rel in plan['additions']['edges']:
        al, aid = rel['a'].split(':', 1); bl, bid = rel['b'].split(':', 1)
        if al not in LABELS or bl not in LABELS or rel['type'] not in RELATIONS:
            raise MigrationError('Invalid relationship')
        tx.run('MATCH (a:' + al + ' {id:$a})-[r:' + rel['type'] + ']->(b:' + bl + ' {id:$b}) '
               'WHERE r.batch_id = $batch AND r.candidate_sha256 = $hash DELETE r',
               a=aid, b=bid, batch=plan['batch_id'], hash=plan['candidate_sha256']).consume()
    for label in ('Fact', 'Source', 'Topic'):
        ids = [n['props']['id'] for n in plan['additions']['nodes'] if n['labels'] == [label]]
        tx.run('MATCH (n:' + label + ') WHERE n.id IN $ids AND n.batch_id = $batch DELETE n', ids=ids, batch=plan['batch_id']).consume()
    for alias in plan['aliases']:
        tx.run('MATCH (n:Topic {id:$id}) SET n.aliases = $aliases', id=alias['id'], aliases=alias['before']).consume()
    tx.run("MATCH (m:KnowledgeMigration {id:$batch}) SET m.state = 'ROLLED_BACK'", batch=plan['batch_id']).consume()


def execute(session, endpoint, plan, mode):
    """One explicit transaction; driver managed transaction retries are not used."""
    tx = session.begin_transaction(timeout=30)
    committing = False
    try:
        if mode in ('apply', 'rollback'):
            classify(read_snapshot(tx, endpoint), plan)
            # Existing anchor serializes cooperating migrations, no new schema.
            # Must be an exclusive maintenance window; arbitrary writers do not honor this lock.
            tx.run('MATCH (n:Topic {id:$id}) SET n._phase52_lock = $batch REMOVE n._phase52_lock',
                   id='risk_factors', batch=plan['batch_id']).consume()
        state = classify(read_snapshot(tx, endpoint), plan)
        if mode == 'verify' or mode == 'apply' and state == 'APPLIED_EXACT' or mode == 'rollback' and state == 'ROLLED_BACK_EXACT':
            tx.rollback()
            return state
        if mode == 'apply' and state != 'NOT_APPLIED' or mode == 'rollback' and state != 'APPLIED_EXACT':
            raise MigrationError('Invalid batch transition; use a new reviewed batch after rollback')
        (write_apply if mode == 'apply' else write_rollback)(tx, plan)
        expected = 'APPLIED_EXACT' if mode == 'apply' else 'ROLLED_BACK_EXACT'
        if classify(read_snapshot(tx, endpoint), plan) != expected:
            raise MigrationError('Transaction postimage mismatch')
        committing = True
        tx.commit()
        return expected
    except Exception as exc:
        if committing:
            raise UnknownCommitOutcome('Commit outcome UNKNOWN. Run verify with original approved export and batch; never blind retry.') from None
        try:
            tx.rollback()
        except Exception:
            pass
        raise exc
    finally:
        tx.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('plan', 'export', 'apply', 'verify', 'rollback'), default='plan')
    parser.add_argument('--snapshot', type=Path)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--approved-manifest-sha256')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--batch-id')
    parser.add_argument('--approved-candidate-sha256')
    parser.add_argument('--approved-baseline-sha256')
    parser.add_argument('--approved-export-sha256')
    parser.add_argument('--expected-target-sha256')
    parser.add_argument('--online', action='store_true')
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--exclusive-maintenance', action='store_true')
    opts = parser.parse_args()
    if opts.output and opts.output.exists():
        parser.error('Output already exists; choose a new evidence filename before any connection or mutation')
    if bool(opts.manifest) != bool(opts.approved_manifest_sha256):
        parser.error('Manifest path and approved manifest hash must be supplied together')
    if opts.mode in ('apply', 'rollback', 'verify') and not opts.manifest:
        parser.error('Apply/rollback/verify require --manifest and --approved-manifest-sha256')
    if opts.manifest and (opts.mode == 'export' or not opts.snapshot):
        parser.error('Manifest validation requires a snapshot-bound plan/verify/apply/rollback')
    if opts.mode == 'plan' and not opts.snapshot:
        merged, c = load_candidate()
        result = {'status': 'OFFLINE_PLAN_NO_TARGET_VERIFIED', 'candidate_sha256': file_hash(CANDIDATE),
                  'baseline_sha256': file_hash(BASE), 'counts': {k: len(merged[k]) for k in ('topics', 'facts', 'sources')},
                  'additions': {k: len(c[k]) for k in ('topics', 'facts', 'sources', 'relations')},
                  'edges_added': 2 * len(c['facts']) + len(c['relations']), 'alias_updates': len(c['alias_additions'])}
    else:
        plan = None
        if opts.mode != 'export':
            if not all((opts.snapshot, opts.batch_id, opts.approved_candidate_sha256, opts.approved_baseline_sha256,
                        opts.approved_export_sha256, opts.expected_target_sha256)):
                parser.error('Approved candidate/baseline/export hashes, target identity, snapshot and batch required')
            if file_hash(opts.snapshot) != opts.approved_export_sha256 or file_hash(BASE) != opts.approved_baseline_sha256:
                raise MigrationError('Approved baseline/export hash mismatch')
            snap = json.loads(opts.snapshot.read_text(encoding='utf-8'))
            if digest(snap['target']) != opts.expected_target_sha256:
                raise MigrationError('Expected target identity mismatch')
            plan = make_plan(snap, opts.batch_id, opts.approved_candidate_sha256)
            if opts.manifest:
                validate_manifest(plan, opts.manifest, opts.approved_manifest_sha256)
        if opts.mode == 'plan':
            result = plan
        else:
            if not opts.online or opts.mode == 'export' and not opts.output:
                parser.error('Explicit --online required; export also requires a new --output file')
            if opts.mode in ('apply', 'rollback') and not (opts.execute and opts.exclusive_maintenance):
                parser.error('Mutation requires --execute --exclusive-maintenance and separately approved deployment')
            if not os.environ.get('SSL_CERT_FILE'):
                raise MigrationError('Use shared TLS bootstrap first')
            from services.neo4j_service import Neo4jKnowledgeRepository
            logging.getLogger('neo4j').setLevel(logging.CRITICAL)
            repo = Neo4jKnowledgeRepository()
            try:
                if not repo.uri.startswith(('neo4j+s://', 'bolt+s://')):
                    raise MigrationError('Verified TLS target required')
                # Verify routes to the writer to avoid reconciling against a stale follower.
                with repo._get_driver().session(database=repo.database, default_access_mode='READ' if opts.mode == 'export' else 'WRITE') as session:
                    if opts.mode == 'export':
                        with session.begin_transaction(timeout=30) as tx:
                            result = read_snapshot(tx, repo.uri)
                            validate_baseline(result, json.loads(BASE.read_text(encoding='utf-8')))
                    else:
                        result = {'state': execute(session, repo.uri, plan, opts.mode)}
            finally:
                repo.close()
    if opts.output:
        with opts.output.open('x', encoding='utf-8') as file:
            json.dump(result, file, ensure_ascii=False, indent=2)
        print(opts.output)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (MigrationError, UnknownCommitOutcome) as error:
        print(type(error).__name__ + ': ' + str(error), file=sys.stderr)
        raise SystemExit(2)
    except Exception as error:
        print('BLOCKED_ENVIRONMENT: ' + type(error).__name__, file=sys.stderr)
        raise SystemExit(2)
