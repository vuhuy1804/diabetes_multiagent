"""Phase5.2A read-only knowledge inventory; no application/history/LLM initialization."""
from collections import Counter
from datetime import datetime, timezone
from difflib import SequenceMatcher
from hashlib import sha256
import json
import logging
import os
from pathlib import Path
import re
import ssl
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))

QUERIES = {
    'labels': 'MATCH (n) UNWIND labels(n) AS label RETURN label, count(*) AS count ORDER BY label',
    'relationships': 'MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS count ORDER BY type',
    'properties': 'MATCH (n) UNWIND labels(n) AS label UNWIND keys(n) AS property RETURN label, property, count(*) AS count ORDER BY label, property',
    'topics': 'MATCH (t:Topic) RETURN properties(t) AS properties ORDER BY t.id',
    'sources': 'MATCH (s:Source) RETURN properties(s) AS properties ORDER BY s.id',
    'facts': 'MATCH (f:Fact) OPTIONAL MATCH (t:Topic)-[:HAS_FACT]->(f) OPTIONAL MATCH (f)-[:SUPPORTED_BY]->(s:Source) RETURN f.id AS id, properties(f) AS properties, collect(DISTINCT t.id) AS topics, collect(DISTINCT s.id) AS sources ORDER BY id',
    'topic_relations': 'MATCH (a:Topic)-[:RELATED_TO]->(b:Topic) RETURN a.id AS from_topic, b.id AS to_topic ORDER BY from_topic, to_topic',
    'distribution': 'MATCH (t:Topic) OPTIONAL MATCH (t)-[:HAS_FACT]->(f:Fact) RETURN t.id AS topic_id, count(f) AS facts ORDER BY topic_id',
    'orphans': 'MATCH (n) WHERE NOT (n)--() UNWIND labels(n) AS label RETURN label, n.id AS id ORDER BY label, id',
    'constraints': 'SHOW CONSTRAINTS YIELD name, type, entityType, labelsOrTypes, properties RETURN name, type, entityType, labelsOrTypes, properties',
    'indexes': 'SHOW INDEXES YIELD name, type, entityType, labelsOrTypes, properties, state RETURN name, type, entityType, labelsOrTypes, properties, state',
}


def assert_read_only(query):
    if query not in QUERIES.values() or re.search(r'\b(CREATE|MERGE|SET|DELETE|DROP|REMOVE|LOAD|FOREACH)\b', query, re.I):
        raise ValueError('Non-allowlisted audit query')


def duplicates(records):
    counts = Counter(row.get('id') for row in records)
    return {str(k): v for k, v in counts.items() if v > 1 or k is None}


def compare(local, remote, keys):
    left = {r['id']: {k: r.get(k, 0 if k == 'priority' else None) for k in keys} for r in local}
    right = {r['id']: {k: r.get(k, 0 if k == 'priority' else None) for k in keys} for r in remote if r.get('id')}
    return {'missing_in_aura': sorted(left.keys() - right.keys()), 'extra_in_aura': sorted(right.keys() - left.keys()),
            'different': [key for key in left.keys() & right.keys() if left[key] != right[key]]}


def main():
    from scripts.build_kg_seed import generate, validate
    from services.neo4j_service import Neo4jKnowledgeRepository
    from services.knowledge_service import normalize
    seed_path = ROOT / 'data/knowledge/curated_knowledge.json'
    seed = json.loads(seed_path.read_text(encoding='utf-8'))
    protected_names = ['.env', 'AGENTS.md', 'requirements.txt', 'frontend/package-lock.json',
        'start_backend.ps1', 'start_evaluation.ps1', 'start_neo4j.ps1', 'scripts/Initialize-TlsEnvironment.ps1',
        'data/knowledge/curated_knowledge.json', 'data/knowledge/DB_diabet.cypher',
        'backend/services/llm_service.py', 'backend/conversation/composition.py',
        'backend/conversation/history_repository.py', 'backend/api/chat_routes.py',
        'backend/agents/dl_prediction_agent.py', 'backend/agents/rule_based_agent.py']
    protected_names += [str(p.relative_to(ROOT)) for p in (ROOT/'outputs').rglob('*')
                        if p.is_file() and p.suffix in ('.json', '.png', '.md')]
    report = {'phase': '5.2A', 'created_utc': datetime.now(timezone.utc).isoformat(), 'status': 'OFFLINE_ONLY',
        'gemini_generation_requests': 0, 'gemini_count_requests': 0, 'aura_writes': 0,
        'protected_sha256': {p: sha256((ROOT/p).read_bytes()).hexdigest() for p in protected_names},
        'seed_validation': validate(seed), 'seed_cypher_matches_generator': generate(seed) == (ROOT/'data/knowledge/DB_diabet.cypher').read_text(encoding='utf-8'),
        'offline_fixture': 'scripts.faq_knowledge_p0.OfflineRepo reads the same curated JSON; not an independent dataset',
        'queries': {}, 'database': {}}
    logging.getLogger('neo4j').setLevel(logging.CRITICAL)
    repo = Neo4jKnowledgeRepository()
    try:
        from services.llm_service import LLMSettings
        report['permanent_effective_llm_disabled'] = not LLMSettings.from_env().enabled
        scheme = repo.uri.split('://')[0]
        context = ssl.create_default_context(cafile=os.environ.get('SSL_CERT_FILE'))
        report['tls'] = {'scheme': scheme, 'ca_environment_present': bool(os.environ.get('SSL_CERT_FILE')),
            'certificate_required': context.verify_mode == ssl.CERT_REQUIRED, 'hostname_check': context.check_hostname}
        if not report['permanent_effective_llm_disabled'] or scheme not in ('neo4j+s', 'bolt+s'):
            raise ValueError('Runtime safety precondition failed')
        repo.verify_connectivity()
        for name, query in QUERIES.items():
            assert_read_only(query)
            try:
                report['database'][name] = repo._read(query)
                report['queries'][name] = {'status': 'PASS', 'query': query}
            except Exception as exc:
                report['queries'][name] = {'status': 'BLOCKED', 'exception_class': type(exc).__name__}
        db = report['database']
        if all(key in db for key in ('topics', 'facts', 'sources', 'topic_relations')):
            topics, sources = [r['properties'] for r in db['topics']], [r['properties'] for r in db['sources']]
            facts = [{**r['properties'], 'source_id': r['sources'][0] if len(r['sources']) == 1 else r['sources']} for r in db['facts']]
            report['parity'] = {
                'topics': compare(seed['topics'], topics, ('name', 'summary', 'aliases', 'category', 'priority')),
                'sources': compare(seed['sources'], sources, ('title', 'publisher', 'url')),
                'facts': compare(seed['facts'], facts, ('text', 'topic_id', 'source_id')),
                'relations_match': {(r['from_topic'],r['to_topic']) for r in seed['relations']} == {(r['from_topic'],r['to_topic']) for r in db['topic_relations']}}
            report['quality'] = {'duplicate_identifiers': {k: duplicates(v) for k,v in [('Topic',topics),('Fact',facts),('Source',sources)]},
                'facts_missing_source': [r['properties'].get('id') for r in db['facts'] if not r['sources']],
                'facts_wrong_topic_cardinality': [r['properties'].get('id') for r in db['facts'] if len(r['topics']) != 1],
                'facts_wrong_source_cardinality': [r['properties'].get('id') for r in db['facts'] if len(r['sources']) != 1],
                'facts_topic_property_edge_mismatch': [r['properties'].get('id') for r in db['facts'] if r['topics'] != [r['properties'].get('topic_id')]],
                'missing_identifiers': {label: sum(not r.get('id') for r in rows) for label,rows in [('Topic',topics),('Fact',facts),('Source',sources)]}}
            near = []
            for i, a in enumerate(facts):
                for b in facts[i+1:]:
                    score = SequenceMatcher(None, normalize(a.get('text','')), normalize(b.get('text',''))).ratio()
                    if score >= .88:
                        near.append({'a': a.get('id'), 'b': b.get('id'), 'similarity': round(score,4),
                                     'classification': 'EXACT_TEXT' if a.get('text') == b.get('text') else 'NEAR_TEXT_REQUIRES_REVIEW'})
            report['quality']['duplicate_candidates'] = near
            from services.knowledge_service import KnowledgeRetrievalService
            from scripts.faq_knowledge_p0 import OfflineRepo
            live_service, offline_service = KnowledgeRetrievalService(repo), KnowledgeRetrievalService(OfflineRepo())
            report['runtime_projection_checks'] = []
            for question in ('HbA1c', 'type 2', 'Triệu chứng tiểu đường', 'Xét nghiệm đánh giá tiểu đường'):
                live_ids = [ev['fact_id'] for ev in live_service.query(question).get('_evidence', [])]
                offline_ids = [ev['fact_id'] for ev in offline_service.query(question).get('_evidence', [])]
                report['runtime_projection_checks'].append({'query': question, 'aura_ids': live_ids, 'offline_ids': offline_ids, 'match': live_ids == offline_ids})
            report['status'] = 'READ_ONLY_AUDIT_PASS' if all(r['status']=='PASS' for r in report['queries'].values()) else 'PARTIAL_SCHEMA_VISIBILITY'
    except Exception as exc:
        report['aura_error'] = {'exception_class': type(exc).__name__, 'status': 'BLOCKED_ENVIRONMENT'}
    finally:
        repo.close()
    target = ROOT/'outputs'/('phase52_audit_'+uuid4().hex[:12]+'.json')
    with target.open('x',encoding='utf-8') as file: json.dump(report,file,ensure_ascii=False,indent=2)
    print(json.dumps({'evidence': str(target.relative_to(ROOT)), 'status': report['status'],
        'seed': report['seed_validation'], 'labels': report['database'].get('labels'), 'quality': report.get('quality')}))
    return 0 if report['status'] == 'READ_ONLY_AUDIT_PASS' else 2


if __name__ == '__main__': sys.exit(main())
