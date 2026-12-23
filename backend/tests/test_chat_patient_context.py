import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from conversation.contracts import ConversationError, ConversationState, Message
from conversation.patient_context import (
    update_features, add_note, switch_subject, missing_features,
    issue_confirmation, consume_confirmation, set_consent,
)
from core.patient_data import PatientDataValidationError, normalize_partial_patient_features


FEATURES = {'gender': 'Male', 'age': 50, 'hypertension': 0, 'heart_disease': 0,
            'smoking_history': 'never', 'bmi': 25, 'HbA1c_level': 5.5, 'blood_glucose_level': 100}


class PatientContextTests(unittest.TestCase):
    def setUp(self):
        self.state = ConversationState('demo', 0, 0)

    def update(self, updates=None, **overrides):
        values = updates or {'age': 50}
        params = dict(turn_id='user-turn', user_text='Thông tin mẫu đã xác nhận',
                      spans={key: (0, 5) for key in values},
                      units={'HbA1c_level': '%', 'blood_glucose_level': 'mg/dL'})
        params.update(overrides)
        update_features(self.state, values, **params)

    def test_partial_validation_no_defaults(self):
        clean, _ = normalize_partial_patient_features({'age': '50', 'gender': ' male '})
        self.assertEqual(clean, {'gender': 'Male', 'age': 50.0})
        self.assertEqual(normalize_partial_patient_features({})[0], {})
        for updates in ({'bad': 1}, {'age': True}, {'age': float('nan')}, {'bmi': '25,5'}):
            with self.subTest(updates=updates), self.assertRaises(PatientDataValidationError):
                normalize_partial_patient_features(updates)

    def test_provenance_and_missing_features(self):
        self.update()
        self.assertEqual(self.state.patient.features, {'age': 50.0})
        self.assertEqual(self.state.patient.provenance['age']['source'], 'user_reported')
        self.assertEqual(len(missing_features(self.state)), 7)

    def test_correction_invalidates_results_and_confirmation(self):
        self.update(FEATURES)
        token = issue_confirmation(self.state, now=0)
        self.state.patient.results['dl_prediction'] = {'prediction': 1}
        self.update({'age': 51})
        self.assertEqual(self.state.patient.features['age'], 51)
        self.assertEqual(self.state.patient.results, {})
        with self.assertRaises(ConversationError):
            consume_confirmation(self.state, token, now=1)

    def test_confirmation_requires_complete_schema_expires_and_consumes_once(self):
        with self.assertRaises(PatientDataValidationError):
            issue_confirmation(self.state, now=0)
        self.update(FEATURES)
        token = issue_confirmation(self.state, now=0)
        with self.assertRaises(ConversationError):
            consume_confirmation(self.state, token, now=300)
        token = issue_confirmation(self.state, now=400)
        self.assertEqual(consume_confirmation(self.state, token, now=401)['age'], 50)
        with self.assertRaises(ConversationError):
            consume_confirmation(self.state, token, now=402)

    def test_confirmation_has_stable_utc_deadline_for_browser(self):
        self.update(FEATURES)
        before = datetime.now(timezone.utc).timestamp()
        issue_confirmation(self.state, now=42, ttl=120)
        pending = self.state.patient.confirmation
        deadline = datetime.fromisoformat(pending['expires_at_utc'])
        self.assertIsNotNone(deadline.tzinfo)
        self.assertAlmostEqual(deadline.timestamp() - before, 120, delta=2)
        self.assertEqual(pending['expires_at'], 162)
        original = pending['expires_at_utc']
        with self.assertRaises(ConversationError):
            consume_confirmation(self.state, 'invalid', now=43)
        self.assertEqual(self.state.patient.confirmation['expires_at_utc'], original)

    def test_units_spans_and_invalid_updates_are_atomic(self):
        for params in ({'units': {}}, {'spans': {'HbA1c_level': (0, 1000)}}):
            with self.assertRaises(ConversationError):
                self.update({'HbA1c_level': 5.5}, **params)
            self.assertEqual(self.state.patient.features, {})
        with self.assertRaises(PatientDataValidationError):
            self.update({'age': 121, 'bmi': 20})
        self.assertEqual(self.state.patient.features, {})

    def test_switch_subject_clears_previous_context(self):
        self.update(FEATURES)
        previous = self.state.patient.subject_id
        self.state.history.append(Message('m', 'user', 'old subject', previous))
        self.state.current_topic = 'old'
        self.state.missing_information.append('symptoms')
        switch_subject(self.state)
        self.assertNotEqual(previous, self.state.patient.subject_id)
        self.assertEqual((self.state.patient.features, self.state.history, self.state.current_topic), ({}, [], None))
        self.assertEqual(self.state.missing_information, [])

    def test_notes_invalidate_and_consent_bound_to_synthetic_policy(self):
        self.state.patient.results['old'] = 1
        add_note(self.state, turn_id='u', text='Triệu chứng giả lập')
        self.assertEqual(self.state.patient.results, {})
        self.assertEqual(self.state.patient.notes[0]['subject_id'], self.state.patient.subject_id)
        set_consent(self.state, provider='gemini', model='test', granted=True, synthetic_data_only=False)
        self.assertIsNone(self.state.consent)
        set_consent(self.state, provider='gemini', model='test', granted=True, synthetic_data_only=True)
        self.assertEqual(self.state.consent['data_policy'], 'synthetic_only')


if __name__ == '__main__':
    unittest.main()
