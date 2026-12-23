"""All generation is mocked, including SDK HTTP contract checks; no API key/network."""
import io
import json
import logging
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from services.llm_service import (
    GeminiProvider, LLMError, LLMRequest, LLMService, LLMSettings,
    ProviderResponse, TurnBudget, input_reservation,
)

SCHEMA = {'type': 'object', 'properties': {'answer': {'type': 'string', 'maxLength': 100}},
          'required': ['answer'], 'additionalProperties': False}
REQUEST = LLMRequest('Trusted server instruction', '{"message":"synthetic"}')
SETTINGS = LLMSettings(enabled=True, api_key='SYNTHETIC_TEST_KEY')
CONSENT = {'provider': 'gemini', 'model': SETTINGS.model, 'data_policy': 'synthetic_only'}


class LLMServiceTests(unittest.TestCase):
    def setUp(self):
        self.transport = Mock()
        self.transport.generate.return_value = ProviderResponse('{"answer":"Xin chào"}', 100, 20)
        self.service = LLMService(SETTINGS, self.transport)

    def generate(self, **kwargs):
        params = dict(budget=TurnBudget(), max_output=700, consent=CONSENT)
        params.update(kwargs)
        return self.service.generate(REQUEST, SCHEMA, **params)

    def assert_code(self, code, call):
        with self.assertRaises(LLMError) as caught:
            call()
        self.assertEqual(caught.exception.code, code)
        self.assertEqual(str(caught.exception), code)

    def test_valid_mock_json_and_usage(self):
        budget = self.service.new_turn_budget()
        reply = self.generate(budget=budget)
        self.assertEqual(reply.output, {'answer': 'Xin chào'})
        self.assertEqual((budget.calls, budget.input_used, budget.output_used), (1, 100, 20))
        self.assertNotIn(SETTINGS.api_key, repr(SETTINGS))

    def test_turn_budget_shared_across_calls(self):
        budget = TurnBudget()
        self.generate(budget=budget)
        self.generate(budget=budget)
        self.assert_code('token_budget_exceeded', lambda: self.generate(budget=budget))
        self.assertEqual(self.transport.generate.call_count, 2)
        self.assertEqual(budget.output_reserved, 1400)

    def test_failed_calls_still_consume_turn_reservations(self):
        self.transport.generate.side_effect = LLMError('timeout')
        budget = TurnBudget()
        for _ in range(2):
            self.assert_code('timeout', lambda: self.generate(budget=budget))
        self.assert_code('token_budget_exceeded', lambda: self.generate(budget=budget))
        self.assertEqual((budget.calls, budget.output_reserved), (2, 1400))

    def test_sdk_count_and_generation_never_retry_on_server_failure(self):
        import httpx
        from google import genai
        requests = []
        def handler(request):
            requests.append(request)
            if request.url.path.endswith(':countTokens'):
                return httpx.Response(200, json={'totalTokens': 20})
            return httpx.Response(503, json={'error': {'code': 503, 'message': 'Synthetic unavailable'}})
        def factory(**kwargs):
            kwargs['http_options'].client_args = {'transport': httpx.MockTransport(handler), 'trust_env': False}
            return genai.Client(**kwargs)
        self.service = LLMService(SETTINGS, GeminiProvider(SETTINGS, client_factory=factory))
        self.assert_code('provider_unavailable', self.generate)
        self.assertEqual(len(requests), 2)  # 1 non-generative count + 1 generation.

    def test_input_and_output_budget_admission(self):
        self.assert_code('token_budget_exceeded', lambda: self.generate(budget=TurnBudget(max_input=100)))
        self.assert_code('token_budget_exceeded', lambda: self.generate(max_output=1401))
        self.transport.generate.assert_not_called()

    def test_disabled_missing_key_and_no_paid_model(self):
        for cfg, code in [(LLMSettings(), 'not_configured'),
                          (replace(SETTINGS, api_key=''), 'missing_api_key'),
                          (replace(SETTINGS, model='paid-pro-model'), 'model_not_allowed')]:
            service = LLMService(cfg, self.transport)
            self.assert_code(code, lambda: service.generate(REQUEST, SCHEMA,
                budget=TurnBudget(), max_output=100, consent=CONSENT))
        self.transport.generate.assert_not_called()

    def test_consent_must_match_model_provider_and_policy(self):
        for consent in (None, {}, dict(CONSENT, model='another'), dict(CONSENT, data_policy='real_data')):
            self.assert_code('consent_required', lambda: self.generate(consent=consent))
        self.transport.generate.assert_not_called()

    def test_invalid_structured_outputs(self):
        for text in ('not-json', '{"answer":4}', '{"answer":"ok","prediction":1}',
                     '{"answer":"first","answer":"second"}', '{"answer":NaN}'):
            self.transport.generate.return_value = ProviderResponse(text, 10, 10)
            self.assert_code('invalid_structured_output', self.generate)

    def test_remote_ref_schema_never_resolved(self):
        schema = dict(SCHEMA, properties={'answer': {'$ref': 'https://example.org/secret'}})
        self.assert_code('invalid_schema', lambda: self.service.generate(REQUEST, schema,
            budget=TurnBudget(), max_output=100, consent=CONSENT))
        self.transport.generate.assert_not_called()

    def test_overlimit_usage_blocks_remaining_turn(self):
        budget = TurnBudget()
        self.transport.generate.return_value = ProviderResponse('{"answer":"ok"}', 10, 701)
        self.assert_code('response_limit_exceeded', lambda: self.generate(budget=budget))
        self.assertTrue(budget.blocked)
        self.assert_code('token_budget_exceeded', lambda: self.generate(budget=budget))

    def test_byte_overlimit_and_invalid_usage(self):
        self.transport.generate.return_value = ProviderResponse('x' * 20000, 10, 10)
        self.assert_code('response_limit_exceeded', self.generate)
        self.transport.generate.return_value = ProviderResponse('{}', True, 0)
        self.assert_code('invalid_provider_response', self.generate)

    def test_errors_no_retry_or_sensitive_logs(self):
        stream = io.StringIO()
        handler = logging.StreamHandler(stream)
        logging.getLogger().addHandler(handler)
        try:
            for error in ('timeout', 'rate_limited', 'quota_exhausted', 'model_unavailable',
                          'network_error', 'provider_unavailable', 'authentication_error', 'safety_block'):
                self.transport.generate.side_effect = LLMError(error)
                self.assert_code(error, self.generate)
            self.transport.generate.side_effect = RuntimeError('SYNTHETIC_TEST_KEY PRIVATE_PROMPT')
            self.assert_code('provider_unavailable', self.generate)
        finally:
            logging.getLogger().removeHandler(handler)
        self.assertEqual(stream.getvalue(), '')
        self.assertEqual(self.transport.generate.call_count, 9)

    def test_config_strict_no_retry_no_provider_fallback(self):
        cfg = LLMSettings.from_env({'LLM_ENABLED': 'true', 'GEMINI_API_KEY': 'synthetic'})
        self.assertTrue(cfg.enabled)
        for env in ({'LLM_MAX_RETRIES': '1'}, {'LLM_PROVIDER': 'openai'},
                    {'LLM_MAX_CALLS_PER_TURN': '3'}, {'LLM_ENABLED': 'maybe'},
                    {'LLM_TIMEOUT_SECONDS': 'nan'}):
            self.assert_code('invalid_configuration', lambda: LLMSettings.from_env(env))


class GeminiSDKTests(unittest.TestCase):
    def test_diagnostics_preserve_status_and_retry_after_without_public_contract_change(self):
        import httpx
        from google.genai.errors import ServerError
        response = httpx.Response(503, headers={
            'Retry-After': '2', 'X-Request-ID': 'PRIVATE_ID', 'X-API-Key': 'SYNTHETIC_KEY'})
        error = ServerError(503, {'error': {'status': 'UNAVAILABLE',
                                          'message': 'PRIVATE_PROMPT SYNTHETIC_KEY'}}, response)
        provider, _, _ = self.provider(error=error)
        with self.assertRaises(LLMError) as caught:
            self.call(provider)
        self.assertEqual(str(caught.exception), 'provider_unavailable')
        diagnostics = caught.exception.diagnostics
        self.assertEqual(diagnostics['http_status'], 503)
        self.assertEqual(diagnostics['provider_status'], 'UNAVAILABLE')
        self.assertEqual(diagnostics['normalized_category'], 'service_unavailable')
        self.assertEqual(diagnostics['retry_after_seconds'], 2)
        self.assertNotIn('PRIVATE', str(diagnostics))
        self.assertNotIn('SYNTHETIC_KEY', str(diagnostics))

    def test_diagnostic_categories_distinguish_errors_and_never_infer_http(self):
        import httpx
        from google.genai import errors
        cases = [
            (errors.ClientError(400, {'error': {'status': 'INVALID_ARGUMENT'}}),
             'provider_unavailable', 'invalid_request', 400),
            (errors.ClientError(401, {}), 'authentication_error', 'authentication_error', 401),
            (errors.ClientError(404, {}), 'model_unavailable', 'model_unavailable', 404),
            (errors.ClientError(429, {}), 'rate_limited', 'rate_limited', 429),
            (errors.ClientError(429, {'error': {'details': [{'reason': 'QUOTA_EXCEEDED'}]}}),
             'quota_exhausted', 'quota_exhausted', 429),
            (errors.ServerError(504, {}), 'timeout', 'timeout', 504),
            (errors.ClientError(408, {}), 'timeout', 'timeout', 408),
            (httpx.ReadTimeout('PRIVATE'), 'timeout', 'timeout', None),
            (httpx.ConnectError('PRIVATE'), 'network_error', 'network_error', None),
            (RuntimeError('PRIVATE'), 'provider_unavailable', 'unexpected_provider_error', None),
        ]
        for original, public, category, status in cases:
            with self.subTest(category=category):
                provider, _, _ = self.provider(error=original)
                with self.assertRaises(LLMError) as caught:
                    self.call(provider)
                self.assertEqual(caught.exception.code, public)
                self.assertEqual(caught.exception.diagnostics['normalized_category'], category)
                self.assertEqual(caught.exception.diagnostics['http_status'], status)

    def test_count_error_diagnostics_survive_service_boundary(self):
        from google.genai.errors import ClientError
        provider, client, _ = self.provider()
        client.models.count_tokens.side_effect = ClientError(429, {'error': {
            'status': 'RESOURCE_EXHAUSTED', 'details': [{'reason': 'QUOTA_EXCEEDED'}]}})
        service = LLMService(SETTINGS, provider)
        with self.assertRaises(LLMError) as caught:
            service.generate(REQUEST, SCHEMA, budget=TurnBudget(), max_output=100, consent=CONSENT)
        self.assertEqual(caught.exception.code, 'quota_exhausted')
        self.assertEqual(caught.exception.diagnostics['provider_reason'], 'QUOTA_EXCEEDED')
        client.models.generate_content.assert_not_called()

    def test_sdk_validation_error_has_separate_diagnostic_category(self):
        from google.genai import types
        try:
            types.GenerateContentConfig(max_output_tokens='not-an-integer')
        except Exception as sdk_error:
            provider, _, _ = self.provider(error=sdk_error)
            with self.assertRaises(LLMError) as caught:
                self.call(provider)
            self.assertEqual(caught.exception.diagnostics['normalized_category'], 'sdk_error')
            self.assertIsNone(caught.exception.diagnostics['http_status'])
        else:
            self.fail('Expected SDK validation to reject invalid token limit')

    def test_error_diagnostics_drop_unknown_fields_and_secret_values(self):
        error = LLMError('provider_unavailable', diagnostics={'body': 'PRIVATE',
            'headers': {'key': 'PRIVATE'}, 'provider_status': 'PRIVATE',
            'http_status': 'PRIVATE', 'retry_after_seconds': float('nan')})
        self.assertNotIn('PRIVATE', str(error.diagnostics))

    def sdk_response(self, *, thinking=0, finish='STOP'):
        from google.genai import types
        return types.GenerateContentResponse(
            candidates=[types.Candidate(content=types.Content(parts=[types.Part(text='{"answer":"ok"}')]),
                                         finish_reason=finish)],
            usage_metadata=types.GenerateContentResponseUsageMetadata(
                prompt_token_count=10, candidates_token_count=5, thoughts_token_count=thinking))

    def provider(self, response=None, error=None):
        client = Mock()
        client.models.count_tokens.return_value = SimpleNamespace(total_tokens=20)
        client.models.generate_content.return_value = response or self.sdk_response()
        client.models.generate_content.side_effect = error
        factory = Mock(return_value=client)
        return GeminiProvider(SETTINGS, client_factory=factory), client, factory

    def call(self, provider):
        return provider.generate(REQUEST, SCHEMA, model=SETTINGS.model, max_input=6000, max_output=700)

    def test_sdk_config_tools_thinking_retry_and_usage(self):
        provider, client, factory = self.provider(self.sdk_response(thinking=10))
        reply = self.call(provider)
        self.assertEqual(reply.output_tokens, 15)
        cfg = client.models.generate_content.call_args.kwargs['config']
        self.assertEqual(cfg.tools, [])
        self.assertTrue(cfg.automatic_function_calling.disable)
        self.assertEqual(cfg.thinking_config.thinking_budget, 0)
        options = factory.call_args.kwargs
        self.assertFalse(options['vertexai'])
        self.assertEqual(options['http_options'].retry_options.attempts, 1)
        self.assertEqual(options['http_options'].timeout, 12000)
        client.close.assert_called_once()

    def test_sdk_errors_classified_without_exception_contents(self):
        import httpx
        from google.genai import errors
        cases = [(httpx.ReadTimeout('PRIVATE'), 'timeout'),
                 (httpx.ConnectError('PRIVATE'), 'network_error'),
                 (errors.ClientError(400, {'error': {'message': 'API_KEY_INVALID PRIVATE'}}), 'authentication_error'),
                 (errors.ClientError(403, {'error': {'message': 'PRIVATE'}}), 'authentication_error'),
                 (errors.ClientError(404, {}), 'model_unavailable'),
                 (errors.ClientError(429, {'error': {'details': ['RequestsPerDay']}}), 'quota_exhausted'),
                 (errors.ClientError(429, {}), 'rate_limited'),
                 (errors.ServerError(503, {}), 'provider_unavailable')]
        for error, expected in cases:
            with self.subTest(expected=expected):
                provider, client, _ = self.provider(error=error)
                with self.assertRaisesRegex(LLMError, '^' + expected + '$'):
                    self.call(provider)
                self.assertEqual(client.models.generate_content.call_count, 1)
                client.close.assert_called_once()

    def test_safety_block_and_truncation(self):
        for finish, code in (('SAFETY', 'safety_block'), ('MAX_TOKENS', 'response_limit_exceeded')):
            provider, _, _ = self.provider(self.sdk_response(finish=finish))
            with self.assertRaisesRegex(LLMError, code):
                self.call(provider)

    def test_remote_count_admission_prevents_generation(self):
        provider, client, _ = self.provider()
        client.models.count_tokens.return_value.total_tokens = 10000
        with self.assertRaisesRegex(LLMError, 'token_budget_exceeded'):
            self.call(provider)
        client.models.generate_content.assert_not_called()

    def test_alternative_free_model_requires_explicit_configuration(self):
        cfg = replace(SETTINGS, model='gemini-3.5-flash-lite')
        _, client, factory = self.provider()
        service = LLMService(cfg, GeminiProvider(cfg, client_factory=factory))
        result = service.generate(REQUEST, SCHEMA, budget=TurnBudget(), max_output=100,
                                  consent=dict(CONSENT, model=cfg.model))
        self.assertEqual(result.model, cfg.model)
        self.assertEqual(client.models.generate_content.call_args.kwargs['model'], cfg.model)
        self.assertIsNone(client.models.generate_content.call_args.kwargs['config'].thinking_config)
        self.assertEqual(client.models.generate_content.call_count, 1)

    def test_invalid_thinking_usage_rejected(self):
        provider, _, _ = self.provider(self.sdk_response(thinking=-1))
        with self.assertRaisesRegex(LLMError, 'invalid_provider_response'):
            self.call(provider)

    def test_real_sdk_http_serialization_offline(self):
        import httpx
        from google import genai
        requests = []
        def handler(request):
            requests.append(request)
            if request.url.path.endswith(':countTokens'):
                return httpx.Response(200, json={'totalTokens': 20})
            return httpx.Response(200, json={'candidates': [{'finishReason': 'STOP',
                'content': {'parts': [{'text': '{"answer":"ok"}'}]}}],
                'usageMetadata': {'promptTokenCount': 10, 'candidatesTokenCount': 5, 'thoughtsTokenCount': 0}})
        def factory(**kwargs):
            kwargs['http_options'].client_args = {'transport': httpx.MockTransport(handler), 'trust_env': False}
            return genai.Client(**kwargs)
        provider = GeminiProvider(SETTINGS, client_factory=factory)
        self.assertEqual(self.call(provider).text, '{"answer":"ok"}')
        self.assertEqual(len(requests), 2)
        body = json.loads(requests[-1].content)
        self.assertEqual(body['generationConfig']['responseJsonSchema'], SCHEMA)
        self.assertNotIn('googleSearch', requests[-1].content.decode())
        self.assertTrue(all(r.url.host == 'generativelanguage.googleapis.com' for r in requests))


if __name__ == '__main__':
    unittest.main()
