"""G4.6 diagnostics, final completeness and actual Flask wire regressions."""
import json
import unittest
from unittest.mock import patch, Mock

import test_chat_backend as fixtures
from conversation.diagnostics import evaluation_capture, observe
from conversation.grounding import validate_segments
from services.llm_service import LLMError


class ResponseQualityTests(unittest.TestCase):
    setUp = fixtures.ChatBackendTests.setUp
    new = fixtures.ChatBackendTests.new
    send = fixtures.ChatBackendTests.send
    payload = fixtures.ChatBackendTests.payload

    def test_diagnostics_text_opt_in_and_context_isolation(self):
        rows = []
        observe(stage='candidate', text='not recorded')
        with evaluation_capture(rows):
            observe(stage='candidate', text='private', untrusted_field='ignored')
        self.assertEqual(rows, [{'stage': 'candidate'}])
        with self.assertRaises(ValueError):
            with evaluation_capture([], include_text=True):
                pass

    def test_segment_reason_and_accepted_rejected_text_are_evaluation_only(self):
        self.transport.override = {'segments': [
            {'kind': 'general', 'text': 'Bạn có thể nêu câu hỏi muốn tìm hiểu thêm.', 'support_ids': []},
            {'kind': 'kg', 'text': 'Tôi tự tạo nguồn.', 'support_ids': ['fake']}]}
        rows = []
        with evaluation_capture(rows, synthetic=True, include_text=True):
            p = self.payload('HbA1c là gì?')
        self.assertTrue(any(row.get('reason') == 'unknown_support_id' for row in rows))
        self.assertTrue(any(row.get('stage') == 'final' for row in rows))
        self.assertNotIn('diagnostics', p)
        self.assertNotIn('events', p)

    def test_numbered_action_list_is_not_an_unverified_medical_threshold(self):
        self.payload('Tôi 48 tuổi.')
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        good = {'kind': 'general', 'text': '1. Bạn nên đi khám.\n2. Mô tả triệu chứng cho nhân viên y tế.', 'support_ids': []}
        self.assertTrue(validate_segments({'segments': [good]}, [], state=state))
        with self.assertRaises(ValueError):
            validate_segments({'segments': [{**good, 'text': good['text'] + '\nNgưỡng xét nghiệm là 8%.'}]}, [], state=state)

    def test_action_intent_cannot_end_with_only_a_question_after_filter(self):
        self.transport.override = {'segments': [
            {'kind': 'general', 'text': 'Người này có triệu chứng gì khiến bạn lo ngại?', 'support_ids': []},
            {'kind': 'general', 'text': 'Bạn chắc chắn mắc bệnh tiểu đường.', 'support_ids': []}]}
        p = self.payload('Một người 48 tuổi có nên đi khám tiểu đường không?')
        self.assertIn('response_completed_by_server', p['warnings'])
        self.assertIn('đi khám', p['answer'])
        self.assertNotIn('chắc chắn mắc', p['answer'])
        self.assertEqual(p['generation_method'], 'llm')

    def test_fallback_reuses_age_symptoms_and_test_history_without_KG(self):
        self.kg.mode = 'no_evidence'
        self.payload('Một người 48 tuổi có nên đi khám tiểu đường không?')
        self.payload('Người này thường xuyên khát nước và hay đi tiểu.')
        self.transport.failure = 'provider_unavailable'
        p = self.payload('Người này chưa từng xét nghiệm HbA1c')
        # Phase5.1 focuses the new test update; prior reports remain in typed state.
        for text in ('chưa từng xét nghiệm HbA1c', 'đi khám'):
            self.assertIn(text, p['answer'])
        self.assertEqual(p['patient_summary']['age'], 48)
        state = self.store.snapshot(self.created['conversation_id'], self.created['conversation_token'])
        self.assertIs(state.patient.observations['symptom.thirst']['value'], True)
        self.assertIs(state.patient.observations['symptom.frequent_urination']['value'], True)
        self.assertEqual(p['generation_method'], 'deterministic_fallback')

    def test_retrieved_irrelevant_evidence_is_not_used_or_called_grounded(self):
        rows = []
        with evaluation_capture(rows, synthetic=True, include_text=True):
            p = self.payload('Một người 48 tuổi có nên đi khám tiểu đường không?')
        ev = next(row for row in rows if row['stage'] == 'retrieval')
        self.assertEqual(ev['retrieved_ids'], ['f1'])
        self.assertEqual(ev['selected_ids'], [])
        self.assertEqual(p['knowledge_status'], 'evidence')
        self.assertEqual(p['sources'], [])
        self.assertNotEqual(p['grounding_status'], 'grounded_kg')

    def test_provider_503_diagnostics_preserved_without_leaking_into_HTTP(self):
        rows = []
        with patch.object(self.transport, 'generate', side_effect=LLMError('provider_unavailable', diagnostics={'http_status': 503})), evaluation_capture(rows):
            p = self.payload('HbA1c là gì?')
        self.assertTrue(any(row.get('diagnostics', {}).get('http_status') == 503 for row in rows))
        self.assertNotIn('diagnostics', p)
        self.assertEqual(p['generation_method'], 'deterministic_fallback')

    def test_actual_chat_wire_trace_has_two_named_agent_records(self):
        response = self.send('Một người 48 tuổi có nên đi khám tiểu đường không?')
        wire = json.loads(response.get_data(as_text=True))
        self.assertEqual([row['agent'] for row in wire['payload']['agent_trace']], ['kg_rag', 'explanation'])
        self.assertTrue(all(row['status'] == 'ok' and row['duration_ms'] >= 0 for row in wire['payload']['agent_trace']))

    def test_live_budget_charges_failures_and_refuses_ninth_request_before_dispatch(self):
        from scripts.gemini_live_smoke import observed_factory
        report = {'generation_limit': 8, 'count_limit': 8, 'generation_requests': 0, 'count_requests': 0}
        client = Mock()
        client.models.count_tokens.side_effect = RuntimeError('synthetic failure')
        client.models.generate_content.side_effect = RuntimeError('synthetic failure')
        wrapped = observed_factory(report, {}, lambda: None, factory=lambda **_: client)()
        for _ in range(8):
            for call in (wrapped.models.count_tokens, wrapped.models.generate_content):
                with self.assertRaises(RuntimeError):
                    call()
        for call in (wrapped.models.count_tokens, wrapped.models.generate_content):
            with self.assertRaises(LLMError):
                call()
        self.assertEqual((report['count_requests'], report['generation_requests']), (8, 8))
        from scripts.chat_quality_eval import evaluation_exit_code
        self.assertEqual(evaluation_exit_code({'turns': [{'status': 'BLOCKED'}]}), 2)
        self.assertEqual(evaluation_exit_code({'turns': [{'status': 'NOT RUN'}]}), 2)

    def test_live_scenario_routing_is_one_generation_per_turn_offline(self):
        from scripts.chat_quality_eval import SCENARIOS, ROUND_TWO_SCENARIOS
        for _, messages in SCENARIOS + ROUND_TWO_SCENARIOS:
            self.created, self.revision = self.new(), 0
            for message in messages:
                before = len(self.transport.calls)
                self.payload(message)
                self.assertLessEqual(len(self.transport.calls) - before, 1)

    def test_round_two_preflight_connection_refusal_prevents_gemini_calls(self):
        from scripts.chat_quality_eval import preflight
        repo = Mock(uri='bolt://127.0.0.1:7687', user='synthetic', password='synthetic', database='test_db')
        repo.verify_connectivity.side_effect = ConnectionRefusedError()
        with patch('services.neo4j_service.Neo4jKnowledgeRepository', return_value=repo), patch('socket.create_connection', side_effect=ConnectionRefusedError()), patch('services.llm_service.LLMService.generate') as generate:
            result = preflight(self.llm.settings)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertEqual(result['neo4j']['reason'], 'connection_refused')
        self.assertEqual(result['chat_api']['status'], 'NOT RUN')
        generate.assert_not_called()
        repo.close.assert_called_once()

    def test_preflight_unwraps_exception_group_without_logging_messages(self):
        import ssl
        from scripts.chat_quality_eval import preflight
        repo = Mock(uri='neo4j+s://example.test', user='synthetic', password='synthetic', database='test_db')
        error = ssl.SSLCertVerificationError('SYNTHETIC_PRIVATE_MESSAGE')
        error.verify_code = 19
        repo.verify_connectivity.side_effect = ExceptionGroup('SYNTHETIC_GROUP_MESSAGE', [error])
        with patch('services.neo4j_service.Neo4jKnowledgeRepository', return_value=repo), patch('socket.create_connection') as connect:
            result = preflight(self.llm.settings)
        self.assertEqual(result['reason'], 'tls_certificate_verification_failed')
        self.assertEqual(result['environment_status'], 'BLOCKED_ENVIRONMENT')
        self.assertNotIn('SYNTHETIC_', json.dumps(result))
        self.assertEqual(result['neo4j']['exception_chain'][-1]['certificate_verify_code'], 19)
        connect.assert_not_called()

    def test_test_history_update_does_not_end_with_only_more_questions(self):
        self.payload('Một người 48 tuổi có nên đi khám không?')
        self.transport.override = {'segments': [{'kind': 'general', 'text': 'Bạn đã trao đổi với cơ sở y tế chưa?', 'support_ids': []}]}
        p = self.payload('Người này chưa từng xét nghiệm HbA1c')
        self.assertIn('response_completed_by_server', p['warnings'])
        self.assertIn('chưa từng xét nghiệm HbA1c', p['answer'])
