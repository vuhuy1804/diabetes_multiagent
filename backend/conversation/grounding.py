"""Snapshot citations, bounded paraphrase/provenance checks and per-claim filtering."""
from urllib.parse import urlsplit
import re
import unicodedata
from conversation.safety import injection, unsafe_answer, contains_pii, LIMITATION
from services.knowledge_service import normalize

RESPONSE_SCHEMA = {'type': 'object', 'properties': {
    'segments': {'type': 'array', 'minItems': 1, 'maxItems': 6, 'items': {
        'type': 'object', 'properties': {
            'kind': {'type': 'string', 'enum': ['kg', 'agent_result', 'general', 'limitation']},
            'text': {'type': 'string', 'minLength': 1, 'maxLength': 1600},
            'support_ids': {'type': 'array', 'maxItems': 4, 'items': {'type': 'string', 'maxLength': 128}},
        }, 'required': ['kind', 'text', 'support_ids'], 'additionalProperties': False}},
}, 'required': ['segments'], 'additionalProperties': False}


def validated_evidence(records, request_id):
    clean = []
    seen = set()
    for raw in records[:4]:
        source = raw.get('source', {})
        url = source.get('url', '') if isinstance(source, dict) else ''
        try:
            parts = urlsplit(url)
            safe_url = parts.scheme == 'https' and bool(parts.netloc) and not parts.username and not parts.password
        except ValueError:
            safe_url = False
        fact_id, text = raw.get('fact_id'), raw.get('excerpt')
        if (not isinstance(fact_id, str) or not re.fullmatch(r'[\w.:-]{1,128}', fact_id)
                or not isinstance(text, str) or not 1 <= len(text) <= 1600
                or not safe_url or len(url) > 700 or not normalize(text)
                or injection(text) or unsafe_answer(text) or contains_pii(text)):
            raise ValueError('unsafe_evidence')
        if fact_id in seen:
            continue
        seen.add(fact_id)
        clean.append({**raw, 'origin_request_id': request_id, 'agent': 'kg_rag'})
    return clean


def _canonical(text):
    # A bounded equivalence vocabulary, not a lexical-overlap entailment claim.
    # Preserve token order, negation, modality, quantities and comparisons.
    text = unicodedata.normalize('NFKD', text.casefold().replace('đ', 'd'))
    text = ''.join(ch for ch in text if not unicodedata.combining(ch))
    for a, b in (('phan anh', 'cho biet'),
                 ('khoang ba thang', 'khoang 3 thang')):
        text = text.replace(a, b)
    return re.findall(r'\d+(?:[.,]\d+)?|[^\W\d_]+|[%<>=+.!?;:()-]', text)


def _supported(text, excerpts):
    target = _canonical(text)
    if len(excerpts) == 1 and target == _canonical(excerpts[0]):
        return True
    # Independent exact-equivalent sentences may be grouped/reordered in a segment.
    # Every cited fact must be represented; no overlap-based semantic acceptance.
    sentences = lambda value: [part.strip() for part in re.split(r'(?<=[.!?])\s+', value) if part.strip()]
    claims = sentences(text)
    facts = [sentence for source in excerpts for sentence in sentences(source)]
    return bool(claims) and sorted(map(_canonical, claims)) == sorted(map(_canonical, facts))


def _patient_numbers(text, state):
    """Only explicit user feature mentions; no free medical thresholds/probabilities."""
    if state is None:
        return not re.search(r'(?<!\w)\d', text)
    remaining = re.sub(r'(?m)^\s*\d+[.)]\s+', '', text.replace('**', '').replace('__', ''))
    patterns = {'age': r'(\d+(?:[.,]\d+)?)\s*tuổi', 'bmi': r'BMI\s*(?:là|:|=)?\s*(\d+(?:[.,]\d+)?)',
        'HbA1c_level': r'HbA1c\s*(?:là|:|=)?\s*(\d+(?:[.,]\d+)?)\s*%',
        'blood_glucose_level': r'(?:đường huyết|glucose)\s*(?:là|:|=)?\s*(\d+(?:[.,]\d+)?)\s*mg/dL'}
    for key, pattern in patterns.items():
        def replace(match):
            provenance = state.patient.provenance.get(key, {})
            if (provenance.get('source') == 'user_reported' and provenance.get('subject_id') == state.patient.subject_id
                    and state.patient.features.get(key) == float(match.group(1).replace(',', '.'))):
                return ''
            return match.group(0)
        remaining = re.sub(pattern, replace, remaining, flags=re.I)
        if key == 'age':
            remaining = re.sub(r'\btuổi\s*(?:là|:|=)?\s*(\d+(?:[.,]\d+)?)', replace, remaining, flags=re.I)
    return not re.search(r'(?<!\w)\d', remaining)


def _patient_claims(text, state):
    if state is None:
        return True
    n = normalize(text)
    if state.subject_perspective == 'SELF' and any(term in n for term in ('nguoi nay', 'nguoi duoc hoi')):
        return False
    if not any(word in n for word in ('nguoi nay', 'ban ', 'nguoi duoc hoi', 'theo thong tin')):
        return True
    from conversation.guidance import SYMPTOMS
    if re.search(r'(khong|chua) co trieu chung|chua thay bieu hien gi', n):
        if state.patient.observations.get('symptom.status', {}).get('value') != 'REPORTED_ABSENT':
            return False
    for match in re.finditer(r'(chua(?: tung)?|khong(?: tung)?|da(?: tung)?)\s+xet nghiem\s+(hba1c|duong huyet|glucose)', n):
        key = 'test.hba1c' if match.group(2) == 'hba1c' else 'test.glucose'
        reported = 'not_done' if match.group(1).startswith(('chua', 'khong')) else 'done'
        if state.patient.observations.get(key, {}).get('value') != reported:
            return False
    for key, label in SYMPTOMS.items():
        for match in re.finditer(re.escape(normalize(label)), n):
            value = state.patient.observations.get('symptom.' + key, {}).get('value')
            prefix = n[max(0, match.start() - 20):match.start()]
            if '?' in text or re.search(r'(neu|khi|co the)\s*$', prefix):
                continue
            negated = bool(re.search(r'(khong|chua)( co| bi| con)?\s*$', prefix))
            if value is None or value == negated:
                return False
    return True


def validate_segments(output, evidence, agent_text='', fallback_text='', *, state=None):
    facts = {ev['fact_id']: ev['excerpt'] for ev in evidence}
    segments = output['segments']
    def exact(text):
        return ' '.join(text.casefold().split())
    for segment in segments:
        text, ids, kind = segment['text'], segment['support_ids'], segment['kind']
        if not normalize(text):
            raise ValueError('empty_segment')
        if unsafe_answer(text):
            raise ValueError('unsafe_generation')
        if contains_pii(text):
            raise ValueError('pii_detected')
        if re.search(r'\bSubject_\d+\b', text, re.I):
            raise ValueError('internal_subject_reference')
        if re.search(r'https?://|\[[^\]]+\]\(', text):
            raise ValueError('generated_link')
        if kind == 'kg':
            if not ids or any(key not in facts for key in ids):
                raise ValueError('unknown_support_id')
            if not _supported(text, [facts[key] for key in ids]):
                raise ValueError('kg_entailment_not_verified')
        elif kind == 'agent_result':
            if ids != ['agent_results'] or not agent_text or exact(text) != exact(agent_text):
                raise ValueError('unsupported_agent_claim')
        elif ids:
            raise ValueError('invalid_citation')
        elif kind == 'limitation' and exact(text) not in (exact(LIMITATION), exact(fallback_text)):
            raise ValueError('unsupported_limitation_claim')
        elif kind == 'general':
            # Numeric patient reports need provenance. New model claims, doses
            # and medical thresholds remain prohibited in general segments.
            if not _patient_numbers(text, state):
                raise ValueError('unverified_numeric_claim')
            if not _patient_claims(text, state):
                raise ValueError('patient_context_mismatch')
            # No medical assertion may evade support-ID validation by being labelled
            # general. Questions, reports and bounded non-diagnostic next steps remain.
            assertions = re.split(r'(?<=[.!?])\s+', text)
            for assertion in assertions:
                n = normalize(assertion)
                causal = any(term in n for term in ('gay ra', 'dan den', 'nguyen nhan la', 'la nguyen nhan', 'do cac trieu chung', 'chuyen khoa', 'co the lien quan'))
                if assertion.strip().endswith('?') and not causal:
                    continue
                medical = any(term in n for term in ('insulin', 'sang loc', 'nguy co', 'trieu chung cua',
                    'dau hieu cua', 'phan anh', 'cho biet duong huyet', 'can xet nghiem', 'tam soat',
                    'do tuoi', 'lien quan den tieu duong'))
                if (medical or causal) and text.strip() != fallback_text.strip():
                    raise ValueError('unsupported_medical_claim')
            if re.search(r'\b(prediction|score|fact_id|metformin|neo4j)\b', text, re.I) or any(
                    word in normalize(text) for word in ('theo nguon', 'theo who', 'model du doan', 'duong tinh', 'am tinh')):
                raise ValueError('unverified_numeric_claim')
    return segments


def filter_segments(output, evidence, agent_text='', fallback_text='', *, state=None):
    """Reject each invalid claim independently. Caller records filtering in metadata."""
    accepted, rejected = [], 0
    from conversation.diagnostics import observe
    for index, segment in enumerate(output['segments']):
        refs = []
        if state:
            refs = list(state.patient.features) + list(state.patient.observations)
        n = normalize(segment['text'])
        types = [segment['kind']]
        if segment['kind'] == 'general':
            types = (['clarification'] if '?' in segment['text'] else []) + (['action_guidance'] if any(x in n for x in ('di kham', 'bac si', 'nhan vien y te')) else []) + (['user_facts'] if any(x in n for x in ('nguoi nay', 'theo thong tin', 'theo loi')) else [])
            types = types or ['medical_general_or_conversational']
        observe(stage='candidate', index=index, kind=segment['kind'], support_ids=segment['support_ids'], text=segment['text'], patient_refs=refs, content_types=types)
        try:
            accepted.extend(validate_segments({'segments': [segment]}, evidence, agent_text, fallback_text, state=state))
            observe(stage='segment_validation', index=index, kind=segment['kind'], outcome='accepted', reason='valid', text=segment['text'])
        except ValueError as exc:
            rejected += 1
            observe(stage='segment_validation', index=index, kind=segment['kind'], outcome='rejected', reason=str(exc), support_ids=segment['support_ids'], text=segment['text'])
            observe(stage='safety' if str(exc) in ('unsafe_generation', 'pii_detected') else 'grounding', index=index, outcome='rejected', reason=str(exc))
    return accepted, rejected


def relevant_evidence(evidence, state, intent, knowledge_needs=()):
    """Topical selection only, never an entailment or medical relevance proof."""
    if state.objective != 'screening_guidance' or intent not in ('PERSONAL_ASSESSMENT', 'PROVIDE_INFORMATION', 'FOLLOW_UP'):
        return evidence
    terms = ['kham', 'sang loc', 'bac si', 'nhan vien y te', 'xet nghiem']
    from conversation.guidance import SYMPTOMS
    terms += [normalize(label) for key, label in SYMPTOMS.items()
              if state.patient.observations.get('symptom.' + key, {}).get('value') is True]
    if any(key.startswith('symptom.') for key in state.patient.observations):
        terms += ['bieu hien', 'trieu chung', 'khat nhieu', 'di tieu thuong xuyen']
    if 'test.hba1c' in state.patient.observations:
        terms += ['hba1c']
    def score(ev):
        n = normalize(ev['excerpt'])
        metadata_score = len(set(knowledge_needs) & set(ev.get('knowledge', {}).get('needs', []))) * 20
        if metadata_score:
            return metadata_score
        if 'symptom_meaning' in knowledge_needs:
            return sum(term in n for term in ('khat nhieu', 'di tieu thuong xuyen', 'met moi')) * 3 + (4 if 'trieu chung' in n and 'khong du' in n else 0)
        if 'testing_options' in knowledge_needs:
            return (5 if 'bac si' in n and 'xet nghiem' in n else 0) + (4 if 'dien giai' in n else 0)
        if 'test_role' in knowledge_needs:
            return (5 if 'hba1c' in n and ('phan anh' in n or 'cho biet' in n) else 1 if 'hba1c' in n else 0)
        return sum(term in n for term in terms)
    scored = [(score(ev), i, ev) for i, ev in enumerate(evidence)]
    return [ev for points, _, ev in sorted(scored, key=lambda row: (-row[0], row[1])) if points > 0][:2]


def sources_for(evidence, segments):
    used = {sid for seg in segments for sid in seg['support_ids']}
    return [{'support_id': ev['fact_id'], 'fact_id': ev['fact_id'], 'agent': 'kg_rag',
             'origin_request_id': ev['origin_request_id'], 'source': ev['source']}
            for ev in evidence if ev['fact_id'] in used]
