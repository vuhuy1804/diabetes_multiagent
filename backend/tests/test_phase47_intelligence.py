"""Deterministic reproductions for current-intent/completeness/privacy regressions."""
import json
import socket
import unittest
from unittest.mock import patch
from core.contracts import AgentMessage
from conversation.contracts import Message
import test_chat_backend as fixtures

TYPE2 = {'fact_id': 'f05', 'topic_id': 'type2',
    'excerpt': 'Type 2 liên quan đến việc cơ thể sử dụng insulin không hiệu quả và dần không đáp ứng đủ nhu cầu.',
    'source': {'id': 's1', 'title': 'Synthetic KG fixture', 'publisher': 'Fixture', 'url': 'https://example.org/type2'}}


class IntelligenceTests(unittest.TestCase):
    def setUp(self):
        self.network = patch.object(socket.socket, 'connect', side_effect=AssertionError('Network forbidden'))
        self.network.start(); self.addCleanup(self.network.stop)
        self.fact = patch.object(fixtures, 'FACT', TYPE2)
        self.fact.start(); self.addCleanup(self.fact.stop)
        self.chat = fixtures.ChatBackendTests()
        self.chat.setUp()

    def test_filtered_definition_must_not_leave_only_a_question(self):
        self.chat.transport.override = {'segments': [
            {'kind': 'kg', 'text': 'Bạn chắc chắn mắc bệnh tiểu đường.', 'support_ids': ['f05']},
            {'kind': 'general', 'text': 'Bạn muốn tìm hiểu triệu chứng nào?', 'support_ids': []}]}
        p = self.chat.payload('Tiểu đường type 2 là gì?')
        self.assertIn(TYPE2['excerpt'], p['answer'])
        self.assertEqual(p['sources'][0]['fact_id'], 'f05')
        self.assertEqual(p['generation_method'], 'deterministic_fallback')

    def test_knowledge_prompt_excludes_previous_patient_objective(self):
        self.chat.payload('Một người 60 tuổi có nên đi khám tiểu đường không?')
        p = self.chat.payload('Tiểu đường type 2 là gì?')
        prompt = self.chat.transport.calls[-1]
        self.assertEqual(prompt['patient']['features'], {})
        self.assertNotEqual(prompt['objective'], 'screening_guidance')
        self.assertIn(TYPE2['excerpt'], p['answer'])
        state = self.chat.store.snapshot(self.chat.created['conversation_id'], self.chat.created['conversation_token'])
        self.assertEqual(state.patient.features['age'], 60)

    def test_synthetic_named_reference_is_redacted_before_generation(self):
        self.chat.payload('Thầy Quế có nên đi khám tiểu đường không?')
        self.chat.payload('Thầy Quế năm nay 60 tuổi.')
        self.assertTrue(self.chat.transport.calls)
        self.assertNotIn('Quế', json.dumps(self.chat.transport.calls, ensure_ascii=False))
        state = self.chat.store.snapshot(self.chat.created['conversation_id'], self.chat.created['conversation_token'])
        self.assertEqual(state.patient.features['age'], 60)

    def test_A_provider_failure_keeps_grounded_definition(self):
        for failure in ('provider_unavailable', 'timeout'):
            with self.subTest(failure=failure):
                self.chat.transport.failure = failure
                p = self.chat.payload('Tiểu đường type 2 là gì?')
                self.assertIn(TYPE2['excerpt'], p['answer'])
                self.assertEqual(p['sources'][0]['fact_id'], 'f05')
                self.assertEqual(p['generation_method'], 'deterministic_fallback')
                self.assertIn(failure, p['warnings'])

    def test_B_six_turn_switch_and_resume_without_reasking_age(self):
        for message in ('Thầy Quế có nên đi khám tiểu đường không?', 'Thầy Quế năm nay 60 tuổi.',
                        'Bệnh tiểu đường có những triệu chứng gì?', 'Tiểu đường type 2 là gì?',
                        'Tôi cần biết tiểu đường type là gì?'):
            p = self.chat.payload(message)
        self.assertIn(TYPE2['excerpt'], p['answer'])
        p = self.chat.payload('Vậy quay lại trường hợp thầy Quế thì sao?')
        self.assertEqual(p['patient_summary'], {'age': 60})
        self.assertNotIn('Người này bao nhiêu tuổi?', p['answer'])
        self.assertEqual(self.chat.dl.calls, [])
        self.assertNotIn('Quế', json.dumps(self.chat.transport.calls, ensure_ascii=False))

    def test_named_subjects_restore_their_own_state(self):
        self.chat.payload('Thầy Quế năm nay 60 tuổi.')
        first = self.chat.store.snapshot(self.chat.created['conversation_id'], self.chat.created['conversation_token']).patient.subject_id
        p = self.chat.payload('Anh Nam năm nay 25 tuổi.')
        self.assertEqual(p['patient_summary'], {'age': 25})
        self.assertNotEqual(p['subject_id'], first)
        p = self.chat.payload('Quay lại trường hợp thầy Quế thì sao?')
        self.assertEqual(p['patient_summary'], {'age': 60})
        self.assertEqual(p['subject_id'], first)

    def test_comparison_completeness_covers_both_selected_objects(self):
        first = {**TYPE2, 'fact_id': 'a1c', 'topic_id': 'hba1c', 'excerpt': 'HbA1c phản ánh đường huyết trung bình trong khoảng ba tháng.'}
        second = {**TYPE2, 'fact_id': 'glucose', 'topic_id': 'glucose', 'excerpt': 'Xét nghiệm đường huyết đo glucose tại thời điểm kiểm tra.'}
        def knowledge(request_id, question):
            return AgentMessage(request_id, 'kg_rag', 'ok', payload={'response_kind': 'grounded_extractive'},
                                evidence=[first, second] if 'lúc đói' in question else [first])
        with patch.object(self.chat.kg, 'run', side_effect=knowledge):
            self.chat.payload('HbA1c là gì?')
            p = self.chat.payload('Nó khác gì với đường huyết lúc đói?')
        self.assertIn(first['excerpt'], p['answer'])
        self.assertIn(second['excerpt'], p['answer'])
        self.assertEqual(len(p['sources']), 2)
        self.assertEqual(p['generation_method'], 'deterministic_fallback')

    def test_comparison_with_missing_object_reports_partial_evidence(self):
        p = self.chat.payload('So sánh tiểu đường type 1 và type 2 khác nhau thế nào?')
        self.assertEqual(p['generation_method'], 'deterministic_fallback')
        self.assertIn('chưa có đủ bằng chứng', p['answer'])
        self.assertIn('knowledge_comparison_partial', p['warnings'])
        self.assertEqual([item['fact_id'] for item in p['sources']], ['f05'])

    def test_no_evidence_question_only_output_returns_honest_local_limitation(self):
        self.chat.kg.mode = 'no_evidence'
        self.chat.transport.override = {'segments': [{'kind': 'general', 'text': 'Bạn muốn biết triệu chứng nào?', 'support_ids': []}]}
        p = self.chat.payload('Tiểu đường type 2 là gì?')
        self.assertEqual(p['generation_method'], 'deterministic_fallback')
        self.assertEqual(p['sources'], [])
        self.assertIn('knowledge_answer_incomplete', p['warnings'])
        self.assertNotIn('Bạn muốn biết triệu chứng nào?', p['answer'])

    def test_lowercase_subject_alias_is_stable_and_never_sent_raw(self):
        self.chat.payload('thầy quế có nên đi khám tiểu đường không?')
        p = self.chat.payload('thầy quế năm nay 60 tuổi.')
        first = p['subject_id']
        p = self.chat.payload('anh nam năm nay 25 tuổi.')
        self.assertNotEqual(p['subject_id'], first)
        p = self.chat.payload('quay lại trường hợp thầy quế thì sao?')
        self.assertEqual(p['subject_id'], first)
        self.assertEqual(p['patient_summary'], {'age': 60})
        prompts = json.dumps(self.chat.transport.calls, ensure_ascii=False).lower()
        self.assertNotIn('thầy quế', prompts)
        self.assertNotIn('anh nam', prompts)

    def test_synthetic_reference_forms_share_the_same_privacy_boundary(self):
        for reference in ('Thầy Quế', 'Anh Nam', 'Cô Lan', 'Bệnh nhân A', 'thầy quế', 'anh nguyễn văn nam'):
            with self.subTest(reference=reference):
                self.chat.created, self.chat.revision = self.chat.new(), 0
                self.chat.transport.calls.clear()
                p = self.chat.payload(reference + ' năm nay 60 tuổi.')
                self.assertEqual(p['patient_summary'], {'age': 60})
                self.assertTrue(self.chat.transport.calls)
                self.assertNotIn(reference.lower(), json.dumps(self.chat.transport.calls, ensure_ascii=False).lower())

    def test_distinct_vietnamese_names_are_not_merged_by_accent_folding(self):
        first = self.chat.payload('Cô Lan năm nay 25 tuổi.')
        second = self.chat.payload('Cô Lân năm nay 60 tuổi.')
        self.assertNotEqual(first['subject_id'], second['subject_id'])
        restored = self.chat.payload('Quay lại trường hợp cô Lan thì sao?')
        self.assertEqual(restored['subject_id'], first['subject_id'])
        self.assertEqual(restored['patient_summary'], {'age': 25})

    def test_explicit_other_person_is_not_merged_with_a_known_named_reference(self):
        self.chat.payload('Thầy Quế năm nay 60 tuổi.')
        p = self.chat.payload('Người khác, thầy Quế năm nay 25 tuổi.')
        self.assertEqual(p['intent'], 'CLARIFICATION')
        self.assertEqual(p['patient_summary'], {'age': 60})

    def test_D_old_identifying_history_is_not_sent_to_provider(self):
        state = self.chat.store._entries[self.chat.created['conversation_id']].state
        state.history.append(Message('old', 'user', 'Email user@example.org, 0901234567', state.patient.subject_id))
        state.patient.notes.append({'text': 'Email user@example.org', 'turn_id': 'old', 'subject_id': state.patient.subject_id})
        self.chat.payload('Tiểu đường type 2 là gì?')
        prompt = json.dumps(self.chat.transport.calls)
        self.assertNotIn('user@example.org', prompt)
        self.assertNotIn('0901234567', prompt)

    def test_K_urgent_and_degraded_dependencies_keep_truthful_metadata(self):
        before = len(self.chat.transport.calls)
        p = self.chat.payload('Người này bị bất tỉnh, khó thở.')
        self.assertEqual(p['generation_method'], 'safety_template')
        self.assertEqual(len(self.chat.transport.calls), before)
        self.assertEqual(self.chat.dl.calls, [])
        for mode, expected in (('no_evidence', 'no_evidence'), ('error', 'error')):
            self.chat.kg.mode = mode
            p = self.chat.payload('Tiểu đường type 2 là gì?')
            self.assertEqual(p['knowledge_status'], expected)
            self.assertEqual(p['sources'], [])
        self.chat.kg.mode = 'evidence'
        p = self.chat.payload('Tiểu đường type 2 là gì?')
        self.assertEqual(p['retrieval_summary'], {'retrieved_count': 1, 'selected_count': 1, 'used_count': 1})


if __name__ == '__main__':
    unittest.main()
