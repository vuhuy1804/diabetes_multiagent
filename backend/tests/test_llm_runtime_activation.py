"""Production factory activation, isolated synthetic configuration, no network."""
from contextlib import ExitStack
import json
import io
import builtins
import os
from pathlib import Path
import runpy
import socket
import subprocess
import sys
import unittest
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))


def exercise(*, enabled=True, consent=True, key=True, initialization_failure=False,
             sdk_failure=False, missing_service=False, main_entrypoint=False,
             question='Tiểu đường type 2 là gì?'):
    with ExitStack() as stack:
        # Install before importing application, fixtures, services or SDK.
        for method in ('connect', 'connect_ex'):
            stack.enter_context(patch.object(socket.socket, method, side_effect=AssertionError('Network forbidden')))
        stack.enter_context(patch('socket.getaddrinfo', side_effect=AssertionError('DNS forbidden')))
        synthetic = {'LLM_ENABLED': str(enabled).lower(), 'LLM_PROVIDER': 'gemini',
                     'LLM_MODEL': 'gemini-3.5-flash-lite', 'GEMINI_API_KEY': 'SYNTHETIC_ONLY' if key else '',
                     'FLASK_HOST': '127.0.0.1', 'FLASK_PORT': '0'}
        stack.enter_context(patch.dict(os.environ, synthetic, clear=True))
        loaded = []
        def load_config(*args, **kwargs):
            loaded.append(True)
            return False
        stack.enter_context(patch('dotenv.load_dotenv', side_effect=load_config))
        from services.llm_service import ProviderResponse
        from services import llm_service
        sys.path.insert(0, str(ROOT / 'backend/tests'))
        from test_chat_backend import FakeKG
        calls = []
        def generated(provider, request, schema, **kwargs):
            assert provider._settings.enabled and provider._settings.api_key == 'SYNTHETIC_ONLY'
            calls.append(True)
            data = json.loads(request.data)
            if data.get('evidence'):
                fact = data['evidence'][0]
                return ProviderResponse(json.dumps({'segments': [{'kind': 'kg', 'text': fact['excerpt'],
                    'support_ids': [fact['support_id']]}]}, ensure_ascii=False), 100, 100)
            return ProviderResponse(json.dumps({'segments': [{'kind': 'general',
                'text': 'Bạn nên trao đổi với nhân viên y tế để được đánh giá trực tiếp khi lo ngại về tiểu đường.',
                'support_ids': []}]}, ensure_ascii=False), 100, 100)
        if initialization_failure:
            adapter = stack.enter_context(patch.object(llm_service, 'GeminiProvider', side_effect=RuntimeError('SYNTHETIC_INIT_FAILURE')))
        elif not sdk_failure:
            adapter = stack.enter_context(patch.object(llm_service.GeminiProvider, 'generate', autospec=True, side_effect=generated))
        # Execute the actual entrypoint module with fresh globals, then call its factory.
        if main_entrypoint:
            stack.enter_context(patch('flask.Flask.run'))
        module = runpy.run_path(str(ROOT / 'backend/app.py'),
                               run_name='__main__' if main_entrypoint else 'runtime_activation_test')
        app = module['app'] if main_entrypoint else module['create_app']()
        runtime = app.extensions['chat_runtime']
        service, coordinator = runtime['llm'], runtime['coordinator']
        assert loaded, 'Dotenv must run before factory configuration'
        assert service.settings.enabled is enabled
        assert coordinator.chat_llm is service
        assert coordinator.explanation_agent.llm_service is service
        if missing_service:
            coordinator.explanation_agent.llm_service = None
        if sdk_failure:
            original_import = builtins.__import__
            def no_sdk(name, *args, **kwargs):
                if name == 'google' or name.startswith('google.'):
                    raise ImportError('SYNTHETIC_MISSING_SDK')
                return original_import(name, *args, **kwargs)
            stack.enter_context(patch('builtins.__import__', side_effect=no_sdk))
        kg = FakeKG()
        coordinator.agents['kg_rag'] = kg
        client = app.test_client()
        created = client.post('/api/chat/conversations', json={
            'external_llm_consent': consent, 'synthetic_data_only': True})
        assert created.status_code == 201
        handle = created.get_json()['payload']
        assert handle['external_processing'] is (enabled and consent)
        response = client.post('/api/chat', json={
            'conversation_id': handle['conversation_id'], 'client_message_id': str(uuid4()),
            'expected_revision': 0, 'message': question},
            headers={'X-Conversation-Token': handle['conversation_token']})
        assert response.status_code == 200, response.status_code
        payload = response.get_json()['payload']
        return payload, {'enabled': service.settings.enabled, 'provider': service.settings.provider,
            'model': service.settings.model, 'api_key_configured': bool(service.settings.api_key),
            'service_injected': coordinator.explanation_agent.llm_service is service,
            'consent_granted': consent, 'mock_generation_calls': len(calls),
            'fallback_reason_codes': payload['warnings'], 'generation_method': payload['generation_method'],
            'kg_called': bool(kg.calls)}


class RuntimeActivationTests(unittest.TestCase):
    def test_A_enabled_and_F_production_factory(self):
        p, d = exercise()
        self.assertEqual(d['mock_generation_calls'], 1)
        self.assertEqual(p['generation_method'], 'llm')
        self.assertNotIn('not_configured', p['warnings'])

    def test_B_disabled(self):
        p, d = exercise(enabled=False)
        self.assertEqual(d['mock_generation_calls'], 0)
        self.assertEqual(p['generation_method'], 'deterministic_fallback')
        self.assertIn('not_configured', p['warnings'])

    def test_C_missing_consent(self):
        p, d = exercise(consent=False)
        self.assertEqual(d['mock_generation_calls'], 0)
        self.assertIn('consent_required', p['warnings'])

    def test_D_missing_key(self):
        p, d = exercise(key=False)
        self.assertEqual(d['mock_generation_calls'], 0)
        self.assertIn('missing_api_key', p['warnings'])

    def test_E_initialization_failure(self):
        p, d = exercise(initialization_failure=True)
        self.assertEqual(d['mock_generation_calls'], 0)
        self.assertEqual(p['generation_method'], 'deterministic_fallback')
        # An adapter construction error must not be called a grounding error.
        self.assertIn('adapter_initialization_failed', p['warnings'])

    def test_G_reported_question(self):
        p, d = exercise(question='Một người 48 tuổi có nên đi khám tiểu đường không?')
        self.assertEqual(p['patient_summary'], {'age': 48.0})
        self.assertEqual(d['mock_generation_calls'], 1)
        self.assertTrue(d['kg_called'])
        self.assertEqual(p['generation_method'], 'llm')
        self.assertNotIn('not_configured', p['warnings'])

    def test_sdk_missing_is_not_disabled_or_provider_request_failure(self):
        p, d = exercise(sdk_failure=True)
        self.assertEqual(d['mock_generation_calls'], 0)
        self.assertIn('sdk_unavailable', p['warnings'])
        self.assertNotIn('not_configured', p['warnings'])

    def test_missing_injection_is_not_configuration_disabled(self):
        p, d = exercise(missing_service=True)
        self.assertEqual(d['mock_generation_calls'], 0)
        self.assertIn('llm_service_unavailable', p['warnings'])
        self.assertNotIn('not_configured', p['warnings'])

    def test_actual_main_entrypoint_with_mock_provider(self):
        p, d = exercise(main_entrypoint=True)
        self.assertTrue(d['enabled'])
        self.assertEqual(p['generation_method'], 'llm')

    def test_main_rejects_reusable_occupied_port_before_factory(self):
        with socket.socket() as existing:
            existing.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            existing.bind(('127.0.0.1', 0))
            existing.listen()
            with ExitStack() as stack:
                stack.enter_context(patch.dict(os.environ, {'LLM_ENABLED': 'true',
                    'GEMINI_API_KEY': 'SYNTHETIC_ONLY', 'FLASK_HOST': '127.0.0.1',
                    'FLASK_PORT': str(existing.getsockname()[1])}, clear=True))
                stack.enter_context(patch('dotenv.load_dotenv', return_value=False))
                stack.enter_context(patch.object(socket.socket, 'connect', side_effect=AssertionError('Network forbidden')))
                stack.enter_context(patch('socket.getaddrinfo', side_effect=AssertionError('DNS forbidden')))
                factory = stack.enter_context(patch('flask.Flask', side_effect=AssertionError('Factory must not run')))
                output = stack.enter_context(patch('sys.stderr', new_callable=io.StringIO))
                with self.assertRaises(SystemExit) as caught:
                    runpy.run_path(str(ROOT / 'backend/app.py'), run_name='__main__')
                self.assertEqual(caught.exception.code, 2)
                self.assertIn('Stop the existing backend', output.getvalue())
                factory.assert_not_called()

    def test_H_independent_processes(self):
        for flag in ('enabled', 'disabled'):
            result = subprocess.run([sys.executable, str(Path(__file__)), '--worker', flag],
                cwd=ROOT, capture_output=True, text=True, timeout=25)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data['enabled'], flag == 'enabled')
            self.assertEqual(data['mock_generation_calls'], 1 if flag == 'enabled' else 0)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--worker']:
        _, result = exercise(enabled=sys.argv[2] == 'enabled', main_entrypoint=True)
        print(json.dumps(result))
    else:
        unittest.main()
