"""Human labels and context-aware local guidance; no diagnoses or model inference."""
FEATURE_LABELS = {'age': 'tuổi', 'bmi': 'BMI', 'gender': 'giới tính trong dataset',
    'hypertension': 'tiền sử tăng huyết áp', 'heart_disease': 'tiền sử bệnh tim',
    'smoking_history': 'lịch sử hút thuốc', 'HbA1c_level': 'HbA1c',
    'blood_glucose_level': 'đường huyết'}
SYMPTOMS = {'thirst': 'khát nước', 'frequent_urination': 'đi tiểu nhiều',
            'fatigue': 'mệt mỏi', 'weight_loss': 'sụt cân'}


def observation_text(key, value):
    if key.startswith('symptom.'):
        return ('có ' if value else 'không có ') + SYMPTOMS.get(key.split('.')[1], 'triệu chứng được khai báo')
    if key.startswith('test.'):
        return ('chưa từng' if value == 'not_done' else 'đã từng') + ' xét nghiệm ' + ('HbA1c' if key.endswith('hba1c') else 'đường huyết')
    if key == 'family.diabetes':
        return ('có' if value else 'không có') + ' tiền sử gia đình về tiểu đường'
    return ''


def questions(state):
    labels = {'age': 'Người này bao nhiêu tuổi?', 'symptoms': 'Người này có triệu chứng gì khiến bạn lo ngại?',
              'test_context': 'Người này đã từng kiểm tra đường huyết hoặc trao đổi với nhân viên y tế chưa?'}
    return [labels.get(key, f'Bạn có thể cung cấp {FEATURE_LABELS.get(key, "thông tin cần làm rõ")} của dữ liệu giả lập không?')
            for key in state.missing_information[:2]]


def local_guidance(state, *, values=None, observations=None, synthesis=False):
    values = state.patient.features if synthesis else (values or {})
    observations = state.patient.observations if synthesis else (observations or {})
    facts = []
    for key, value in values.items():
        value = format(value, 'g') if isinstance(value, (int, float)) else str(value)
        facts.append(f'{value} tuổi' if key == 'age' else f'{FEATURE_LABELS.get(key, "dữ liệu")}: {value}')
    facts += [observation_text(key, item['value']) for key, item in observations.items()]
    text = ('Theo thông tin bạn cung cấp, người này ' + '; '.join(filter(None, facts)) + '. ') if facts else ''
    if state.assessment_requested:
        text += 'Phân tích bằng model cần dữ liệu mẫu còn thiếu và xác nhận trước khi chạy. '
    elif synthesis or any(key.startswith('symptom.') and item['value'] for key, item in state.patient.observations.items()):
        text += ('Bước tiếp theo là giúp người này đi khám để được đánh giá trực tiếp. '
                 'Khi trao đổi với nhân viên y tế, hãy mô tả các triệu chứng và mang theo kết quả kiểm tra đã có, nếu có. '
                 'Hỏi về việc kiểm tra đường huyết phù hợp; nói rõ những xét nghiệm chưa từng làm. '
                 'Không thể kết luận nguyên nhân hoặc chẩn đoán tiểu đường qua chat. ')
    else:
        text += 'Có thể trao đổi với nhân viên y tế về việc kiểm tra phù hợp; chỉ thông tin hiện tại chưa đủ để kết luận bệnh. '
    if state.missing_information:
        q = questions(state)
        text += ' '.join(q)
    return text.strip()


def needs_action(state, message, intent):
    from conversation.intent_router import action_guidance
    return state.objective == 'screening_guidance' and (action_guidance(message) or intent == 'PERSONAL_ASSESSMENT')


def has_action(text):
    from services.knowledge_service import normalize
    # A question about having seen a doctor is not an answer about what to do next.
    statements = [part for part in text.split('\n') if '?' not in part]
    n = normalize(' '.join(statements))
    return any(phrase in n for phrase in ('nen di kham', 'can di kham', 'hay di kham', 'giup nguoi nay di kham',
        'nen trao doi', 'hay trao doi', 'nen lien he', 'can lien he', 'dat lich kham', 'nen gap bac si',
        'nen den co so y te', 'buoc tiep theo la'))
