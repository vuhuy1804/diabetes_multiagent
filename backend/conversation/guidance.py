"""Human labels and context-aware local guidance; no diagnoses or model inference."""
FEATURE_LABELS = {'age': 'tuổi', 'bmi': 'BMI', 'gender': 'giới tính trong dataset',
    'hypertension': 'tiền sử tăng huyết áp', 'heart_disease': 'tiền sử bệnh tim',
    'smoking_history': 'lịch sử hút thuốc', 'HbA1c_level': 'HbA1c',
    'blood_glucose_level': 'đường huyết'}
SYMPTOMS = {'thirst': 'khát nước', 'frequent_urination': 'đi tiểu nhiều',
            'fatigue': 'mệt mỏi', 'weight_loss': 'sụt cân'}


def observation_text(key, value):
    if key == 'symptom.status':
        return {'REPORTED_ABSENT': 'chưa có triệu chứng theo lời khai',
                'PRESENT': '', 'UNKNOWN': 'chưa rõ thông tin triệu chứng'}.get(value, '')
    if key.startswith('symptom.'):
        return ('có ' if value else 'không có ') + SYMPTOMS.get(key.split('.')[1], 'triệu chứng được khai báo')
    if key.startswith('test.'):
        return ('chưa từng' if value == 'not_done' else 'đã từng') + ' xét nghiệm ' + ('HbA1c' if key.endswith('hba1c') else 'đường huyết')
    if key == 'family.diabetes':
        return ('có' if value else 'không có') + ' tiền sử gia đình về tiểu đường'
    return ''


def questions(state):
    who = 'Bạn' if state.subject_perspective == 'SELF' else 'Người được hỏi'
    labels = {'age': f'{who} bao nhiêu tuổi?', 'symptoms': f'{who} có triệu chứng gì khiến bạn lo ngại?',
              'test_context': f'{who} đã từng kiểm tra đường huyết hoặc trao đổi với nhân viên y tế chưa?'}
    missing = [key for key in state.missing_information
               if not (key == 'age' and 'age' in state.patient.features)
               and not (key == 'symptoms' and symptoms_known(state))]
    return [labels.get(key, f'Bạn có thể cung cấp {FEATURE_LABELS.get(key, "thông tin cần làm rõ")} của dữ liệu giả lập không?')
            for key in missing[:2]]


def symptoms_known(state):
    return (state.patient.observations.get('symptom.status', {}).get('value') in ('REPORTED_ABSENT', 'PRESENT')
            or any(key != 'symptom.status' and key.startswith('symptom.') and item['value'] is True
                   for key, item in state.patient.observations.items()))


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
    elif synthesis or any(key.startswith('symptom.') and item['value'] is True for key, item in state.patient.observations.items()):
        text += ('Bước tiếp theo là giúp người này đi khám để được đánh giá trực tiếp. '
                 'Khi trao đổi với nhân viên y tế, hãy mô tả các triệu chứng và mang theo kết quả kiểm tra đã có, nếu có. '
                 'Hỏi về việc kiểm tra đường huyết phù hợp; nói rõ những xét nghiệm chưa từng làm. '
                 'Không thể kết luận nguyên nhân hoặc chẩn đoán tiểu đường qua chat. ')
    else:
        text += 'Có thể trao đổi với nhân viên y tế về việc kiểm tra phù hợp; chỉ thông tin hiện tại chưa đủ để kết luận bệnh. '
    if questions(state):
        q = questions(state)
        text += ' '.join(q)
    if state.subject_perspective == 'SELF':
        text = text.replace('người này', 'bạn').replace('Người này', 'Bạn')
    return text.strip()


def clinical_turn(state, intent):
    return state.objective == 'screening_guidance' and intent in ('PERSONAL_ASSESSMENT', 'PROVIDE_INFORMATION', 'FOLLOW_UP')


def clinical_fallback(state, message, evidence, knowledge_status):
    """Processed reports + exact sourced facts + distinct server safety policy.

    This is not a clinical guideline or age-based screening recommendation.
    """
    from conversation.extraction import extract_patient
    data = extract_patient(message)
    who = 'Bạn' if state.subject_perspective == 'SELF' else 'Người được hỏi'
    reports = []
    if 'age' in state.patient.features:
        reports.append(f"{state.patient.features['age']:g} tuổi")
    reports += [observation_text(key, item['value']) for key, item in state.patient.observations.items()
                if key.startswith('symptom.')]
    tests = [observation_text(key, item['value']) for key, item in state.patient.observations.items()
             if key.startswith('test.')]
    # New test context is the focus; retained symptoms remain available in typed state.
    if any(key.startswith('test.') for key in data.observations):
        report = f'{who} cho biết ' + '; '.join(tests) + '.'
    elif reports:
        report = f'{who} cho biết ' + '; '.join(filter(None, reports)) + '.'
    else:
        report = ''
    policy = []
    if report:
        policy.append(report)
    from services.knowledge_service import normalize
    n = normalize(message)
    if 'phu hop' in n:
        policy.append('Thông tin hiện có chưa đủ để xác định xét nghiệm phù hợp cho từng người; hãy trao đổi với nhân viên y tế về bối cảnh và giới hạn xét nghiệm.')
    if 'ngay' in n:
        policy.append('Chat chưa đủ thông tin để xác định mức độ khẩn cấp hoặc thời điểm cần khám; hãy trao đổi với nhân viên y tế về thời điểm phù hợp.')
    if state.patient.observations.get('symptom.status', {}).get('value') == 'REPORTED_ABSENT':
        policy.append('Lời khai chưa có triệu chứng không loại trừ tiểu đường; có thể trao đổi với nhân viên y tế về sàng lọc và kiểm tra phù hợp.')
    if any(key.startswith('test.') for key in data.observations):
        policy.append('Khi đi khám, hãy nói rõ xét nghiệm đã và chưa làm để nhân viên y tế tư vấn kiểm tra phù hợp.')
        if 'test.hba1c' in data.observations and 'test.glucose' not in state.patient.observations:
            policy.append('Thông tin về HbA1c chưa cho biết bạn đã làm các xét nghiệm đường huyết khác hay chưa.'
                          if state.subject_perspective == 'SELF' else
                          'Thông tin về HbA1c chưa cho biết người được hỏi đã làm các xét nghiệm đường huyết khác hay chưa.')
    elif state.patient.observations.get('symptom.status', {}).get('value') == 'REPORTED_ABSENT':
        pass
    elif any(key.startswith('symptom.') and item['value'] is True for key, item in state.patient.observations.items()):
        policy.append(f'{who} nên đi khám để được đánh giá trực tiếp.')
        policy.append('Khi đi khám, hãy trình bày các triệu chứng và kết quả kiểm tra đã có, nếu có.')
    else:
        policy.append(f'{who} nên đi khám để được đánh giá trực tiếp.')
        policy.append('Khi trao đổi với nhân viên y tế, hãy nêu lo ngại tiểu đường và hỏi về việc kiểm tra phù hợp.')
    policy.append('Chat không thể xác định có mắc tiểu đường hay không.')
    if not evidence:
        policy.append('Chưa có bằng chứng KG phù hợp để giải thích thêm.' if knowledge_status != 'error'
                      else 'KG đang không sẵn sàng; phần giải thích có nguồn chưa thể cung cấp.')
    # Server text is explicitly uncited; only exact KG excerpts receive support IDs.
    segments = ([{'kind': 'general', 'text': report, 'support_ids': []}] if report else [])
    segments += [{'kind': 'kg', 'text': ev['excerpt'], 'support_ids': [ev['fact_id']]} for ev in evidence]
    policy_text = ' '.join(policy[1:] if report else policy)
    segments.append({'kind': 'limitation', 'text': policy_text, 'support_ids': []})
    if questions(state):
        segments.append({'kind': 'general', 'text': questions(state)[0], 'support_ids': []})
    return segments


def complete_clinical(accepted, required, state):
    """Recover missing clinical components without discarding validated KG prose."""
    from services.knowledge_service import normalize
    used = {ref for seg in accepted for ref in seg['support_ids']}
    def redundant_question(segment):
        if segment['kind'] != 'general' or not segment['text'].strip().endswith('?'):
            return False
        n = normalize(segment['text'])
        return (('bao nhieu tuoi' in n and 'age' in state.patient.features)
                or ('trieu chung' in n and symptoms_known(state))
                or ('da tung' in n and 'hba1c' in n and 'test.hba1c' in state.patient.observations))
    result = [segment for segment in accepted if not redundant_question(segment)]
    for segment in required:
        if segment['kind'] == 'kg':
            if not set(segment['support_ids']).issubset(used):
                result.append(segment)
        elif segment['kind'] == 'limitation':
            # LLM follow-up/disclaimer is not a substitute for server safety policy.
            if not any(normalize(s['text']) == normalize(segment['text']) for s in result):
                result.append(segment)
        elif not segment['text'].endswith('?'):
            if not any(normalize(segment['text']) in normalize(s['text']) for s in result):
                result.insert(0, segment)
        elif not any('?' in s['text'] for s in result):
            result.append(segment)
    return result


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
