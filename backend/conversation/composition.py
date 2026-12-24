"""Deterministic planning/composition of validated content, without semantic inference."""
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
import json
import re

from conversation.safety import contains_pii, unsafe_answer
from services.knowledge_service import normalize


@dataclass(frozen=True)
class ResponsePlan:
    mode: str
    order: tuple
    questions_allowed: bool
    incremental: bool = False

    def prompt_hint(self):
        return {'mode': self.mode, 'order': list(self.order), 'questions_allowed': self.questions_allowed,
                'incremental': self.incremental}


def plan_response(state, message, intent, *, safety=False, agent_text=''):
    from conversation.guidance import clinical_turn
    from conversation.intent_router import action_guidance
    if safety:
        return ResponsePlan('safety', ('main',), False)
    knowledge = intent == 'KNOWLEDGE_QUERY' or (intent == 'FOLLOW_UP' and state.current_topic is not None and state.objective is None and not agent_text)
    if knowledge:
        return ResponsePlan('knowledge', ('evidence', 'main', 'uncertainty', 'other'), False)
    if clinical_turn(state, intent):
        order = ('main', 'context', 'evidence', 'next_step', 'uncertainty', 'other', 'question')
        if not action_guidance(message):
            order = ('context', 'main', 'evidence', 'next_step', 'uncertainty', 'other', 'question')
        from conversation.extraction import extract_patient
        data = extract_patient(message)
        incremental = bool((data.values or data.observations) and not action_guidance(message)
                           and any(m.role == 'assistant' and m.subject_id == state.patient.subject_id for m in state.history))
        return ResponsePlan('clinical', order, bool(state.missing_information), incremental)
    return ResponsePlan('conversation', ('main', 'context', 'evidence', 'next_step', 'uncertainty', 'other', 'question'), True)


@dataclass
class Part:
    segment: dict
    origin: str
    role: str


@dataclass
class ComposedResponse:
    segments: list
    origins: list
    answer: str
    removed_count: int


def _exact(text):
    # Accent/negation/units/punctuation remain significant for deduplication.
    return ' '.join(text.casefold().split())


def knowledge_key(segment, evidence):
    """Exact content AND cited source snapshot; no cross-source deduplication."""
    refs = set(segment['support_ids'])
    snapshots = [{k: ev[k] for k in ('fact_id', 'excerpt', 'source', 'knowledge', 'applicability') if k in ev}
                 for ev in evidence if ev['fact_id'] in refs]
    return sha256(json.dumps([segment, snapshots], ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def _action_key(text, state):
    # Full-sentence audited equivalents only. Conditional/specialist/timing/extra
    # qualification variants never match and are retained independently.
    who = 'Bạn' if state.subject_perspective == 'SELF' else 'Người được hỏi'
    allowed = (f'{who} nên đi khám để được đánh giá trực tiếp.',
               f'{who} nên sắp xếp đi khám để được đánh giá trực tiếp.')
    return 'evaluation_action' if _exact(text) in {_exact(value) for value in allowed} else None


def _role(segment, state):
    if segment['kind'] in ('kg', 'agent_result'):
        return 'evidence'
    text = segment['text'].strip()
    if text.endswith('?'):
        return 'question'
    if _action_key(text, state):
        return 'main'
    n = normalize(text)
    if n.startswith(('ban cho biet', 'nguoi duoc hoi cho biet', 'theo thong tin', 'theo loi khai')):
        return 'context'
    if n.startswith(('khi di kham', 'khi trao doi', 'hay trinh bay', 'hay mo ta')):
        return 'next_step'
    if segment['kind'] == 'limitation':
        return 'uncertainty'
    return 'other'


def _server_parts(segments, state, *, safety=False):
    result = []
    for segment in segments:
        # Only authored server policy is split at complete sentence boundaries;
        # model statements and KG claims remain unchanged, including qualifiers.
        pieces = [segment['text']]
        if segment['kind'] == 'limitation' and not safety:
            pieces = re.split(r'(?<=[.!?])\s+', segment['text'])
        for text in pieces:
            if text.strip():
                value = {**deepcopy(segment), 'text': text.strip()}
                result.append(Part(value, 'server', _role(value, state)))
    return result


def _key(part, state):
    segment = part.segment
    action = _action_key(segment['text'], state)
    if action and not segment['support_ids']:
        return ('action', action)
    # Do not deduplicate different citations, kinds, numeric/conditional scope.
    return (segment['kind'], _exact(segment['text']), tuple(sorted(segment['support_ids'])))


def compose_response(segments, llm_segments, server_segments, *, state, plan,
                     evidence, agent_text='', fallback_text=''):
    """Reorder/deduplicate only; every retained model segment is validated again."""
    from conversation.grounding import validate_segments
    trusted = _server_parts(server_segments, state, safety=plan.mode == 'safety')
    # Only exact previously displayed claims for this subject can be omitted on
    # a data-only update. New citations, qualifiers and safety policy survive.
    repeated_claims = [part.segment['text'] for part in trusted
                       if part.segment['kind'] == 'kg'
                       and knowledge_key(part.segment, evidence) in state.patient.displayed_knowledge]
    omit = set(repeated_claims[1:]) if (plan.incremental and not any(
        key.startswith('symptom.') and item['value'] is True
        for key, item in state.patient.observations.items())) else set()
    def repeated(part):
        return (part.segment['kind'] == 'kg' and part.segment['text'] in omit
                and knowledge_key(part.segment, evidence) in state.patient.displayed_knowledge)
    trusted = [part for part in trusted if not repeated(part)]
    trusted_values = [part.segment for part in trusted]
    pool = []
    for segment in segments:
        if segment in llm_segments:
            pool.append(Part(deepcopy(segment), 'validated_llm', _role(segment, state)))
        else:
            if segment not in server_segments:
                # Knowledge completeness may append an authored limitation.
                # Caller must explicitly supply all trusted server segments.
                raise ValueError('untrusted_composition_content')
            pool.extend(_server_parts([segment], state, safety=plan.mode == 'safety'))
    if plan.mode == 'safety':
        pool = trusted
    else:
        pool = [part for part in pool if not repeated(part)
                and (plan.questions_allowed or part.role != 'question')]
    # Prefer retained model prose for an identical/audited-equivalent component.
    # Citation-bearing segments with different supports always remain separate.
    kept, positions = [], {}
    for part in pool:
        key = _key(part, state)
        if key in positions:
            index = positions[key]
            if kept[index].origin == 'server' and part.origin == 'validated_llm':
                kept[index] = part
        else:
            positions[key] = len(kept); kept.append(part)
    if plan.mode != 'safety':
        ranks = {role: i for i, role in enumerate(plan.order)}
        kept.sort(key=lambda part: ranks.get(part.role, len(ranks)))
    if not kept:
        raise ValueError('missing_required_answer')
    for part in kept:
        segment = part.segment
        if unsafe_answer(segment['text']) or contains_pii(segment['text']):
            raise ValueError('unsafe_composition')
        if part.origin == 'validated_llm' or segment['kind'] in ('kg', 'agent_result', 'general'):
            validate_segments({'segments': [segment]}, evidence, agent_text, fallback_text, state=state)
        elif segment not in trusted_values:
            raise ValueError('untrusted_composition_content')
    if plan.mode == 'clinical':
        # Every required server component must survive or have a full audited
        # equivalent. No evidence/qualification is removed by lexical overlap.
        actual = {_key(part, state) for part in kept}
        for part in trusted:
            if part.role != 'question' and _key(part, state) not in actual:
                # A validated grouped KG segment may already cover required IDs.
                if part.segment['kind'] == 'kg' and set(part.segment['support_ids']).issubset(
                        {ref for p in kept if p.segment['kind'] == 'kg' for ref in p.segment['support_ids']}):
                    continue
                raise ValueError('missing_required_answer')
    # Whitespace-only layout changes do not rewrite/merge medical claims or IDs.
    paragraphs, previous_role = [], None
    for part in kept:
        text = part.segment['text']
        if part.segment['kind'] == 'kg' and not re.search(r'(?m)^\s*(?:[-*#>]|\d+[.)])\s', text):
            text = re.sub(r'\n\s*\n', ' ', text)
        if paragraphs and part.role == previous_role and part.role in ('evidence', 'next_step', 'uncertainty'):
            paragraphs[-1] += ' ' + text
        else:
            paragraphs.append(text)
        previous_role = part.role
    return ComposedResponse([part.segment for part in kept], [part.origin for part in kept],
        '\n\n'.join(paragraphs), len(pool) - len(kept))
