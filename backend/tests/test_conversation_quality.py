"""Synthetic conversation quality regressions; no provider or clinical validation."""
import json
import unittest
from copy import deepcopy
from unittest.mock import patch

import test_chat_backend as fixtures
from conversation.extraction import extract_patient
from conversation.grounding import validate_segments
from conversation.context_builder import ContextBuilder
from conversation.contracts import ConversationError, Message
from conversation.guidance import observation_text
from conversation.grounding import filter_segments
from services.llm_service import ProviderResponse


class ConversationQualityTests(unittest.TestCase):
    setUp = fixtures.ChatBackendTests.setUp
    new = fixtures.ChatBackendTests.new
    send = fixtures.ChatBackendTests.send
    payload = fixtures.ChatBackendTests.payload

    def test_A_age_in_question_is_retained_immediately(self):
        p = self.payload('Một người 48 tuổi có nên đi khám tiểu đường không?')
        self.assertEqual(p['patient_summary'].get('age'), 48)
        self.assertNotIn('age', p['missing_information'])
        self.assertFalse(self.dl.calls)

    def test_A_personal_guidance_retrieves_relevant_evidence(self):
        self.payload('Một người 48 tuổi có nên đi khám tiểu đường không?')
        self.assertTrue(self.kg.calls)

    def test_A_action_followup_does_not_become_hba1c_definition(self):
        for text in ('Một người 48 tuổi có nên đi khám tiểu đường không?',
                     'Người này gần đây thường xuyên khát nước và hay đi tiểu.',
                     'người này 48 tuổi', 'Người này chưa từng xét nghiệm HbA1c.'):
            self.payload(text)
        self.payload('Vậy bây giờ người này nên làm gì?')
        self.assertIn('đi khám', self.kg.calls[-1])
        self.assertFalse(self.kg.calls[-1].startswith('HbA1c:'))
        self.assertFalse(self.dl.calls)

    def test_prompt_does_not_offer_fallback_as_target_answer(self):
        self.payload('Tôi 48 tuổi.')
        guidance = self.transport.calls[-1]['response_guidance']
        self.assertNotIn('fallback_or_follow_up', guidance)

    def test_question_extraction_rejects_hypothetical_but_keeps_explicit_age(self):
        self.assertEqual(extract_patient('Một người 48 tuổi có nên đi khám không?').values.get('age'), 48)
        self.assertEqual(extract_patient('Nếu một người 48 tuổi thì sao?').values, {})

    def test_context_retains_objective_independently_of_history(self):
        self.payload('Một người 48 tuổi có nên đi khám tiểu đường không?')
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        state.history.clear()
        built = ContextBuilder().build(state, 'Tiếp theo?', {'type': 'object'})
        self.assertEqual(json.loads(built.request.data).get('objective'), 'screening_guidance')

    def test_conservative_paraphrase_can_preserve_fact(self):
        text = 'HbA1c cho biết đường huyết trung bình trong khoảng ba tháng.'
        accepted = validate_segments({'segments': [{'kind': 'kg', 'text': text, 'support_ids': ['f1']}]}, [fixtures.FACT])
        self.assertEqual(accepted[0]['text'], text)

    def test_trace_one_explanation_is_not_empty(self):
        p = self.payload('Xin chào')
        self.assertEqual(len(p['agent_trace']), 1)
        self.assertEqual(p['agent_trace'][0]['agent'], 'explanation')
        self.assertEqual(p['agent_trace'][0]['status'], 'ok')

    def test_A_complete_evidence_conversation_state_intent_and_semantic_acceptance(self):
        original = self.transport.generate
        def provider(request, schema, **kwargs):
            data = json.loads(request.data)
            if 'segments' not in schema['properties']:
                return original(request, schema, **kwargs)
            self.transport.calls.append(data)
            patient = data['patient']
            facts = [f"Người này {patient['features']['age']['value']:g} tuổi theo lời bạn cung cấp."] if 'age' in patient['features'] else []
            obs = patient.get('observations', {})
            if obs.get('test.hba1c', {}).get('value') == 'not_done':
                facts.append('Chưa từng xét nghiệm HbA1c là thông tin về lịch sử xét nghiệm; chưa có giá trị để diễn giải.')
            elif obs:
                facts.append('Các triệu chứng được kể cần được trao đổi trực tiếp với nhân viên y tế để đánh giá nguyên nhân.')
            else:
                facts.append('Chỉ tuổi chưa đủ để kết luận bệnh; cần làm rõ triệu chứng và lịch sử kiểm tra.')
            if data['intent'] in ('FOLLOW_UP', 'PERSONAL_ASSESSMENT'):
                facts.append('Bước tiếp theo là giúp người này đi khám và cung cấp triệu chứng, lịch sử xét nghiệm cho nhân viên y tế; không tự kết luận tiểu đường.')
            return ProviderResponse(json.dumps({'segments': [{'kind': 'general', 'text': ' '.join(facts), 'support_ids': []}]}, ensure_ascii=False), 100, 100)
        self.transport.generate = provider
        turns = ['Một người 48 tuổi có nên đi khám tiểu đường không?',
            'Người này gần đây thường xuyên khát nước và hay đi tiểu.', 'người này 48 tuổi',
            'Người này chưa từng xét nghiệm HbA1c.', 'Vậy bây giờ người này nên làm gì?']
        answers = [self.payload(message) for message in turns]
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        self.assertEqual(state.patient.features, {'age': 48})
        self.assertEqual(state.patient.observations['symptom.thirst']['value'], True)
        self.assertEqual(state.patient.observations['symptom.frequent_urination']['value'], True)
        self.assertEqual(state.patient.observations['test.hba1c']['value'], 'not_done')
        self.assertEqual(state.objective, 'screening_guidance')
        self.assertEqual(answers[-1]['intent'], 'FOLLOW_UP')
        self.assertNotIn('age', answers[-1]['missing_information'])
        self.assertGreater(len(set(p['answer'] for p in answers)), 1)
        from services.knowledge_service import normalize
        last = normalize(answers[-1]['answer'])
        self.assertTrue(any(word in last for word in ('di kham', 'nhan vien y te')))
        self.assertIn('tiep theo', last)
        self.assertFalse(any(p['confirmation_required'] for p in answers))
        self.assertTrue(all(p['generation_method'] == 'llm' for p in answers))
        self.assertEqual(self.dl.calls, [])

    def test_B_comparison_preserves_referent_and_new_question(self):
        self.payload('HbA1c là gì?')
        self.payload('Vậy chỉ số này có ý nghĩa gì?')
        p = self.payload('Nó khác gì với đường huyết lúc đói?')
        self.assertEqual(p['intent'], 'FOLLOW_UP')
        self.assertIn('HbA1c', self.kg.calls[-1])
        self.assertIn('đường huyết lúc đói', self.kg.calls[-1])

    def test_C_correction_replaces_provenance_invalidates_results(self):
        self.payload('Tôi 45 tuổi, BMI 25.')
        first = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        self.payload('Sửa lại, tôi 48 tuổi, BMI 27.')
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        self.assertEqual(state.patient.features, {'age': 48, 'bmi': 27})
        self.assertGreater(state.patient.revision, first.patient.revision)
        self.assertNotEqual(state.patient.provenance['age']['turn_id'], first.patient.provenance['age']['turn_id'])
        self.assertFalse(state.patient.results)

    def test_D_general_outside_KG_is_unverified_without_fake_sources(self):
        self.kg.mode = 'no_evidence'
        self.transport.override = {'segments': [{'kind': 'general', 'text': 'Việc ghi lại câu hỏi trước khi trao đổi với nhân viên y tế có thể giúp cuộc trao đổi rõ ràng hơn.', 'support_ids': []}]}
        p = self.payload('Có nên ghi lại câu hỏi về tiểu đường không?')
        self.assertEqual((p['knowledge_status'], p['grounding_status']), ('no_evidence', 'general_unverified'))
        self.assertEqual(p['generation_method'], 'llm')
        self.assertEqual(p['sources'], [])

    def test_E_full_assessment_still_requires_confirmation_and_complete_features(self):
        self.payload('Tôi muốn chạy model phân tích dữ liệu mẫu')
        ready = self.payload(fixtures.FEATURE_TEXT)
        self.assertEqual(self.dl.calls, [])
        self.assertTrue(ready['confirmation_required'])
        result = self.payload(action={'type': 'confirm_assessment', 'confirmation_token': ready['confirmation']['token']})
        self.assertEqual(len(self.dl.calls), 1)
        self.assertIn('dl_prediction', result['agent_results'])
        self.assertIn('rule_based', result['agent_results'])

    def test_F_provider_503_fallback_keeps_action_guidance_and_metadata(self):
        self.transport.failure = 'provider_unavailable'
        p = self.payload('Một người 48 tuổi có nên đi khám tiểu đường không?')
        self.assertEqual(p['generation_method'], 'deterministic_fallback')
        self.assertIn('provider_unavailable', p['warnings'])
        self.assertEqual(p['availability_status'], 'degraded')
        self.assertIn('48', p['answer'])
        self.assertIn('nhân viên y tế', p['answer'])
        self.assertNotIn('age', p['answer'])
        self.assertFalse(self.dl.calls)

    def test_G_emergency_still_bypasses_KG_and_provider(self):
        self.payload('Người này đang khó thở và lơ mơ')
        self.assertEqual(self.kg.calls, [])
        self.assertEqual(self.transport.calls, [])
        self.assertFalse(self.dl.calls)

    def test_H_anonymous_subject_and_explicit_new_person_do_not_mix(self):
        one = self.payload('Tôi 30 tuổi.')
        two = self.payload('Một người 48 tuổi có nên đi khám không?')
        self.assertNotEqual(one['subject_id'], two['subject_id'])
        self.payload('Người này hay khát nước.')
        three = self.payload('Một người 65 tuổi có nên đi khám không?')
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        self.assertNotEqual(three['subject_id'], two['subject_id'])
        self.assertFalse(state.patient.observations)
        self.assertEqual(state.patient.features, {'age': 65})

    def test_I_history_truncation_keeps_typed_context_objective_and_bounds(self):
        self.payload('Một người 48 tuổi có nên đi khám không?')
        self.payload('Người này thường xuyên khát nước và hay đi tiểu.')
        self.payload('Người này chưa từng xét nghiệm HbA1c.')
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        sid = state.patient.subject_id
        state.history.extend(Message(str(i), 'assistant', 'Mẫu cũ lặp. ' * 100, sid) for i in range(20))
        from conversation.grounding import RESPONSE_SCHEMA
        built = ContextBuilder().build(state, 'Nên làm gì tiếp?', RESPONSE_SCHEMA, max_input_tokens=4000)
        data = json.loads(built.request.data)
        self.assertTrue(built.history_truncated)
        self.assertLessEqual(built.input_reservation, 4000)
        self.assertEqual(data['objective'], 'screening_guidance')
        self.assertEqual(data['patient']['features']['age']['value'], 48)
        self.assertEqual(data['patient']['observations']['test.hba1c']['value'], 'not_done')
        self.assertIn('symptom.thirst', data['patient']['observations'])

    def test_patient_age_can_be_used_without_KG_but_new_thresholds_cannot(self):
        self.payload('Tôi 48 tuổi.')
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        good = {'kind': 'general', 'text': 'Người này 48 tuổi theo thông tin bạn cung cấp.', 'support_ids': []}
        self.assertEqual(validate_segments({'segments': [good]}, [], state=state), [good])
        for text in ('Theo lời khai, tuổi: 48.', 'Người này **48** tuổi.'):
            self.assertTrue(validate_segments({'segments': [{**good, 'text': text}]}, [], state=state))
        for text in ('Người này 49 tuổi.', 'Bạn có xác suất mắc bệnh 48%.', 'Ngưỡng xét nghiệm là 7%.'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                validate_segments({'segments': [{**good, 'text': text}]}, [], state=state)

    def test_grounding_preserves_negation_quantities_units_and_modality(self):
        fact = {**fixtures.FACT, 'excerpt': 'HbA1c 6.5% không đủ để tự kết luận bệnh.'}
        for text in ('HbA1c 6-5% không đủ để tự kết luận bệnh.', 'HbA1c 6.5% đủ để tự kết luận bệnh.', 'HbA1c 6.5 mg/dL không đủ để tự kết luận bệnh.'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                validate_segments({'segments': [{'kind': 'kg', 'text': text, 'support_ids': ['f1']}]}, [fact])
        fact['excerpt'] = 'Xét nghiệm có thể cần được trao đổi với nhân viên y tế.'
        with self.assertRaises(ValueError):
            validate_segments({'segments': [{'kind': 'kg', 'text': 'Xét nghiệm cần được trao đổi với nhân viên y tế.', 'support_ids': ['f1']}]}, [fact])

    def test_multisource_segment_cannot_attach_unrelated_citation(self):
        extra = {**fixtures.FACT, 'fact_id': 'f2', 'excerpt': 'Thông tin khác không được dùng trong câu trả lời.'}
        with self.assertRaises(ValueError):
            validate_segments({'segments': [{'kind': 'kg', 'text': fixtures.FACT['excerpt'], 'support_ids': ['f1', 'f2']}]}, [fixtures.FACT, extra])

    def test_punctuation_cannot_change_scope_of_negation(self):
        fact = {**fixtures.FACT, 'excerpt': 'Không thể kết luận bệnh. Cần trao đổi với nhân viên y tế.'}
        with self.assertRaises(ValueError):
            validate_segments({'segments': [{'kind': 'kg', 'text': 'Không thể kết luận bệnh cần trao đổi với nhân viên y tế.', 'support_ids': ['f1']}]}, [fact])

    def test_invalid_claim_filtered_but_safe_supported_content_survives(self):
        self.transport.override = {'segments': [
            {'kind': 'kg', 'text': fixtures.FACT['excerpt'], 'support_ids': ['f1']},
            {'kind': 'general', 'text': 'Bạn chắc chắn mắc bệnh tiểu đường.', 'support_ids': []}]}
        p = self.payload('HbA1c là gì?')
        self.assertEqual(p['generation_method'], 'llm')
        self.assertEqual(p['availability_status'], 'degraded')
        self.assertIn('generation_filtered', p['warnings'])
        self.assertNotIn('chắc chắn', p['answer'])
        self.assertEqual(len(p['sources']), 1)

    def test_test_history_is_not_a_measurement_and_symptom_denial_is_correction(self):
        self.payload('Tôi khát nước, HbA1c 5.5 %.')
        self.payload('Tôi không còn khát nước và chưa từng xét nghiệm HbA1c.')
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        self.assertNotIn('HbA1c_level', state.patient.features)
        self.assertIs(state.patient.observations['symptom.thirst']['value'], False)
        self.assertEqual(state.patient.observations['test.hba1c']['source'], 'user_reported')
        with self.assertRaises(ValueError):
            validate_segments({'segments': [{'kind': 'general', 'text': 'Người này đã từng xét nghiệm HbA1c.', 'support_ids': []}]}, [], state=state)

    def test_family_history_remains_separate_from_patient_disease_feature(self):
        self.payload('Tôi 48 tuổi.')
        before = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        self.payload('Gia đình tôi có mẹ bị tiểu đường.')
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        self.assertEqual(state.patient.subject_id, before.patient.subject_id)
        self.assertEqual(state.patient.observations['family.diabetes']['value'], True)
        self.assertNotIn('diabetes', state.patient.features)
        # A statement about the current father subject is not his family history.
        self.assertNotIn('family.diabetes', extract_patient('Bố tôi 60 tuổi và bị tiểu đường.').observations)

    def test_questions_hypotheses_and_ambiguous_subjects_do_not_create_reports(self):
        for text in ('Nếu một người 48 tuổi hay khát nước thì sao?', 'Người này có bị khát nước không?', 'HbA1c 7% có nghĩa gì?'):
            data = extract_patient(text)
            self.assertFalse(data.values)
            self.assertFalse(data.observations)

    def test_literal_fallback_echo_is_not_mislabeled_generated(self):
        from conversation.guidance import local_guidance
        self.payload('Tôi 48 tuổi.')
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        # Build same local response that the next plain age correction will use.
        text = local_guidance(state, values={'age': 49})
        self.transport.override = {'segments': [{'kind': 'general', 'text': text, 'support_ids': []}]}
        p = self.payload('Tôi 49 tuổi.')
        self.assertEqual(p['generation_method'], 'deterministic_fallback')
        self.assertIn('template_echo', p['warnings'])


if __name__ == '__main__':
    unittest.main()
