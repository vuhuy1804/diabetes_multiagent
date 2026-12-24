"""Review manifest and in-memory idempotency/rollback rehearsal. NO Aura writer."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
from scripts.phase52_candidate import BASE, CANDIDATE, load_candidate


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()


def manifest():
    merged, candidate = load_candidate()
    base = json.loads(BASE.read_text(encoding='utf-8'))
    ops = []
    for key, kind in [('topics', 'ADD_TOPIC'), ('facts', 'ADD_FACT'), ('sources', 'ADD_SOURCE')]:
        ops.extend({'type': kind, 'id': row['id'], 'payload_sha256': fingerprint(row)} for row in candidate[key])
    for fact in candidate['facts']:
        ops += [{'type': 'ADD_RELATIONSHIP', 'from': fact['topic_id'], 'relationship': 'HAS_FACT', 'to': fact['id']},
                {'type': 'ADD_RELATIONSHIP', 'from': fact['id'], 'relationship': 'SUPPORTED_BY', 'to': fact['source_id']}]
    ops += [{'type': 'ADD_RELATIONSHIP', **row} for row in candidate['relations']]
    ops += [{'type': 'UPDATE_PROPOSAL', 'id': topic_id, 'property': 'aliases', 'add': aliases,
             'preimage': next(t['aliases'] for t in base['topics'] if t['id'] == topic_id)}
            for topic_id, aliases in candidate['alias_additions'].items()]
    ops += [{'type': 'NO_CHANGE', 'entity': key, 'id': row['id'],
             'except_properties': ['aliases'] if key == 'topics' and row['id'] in candidate['alias_additions'] else []}
            for key in ('facts', 'sources', 'topics') for row in base[key]]
    ops.extend(candidate['unapproved_proposals'])
    first, ledger = simulate(base, candidate)
    second, _ = simulate(first, candidate, ledger)
    restored = rollback(second, ledger)
    assert first == second and restored == base and merged == first
    return {'batch_id': 'phase52-candidate-v1', 'status': 'PLAN_ONLY_APPROVAL_REQUIRED',
            'candidate_sha256': sha256(CANDIDATE.read_bytes()).hexdigest(),
            'base_sha256': sha256(BASE.read_bytes()).hexdigest(),
            'operations': ops, 'in_memory_rehearsal': {'idempotent': True, 'rollback_exact': True,
              'preconditions_collision_and_drift_checked': True,
              'before': {k: len(base[k]) for k in ('topics', 'facts', 'sources', 'relations')},
              'after': {k: len(first[k]) for k in ('topics', 'facts', 'sources', 'relations')}},
            'not_verified': ['Neo4j transaction rollback', 'Aura backup/restore availability', 'production deployment'],
            'deployment_note': 'Nested knowledge must be serialized to Fact.knowledge_json; source version/locator are Fact snapshot fields; Topic.knowledge_needs is a string list. Existing seed generator omits these fields and is NOT a deployment writer.'}


def simulate(snapshot, candidate, ledger=None):
    """Pure JSON graph model; fail on unowned collision, including identical payload."""
    if ledger:
        if fingerprint(snapshot) != ledger['post_sha256']:
            raise ValueError('post-state drift; cannot replay')
        return deepcopy(snapshot), ledger
    graph = deepcopy(snapshot)
    preimage = deepcopy(snapshot)
    for key in ('topics', 'facts', 'sources'):
        existing = {r['id'] for r in graph[key]}
        if any(row['id'] in existing for row in candidate[key]):
            raise ValueError('unowned identifier collision')
        graph[key].extend(deepcopy(candidate[key]))
    graph['relations'].extend(deepcopy(candidate['relations']))
    graph['version'] = candidate['version']
    graph['source_verifications'] = deepcopy(candidate['source_verifications'])
    for topic_id, aliases in candidate['alias_additions'].items():
        topic = next(t for t in graph['topics'] if t['id'] == topic_id)
        topic['aliases'] = list(dict.fromkeys(topic['aliases'] + aliases))
    return graph, {'preimage': preimage, 'post_sha256': fingerprint(graph)}


def rollback(snapshot, ledger):
    if fingerprint(snapshot) != ledger['post_sha256']:
        raise ValueError('post-state drift; manual reconciliation required')
    return deepcopy(ledger['preimage'])


if __name__ == '__main__':
    target = ROOT / 'outputs' / ('phase52_manifest_' + uuid4().hex[:12] + '.json')
    result = manifest()
    with target.open('x', encoding='utf-8') as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
    print(target.relative_to(ROOT))
