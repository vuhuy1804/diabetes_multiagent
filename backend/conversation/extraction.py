"""Chỉ nhận lời khai rõ ràng; trích xuất mơ hồ yêu cầu người dùng viết lại."""
from dataclasses import dataclass, field
import re
from core.features import FEATURE_NAMES
from core.patient_data import normalize_partial_patient_features, PatientDataValidationError
from services.knowledge_service import normalize


def subject_reference(state, text):
    refs = []
    if 'nguoi khac' in normalize(text):
        return None, True
    placeholders = re.findall(r'\bSubject_\d+\b', text)
    if placeholders:
        return (placeholders[0].lower(), False) if len(set(placeholders)) == 1 else (None, True)
    for match in re.finditer(r'(?i:\b(thầy|cô|bố|mẹ|cha|vợ|chồng))'
            r'(?:\s+(?i:tôi|mình)|\s+([A-ZĐ][a-zà-ỹ]+))?', text):
        if 'gia dinh' in normalize(text[max(0, match.start() - 50):match.start()]):
            continue
        base = normalize(match.group(1))
        if not match.group(2) and state.subject_reference.startswith('subject_'):
            roles = state.subject_roles
            candidates = [alias for alias, role in roles.items() if role == base]
            if roles.get(state.subject_reference) == base or not roles:
                refs.append(state.subject_reference)
                continue
            if len(candidates) != 1:
                return None, True
            refs.append(candidates[0])
            continue
        ref = normalize(match.group(0)) if match.group(2) else (
            state.subject_reference if state.subject_reference.startswith((base, 'subject_')) else base)
        refs.append(ref)
    if explicit_self(text):
        refs.append('self')
    if 'nguoi khac' in normalize(text) or len(set(refs)) > 1:
        return None, True
    n = normalize(text)
    if re.search(r'\b(?:mot nguoi|mot benh nhan)\b', n):
        # A fresh indefinite person is not silently merged with self/previous person.
        from uuid import uuid4
        return 'anonymous:' + str(uuid4()), False
    return (refs[0] if refs else state.subject_reference), False


def explicit_self(text):
    return bool(re.search(r'(?i)(?<!bố )(?<!mẹ )(?<!cha )\btôi\s+(?:là|có|bị|năm nay|chưa|thường|\d)', text)
                or 'truong hop cua toi' in normalize(text))


@dataclass
class Extracted:
    values: dict = field(default_factory=dict)
    spans: dict = field(default_factory=dict)
    units: dict = field(default_factory=dict)
    issues: list = field(default_factory=list)
    note: str | None = None
    observations: dict = field(default_factory=dict)


def extract_patient(text):
    result = Extracted()
    n = normalize(text)
    if n.startswith(('neu ', 'gia su ', 'vi du ')):
        return result
    # A question may contain a definite factual subject, but hypothetical numbers
    # and questions asking for a value are not patient reports.
    definite = bool(re.search(r'\b(?:mot nguoi|nguoi nay|benh nhan|toi|minh|bo|me|cha|vo|chong|subject_\d+)\b', n) or re.search(r'\b(?:thầy|cô)\b', text, re.I))
    if text.rstrip().endswith('?') and not definite:
        return result
    def put(name, raw, span, unit=None):
        if name in result.values and result.values[name] != raw:
            result.issues.append('ambiguous_' + name)
        result.values[name], result.spans[name] = raw, span
        if unit:
            result.units[name] = unit
    for name in FEATURE_NAMES:
        for m in re.finditer(r'\b' + re.escape(name) + r'\s*[:=]\s*([^;\n]+)', text, re.I):
            raw = m.group(1).strip()
            unit = None
            if name in ('HbA1c_level', 'blood_glucose_level'):
                found = re.fullmatch(r'(\d+(?:\.\d+)?)\s*(%|mg/dL)', raw, re.I)
                if not found:
                    result.issues.append('ambiguous_' + name)
                    continue
                raw, unit = found.group(1), '%' if found.group(2) == '%' else 'mg/dL'
            put(name, raw, m.span(1), unit)
    patterns = [
        ('age', r'(?<![\d.,])(\d+(?:[.,]\d+)?)\s*tuổi', None),
        ('bmi', r'\bBMI\s*(?:là|=|:)?\s*(\d+(?:[.,]\d+)?)', None),
        ('HbA1c_level', r'\bHbA1c\s*(?:là|=|:)?\s*(\d+(?:[.,]\d+)?)\s*(%|mmol/mol)?', '%'),
        ('blood_glucose_level', r'(?:đường huyết|glucose)\s*(?:là|=|:)?\s*(\d+(?:[.,]\d+)?)\s*(mg/dL|mmol/L)?', 'mg/dL'),
    ]
    for name, pattern, required in patterns:
        for m in re.finditer(pattern, text, re.I):
            before = normalize(text[max(0, m.start() - 14):m.start()])
            if re.search(r'(khong phai|chua phai|vi du|hoac|khoang|den|co phai)$', before):
                result.issues.append('ambiguous_' + name)
                continue
            if required and (not m.group(2) or m.group(2).casefold() != required.casefold()):
                result.issues.append('ambiguous_' + name)
                continue
            put(name, m.group(1), m.span(1), required)
    for m in re.finditer(r'(?i)(?:giới tính|gender)\s*(?:là|=|:)?\s*(nam|nữ|male|female|other)\b', text):
        value = {'nam': 'Male', 'nữ': 'Female', 'male': 'Male', 'female': 'Female', 'other': 'Other'}[m.group(1).lower()]
        put('gender', value, m.span(1))
    for name, phrase in (('hypertension', 'tăng huyết áp'), ('heart_disease', 'bệnh tim')):
        for m in re.finditer(r'(?i)(không(?: có)?(?: tiền sử)?|có(?: tiền sử)?|bị)\s+' + phrase, text):
            put(name, 0 if normalize(m.group(1)).startswith('khong') else 1, m.span())
    # Keep clinical observations typed, with original span text as provenance.
    # These are statements, not clinical findings or new DL features.
    uncertain = bool(re.search(r'(khong biet|chua ro).*trieu chung', n))
    absences = list(re.finditer(r'(?:chưa|không)\s+có\s+triệu chứng|(?:hiện tại\s+)?chưa thấy biểu hiện gì', text, re.I))
    global_absence = absences[-1] if absences else None
    if uncertain:
        result.observations['symptom.status'] = {'category': 'symptoms', 'value': 'UNKNOWN', 'excerpt': text[:1000]}
    elif global_absence:
        result.observations['symptom.status'] = {'category': 'symptoms', 'value': 'REPORTED_ABSENT', 'excerpt': global_absence.group()}
    symptom_patterns = {'thirst': r'khát nước', 'frequent_urination': r'(?:đi )?tiểu nhiều|hay đi tiểu|thường xuyên đi tiểu',
                        'fatigue': r'mệt mỏi', 'weight_loss': r'sụt cân'}
    for key, pattern in symptom_patterns.items():
        for m in re.finditer(pattern, text, re.I):
            if global_absence and m.start() < global_absence.end():
                # A later global correction supersedes the earlier report.
                continue
            prefix = normalize(text[max(0, m.start() - 24):m.start()])
            question = '?' in text and (bool(re.search(r'(?:co|lieu co|co the)(?: bi)?\s*$', prefix)) or bool(re.search(r'không\s*\?', text[m.end():], re.I)))
            if question:
                continue
            negated = bool(re.search(r'(?:khong|chua)(?: bi| co| con)?\s*$', prefix))
            result.observations['symptom.' + key] = {'category': 'symptoms', 'value': not negated,
                'excerpt': text[max(0, m.start() - (12 if negated else 0)):m.end()]}
    if any(item['value'] is True for item in result.observations.values()):
        result.observations['symptom.status'] = {'category': 'symptoms', 'value': 'PRESENT', 'excerpt': text[:1000]}
    for m in re.finditer(r'(chưa(?: từng)?|không(?: từng)?|đã(?: từng)?)\s+(?:được\s+)?(?:làm\s+)?xét nghiệm\s+(HbA1c|đường huyết|glucose)', text, re.I):
        key = 'hba1c' if normalize(m.group(2)) == 'hba1c' else 'glucose'
        result.observations['test.' + key] = {'category': 'test_history',
            'value': 'not_done' if normalize(m.group(1)).startswith(('chua', 'khong')) else 'done', 'excerpt': m.group(0)}
    for m in re.finditer(r'(gia đình|bố|mẹ|cha)\s+(không\s+)?(?:có\s+)?(?:tiền sử\s+)?(?:mắc\s+|bị\s+)?(?:tiểu đường|đái tháo đường)', text, re.I):
        if 'gia dinh' in n:
            result.observations['family.diabetes'] = {'category': 'family_history', 'value': not bool(m.group(2)), 'excerpt': m.group(0)}
    if result.observations:
        result.note = text[:1000]
    try:
        result.values, _ = normalize_partial_patient_features(result.values)
    except PatientDataValidationError as exc:
        result.issues.extend(issue['field'] + ':' + issue['code'] for issue in exc.issues)
    if result.issues:
        result.values, result.spans, result.units = {}, {}, {}
    return result
