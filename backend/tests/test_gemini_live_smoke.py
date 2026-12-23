"""Kiểm tra harness bằng mock, không cần .env/key/network."""
import contextlib
import importlib.util
import io
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
spec = importlib.util.spec_from_file_location('gemini_live_smoke', BACKEND / 'scripts/gemini_live_smoke.py')
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)
from services.llm_service import LLMError, LLMResult, LLMSettings, TurnBudget

SETTINGS = LLMSettings(api_key='SYNTHETIC_KEY', model='gemini-3.5-flash-lite')


class LiveSmokeHarnessTests(unittest.TestCase):
    def test_followup_only_uses_single_attempt_and_single_count_cap(self):
        report, row = smoke.new_report(SETTINGS), {}
        report.update(round=3, generation_limit=1, count_limit=1)
        client = Mock()
        client.models.generate_content.return_value = SimpleNamespace(usage_metadata=None, model_version=SETTINGS.model)
        wrapped = smoke.observed_factory(report, row, lambda: None, factory=lambda **_: client)()
        wrapped.models.count_tokens()
        wrapped.models.generate_content()
        with self.assertRaisesRegex(LLMError, 'live_generation_limit'):
            wrapped.models.generate_content()
        with self.assertRaisesRegex(LLMError, 'live_count_limit'):
            wrapped.models.count_tokens()

    def test_followup_only_selector_does_not_repeat_basic_or_structured(self):
        report = smoke.new_report(SETTINGS)
        report.update(round=3, generation_limit=1, count_limit=1)
        service = Mock()
        service.new_turn_budget.side_effect = lambda: TurnBudget()
        service.generate.return_value = LLMResult({'answer': 'HbA1c giả lập.', 'language': 'vi'},
                                                  10, 10, 1.0, 'gemini', SETTINGS.model)
        smoke.run_smoke(SETTINGS, report, lambda: None, service_factory=lambda *_: service,
                        case_names=['context_follow_up'])
        self.assertEqual([row['name'] for row in report['tests']], ['context_follow_up'])
        self.assertEqual(service.generate.call_count, 1)

    def test_round_two_caps_both_count_and_generation_at_two(self):
        report, row = smoke.new_report(SETTINGS, round_two=True), {}
        client = Mock()
        client.models.generate_content.return_value = SimpleNamespace(
            usage_metadata=None, model_version=SETTINGS.model)
        wrapped = smoke.observed_factory(report, row, lambda: None, factory=lambda **_: client)()
        for _ in range(2):
            wrapped.models.count_tokens()
            wrapped.models.generate_content()
        with self.assertRaisesRegex(LLMError, 'live_count_limit'):
            wrapped.models.count_tokens()
        with self.assertRaisesRegex(LLMError, 'live_generation_limit'):
            wrapped.models.generate_content()
        self.assertEqual((report['count_requests'], report['generation_requests']), (2, 2))

    def test_round_two_never_calls_basic_or_followup_without_review(self):
        report = smoke.new_report(SETTINGS, round_two=True)
        factory = Mock()
        with self.assertRaisesRegex(LLMError, 'basic_already_verified'):
            smoke.run_smoke(SETTINGS, report, lambda: None, service_factory=factory)
        with self.assertRaisesRegex(LLMError, 'content_review_required'):
            smoke.run_smoke(SETTINGS, report, lambda: None, service_factory=factory,
                            case_names=['context_follow_up'])
        factory.assert_not_called()

    def test_round_two_requires_content_review_and_cannot_repeat_case(self):
        report = smoke.new_report(SETTINGS, round_two=True)
        service = Mock()
        service.new_turn_budget.side_effect = lambda: TurnBudget()
        service.generate.return_value = LLMResult({'answer': 'HbA1c giả lập.', 'language': 'vi'},
                                                  10, 10, 1.0, 'gemini', SETTINGS.model)
        smoke.run_smoke(SETTINGS, report, lambda: None, service_factory=lambda *_: service,
                        case_names=['structured_vietnamese'])
        self.assertEqual(report['tests'][0]['error_type'], 'content_review_pending')
        with self.assertRaisesRegex(LLMError, 'live_case_already_attempted'):
            smoke.run_smoke(SETTINGS, report, lambda: None, service_factory=lambda *_: service,
                            case_names=['structured_vietnamese'])
        report['tests'][0].update(status='PASS', error_type=None, content_review={'status': 'PASS'})
        smoke.run_smoke(SETTINGS, report, lambda: None, service_factory=lambda *_: service,
                        case_names=['context_follow_up'])
        self.assertEqual(service.generate.call_count, 2)

    def test_no_live_flag_does_not_load_config_or_call_service(self):
        with patch.object(sys, 'argv', ['smoke']), patch.object(smoke, 'LLMService') as service:
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(smoke.main(), 2)
            service.assert_not_called()
            self.assertIn('NOT_RUN', output.getvalue())

    def test_context_case_contains_history_but_no_patient_values(self):
        cases = smoke.prepare_cases()
        self.assertEqual(len(cases), 3)
        import json
        data = json.loads(cases[-1][1].data)
        self.assertEqual(len(data['history']), 2)
        self.assertEqual(data['patient']['features'], {})

    def test_three_cases_go_through_service_and_schema_without_changing_enabled(self):
        factory = Mock()
        service = factory.return_value
        service.new_turn_budget.side_effect = lambda: TurnBudget()
        service.generate.return_value = LLMResult({'answer': 'Giải thích HbA1c giả lập.', 'language': 'vi'},
                                                  100, 20, 1.0, 'gemini', SETTINGS.model)
        report = smoke.new_report(SETTINGS)
        self.assertEqual(smoke.run_smoke(SETTINGS, report, lambda: None, service_factory=factory), 0)
        self.assertFalse(SETTINGS.enabled)
        self.assertEqual(service.generate.call_count, 3)
        for call in service.generate.call_args_list:
            self.assertEqual(call.kwargs['consent']['data_policy'], 'synthetic_only')
        self.assertTrue(all(row['schema_valid'] for row in report['tests']))
        self.assertNotIn(SETTINGS.api_key, str(report))

    def test_provider_error_stops_remaining_tests_without_retry(self):
        service = Mock()
        service.new_turn_budget.side_effect = lambda: TurnBudget()
        service.generate.side_effect = LLMError('quota_exhausted')
        report = smoke.new_report(SETTINGS)
        self.assertEqual(smoke.run_smoke(SETTINGS, report, lambda: None,
                                        service_factory=lambda *_: service), 2)
        self.assertEqual(service.generate.call_count, 1)
        self.assertEqual([row['status'] for row in report['tests']], ['BLOCKED'] * 3)
        self.assertEqual(report['tests'][-1]['error_type'], 'stopped_after_previous_failure')

    def test_preview_failure_does_not_invalidate_validated_generation(self):
        service = Mock()
        service.new_turn_budget.side_effect = lambda: TurnBudget()
        service.generate.return_value = LLMResult({'answer': 'Nội dung giả lập.', 'language': 'vi'},
                                                  10, 10, 1.0, 'gemini', SETTINGS.model)
        report = smoke.new_report(SETTINGS)
        preview = Mock(side_effect=UnicodeEncodeError('ascii', 'ệ', 0, 1, 'synthetic'))
        code = smoke.run_smoke(SETTINGS, report, lambda: None,
                              service_factory=lambda *_: service, preview=preview)
        self.assertEqual(code, 0)
        self.assertTrue(all(row['preview_unavailable'] for row in report['tests']))

    def preview_failure_report(self):
        report = smoke.new_report(SETTINGS)
        report['generation_requests'] = 1
        report['tests'] = [{'name': 'basic_connectivity', 'status': 'FAIL', 'schema_valid': True,
            'error_type': 'smoke_execution_error', 'vietnamese_markers_present': True,
            'hba1c_topic_present': False, 'url_or_citation_marker_present': False},
            {'error_type': 'stopped_after_previous_failure'},
            {'error_type': 'stopped_after_previous_failure'}]
        return report

    def test_resume_only_known_preview_failure_never_provider_failure(self):
        report = self.preview_failure_report()
        self.assertEqual(smoke.resume_after_preview_failure(report), 1)
        self.assertEqual(len(report['tests']), 1)
        self.assertEqual(report['tests'][0]['status'], 'PASS')
        self.assertEqual(report['generation_requests'], 1)
        for error in ('quota_exhausted', 'timeout', 'model_unavailable', 'authentication_error'):
            report = self.preview_failure_report()
            report['tests'][0]['error_type'] = error
            with self.assertRaisesRegex(LLMError, 'resume_not_safe'):
                smoke.resume_after_preview_failure(report)

    def test_resume_skips_already_completed_case(self):
        report = self.preview_failure_report()
        index = smoke.resume_after_preview_failure(report)
        service = Mock()
        service.new_turn_budget.side_effect = lambda: TurnBudget()
        service.generate.return_value = LLMResult({'answer': 'HbA1c giả lập.', 'language': 'vi'},
                                                  10, 10, 1.0, 'gemini', SETTINGS.model)
        code = smoke.run_smoke(SETTINGS, report, lambda: None,
                              service_factory=lambda *_: service, start_index=index)
        self.assertEqual(code, 0)
        self.assertEqual(service.generate.call_count, 2)
        self.assertEqual(len(report['tests']), 3)

    def test_hard_generation_cap_and_metadata_whitelist(self):
        report, row = smoke.new_report(SETTINGS), {}
        client = Mock()
        client.models.generate_content.return_value = SimpleNamespace(
            usage_metadata=SimpleNamespace(prompt_token_count=10, candidates_token_count=5,
                thoughts_token_count=2, total_token_count=17),
            model_version='gemini-3.5-flash-lite', private_raw='NEVER_LOG')
        factory = smoke.observed_factory(report, row, lambda: None, factory=lambda **_: client)
        wrapped = factory()
        for _ in range(3):
            wrapped.models.generate_content()
        with self.assertRaisesRegex(LLMError, 'live_generation_limit'):
            wrapped.models.generate_content()
        self.assertEqual(report['generation_requests'], 3)
        self.assertEqual(row['thinking_tokens'], 2)
        self.assertNotIn('NEVER_LOG', str(row))

    def test_provider_error_telemetry_has_no_raw_message_or_key(self):
        from google.genai.errors import ServerError
        report, row = smoke.new_report(SETTINGS), {}
        client = Mock()
        client.models.generate_content.side_effect = ServerError(503, {
            'error': {'message': 'SYNTHETIC_KEY PRIVATE_PROMPT'}})
        wrapped = smoke.observed_factory(report, row, lambda: None,
                                         factory=lambda **_: client)()
        with self.assertRaises(ServerError):
            wrapped.models.generate_content()
        self.assertEqual(row['provider_http_status'], 503)
        self.assertEqual(row['provider_exception_kind'], 'ServerError')
        self.assertNotIn('SYNTHETIC_KEY', str(row))
        self.assertNotIn('PRIVATE_PROMPT', str(row))


if __name__ == '__main__':
    unittest.main()
