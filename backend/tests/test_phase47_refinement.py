"""Quality assertions over synthetic text and bundled facts, never live quality claims."""
from copy import deepcopy
import json
import socket
import unittest
from unittest.mock import patch

from scripts.refine47_eval import runtime, evaluate, TURNS
from conversation.context_builder import ContextBuilder, SYSTEM_INSTRUCTIONS
from conversation.contracts import Message
from conversation.grounding import RESPONSE_SCHEMA, validate_segments
from conversation.history_repository import encode_state, decode_state


class RefinementTests(unittest.TestCase):
    def setUp(self):
        for method in ('connect', 'connect_ex'):
            handle = patch.object(socket.socket, method, side_effect=AssertionError('Offline only'))
            handle.start(); self.addCleanup(handle.stop)
        self.chat = runtime()

    def state(self):
        return self.chat.store.snapshot(self.chat.created['conversation_id'], self.chat.created['conversation_token'])

    def test_A_exact_seven_turn_state_evidence_and_final_content(self):
        rows = evaluate()
        for row in rows:
            p = row['final']
            self.assertEqual(row['subject_reference'], 'self')
            self.assertTrue(p['answer'].strip())
            self.assertNotIn('người này', p['answer'])
            self.assertTrue(p['sources'])
            self.assertGreater(p['content_origin']['validated_llm_segments'], 0)
            if row['turn'] in (4, 5):
                self.assertEqual(row['intent'], 'KNOWLEDGE_QUERY')
                self.assertIsNone(row['objective'])
                self.assertEqual(row['mock_input']['perspective'], 'GENERAL')
                self.assertEqual(row['mock_input']['patient']['features'], {})
            else:
                self.assertEqual(row['objective'], 'screening_guidance')
                self.assertIn('Bạn', p['answer'])
                self.assertIn('khám', p['answer'])
                self.assertEqual(p['grounding_status'], 'mixed')
            if row['turn'] >= 2:
                self.assertEqual(row['patient_features']['age'], 60)
        self.assertIn('khát', rows[2]['final']['answer'])
        self.assertIn('chưa từng xét nghiệm HbA1c', rows[6]['final']['answer'])
        self.assertNotIn('chưa từng xét nghiệm đường huyết', rows[6]['final']['answer'])

    def test_B_bounded_paraphrase_preserves_time_numeric_scope(self):
        self.chat.payload(TURNS[4])
        self.chat.transport.override = {'segments': [{'kind': 'kg',
            'text': 'HbA1c cho biết đường huyết trung bình trong khoảng 3 tháng trước xét nghiệm.',
            'support_ids': ['f13']}]}
        p = self.chat.payload(TURNS[4])
        self.assertEqual(p['generation_method'], 'llm')
        self.assertIn('cho biết', p['answer'])
        self.assertEqual([s['fact_id'] for s in p['sources']], ['f13'])
        facts = self.chat.kg.service.query('HbA1c là gì?')['_evidence']
        grouped = {'kind': 'kg', 'text': facts[1]['excerpt'] + '\n\n' + facts[0]['excerpt'],
                   'support_ids': [facts[0]['fact_id'], facts[1]['fact_id']]}
        self.assertEqual(validate_segments({'segments': [grouped]}, facts), [grouped])

    def test_C_unsupported_claim_does_not_erase_valid_content(self):
        self.chat.transport.override = {'segments': [
            {'kind': 'general', 'text': 'Ở độ tuổi 60, sàng lọc là rất quan trọng.', 'support_ids': []},
            {'kind': 'general', 'text': 'Bạn có triệu chứng nào?', 'support_ids': []}]}
        self.chat.payload(TURNS[0]); p = self.chat.payload(TURNS[1])
        self.assertNotIn('rất quan trọng', p['answer'])
        self.assertIn('generation_filtered', p['warnings'])
        self.assertIn('60 tuổi', p['answer'])
        self.assertIn('khám', p['answer'])

    def test_C_wrong_numbers_negation_and_unrelated_citation_rejected(self):
        facts = self.chat.kg.service.query('HbA1c là gì?')['_evidence']
        for text, refs in [('HbA1c phản ánh đường huyết trung bình trong khoảng 6 tháng trước xét nghiệm.', ['f13']),
                ('HbA1c không phản ánh đường huyết trung bình trong khoảng ba tháng trước xét nghiệm.', ['f13']),
                (facts[0]['excerpt'], ['f13', 'f14'])]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                validate_segments({'segments': [{'kind': 'kg', 'text': text, 'support_ids': refs}]}, facts)

    def test_D_filter_cannot_leave_only_disclaimer_and_question(self):
        rows = evaluate(mode='filtered')
        for index in (2, 5, 6):
            p = rows[index]['final']
            self.assertIn('response_completed_by_server', p['warnings'])
            self.assertTrue(p['sources'])
            self.assertNotIn('chắc chắn mắc', p['answer'])
            self.assertIn('khám', p['answer'])
            self.assertGreater(p['content_origin']['server_segments'], 0)

    def test_E_only_active_guidance_retrieves_for_patient_update(self):
        self.chat.payload('Tôi năm nay 60 tuổi.')
        self.assertEqual(self.chat.kg.calls, [])
        self.chat.payload(TURNS[0])
        previous = len(self.chat.kg.calls)
        self.chat.payload('Tôi năm nay 61 tuổi.')
        self.assertEqual(len(self.chat.kg.calls), previous + 1)
        self.chat.payload('Tiểu đường type 2 là gì?')
        self.chat.payload('Xin chào')
        previous = len(self.chat.kg.calls)
        self.chat.payload('Xin chào')
        self.assertEqual(len(self.chat.kg.calls), previous)
        self.chat.transport.override = {'segments': [
            {'kind': 'general', 'text': 'Bạn bao nhiêu tuổi?', 'support_ids': []}]}
        p = self.chat.payload('Vậy với trường hợp của tôi thì có nên đi khám không?')
        self.assertNotIn('bao nhiêu tuổi?', p['answer'])
        self.assertEqual(p['generation_method'], 'deterministic_fallback')

    def test_E_selected_facts_answer_actual_need_not_age_keyword(self):
        rows = evaluate()
        self.assertNotIn('f24', [s['fact_id'] for s in rows[1]['final']['sources']])
        self.assertIn('f08', [s['fact_id'] for s in rows[2]['final']['sources']])
        self.assertIn('f13', [s['fact_id'] for s in rows[6]['final']['sources']])

    def test_F_adaptive_fallback_disabled_and_provider_failure(self):
        for mode in ('disabled', 'provider_unavailable'):
            with self.subTest(mode=mode):
                rows = evaluate(mode=mode)
                self.assertEqual(len({r['final']['answer'] for r in rows}), 7)
                for row in rows:
                    p = row['final']
                    self.assertEqual(p['generation_method'], 'deterministic_fallback')
                    self.assertEqual(p['content_origin']['validated_llm_segments'], 0)
                    self.assertTrue(p['sources'])
                self.assertIn('60 tuổi', rows[2]['final']['answer'])
                self.assertIn('chưa từng xét nghiệm HbA1c', rows[6]['final']['answer'])

    def test_F_KG_unavailable_preserves_safe_guidance(self):
        from core.contracts import AgentMessage
        self.chat.transport.failure = 'timeout'
        with patch.object(self.chat.kg, 'run', return_value=AgentMessage('synthetic', 'kg_rag', 'error',
                payload={'error_type': 'neo4j_unavailable'})):
            p = self.chat.payload(TURNS[0])
        self.assertEqual(p['sources'], [])
        self.assertIn('khám', p['answer'])
        self.assertIn('timeout', p['warnings'])

    def test_G_self_other_resume_and_general_do_not_mix(self):
        self.chat.payload(TURNS[0]); self.chat.payload(TURNS[1])
        sid = self.state().patient.subject_id
        self.chat.payload('Một người giả lập khác 35 tuổi.')
        self.assertEqual(self.state().subject_perspective, 'THIRD_PARTY')
        self.assertEqual(self.state().patient.features['age'], 35)
        p = self.chat.payload('Quay lại trường hợp của tôi.')
        self.assertEqual(self.state().patient.subject_id, sid)
        self.assertEqual(self.state().subject_perspective, 'SELF')
        self.assertEqual(p['patient_summary']['age'], 60)
        self.chat.payload(TURNS[4])
        self.assertEqual(self.chat.transport.calls[-1]['perspective'], 'GENERAL')

    def test_H_budget_keeps_structured_state_under_long_history(self):
        self.chat.payload(TURNS[0]); self.chat.payload(TURNS[1]); self.chat.payload(TURNS[2])
        state = self.state()
        state.history = [Message(str(i), 'user', 'x' * 300, state.patient.subject_id) for i in range(20)]
        built = ContextBuilder().build(state, TURNS[5], RESPONSE_SCHEMA, max_input_tokens=4000)
        data = json.loads(built.request.data)
        self.assertTrue(built.history_truncated)
        self.assertLessEqual(built.input_reservation, 4000)
        self.assertEqual(data['objective'], 'screening_guidance')
        self.assertEqual(data['patient']['features']['age']['value'], 60)
        self.assertEqual(data['perspective'], 'SELF')
        self.assertIn('No diagnosis', built.request.system)

    def test_G_wrong_third_person_candidate_is_filtered_for_self(self):
        self.chat.payload(TURNS[0])
        self.chat.transport.override = {'segments': [
            {'kind': 'general', 'text': 'Người này 60 tuổi.', 'support_ids': []}]}
        p = self.chat.payload(TURNS[1])
        self.assertNotIn('Người này', p['answer'])
        self.assertIn('Bạn cho biết 60 tuổi', p['answer'])
        self.assertEqual(p['generation_method'], 'deterministic_fallback')
        self.assertEqual(p['content_origin']['validated_llm_segments'], 0)

    def test_I_old_state_default_and_current_perspective_restore(self):
        self.chat.payload(TURNS[0]); self.chat.payload(TURNS[1])
        state = self.state()
        self.assertEqual(decode_state(encode_state(state), 100).subject_perspective, 'SELF')
        old = json.loads(encode_state(state)); old.pop('subject_perspective')
        restored = decode_state(json.dumps(old), 100)
        self.assertEqual(restored.subject_perspective, 'GENERAL')
        self.assertEqual(restored.patient.features['age'], 60)

    def test_I_SQLite_restart_restores_perspective_without_nonce(self):
        from test_phase47_history import HistoryTests
        history = HistoryTests(); history.setUp(); self.addCleanup(history.doCleanups)
        history.send(TURNS[0]); history.send(TURNS[1]); history.factory()
        cid = history.handle['conversation_id']
        response = history.client.post(f'/api/chat/conversations/{cid}/resume', json={}, headers=history.headers)
        self.assertEqual(response.status_code, 200)
        history.handle = response.get_json()['payload']
        result = history.send(TURNS[5]).get_json()['payload']
        self.assertIn('Bạn', result['answer'])
        self.assertNotIn('người này', result['answer'])
        self.assertEqual(result['patient_summary']['age'], 60)
        self.assertFalse(result['confirmation_required'])

    def test_J_urgent_safety_bypasses_provider_and_knowledge(self):
        p = self.chat.payload('Tôi khó thở.')
        self.assertEqual(p['generation_method'], 'safety_template')
        self.assertEqual(self.chat.transport.calls, [])
        self.assertEqual(self.chat.kg.calls, [])
        self.assertEqual(self.chat.dl.calls, [])


if __name__ == '__main__':
    unittest.main()
