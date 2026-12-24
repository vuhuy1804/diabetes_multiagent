"""Lossless Neo4j property projection for public curated KG data only."""
import json
import math


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def properties(value):
    def scalar(v):
        return type(v) in (str, bool, int) or type(v) is float and math.isfinite(v)
    for key, item in value.items():
        if not isinstance(key, str) or not (scalar(item) or isinstance(item, list) and
                (not item or all(type(v) is type(item[0]) and scalar(v) for v in item))):
            raise ValueError('Unsupported Neo4j property type')
    return value


def node_properties(kind, row, reviews=None):
    result = dict(row)
    if kind == 'Fact':
        result.pop('source_id', None)  # relationship owns the source reference
        if 'knowledge' in result:
            meta = result.pop('knowledge')
            from services.knowledge_applicability import valid_conditions
            review = (reviews or {}).get(row['source_id'], {})
            if (meta.get('verification_status') != 'SOURCE_VERIFIED' or not valid_conditions(meta.get('conditions'))
                    or review.get('status') != 'SOURCE_VERIFIED'
                    or not all(isinstance(review.get(k), str) and review[k].strip()
                               for k in ('version', 'retrieved_at', 'locator')) or not row.get('source_locator')):
                raise ValueError('Missing scoped knowledge provenance')
            result.update(knowledge_json=canonical(meta), source_version=review['version'],
                          source_retrieved_at=review['retrieved_at'], source_verification_json=canonical(review))
    if kind == 'Topic':
        result.setdefault('priority', 0)
    if kind == 'Source' and row['id'] in (reviews or {}):
        result['verification_json'] = canonical(reviews[row['id']])
        result['retrieved_at'] = reviews[row['id']]['retrieved_at']
    return properties(result)


def evidence_row(topic, fact, source):
    row = dict(topic_id=topic['id'], topic_name=topic['name'], fact_id=fact['id'], text=fact['text'],
               source_id=source['id'], source_title=source['title'], publisher=source['publisher'], source_url=source['url'])
    for key in ('knowledge_json', 'source_version', 'source_locator', 'source_retrieved_at', 'source_verification_json', 'batch_id'):
        if key in fact:
            row[key] = fact[key]
    return row
