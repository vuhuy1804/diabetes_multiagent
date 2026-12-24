"""Synthetic regression only: no network, production history or provider."""
from dataclasses import replace
import json
import socket
import unittest
from unittest.mock import patch

from conversation.extraction import extract_patient
from conversation.patient_context import update_observations
from conversation.contracts import ConversationState
from conversation.guidance import symptoms_known
from conversation.history_repository import encode_state, decode_state
from scripts.refine47_eval import runtime, TURNS
from scripts.phase52_candidate import CandidateRepository
from agents.kg_rag_agent import KGRAGAgent
from services.knowledge_service import KnowledgeRetrievalService

LECTURER = ['Thầy Quế có nên đi khám tiểu đường không?',
    'Thầy Quế 60 tuổi, chưa có triệu chứng.', 'Thầy chưa từng xét nghiệm đường huyết.',
    'Vậy thầy có cần đi khám ngay không?', 'HbA1c là gì?',
    'Vậy xét nghiệm này có phù hợp với thầy không?']


def run_scenario(turns, enhanced=False, mock=False, output=None):
    chat = runtime()
    chat.llm.settings = replace(chat.llm.settings, enabled=mock)
    chat.transport.override = output
    chat.coordinator.agents['kg_rag'] = KGRAGAgent(KnowledgeRetrievalService(CandidateRepository(enhanced)))
    queries = []
    kg = chat.coordinator.agents['kg_rag']
    original_run = kg.run
    def query(request_id, question, context=None):
        queries.append({'question': question, 'context': context})
        assert 'Quế' not in question and 'Lan' not in question
        return original_run(request_id, question, context)
    kg.run = query
    rows = []
    try:
        from conversation.diagnostics import evaluation_capture
        for text in turns:
            events = []
            with evaluation_capture(events, synthetic=True, include_text=True):
                p = chat.payload(text)
            state = chat.store.snapshot(chat.created['conversation_id'], chat.created['conversation_token'])
            rows.append({'user': text, 'final': p, 'subject': state.subject_reference,
                         'objective': state.objective, 'suspended_objective': state.suspended_objective,
                         'observations': state.patient.observations, 'events': events, 'kg_queries': queries[:]})
        assert not chat.dl.calls
        assert 'Quế' not in json.dumps(chat.transport.calls, ensure_ascii=False)
        return rows, chat.transport.calls
    finally:
        chat.doCleanups()


class HotfixTests(unittest.TestCase):
    def setUp(self):
        for target in ('socket.socket.connect', 'socket.socket.connect_ex', 'socket.getaddrinfo'):
            p = patch(target, side_effect=AssertionError('Offline only')); p.start(); self.addCleanup(p.stop)
        p = patch('dotenv.load_dotenv', return_value=False); p.start(); self.addCleanup(p.stop)

    def test_negative_and_uncertain_examples(self):
        for text, value in [('Chưa có triệu chứng', 'REPORTED_ABSENT'),
            ('Không có triệu chứng', 'REPORTED_ABSENT'),
            ('Hiện tại chưa thấy biểu hiện gì', 'REPORTED_ABSENT'),
            ('Không biết có triệu chứng gì không', 'UNKNOWN'),
            ('Chưa rõ có triệu chứng hay không', 'UNKNOWN'),
            ('Thầy Quế 60 tuổi, chưa có triệu chứng', 'REPORTED_ABSENT'),
            ('Trước đây không có triệu chứng, gần đây hay khát nước', 'PRESENT')]:
            with self.subTest(text=text):
                self.assertEqual(extract_patient(text).observations['symptom.status']['value'], value)
        self.assertEqual(extract_patient('Xin chào').observations, {})
        self.assertEqual(extract_patient('Trước đây hay khát nước, hiện không có triệu chứng').observations['symptom.status']['value'], 'REPORTED_ABSENT')

    def test_specific_negation_and_mixed_reports(self):
        for text in ('Không khát nước', 'Không đi tiểu nhiều'):
            data = extract_patient(text)
            self.assertNotIn('symptom.status', data.observations)
            self.assertEqual([i['value'] for i in data.observations.values()], [False])
        data = extract_patient('Không khát nước nhưng thường xuyên đi tiểu nhiều')
        self.assertFalse(data.observations['symptom.thirst']['value'])
        self.assertTrue(data.observations['symptom.frequent_urination']['value'])

    def test_corrections_revision_and_history_roundtrip(self):
        state = ConversationState('synthetic', 0, 0)
        for index, (text, expected) in enumerate([
            ('Chưa có triệu chứng', 'REPORTED_ABSENT'), ('Hay khát nước', 'PRESENT'),
            ('Không có triệu chứng', 'REPORTED_ABSENT'), ('Chưa rõ có triệu chứng hay không', 'UNKNOWN')]):
            update_observations(state, extract_patient(text).observations, turn_id=str(index))
            self.assertEqual(state.patient.observations['symptom.status']['value'], expected)
            self.assertEqual(state.patient.revision, index + 1)
            self.assertEqual(state.patient.observations['symptom.status']['source'], 'user_reported')
            state = decode_state(encode_state(state), 0)
        self.assertFalse(symptoms_known(state))
        self.assertNotIn('symptom.thirst', state.patient.observations)

    def test_four_modes_lecturer_and_original_seven_turns(self):
        for enhanced in (False, True):
            for mock in (False, True):
                with self.subTest(candidate=enhanced, mock=mock):
                    rows, calls = run_scenario(LECTURER, enhanced, mock)
                    self.assertEqual(len({r['final']['subject_id'] for r in rows}), 1)
                    for row in rows[1:]:
                        self.assertEqual(row['final']['patient_summary']['age'], 60)
                        self.assertEqual(row['observations']['symptom.status']['value'], 'REPORTED_ABSENT')
                        self.assertNotIn('bao nhiêu tuổi?', row['final']['answer'])
                        self.assertNotIn('có triệu chứng gì', row['final']['answer'])
                        self.assertNotIn('composition_validation_failed', row['final']['warnings'])
                    self.assertNotEqual(rows[0]['final']['answer'], rows[1]['final']['answer'])
                    self.assertTrue(rows[2]['observations'].get('test.glucose'))
                    self.assertEqual(rows[4]['final']['intent'], 'KNOWLEDGE_QUERY')
                    self.assertEqual(rows[5]['objective'], 'screening_guidance')
                    if mock: self.assertTrue(calls)
                    original, _ = run_scenario(TURNS, enhanced, mock)
                    self.assertEqual(original[-1]['final']['patient_summary']['age'], 60)
                    self.assertEqual(original[-1]['observations']['test.hba1c']['value'], 'not_done')

    def test_subject_switch_isolation_and_pronoun(self):
        rows, _ = run_scenario([LECTURER[1], 'Cô Lan 40 tuổi, hay khát nước.',
                               'Cô không khát nước.', LECTURER[1], LECTURER[2]])
        self.assertEqual(rows[0]['final']['subject_id'], rows[3]['final']['subject_id'])
        self.assertNotEqual(rows[0]['final']['subject_id'], rows[1]['final']['subject_id'])
        self.assertEqual(rows[3]['observations']['symptom.status']['value'], 'REPORTED_ABSENT')
        self.assertEqual(rows[4]['final']['subject_id'], rows[3]['final']['subject_id'])
        rows, _ = run_scenario([LECTURER[1], 'Cô Lan 40 tuổi, hay khát nước.', LECTURER[2]])
        self.assertEqual(rows[2]['final']['subject_id'], rows[0]['final']['subject_id'])
        self.assertEqual(rows[2]['final']['patient_summary']['age'], 60)

    def test_real_data_hold_and_provider_privacy(self):
        chat = runtime(); self.addCleanup(chat.doCleanups)
        chat.payload(LECTURER[0]); chat.payload(LECTURER[1])
        sent = json.dumps(chat.transport.calls, ensure_ascii=False)
        self.assertNotIn('Quế', sent); self.assertNotIn('subject_aliases', sent)
        self.assertNotIn('subject_roles', sent)
        self.assertNotIn('Quế', json.dumps(chat.kg.calls, ensure_ascii=False))
        self.assertIn('Subject_1', sent)
        n = len(chat.transport.calls)
        chat.payload('Đây là bệnh nhân thật'); chat.payload('Thầy Quế 60 tuổi')
        self.assertEqual(len(chat.transport.calls), n)

    def test_absence_does_not_change_guideline_eligibility_or_classic_symptom_flags(self):
        from services.knowledge_applicability import chat_knowledge_context
        state = ConversationState('synthetic', 0, 0)
        update_observations(state, extract_patient('Chưa có triệu chứng').observations, turn_id='1')
        context = chat_knowledge_context(state, ['age_screening'])['patient']
        self.assertNotIn('symptomatic', context)
        self.assertNotIn('classic_symptoms_or_crisis', context)
        update_observations(state, extract_patient('Hay khát nước').observations, turn_id='2')
        context = chat_knowledge_context(state, ['symptom_meaning'])['patient']
        self.assertIs(context['symptomatic'], True)
        self.assertNotIn('classic_symptoms_or_crisis', context)

    def test_legacy_state_and_multiple_references_fail_closed(self):
        from conversation.extraction import subject_reference
        state = ConversationState('synthetic', 0, 0, subject_reference='subject_1')
        raw = json.loads(encode_state(state)); raw.pop('subject_roles')
        restored = decode_state(json.dumps(raw), 0)
        self.assertEqual(subject_reference(restored, 'Thầy chưa từng xét nghiệm đường huyết.'), ('subject_1', False))
        self.assertEqual(subject_reference(restored, 'Subject_1 60 tuổi, Subject_2 40 tuổi'), (None, True))

    def test_context_eviction_preserves_typed_absence_and_age(self):
        chat = runtime(); self.addCleanup(chat.doCleanups)
        chat.payload(LECTURER[0]); chat.payload(LECTURER[1])
        for _ in range(15): chat.payload('HbA1c là gì?')
        p = chat.payload(LECTURER[5])
        self.assertEqual(p['patient_summary']['age'], 60)
        self.assertNotIn('có triệu chứng gì', p['answer'])
        self.assertFalse(chat.dl.calls)

    def test_mock_filtered_claim_is_rejected_without_weakening_grounding(self):
        rows, _ = run_scenario(LECTURER[:2], mock=True, output={'segments': [
            {'kind': 'kg', 'text': 'Bạn chắc chắn mắc bệnh tiểu đường.', 'support_ids': ['f11']},
            {'kind': 'general', 'text': 'Người được hỏi có triệu chứng gì?', 'support_ids': []}]})
        self.assertNotIn('chắc chắn mắc', rows[1]['final']['answer'])
        self.assertNotIn('có triệu chứng gì?', rows[1]['final']['answer'])
        self.assertTrue(any(e['stage'] == 'segment_validation' and e['outcome'] == 'rejected'
                            for row in rows for e in row['events']))

    def test_incremental_fingerprint_preserves_changed_citations_and_qualifiers(self):
        from copy import deepcopy
        from conversation.composition import knowledge_key
        ev = {'fact_id': 'f1', 'excerpt': 'Thông tin nguồn có điều kiện.', 'source': {'url': 'https://example.org/a'}}
        segment = {'kind': 'kg', 'text': ev['excerpt'], 'support_ids': ['f1']}
        old = knowledge_key(segment, [ev])
        changed = deepcopy(ev); changed['source']['url'] = 'https://example.org/b'
        self.assertNotEqual(old, knowledge_key(segment, [changed]))
        other = {**segment, 'support_ids': ['f2']}
        self.assertNotEqual(old, knowledge_key(other, [{**ev, 'fact_id': 'f2'}]))
        self.assertNotEqual(old, knowledge_key({**segment, 'text': ev['excerpt'] + ' Giới hạn mới.'}, [ev]))

    def test_temporary_sqlite_restore_alias_and_subject_context(self):
        from test_phase47_history import HistoryTests
        h = HistoryTests(); h.setUp(); self.addCleanup(h.doCleanups)
        first = h.send(LECTURER[0]).get_json()['payload']
        second = h.send(LECTURER[1]).get_json()['payload']
        self.assertEqual(first['subject_id'], second['subject_id'])
        h.factory()
        restored = h.client.post('/api/chat/conversations/' + h.handle['conversation_id'] + '/resume',
                                 json={}, headers=h.headers).get_json()['payload']
        self.assertEqual(restored['patient_summary']['age'], 60)
        self.assertEqual(restored['subject_id'], first['subject_id'])
        self.assertEqual(restored['messages'][0]['text'], LECTURER[0])
        self.assertEqual(restored['messages'][2]['text'], LECTURER[1])
        self.assertIn('Quế'.encode(), h.path.read_bytes())
        h.handle = restored
        third = h.send(LECTURER[2]).get_json()['payload']
        self.assertEqual(third['subject_id'], first['subject_id'])
        self.assertNotIn('có triệu chứng gì', third['answer'])


if __name__ == '__main__':
    unittest.main()
