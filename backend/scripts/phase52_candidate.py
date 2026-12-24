"""Explicit offline candidate overlay. No driver, env, application or write API."""
from copy import deepcopy
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
from scripts.build_kg_seed import validate

BASE = ROOT / 'data/knowledge/curated_knowledge.json'
CANDIDATE = ROOT / 'data/knowledge/candidates/phase52_enhancement_v2_c1.json'


def load_candidate(candidate=None, base=None):
    base = deepcopy(base if base is not None else json.loads(BASE.read_text(encoding='utf-8')))
    candidate = deepcopy(candidate if candidate is not None else json.loads(CANDIDATE.read_text(encoding='utf-8')))
    if candidate['base_version'] != base['version']:
        raise ValueError('baseline version mismatch')
    merged = deepcopy(base)
    for key in ('topics', 'facts', 'sources'):
        old = {row['id'] for row in base[key]}
        if any(row['id'] in old for row in candidate[key]):
            raise ValueError('candidate overwrites existing identifier')
        merged[key].extend(candidate[key])
    merged['relations'].extend(candidate['relations'])
    for topic_id, aliases in candidate['alias_additions'].items():
        topic = next(t for t in merged['topics'] if t['id'] == topic_id)
        topic['aliases'] = list(dict.fromkeys(topic['aliases'] + aliases))
    validate(merged)
    merged['version'] = candidate['version']
    merged['source_verifications'] = deepcopy(candidate['source_verifications'])
    used = {f['source_id'] for f in merged['facts']}
    if any(s['id'] not in used for s in merged['sources']):
        raise ValueError('orphan source')
    for fact in candidate['facts']:
        meta = fact['knowledge']
        review = candidate['source_verifications'].get(fact['source_id'], {})
        if meta.get('verification_status') != 'SOURCE_VERIFIED' or review.get('status') != 'SOURCE_VERIFIED':
            raise ValueError('unverified candidate fact')
        if not fact.get('source_locator') or not meta.get('purpose') or not isinstance(meta.get('conditions'), dict):
            raise ValueError('incomplete applicability/provenance')
        if not all(review.get(k) for k in ('version', 'retrieved_at', 'locator')):
            raise ValueError('missing source review')
        from services.knowledge_service import _safe_evidence
        source = next(s for s in merged['sources'] if s['id'] == fact['source_id'])
        topic = next(t for t in merged['topics'] if t['id'] == fact['topic_id'])
        if not _safe_evidence({'fact_id': fact['id'], 'topic_id': topic['id'], 'topic_name': topic['name'],
                              'text': fact['text'], 'source_id': source['id'], 'source_title': source['title'],
                              'source_url': source['url'], 'publisher': source['publisher'],
                              'knowledge_json': json.dumps(meta), 'source_version': review['version'],
                              'source_locator': fact['source_locator']}):
            raise ValueError('candidate incompatible with safe retrieval metadata')
        for claim in meta.get('numeric_claims', []):
            if not claim.get('unit') or not claim.get('meaning'):
                raise ValueError('numeric claim missing unit or meaning')
            if not re.search(r'(?<!\d)' + re.escape(str(claim['value'])) + r'(?!\d)', fact['text']):
                raise ValueError('numeric claim not in fact')
            units = {'years': r'tuổi|năm', 'hours': r'giờ', 'hour': r'giờ',
                     'kg/m²': 'kg/m²', '%': '%', 'mg/dL': 'mg/dL', 'g': r'\bg\b'}
            if claim['unit'] not in units or not re.search(units[claim['unit']], fact['text']):
                raise ValueError('numeric unit inconsistent with fact')
        clinical_text = re.sub(r'\btype\s+2\b', '', fact['text'], flags=re.I)
        text_numbers = set(re.findall(r'(?<!\w)[0-9]+(?:\.[0-9]+)?(?!\w)', clinical_text))
        declared = {str(claim['value']) for claim in meta.get('numeric_claims', [])}
        version_years = set(re.findall(r'\b(?:19|20)[0-9]{2}\b', review['version']))
        if text_numbers - declared - version_years:
            raise ValueError('undeclared numeric claim')
    return merged, candidate


class CandidateRepository:
    """Same per-topic pool contract as Aura; selected only by explicit injection."""
    def __init__(self, enhanced=True, data=None):
        merged, self.candidate = load_candidate()
        self.data = deepcopy(data if data is not None else merged if enhanced else json.loads(BASE.read_text(encoding='utf-8')))
        self.topics = {t['id']: t for t in self.data['topics']}
        self.sources = {s['id']: s for s in self.data['sources']}

    def readiness(self):
        return 'ready'

    def knowledge_version(self):
        return self.data['version']

    def list_topics(self):
        return list(self.topics.values())

    def evidence_for_topics(self, topic_ids, limit=24):
        rows = []
        for topic_id in topic_ids[:2]:
            facts = sorted((f for f in self.data['facts'] if f['topic_id'] == topic_id), key=lambda f: f['id'])
            for f in facts[:max(1, min(limit, 48))]:
                source = self.sources.get(f['source_id'])
                if source is None:
                    continue
                from services.knowledge_serialization import evidence_row, node_properties
                row = evidence_row(self.topics[topic_id], node_properties('Fact', f, self.data.get('source_verifications', self.candidate['source_verifications'])), source)
                rows.append(row)
        return rows
