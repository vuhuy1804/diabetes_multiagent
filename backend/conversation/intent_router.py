"""Luật rõ ràng trước; LLM plan chỉ đề xuất intent/query, không thực thi Agent."""
from dataclasses import dataclass
from copy import deepcopy
import re

from conversation.context_builder import ContextBuilder
from conversation.safety import cloud_allowed, contains_pii
from services.knowledge_service import normalize, validate_question
from services.llm_service import LLMError

INTENTS = ('GENERAL_CHAT', 'KNOWLEDGE_QUERY', 'PERSONAL_ASSESSMENT', 'PROVIDE_INFORMATION',
           'CLARIFICATION', 'FOLLOW_UP', 'CONFIRMATION', 'EMERGENCY', 'OUT_OF_SCOPE')
TOPICS = {'hba1c': 'HbA1c', 'glucose': 'đường huyết', 'nutrition': 'dinh dưỡng tiểu đường',
          'symptoms': 'triệu chứng tiểu đường', 'exercise': 'vận động tiểu đường',
          'type2': 'tiểu đường type 2', 'type1': 'tiểu đường type 1', 'types': 'các loại tiểu đường'}
PLAN_SCHEMA = {'type': 'object', 'properties': {
    'intent': {'type': 'string', 'enum': list(INTENTS)},
    'query': {'type': 'string', 'maxLength': 500},
    'needs_clarification': {'type': 'boolean'},
}, 'required': ['intent', 'query', 'needs_clarification'], 'additionalProperties': False}


@dataclass
class ChatPlan:
    intent: str
    query: str = ''
    clarify: bool = False
    warning: str | None = None
    knowledge_needs: tuple = ()


def guidance_knowledge(state, message):
    """One scoped retrieval for the current knowledge need, never all patient turns."""
    if state.objective != 'screening_guidance' or state.assessment_requested:
        return (), ''
    from conversation.extraction import extract_patient
    data = extract_patient(message)
    if data.observations.get('test.hba1c'):
        return ('test_role',), 'HbA1c là gì?'
    if data.observations.get('test.glucose'):
        return ('testing_options',), 'Xét nghiệm đánh giá tiểu đường'
    if state.current_topic == 'hba1c' and 'phu hop' in normalize(message):
        return ('test_role',), 'HbA1c là gì?'
    if any(key.startswith('symptom.') and item['value'] is True for key, item in data.observations.items()) or (
            (action_guidance(message) or 'age' in data.values) and any(key.startswith('symptom.') and item['value'] is True
            for key, item in state.patient.observations.items())):
        return ('symptom_meaning',), 'Triệu chứng tiểu đường' + ('; đi khám' if action_guidance(message) else '')
    if 'age' in data.values:
        # Legacy topics retain the testing query; metadata-capable retrieval may
        # resolve the age need to a separately sourced screening topic.
        return ('age_screening', 'testing_options'), 'Xét nghiệm đánh giá tiểu đường'
    if data.observations.get('symptom.status', {}).get('value') == 'REPORTED_ABSENT':
        return ('testing_options',), 'Xét nghiệm đánh giá tiểu đường'
    n = normalize(message)
    if any(term in n for term in ('tien su gia dinh', 'bo toi bi', 'me toi bi', 'anh chi em')):
        return ('family_history', 'risk_context'), 'Yếu tố nguy cơ tiểu đường: tiền sử gia đình'
    if any(term in n for term in ('it van dong', 'thua can', 'beo phi', 'bmi')):
        return ('weight_activity', 'bmi_context'), 'Yếu tố nguy cơ tiểu đường: BMI và ít vận động'
    if action_guidance(message) or 'quay lai' in normalize(message):
        return ('testing_options',), 'Xét nghiệm đánh giá tiểu đường'
    return (), ''


def action_guidance(message):
    n = normalize(message)
    return any(x in n for x in ('nen lam gi', 'can lam gi', 'nen di kham', 'co can di kham',
                               'co nen di kham', 'buoc tiep theo', 'gio phai lam sao'))


def comparison_targets(state, message):
    n = normalize(message)
    targets = set()
    patterns = {'hba1c': r'\b(?:hba1c|a1c)\b', 'glucose': r'glucose|duong huyet',
                'type1': r'type\s*1', 'type2': r'type\s*2'}
    for key, pattern in patterns.items():
        if re.search(pattern, n):
            targets.add(key)
    if any(term in n for term in ('no khac', 'chi so nay', 'chi so do')) and state.current_topic in patterns:
        targets.add(state.current_topic)
    return targets, patterns


def guidance_query(state, message):
    # Keep the action intent; do not let the last test keyword replace it.
    symptoms = [label for key, label in (('thirst', 'khát nước'), ('frequent_urination', 'đi tiểu nhiều'),
        ('fatigue', 'mệt mỏi'), ('weight_loss', 'sụt cân'))
        if state.patient.observations.get('symptom.' + key, {}).get('value') is True]
    return ('tiểu đường: khi nào nên đi khám, triệu chứng và xét nghiệm' +
            (': ' + ', '.join(symptoms) if symptoms else ''))[:500]


def update_topic(state, message):
    n = normalize(message)
    for key, patterns in (('type2', ('type 2', 'type2')), ('type1', ('type 1', 'type1')),
                          ('hba1c', ('hba1c', 'a1c')), ('glucose', ('duong huyet', 'glucose')),
                          ('nutrition', ('an gi', 'dinh duong')), ('symptoms', ('trieu chung',)),
                          ('exercise', ('van dong', 'tap luyen'))):
        if any(p in n for p in patterns):
            state.current_topic = key
            return


def resolve_query(state, message):
    n = normalize(message)
    if 'type' in n and not re.search(r'type\s*[12]', n) and state.current_topic in ('type1', 'type2'):
        message = TOPICS[state.current_topic] + ': ' + message
    explicit = any(x in n for x in ('hba1c', 'glucose', 'duong huyet', 'type 1', 'type 2', 'type1', 'type2', 'trieu chung', 'tieu duong', 'dai thao duong'))
    follow = any(x in n for x in ('chi so nay', 'chi so do', 'vay', 'con ', 'tai sao', 'giai thich them', 'no khac', 'no co'))
    if follow and (not explicit or any(term in n for term in ('chi so nay', 'chi so do', 'no khac'))):
        topic = TOPICS.get(state.current_topic)
        if not topic:
            return '', True
        message = f'{topic}: {message}'
    try:
        return validate_question(message), False
    except ValueError:
        return '', True


def plan_turn(state, message, *, llm, budget, supplied=False):
    n = normalize(message)
    if n in ('xin chao', 'chao', 'hello', 'hi', 'cam on', 'ban la ai', 'ban lam duoc gi'):
        return ChatPlan('GENERAL_CHAT')
    if state.patient.results and any(x in n for x in ('ket qua', 'score', 'nhan dataset', 'co luat')):
        return ChatPlan('CLARIFICATION')
    if any(x in n for x in ('phan tich', 'danh gia nguy co', 'chay model', 'chay mo hinh', 'du doan nguy co')):
        return ChatPlan('PERSONAL_ASSESSMENT')
    if action_guidance(message):
        return ChatPlan('FOLLOW_UP' if state.objective == 'screening_guidance' else 'PERSONAL_ASSESSMENT', guidance_query(state, message))
    if 'phu hop' in n and any(term in n for term in ('voi toi', 'voi thay', 'voi co', 'truong hop', 'subject_')):
        return ChatPlan('PERSONAL_ASSESSMENT', guidance_query(state, message))
    if 'quay lai' in n and ('truong hop' in n or 'nguoi' in n or 'subject_' in n):
        return ChatPlan('FOLLOW_UP', guidance_query(state, message))
    if 'no khac' in n:
        query, unclear = resolve_query(state, message)
        return ChatPlan('FOLLOW_UP', query, unclear)
    if any(x in n for x in ('la gi', 'khac gi', 'so sanh', 'nhung trieu chung', 'trieu chung gi', 'biet them ve')) and any(x in n for x in ('tieu duong', 'dai thao duong', 'hba1c', 'duong huyet', 'insulin', 'glucose', 'type')):
        query, unclear = resolve_query(state, message)
        return ChatPlan('CLARIFICATION' if unclear else 'KNOWLEDGE_QUERY', query, unclear)
    if supplied:
        return ChatPlan('PROVIDE_INFORMATION')
    if any(x in n for x in ('khat nuoc', 'chua tung xet nghiem')):
        return ChatPlan('PERSONAL_ASSESSMENT', guidance_query(state, message))
    if any(x in n for x in ('chi so nay', 'chi so do', 'giai thich them', 'tai sao', 'vay ', 'no khac', 'no co')):
        query, unclear = resolve_query(state, message)
        return ChatPlan('CLARIFICATION' if 'giai thich' in n else 'FOLLOW_UP', query, unclear)
    if any(x in n for x in ('tieu duong', 'dai thao duong', 'hba1c', 'duong huyet', 'insulin', 'glucose')):
        query, unclear = resolve_query(state, message)
        return ChatPlan('CLARIFICATION' if unclear else 'KNOWLEDGE_QUERY', query, unclear)
    if any(x in n for x in ('bong da', 'chung khoan', 'lap trinh', 'thoi tiet', 'bitcoin', 'dong co', 'sua xe', 'xe may')):
        return ChatPlan('OUT_OF_SCOPE')
    if n in ('co', 'khong', 'dong y', 'xac nhan'):
        return ChatPlan('CLARIFICATION', clarify=True)
    if not cloud_allowed(state, message):
        return ChatPlan('CLARIFICATION', clarify=True, warning='consent_required')
    try:
        safe = deepcopy(state)
        from conversation.privacy import safe_history, permission
        safe.history = safe_history(safe)
        safe.patient.notes = [note for note in safe.patient.notes if not contains_pii(note['text'])]
        built = ContextBuilder(history_turns=2).build(safe, message, PLAN_SCHEMA,
            max_input_tokens=min(3000, budget.max_input - budget.input_reserved))
        result = llm.generate(built.request, PLAN_SCHEMA, budget=budget,
                              max_output=400, consent=permission(state))
        data = result.output
        if data['intent'] not in INTENTS:
            raise LLMError('invalid_structured_output')
        # Plan không xác nhận inference; chỉ được nâng cờ an toàn để dùng template
        # server. Rewrite phải giữ ý/token user, không thêm dữ kiện.
        intent = data['intent']
        if intent == 'CONFIRMATION':
            return ChatPlan('CLARIFICATION', clarify=True, warning='invalid_llm_plan')
        if intent == 'EMERGENCY':
            return ChatPlan('EMERGENCY')
        query, unclear = resolve_query(state, message)
        proposed = normalize(data['query'])
        allowed = set(normalize(message + ' ' + TOPICS.get(state.current_topic, '')).split())
        if proposed and not set(proposed.split()).issubset(allowed):
            return ChatPlan('CLARIFICATION', clarify=True, warning='invalid_llm_plan')
        return ChatPlan(intent, query, data['needs_clarification'] or unclear)
    except Exception as exc:
        return ChatPlan('CLARIFICATION', clarify=True,
                        warning=exc.code if isinstance(exc, LLMError) else 'invalid_llm_plan')
