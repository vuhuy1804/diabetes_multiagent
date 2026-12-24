"""Phase5.1: ordering/dedup/provenance and grounding, synthetic only."""
from copy import deepcopy
import json
import socket
import unittest
from unittest.mock import patch

from conversation.composition import plan_response, compose_response
from conversation.contracts import ConversationState
from conversation.grounding import validate_segments, sources_for
from scripts.phase51_eval import evaluate
from scripts.refine47_eval import runtime, TURNS


def segment(text, kind='general', ids=()):
    return {'kind': kind, 'text': text, 'support_ids': list(ids)}


class CompositionTests(unittest.TestCase):
    def setUp(self):
        for method in ('connect', 'connect_ex'):
            handle = patch.object(socket.socket, method, side_effect=AssertionError('Offline only'))
            handle.start(); self.addCleanup(handle.stop)
        self.state = ConversationState('synthetic', 0, 0, subject_perspective='SELF')
        self.state.objective = 'screening_guidance'
        self.state.missing_information = ['age']
        self.action = segment('Bạn nên đi khám để được đánh giá trực tiếp.', 'limitation')
        self.question = segment('Bạn bao nhiêu tuổi?')
        self.limit = segment('Chat không thể xác định có mắc tiểu đường hay không.', 'limitation')

    def compose(self, values, llm=(), server=None, evidence=(), state=None, intent='PERSONAL_ASSESSMENT', message=TURNS[0]):
        state = state or self.state
        return compose_response(values, list(llm), values if server is None else server, state=state,
            plan=plan_response(state, message, intent), evidence=list(evidence))

    def test_A_all_six_modes_preserve_every_turn_context_and_origin(self):
        for mode in ('disabled', 'valid', 'partially_filtered', 'provider_unavailable', 'grounding_failure', 'kg_unavailable'):
            rows = evaluate(mode)
            for row in rows:
                p = row['final']
                with self.subTest(mode=mode, turn=row['turn']):
                    self.assertEqual(row['subject_perspective'], 'SELF')
                    self.assertEqual(len(p['segments']), len(p['segment_origins']))
                    self.assertEqual(p['content_origin']['validated_llm_segments'], p['segment_origins'].count('validated_llm'))
                    self.assertLessEqual(row['mock_calls'], 1)
                    self.assertTrue(p['answer'])
                    if row['turn'] >= 2: self.assertEqual(p['patient_summary']['age'], 60)
                    if row['turn'] in (4, 5): self.assertIsNone(row['objective'])
                    else: self.assertEqual(row['objective'], 'screening_guidance')
                    if mode in ('disabled', 'provider_unavailable', 'grounding_failure', 'kg_unavailable'):
                        self.assertEqual(p['generation_method'], 'deterministic_fallback')
                        self.assertEqual(p['content_origin']['validated_llm_segments'], 0)
                    if mode == 'kg_unavailable': self.assertEqual(p['sources'], [])

    def test_B_action_before_followup_and_order_is_stable(self):
        values = [self.question, self.limit, self.action]
        result = self.compose(values)
        self.assertEqual(result.segments[0], self.action)
        self.assertEqual(result.segments[-1], self.question)
        self.assertEqual(self.compose(result.segments).segments, result.segments)
        self.assertEqual(values[0], self.question)  # no caller mutation

    def test_B_knowledge_has_no_forced_question(self):
        chat = runtime(); ev = chat.kg.service.query('HbA1c là gì?')['_evidence'][:1]
        fact = segment(ev[0]['excerpt'], 'kg', [ev[0]['fact_id']])
        result = self.compose([self.question, fact], evidence=ev, intent='KNOWLEDGE_QUERY')
        self.assertEqual(result.segments, [fact])

    def test_B_unknown_clarification_still_has_question(self):
        state = deepcopy(self.state); state.objective = None
        p = self.compose([self.question], state=state, intent='CLARIFICATION')
        self.assertEqual(p.segments, [self.question])

    def test_B_removed_knowledge_question_has_no_phantom_unverified_notice(self):
        chat = runtime()
        ev = chat.kg.service.query('HbA1c là gì?')['_evidence'][0]
        chat.transport.override = {'segments': [segment(ev['excerpt'], 'kg', [ev['fact_id']]), self.question]}
        p = chat.payload('HbA1c là gì?')
        self.assertNotIn(self.question['text'], p['answer'])
        self.assertNotIn('thông tin chung', p['answer'])
        self.assertEqual(p['grounding_status'], 'grounded_kg')
        self.assertEqual(p['segment_origins'], ['validated_llm'])

    def test_B_urgent_safety_is_not_reordered_or_generated(self):
        chat = runtime(); p = chat.payload('Tôi khó thở và lơ mơ.')
        self.assertEqual(p['generation_method'], 'safety_template')
        self.assertIn('khẩn cấp', p['answer'])
        self.assertEqual(chat.transport.calls, [])
        self.assertEqual(chat.kg.calls, [])

    def test_C_audited_action_equivalence_retains_one_and_real_origin(self):
        model = segment('Bạn nên sắp xếp đi khám để được đánh giá trực tiếp.')
        result = self.compose([model, self.action, self.limit], llm=[model], server=[self.action, self.limit])
        self.assertEqual(sum('đi khám' in s['text'] for s in result.segments), 1)
        self.assertEqual(result.origins[0], 'validated_llm')
        self.assertEqual(result.removed_count, 1)

    def test_C_conditions_are_not_deduplicated_as_unconditional_action(self):
        conditional = segment('Nếu còn lo ngại, bạn nên đi khám để được đánh giá trực tiếp.')
        result = self.compose([conditional, self.action], llm=[conditional], server=[self.action])
        self.assertEqual(len(result.segments), 2)
        self.assertIn(conditional, result.segments)

    def test_C_exact_questions_and_disclaimers_deduplicated(self):
        result = self.compose([self.action, self.limit, self.question, self.limit, self.question])
        self.assertEqual(len(result.segments), 3)
        self.assertEqual(result.segments[-1], self.question)

    def test_C_patient_summary_exact_duplicate_removed(self):
        chat = runtime(); chat.payload(TURNS[1])
        state = chat.store.snapshot(chat.created['conversation_id'], chat.created['conversation_token'])
        report = segment('Bạn cho biết 60 tuổi.')
        result = self.compose([report, report], llm=[report], server=[report], state=state, message=TURNS[1])
        self.assertEqual(result.segments, [report])

    def test_C_different_citations_are_preserved_and_mapped(self):
        chat = runtime(); ev = chat.kg.service.query('HbA1c là gì?')['_evidence'][:1]
        ev.append({**deepcopy(ev[0]), 'fact_id': 'same_fact_other_source'})
        for item in ev: item['origin_request_id'] = 'synthetic'
        facts = [segment(e['excerpt'], 'kg', [e['fact_id']]) for e in ev]
        result = self.compose(facts, evidence=ev, intent='KNOWLEDGE_QUERY')
        self.assertEqual(len(result.segments), 2)
        self.assertEqual(len(sources_for(ev, result.segments)), 2)

    def test_D_numeric_negation_scope_causal_and_support_changes_rejected(self):
        chat = runtime(); facts = chat.kg.service.query('HbA1c là gì?')['_evidence']
        original = facts[0]['excerpt']
        for text, ids in [(original.replace('ba tháng', 'sáu tháng'), ['f13']),
                (original.replace('phản ánh', 'không phản ánh'), ['f13']),
                ('Ở mọi người, ' + original, ['f13']),
                (original + ' Vì vậy bạn mắc bệnh.', ['f13']), (original, ['unknown'])]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                validate_segments({'segments': [segment(text, 'kg', ids)]}, facts)

    def test_D_bounded_paraphrase_and_multiple_claims_kept_unchanged(self):
        chat = runtime(); ev = chat.kg.service.query('HbA1c là gì?')['_evidence']
        text = '\n\n'.join(e['excerpt'] for e in ev).replace('phản ánh', 'cho biết').replace('ba tháng', '3 tháng')
        model = segment(text, 'kg', [e['fact_id'] for e in ev])
        result = self.compose([model], llm=[model], server=[], evidence=ev, intent='KNOWLEDGE_QUERY')
        self.assertEqual(result.segments[0], model)
        self.assertIn('3 tháng', result.answer)

    def test_D_unsupported_causal_premise_cannot_hide_in_general_question(self):
        with self.assertRaisesRegex(ValueError, 'unsupported_medical_claim'):
            validate_segments({'segments': [segment('Các triệu chứng có thể liên quan nhiều bệnh, bạn cần khám chuyên khoa không?')]}, [], state=self.state)

    def test_D_final_validation_rejects_untrusted_server_content(self):
        with self.assertRaises(ValueError):
            self.compose([segment('Một nội dung chưa được xác thực.')], server=[])

    def test_D_final_patient_consistency_includes_server_reports(self):
        chat = runtime(); chat.payload(TURNS[1])
        state = chat.store.snapshot(chat.created['conversation_id'], chat.created['conversation_token'])
        wrong = segment('Bạn cho biết 61 tuổi.')
        with self.assertRaisesRegex(ValueError, 'unverified_numeric_claim'):
            self.compose([wrong], state=state)

    def test_E_order_and_non_repetition_not_llm_segment_count(self):
        rows = evaluate('valid')
        for row in rows:
            p = row['final']
            if row['turn'] not in (4, 5):
                self.assertLessEqual(sum('nên' in s['text'] and 'đi khám' in s['text'] for s in p['segments']), 1)
                questions = [i for i, s in enumerate(p['segments']) if s['text'].endswith('?')]
                if questions: self.assertEqual(questions[-1], len(p['segments']) - 1)
        self.assertFalse(rows[0]['final']['segments'][0]['text'].endswith('?'))

    def test_F_filter_recovery_keeps_step_and_clinical_evidence(self):
        rows = evaluate('partially_filtered')
        for row in rows:
            p = row['final']
            self.assertTrue(p['sources'])
            self.assertNotIn('Chỉ các triệu chứng này đủ', p['answer'])
            self.assertIn('generation_filtered', p['warnings'])
            if row['turn'] not in (4, 5): self.assertIn('khám', p['answer'])

    def test_F_test_update_does_not_repeat_entire_patient_context(self):
        row = evaluate('disabled')[-1]
        self.assertEqual(row['patient']['age'], 60)
        self.assertIn('chưa từng xét nghiệm HbA1c', row['final']['answer'])
        self.assertNotIn('60 tuổi', row['final']['answer'])
        self.assertNotIn('chưa từng xét nghiệm đường huyết', row['final']['answer'])

    def test_G_post_composition_metadata_matches_citations_and_segments(self):
        for row in evaluate('valid'):
            p = row['final']
            used = {ref for s in p['segments'] for ref in s['support_ids']}
            self.assertEqual({s['fact_id'] for s in p['sources']}, used)
            self.assertEqual(p['retrieval_summary']['used_count'], len(p['sources']))
            self.assertEqual(sum(p['content_origin'].values()), len(p['segments']))
            self.assertNotIn('composition_validation_failed', p['warnings'])


if __name__ == '__main__': unittest.main()
