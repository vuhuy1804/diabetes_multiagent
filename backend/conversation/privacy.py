"""Synthetic references only; never treat pseudonymization as real-data consent."""
from hashlib import sha256
import re
import unicodedata
from services.knowledge_service import normalize

REFERENCE = re.compile(r'(?i:\b(?:thầy|cô|anh|chị|ông|bà|bác|bố|mẹ|cha|vợ|chồng|em|bệnh nhân))\s+[^\W\d_]+(?:\s+[^\W\d_]+){0,2}')
STOP_WORDS = set('có nên cần phải bị là ấy ta này đó đang không cho chưa làm đi vừa được hỏi sĩ năm nay thì muốn khỏe sức xét nghiệm đường tiểu tôi mình của về'.split())
SURNAMES = set('nguyen tran le pham hoang huynh dang vu vo do bui'.split())
PRIVATE_NOTICE = '[Nội dung riêng tư không được lưu.]'


def hard_private(text):
    n = normalize(text)
    return bool(re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?:\+84|0)\d[\d .-]{7,}|\b\d{8,}\b|\b(?:AIza|sk-)[A-Za-z0-9_-]{12,}|\b(?:BN|MRN|CCCD|CMND|MSBN)[\s:_-]*[A-Z0-9]{3,}\b', text)
        or any(term in n for term in ('dia chi', 'can cuoc', 'so dien thoai', 'ten toi la',
            'benh nhan that', 'du lieu that', 'ho so benh an that', 'ma benh nhan', 'mat khau', 'api key', 'secret key')))


def permission(state):
    return state.consent or getattr(state, 'demo_authorization', None)


def sanitize_message(state, text, *, respect_hold=True, record_display=False):
    if (respect_hold and getattr(state, 'privacy_hold', False)) or hard_private(text):
        return PRIVATE_NOTICE, True
    synthetic = getattr(state, 'synthetic_demo', False) or state.consent is not None
    def replace(match):
        words = list(re.finditer(r'\S+', match.group()))
        start = 2 if normalize(match.group()).startswith('benh nhan ') else 1
        first = words[start].group()
        if first.casefold() in STOP_WORDS:
            return match.group()
        end = start + 1
        while end < len(words):
            token = words[end].group()
            if token.casefold() in STOP_WORDS or not (token[0].isupper() or normalize(first) in SURNAMES):
                break
            end += 1
        cut = words[end - 1].end()
        reference, remainder = match.group()[:cut], match.group()[cut:]
        identity = ' '.join(unicodedata.normalize('NFC', reference).casefold().split())
        digest = sha256(identity.encode()).hexdigest()
        aliases = state.subject_aliases
        if digest not in aliases:
            if len(aliases) >= 32:
                return PRIVATE_NOTICE
            aliases[digest] = 'Subject_' + str(len(aliases) + 1)
        role = normalize(reference).split()[0]
        state.subject_roles[aliases[digest].lower()] = role
        if record_display:
            state.subject_display_labels[aliases[digest].lower()] = reference
        return aliases[digest] + remainder
    clean = REFERENCE.sub(replace, text) if synthetic else text
    from conversation.safety import contains_pii
    return (PRIVATE_NOTICE, True) if contains_pii(clean) or PRIVATE_NOTICE in clean else (clean, False)


def safe_history(state):
    from copy import deepcopy
    result = []
    for item in state.history:
        clean, blocked = sanitize_message(state, item.text, respect_hold=False)
        if not blocked:
            entry = deepcopy(item); entry.text = clean; result.append(entry)
    return result
