"""C.2A read-only preflight. Never dispatches migration apply/rollback or write Cypher."""
from collections import Counter
from datetime import datetime, timezone
import argparse
import json
import logging
import os
from pathlib import Path
import re
import ssl
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
from scripts import phase52_migrate as migration

EXPECTED = {
    'data/knowledge/candidates/phase52_enhancement_v2_c1.json': '010d533cf88bc78b22c8c39293fb4ec28affb94177ba6c6c82c22fe5e530e57b',
    'outputs/phase52c1_manifest_20261224.json': '18403fa6c3841fb27b8af31eda9a9e4aea5c060bac648950f0334eef356a7186',
    'data/knowledge/curated_knowledge.json': '0cd07daf20c111379ffeb1a8a0f0f5d35bf7f6e6e3c20e98ce76239472fbf4a0',
}
MANIFEST = ROOT / 'outputs/phase52c1_manifest_20261224.json'
EXTRA_QUERIES = {
    'labels': 'MATCH (n) UNWIND labels(n) AS label RETURN label, count(*) AS count ORDER BY label',
    'all_nodes': 'MATCH (n) RETURN count(n) AS count',
    'all_relationships': 'MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS count ORDER BY type',
    'version_marker': "MATCH (m:KnowledgeMigration) WHERE m.state = 'APPLIED' RETURN m.dataset_version AS version",
    'version_owned': 'MATCH (n) WHERE (n:Fact OR n:Topic OR n:Source) AND n.batch_id IS NOT NULL RETURN DISTINCT n.dataset_version AS version',
}
READ_ALLOWLIST = frozenset((*migration.QUERIES.values(), *EXTRA_QUERIES.values()))


def assert_read_only(query):
    # No EXPLAIN/PROFILE of writes, arbitrary procedures, dynamic input or query suffixes.
    if query not in READ_ALLOWLIST or re.search(r'\b(CREATE|MERGE|SET|REMOVE|DELETE|DETACH|DROP|LOAD|FOREACH|PROFILE)\b', query, re.I):
        raise migration.MigrationError('Query rejected before dispatch: outside read-only allowlist')


class ReadOnlyTransaction:
    def __init__(self, tx, audit):
        self.tx, self.audit = tx, audit

    def run(self, query, **params):
        assert_read_only(query)
        raw = self.tx.run(query, **params)
        records = list(raw)
        summary = raw.consume()
        if summary.counters.contains_updates or summary.counters.contains_system_updates:
            raise migration.MigrationError('Unexpected update counters in read-only preflight')
        self.audit.append({'query_sha256': migration.digest(query), 'rows': len(records),
                           'contains_updates': False, 'contains_system_updates': False})
        return records


def integrity():
    checks = {name: {'expected': expected, 'actual': migration.file_hash(ROOT/name)} for name, expected in EXPECTED.items()}
    if any(c['expected'] != c['actual'] for c in checks.values()):
        raise migration.MigrationError('Reviewed candidate/manifest/baseline integrity mismatch; readiness blocked')
    return checks


def structured_diff(left, right, path=''):
    """No raw values in drift artifacts: unexpected KG properties might be sensitive."""
    if left == right:
        return []
    if isinstance(left, dict) and isinstance(right, dict):
        result = []
        for key in sorted(left.keys() | right.keys()):
            result += structured_diff(left.get(key), right.get(key), path + '/' + key)
        return result
    if isinstance(left, list) and isinstance(right, list) and len(left) == len(right):
        result = []
        for index, (a, b) in enumerate(zip(left, right)):
            result += structured_diff(a, b, path + '/' + str(index))
        return result
    return [{'path': path, 'reviewed_sha256': migration.digest(left), 'actual_sha256': migration.digest(right)}]


def write(folder, name, value):
    path = folder / name
    with path.open('x', encoding='utf-8') as file:
        json.dump(value, file, ensure_ascii=False, sort_keys=True, indent=2)
    return path


def inventory(snapshot):
    return {'nodes': dict(Counter(n['labels'][0] for n in snapshot['nodes'])),
            'relationships': dict(Counter(r['type'] for r in snapshot['edges'])),
            'KG_nodes': len(snapshot['nodes']), 'KG_relationships': len(snapshot['edges']),
            'journal_nodes': len(snapshot['batches'])}


def validate_references(snapshot):
    nodes = {n['key'] for n in snapshot['nodes']}
    if len(nodes) != len(snapshot['nodes']) or any(r['a'] not in nodes or r['b'] not in nodes for r in snapshot['edges']):
        raise migration.MigrationError('Duplicate ID or orphan edge in recovery snapshot')
    for node in snapshot['nodes']:
        key = node['key']
        if node['labels'] == ['Fact']:
            inbound = [r for r in snapshot['edges'] if r['type'] == 'HAS_FACT' and r['b'] == key]
            outbound = [r for r in snapshot['edges'] if r['type'] == 'SUPPORTED_BY' and r['a'] == key]
            if len(inbound) != 1 or len(outbound) != 1:
                raise migration.MigrationError('Fact relationship cardinality invalid')


def read_live(session, endpoint, repository, audit):
    with session.begin_transaction(timeout=30) as raw_tx:
        tx = ReadOnlyTransaction(raw_tx, audit)
        snapshot = migration.read_snapshot(tx, endpoint)
        aggregates = {key: [r.data() for r in tx.run(EXTRA_QUERIES[key])]
                      for key in ('labels', 'all_nodes', 'all_relationships')}
        if aggregates['all_nodes'] != [{'count': len(snapshot['nodes']) + len(snapshot['batches'])}]:
            raise migration.MigrationError('Unexpected nodes outside reviewed KG/journal')
        expected_edges = [{'type': key, 'count': value} for key, value in sorted(Counter(r['type'] for r in snapshot['edges']).items())]
        if aggregates['all_relationships'] != expected_edges:
            raise migration.MigrationError('Unexpected relationship inventory outside reviewed KG')
        previous = repository._read
        repository._read = lambda query, params=None: [r.data() for r in tx.run(query, **(params or {}))]
        try:
            version = repository.knowledge_version()  # actual production method, explicit allowlisted reads
        finally:
            repository._read = previous
        return snapshot, aggregates, version


def run(folder):
    hash_checks = integrity()  # before dotenv loading or any driver connection
    reviewed = json.loads(MANIFEST.read_text(encoding='utf-8'))
    base = json.loads(migration.BASE.read_text(encoding='utf-8'))
    now = lambda: datetime.now(timezone.utc).isoformat()
    if not os.environ.get('SSL_CERT_FILE'):
        raise migration.MigrationError('Shared TLS bootstrap required')
    context = ssl.create_default_context(cafile=os.environ['SSL_CERT_FILE'])
    if context.verify_mode != ssl.CERT_REQUIRED or not context.check_hostname or context.keylog_filename:
        raise migration.MigrationError('Verified TLS policy required; no key logging')
    from services.neo4j_service import Neo4jKnowledgeRepository
    from services.llm_service import LLMSettings
    import neo4j
    logging.getLogger('neo4j').setLevel(logging.CRITICAL)
    repo = Neo4jKnowledgeRepository()
    audit = []
    try:
        if LLMSettings.from_env().enabled or not repo.uri.startswith(('neo4j+s://', 'bolt+s://')):
            raise migration.MigrationError('Runtime safety gate: disabled LLM and verified TLS target required')
        with repo._get_driver().session(database=repo.database, default_access_mode='READ') as session:
            before_time = now()
            before, aggregates, version = read_live(session, repo.uri, repo, audit)
            differences = structured_diff(reviewed['baseline'], before)
            comparison = {'status': 'BASELINE_VERIFIED_READ_ONLY' if not differences else 'BLOCKED_BASELINE_DRIFT',
                          'differences': differences, 'target_matches_reviewed': before['target'] == reviewed['baseline']['target'],
                          'schema_and_index_inventory_equal': all(before[k] == reviewed['baseline'][k] for k in ('constraints','indexes')),
                          'canonical_snapshot_sha256': migration.digest(before),
                          'reviewed_canonical_snapshot_sha256': migration.digest(reviewed['baseline'])}
            write(folder, 'baseline_comparison.json', comparison)
            if differences:
                raise migration.MigrationError('Unexpected baseline drift; no export or manifest regeneration')
            migration.validate_baseline(before, base)
            validate_references(before)
            if version != base['version']:
                raise migration.MigrationError('Unexpected runtime dataset version')
            snapshot_path = write(folder, 'baseline_before.json', before)
            parsed = json.loads(snapshot_path.read_text(encoding='utf-8'))
            if parsed != before or migration.digest(parsed) != migration.digest(before):
                raise migration.MigrationError('Fresh export roundtrip mismatch')
            plan = migration.make_plan(parsed, reviewed['batch_id'], reviewed['candidate_sha256'])
            migration.validate_manifest(plan, MANIFEST, EXPECTED['outputs/phase52c1_manifest_20261224.json'])
            argv = [sys.executable, '-X', 'utf8', '-B', str(ROOT/'backend/scripts/phase52_migrate.py'),
                    '--mode', 'plan', '--snapshot', str(snapshot_path),
                    '--manifest', str(MANIFEST), '--approved-manifest-sha256', migration.file_hash(MANIFEST),
                    '--batch-id', reviewed['batch_id'], '--approved-candidate-sha256', reviewed['candidate_sha256'],
                    '--approved-baseline-sha256', migration.file_hash(migration.BASE),
                    '--approved-export-sha256', migration.file_hash(snapshot_path),
                    '--expected-target-sha256', migration.digest(before['target'])]
            process = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', timeout=30)
            if process.returncode != 0:
                raise migration.MigrationError('Dedicated offline CLI dry-run failed; no apply dispatched')
            dry_run = json.loads(process.stdout)
            if dry_run != reviewed:
                raise migration.MigrationError('Dry-run operations/images differ from approved-review manifest')
            write(folder, 'dry_run.json', dry_run)
            after, after_aggregates, after_version = read_live(session, repo.uri, repo, audit)
            after_time = now()
            write(folder, 'baseline_after.json', after)
            after_diff = structured_diff(before, after)
            write(folder, 'dry_run_comparison.json', {'differences':after_diff, 'snapshot_unchanged':not after_diff,
                  'aggregates_unchanged':aggregates == after_aggregates, 'version_unchanged':version == after_version})
            if after_diff or aggregates != after_aggregates or version != after_version:
                raise migration.MigrationError('Database drift during read-only preflight; readiness blocked')
            recovery = {'type':'KG_LOGICAL_EXPORT_NOT_FULL_BACKUP', 'exported_at_utc':before_time,
                        'observed_unchanged_through_utc':after_time, 'dataset_version':version,
                        'version_provenance':'Legacy runtime fallback plus exact canonical baseline match; no persisted version marker',
                        'canonical_dataset_sha256_bytes':migration.file_hash(migration.BASE),
                        'export_sha256_bytes':migration.file_hash(snapshot_path), 'snapshot_sha256_canonical':migration.digest(before),
                        'target_identity_sha256':migration.digest(before['target']), 'inventory':inventory(before),
                        'alias_preimage':reviewed['aliases'], 'schema_sha256':migration.digest({k:before[k] for k in ('constraints','indexes')}),
                        'parse_roundtrip':True, 'required_properties_exact':True, 'references_valid':True,
                        'public_data_only_basis':'Exact equality to reviewed public curated KG, property whitelist by full baseline equality; endpoint hashed, no credentials/history exported',
                        'full_database_backup':'NOT RUN', 'Aura_snapshot':'NOT VERIFIED', 'real_restore':'NOT RUN',
                        'account_capability':'ACCOUNT_CAPABILITY_UNVERIFIED', 'rollback_image':'Reviewed manifest rolled_back; exact KG plus journal tombstone'}
            write(folder, 'recovery.json', recovery)
            result = {'status':'BASELINE_VERIFIED_READ_ONLY_DRY_RUN_PASS', 'started_utc':before_time, 'finished_utc':after_time,
                      'hash_integrity':hash_checks, 'target_identity_sha256':migration.digest(before['target']),
                      'runtime':{'python':sys.version.split()[0], 'executable':sys.executable, 'prefix':sys.prefix,
                                 'project_venv':Path(sys.executable).resolve()==(ROOT/'.venv/Scripts/python.exe').resolve(),
                                 'neo4j_driver':neo4j.__version__, 'LLM_enabled':False, 'knowledge_version':version},
                      'connection':{'authentication':'PASS (actual read statements succeeded)', 'accessibility':'PASS',
                                    'scheme':repo.uri.split('://')[0], 'certificate_required':True,'hostname_verification':True,
                                    'shared_TLS_policy':'UNCHANGED; successful +s driver connection under existing CA bootstrap'},
                      'inventory':inventory(before), 'post_inventory':inventory(reviewed['post']),
                      'batch_state':migration.classify(before,reviewed),'plan_matches_reviewed_manifest':True,
                      'dry_run_command':argv[4:], 'read_queries':audit, 'production_writes':0,'schema_mutations':0,
                      'Gemini_generation_count_retry':[0,0,0], 'apply_or_rollback_dispatched':False,
                      'real_write_transaction':'NOT RUN','real_rollback':'NOT RUN','real_restore':'NOT RUN',
                      'write_EXPLAIN_PROFILE':'NOT RUN; write statements never allowed by preflight allowlist'}
            write(folder, 'preflight.json', result)
            return result
    finally:
        repo.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence-dir', required=True, type=Path)
    args = parser.parse_args()
    folder = args.evidence_dir.resolve()
    if ROOT/'outputs' not in folder.parents or not folder.is_dir():
        parser.error('Use an existing unique evidence directory under project outputs')
    if any((folder/name).exists() for name in ('preflight.json','baseline_before.json','baseline_comparison.json','failure.json')):
        parser.error('Evidence path already used; never overwrite or resume historical preflight')
    try:
        result = run(folder)
        print(result['status']); print(folder.relative_to(ROOT))
        return 0
    except Exception as exc:
        write(folder, 'failure.json', {'status':'BLOCKED', 'exception_kind':type(exc).__name__,
              'reason':str(exc) if isinstance(exc,migration.MigrationError) else 'Read-only preflight failed; raw exception withheld',
              'production_writes':0,'apply_or_rollback_dispatched':False})
        print('BLOCKED: '+type(exc).__name__,file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
