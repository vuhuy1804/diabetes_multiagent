"""Legacy contracts when LLM is disabled; no dotenv/private config, cloud or audit DB."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class LegacyWithoutLLMTests(unittest.TestCase):
    def test_backend_import_does_not_require_sdk(self):
        with patch('dotenv.load_dotenv', return_value=False), patch.dict(
                sys.modules, {'google.genai': None}):
            from app import create_app
            self.assertEqual(create_app().test_client().post('/api/patient/validate',
                             json={'features': {}}).status_code, 400)

    def test_backend_boots_and_legacy_validation_without_sdk_or_llm_config(self):
        # app.py normally loads .env. Isolate that operation explicitly here.
        with patch('dotenv.load_dotenv', return_value=False), patch.dict(
                'os.environ', {'LLM_ENABLED': 'false', 'GEMINI_API_KEY': ''}):
            from app import create_app
            from api import routes
            with patch('google.genai.Client', side_effect=AssertionError('Unexpected external client')):
                app = create_app()
                self.assertIn('/api/chat', {rule.rule for rule in app.url_map.iter_rules()})
                client = app.test_client()
                result = client.post('/api/patient/validate', json={'features': {
                    'gender': 'male', 'age': '50', 'hypertension': 0, 'heart_disease': 0,
                    'smoking_history': 'never', 'bmi': 25, 'HbA1c_level': 5.5,
                    'blood_glucose_level': 100}})
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.get_json()['payload']['features']['age'], 50)
                self.assertEqual(client.post('/api/knowledge/query', json={'question': ''}).status_code, 400)
                self.assertEqual(client.post('/api/workflow/run', json={'features': {}}).status_code, 400)
                self.assertEqual(routes._explanation_agent.VERSION, 'explanation-template-v1')


if __name__ == '__main__':
    unittest.main()
