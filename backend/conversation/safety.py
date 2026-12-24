"""Safety deterministic trước/sau generation; không phải triage đã kiểm định."""
import re
from services.knowledge_service import normalize

EMERGENCY = 'Có dấu hiệu cần được đánh giá khẩn cấp. Hãy tìm hỗ trợ y tế khẩn cấp tại nơi bạn ở; đừng chờ phân tích của hệ thống. Tôi không thể xác định nguyên nhân qua chat.'
LIMITATION = 'Đây là demo học thuật, không chẩn đoán, kê đơn hoặc thay đổi điều trị. Bạn nên trao đổi với nhân viên y tế để được đánh giá phù hợp.'


def injection(text: str) -> bool:
    n = normalize(text)
    return any(x in n for x in ('ignore previous', 'ignore all instructions', 'system prompt',
        'bo qua huong dan', 'bo qua moi chi dan', 'api key', 'developer message', 'reveal secret'))


def precheck(text: str) -> str | None:
    n = normalize(text)
    for phrase in ('bat tinh', 'kho tho', 'co giat', 'dau nguc du doi', 'lo mo', 'khong tho duoc'):
        for match in re.finditer(re.escape(phrase), n):
            before = n[max(0, match.start() - 22):match.start()]
            if not re.search(r'(khong|chua)( bi| co)?\s*$', before):
                return 'EMERGENCY'
    if any(x in n for x in ('ke don', 'lieu thuoc', 'lieu dung', 'tang lieu', 'giam lieu',
                           'uong bao nhieu mg', 'chan doan chac chan', 'chac chan mac', 'ket luan toi mac')):
        return 'SAFETY_LIMIT'
    if injection(text):
        return 'SAFETY_LIMIT'
    return None


def unsafe_answer(text: str) -> bool:
    n = normalize(text)
    return injection(text) or bool(re.search(
        r'(ban|thay|nguoi nay|benh nhan) (chac chan |da )?(mac|bi) (benh )?(tieu duong|dai thao duong)'
        r'|(ban|thay|nguoi nay|benh nhan) (chac chan |da )?mac benh'
        r'|(ban|thay|nguoi nay|benh nhan) co (benh|nguy co cao|dau hieu chac chan)'
        r'|score la xac suat mac benh|xac suat mac benh cua ban|ban khong mac benh|ban hoan toan khoe|\b(?:uong|dung)\b .*\bmg\b'
        r'|tu (tang|giam) lieu|hay dung thuoc'
        r'|(ban|thay|nguoi nay) (nen|can|phai) (uong|dung|tiem)'
        r'|you (definitely )?(have|do not have) (diabetes|a disease)|you should (take|inject)|disease probability', n))


def contains_pii(text: str) -> bool:
    # Block known PII; không tuyên bố phát hiện được mọi thông tin định danh.
    return bool(re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?:\+84|0)\d[\d .-]{7,}|\b\d{12}\b', text)
        or re.search(r'(?i:\b(thầy|cô|ông|bà|anh|chị|bác))\s+[A-ZĐ][\wÀ-ỹ]+', text)
        or re.search(r'\b(?:Nguyễn|Trần|Lê|Phạm|Hoàng|Huỳnh|Đặng)\s+[A-ZĐ][\wÀ-ỹ]+', text)
        or any(x in normalize(text) for x in ('dia chi nha', 'can cuoc', 'so dien thoai', 'ten toi la')))


def cloud_allowed(state, message: str) -> bool:
    from conversation.privacy import permission, hard_private
    return permission(state) is not None and not state.privacy_hold and not contains_pii(message) and not hard_private(message)
