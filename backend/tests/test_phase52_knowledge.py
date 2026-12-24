"""Source/applicability/grounding adversarial checks, synthetic and offline only."""
from copy import deepcopy
from dataclasses import replace
import json
import socket
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.kg_rag_agent import KGRAGAgent
from conversation.contracts import ConversationState
from conversation.grounding import validated_evidence, validate_segments, sources_for
from scripts.phase52_candidate import CandidateRepository, load_candidate, BASE
from scripts.phase52_eval import conversation
from scripts.refine47_eval import runtime
from services.knowledge_applicability import applicability, chat_knowledge_context
from services.knowledge_service import KnowledgeRetrievalService, _safe_evidence
from services.neo4j_service import KnowledgeDatabaseError


class Phase52KnowledgeTests(unittest.TestCase):
    def setUp(self):
        for target in ('socket.socket.connect', 'socket.socket.connect_ex'):
            guard = patch(target, side_effect=AssertionError('Offline only'))
            guard.start(); self.addCleanup(guard.stop)
        guard = patch('dotenv.load_dotenv', return_value=False)
        guard.start(); self.addCleanup(guard.stop)
        self.repo = CandidateRepository()
        self.svc = KnowledgeRetrievalService(self.repo)

    def chat(self):
        chat = runtime()
        chat.llm.settings = replace(chat.llm.settings, enabled=False)
        chat.coordinator.agents['kg_rag'] = KGRAGAgent(self.svc)
        self.addCleanup(chat.doCleanups)
        return chat

    def test_additive_ids_and_old_citation_content_preserved(self):
        merged, candidate = load_candidate()
        base = json.loads(BASE.read_text(encoding='utf-8'))
        for key in ('sources', 'facts'):
            by_id = {r['id']: r for r in merged[key]}
            for row in base[key]:
                self.assertEqual(row, by_id[row['id']])
        self.assertFalse(candidate['clinical_expert_validation'])
        self.assertFalse(any('2027' in f['text'] for f in candidate['facts']))

    def test_overwrite_or_unverified_or_orphan_candidate_rejected(self):
        _, original = load_candidate()
        for modification in ('duplicate', 'unverified', 'orphan', 'numeric', 'unit', 'extra_numeric'):
            d = deepcopy(original)
            if modification == 'duplicate': d['facts'][0]['id'] = 'f05'
            if modification == 'unverified': d['facts'][0]['knowledge']['verification_status'] = 'UNVERIFIED'
            if modification == 'orphan': d['facts'][0]['source_id'] = 'missing'
            if modification == 'numeric': d['facts'][0]['knowledge']['numeric_claims'][0]['value'] = 987
            if modification == 'unit': d['facts'][0]['knowledge']['numeric_claims'][0]['unit'] = 'mg/dL'
            if modification == 'extra_numeric': d['facts'][0]['text'] += ' 987 mg/dL.'
            with self.subTest(modification=modification), self.assertRaises(ValueError): load_candidate(d)

    def test_applicability_unknown_is_not_eligible_and_explicit_exclusions(self):
        conditions = {'age_min': 35, 'age_max': 70, 'bmi_min': 25, 'symptomatic': False, 'pregnant': False}
        self.assertEqual(applicability(conditions, {'age': 60}), 'UNKNOWN')
        for context in ({'age': 20}, {'age': 80}, {'symptomatic': True}, {'pregnant': True}, {'bmi': 20}):
            self.assertEqual(applicability(conditions, context), 'EXCLUDED')
        self.assertEqual(applicability(conditions, {'age': 50, 'bmi': 28, 'symptomatic': False, 'pregnant': False}), 'MATCH')

    def test_context_whitelist_does_not_infer_asymptomatic_or_ethnicity(self):
        state = ConversationState('synthetic', 0, 0)
        state.patient.features = {'age': 40, 'bmi': 22, 'HbA1c_level': 6}
        state.patient.observations = {'symptom.thirst': {'value': False}}
        context = chat_knowledge_context(state, ['age_screening'])
        self.assertEqual(set(context['patient']), {'age', 'bmi'})
        state.patient.observations['symptom.thirst']['value'] = True
        self.assertIs(chat_knowledge_context(state, [])['patient']['symptomatic'], True)

    def test_age_guidance_across_ages_never_infers_eligibility(self):
        for age in (20, 35, 60, 80):
            answer = self.svc.query('Xét nghiệm đánh giá tiểu đường', context={'needs': ['age_screening'], 'patient': {'age': age}})
            ids = {e['fact_id'] for e in answer['_evidence']}
            self.assertIn('f52-risk-age', ids)
            self.assertEqual('f52-screen-niddk-age' in ids, age >= 35)
            self.assertTrue(all(e.get('applicability') != 'MATCH' for e in answer['_evidence'] if e['topic_id'] == 'screening'))

    def test_symptomatic_context_excludes_asymptomatic_guidelines(self):
        answer = self.svc.query('Sàng lọc', context={'patient': {'symptomatic': True}})
        self.assertEqual(answer['response_kind'], 'no_evidence')

    def test_metadata_missing_source_malformed_unverified_fail_closed(self):
        raw = next(r for r in self.repo.evidence_for_topics(['screening'], 24) if 'knowledge_json' in r)
        for field, value in [('source_url', ''), ('knowledge_json', '{'), ('source_version', None), ('source_locator', '')]:
            row = {**raw, field: value}
            with self.subTest(field=field): self.assertIsNone(_safe_evidence(row))
        for meta in ({'verification_status': 'UNVERIFIED'}, {'conditions': {'age_min': 'thirty'}},
                     {'conditions': {'ethnicity': 'Vietnamese'}}, {'conditions': {'age_min': 70, 'age_max': 35}}, {'purpose': {}}):
            current = json.loads(raw['knowledge_json']); current.update(meta)
            self.assertIsNone(_safe_evidence({**raw, 'knowledge_json': json.dumps(current)}))

    def test_each_candidate_fact_grounding_and_citation_roundtrip(self):
        for fact in self.repo.candidate['facts']:
            raw = next(r for r in self.repo.evidence_for_topics([fact['topic_id']], 48) if r['fact_id'] == fact['id'])
            ev = validated_evidence([_safe_evidence(raw)], 'synthetic')
            segment = {'kind': 'kg', 'text': fact['text'], 'support_ids': [fact['id']]}
            with self.subTest(fact=fact['id']):
                validate_segments({'segments': [segment]}, ev)
                sources = sources_for(ev, [segment])
                self.assertTrue(sources)
                self.assertIn('version', ev[0]['source'])
                self.assertEqual(ev[0]['source']['locator'], fact['source_locator'])
                for claim in fact['knowledge']['numeric_claims']:
                    wrong = {**segment, 'text': segment['text'].replace(str(claim['value']), '987', 1)}
                    with self.assertRaises(ValueError): validate_segments({'segments': [wrong]}, ev)

    def test_scope_and_negation_cannot_be_dropped(self):
        raw = next(r for r in self.repo.evidence_for_topics(['screening'], 24) if r['fact_id'] == 'f52-screen-uspstf')
        ev = [_safe_evidence(raw)]
        for text in ('Mọi người đều cần xét nghiệm hàng năm.', ev[0]['excerpt'].replace('không mang thai, ', '')):
            with self.assertRaises(ValueError):
                validate_segments({'segments': [{'kind': 'kg', 'text': text, 'support_ids': [ev[0]['fact_id']]}]}, ev)

    def test_test_specific_cutoffs_do_not_mix(self):
        for question, expected in [('Ngưỡng HbA1c', 'f52-lab-a1c'), ('Glucose ngẫu nhiên', 'f52-lab-rpg')]:
            answer = self.svc.query(question, context={'patient': {'symptomatic': True, 'pregnant': False}})
            ids = {e['fact_id'] for e in answer['_evidence']}
            self.assertIn(expected, ids)
            self.assertNotIn('f52-lab-fpg', ids)
            self.assertNotIn('f52-lab-ogtt', ids)

    def test_seven_turns_use_real_candidate_context_and_preserve_switch(self):
        rows = conversation(True)
        selected = lambda i: next(e['selected_ids'] for e in rows[i]['events'] if e['stage'] == 'retrieval')
        self.assertIn('f52-screen-niddk-age', selected(1))
        self.assertIn('f52-symptom-evaluation', selected(2))
        self.assertEqual(selected(3), ['f05'])
        for i in (4, 6): self.assertEqual(set(selected(i)), {'f13', 'f14'})
        self.assertEqual(rows[6]['observations']['test.hba1c']['value'], 'not_done')
        self.assertNotIn('test.glucose', rows[6]['observations'])
        self.assertTrue(all(r['final']['generation_method'] == 'deterministic_fallback' for r in rows))

    def test_age_without_objective_does_not_trigger_assessment(self):
        chat = self.chat(); result = chat.payload('Tôi năm nay 60 tuổi.')
        self.assertEqual(result['retrieval_summary']['retrieved_count'], 0)
        self.assertEqual(chat.dl.calls, [])

    def test_urgent_template_has_priority_over_kg(self):
        chat = self.chat(); result = chat.payload('Tôi khó thở và lơ mơ.')
        self.assertEqual(result['generation_method'], 'safety_template')
        self.assertEqual(result['sources'], [])
        self.assertEqual(chat.dl.calls, [])

    def test_unavailable_kg_has_no_fabricated_citations(self):
        chat = self.chat()
        with patch.object(self.repo, 'list_topics', side_effect=KnowledgeDatabaseError('synthetic')):
            result = chat.payload('HbA1c là gì?')
        self.assertEqual(result['knowledge_status'], 'error')
        self.assertEqual(result['sources'], [])
        self.assertEqual(result['availability_status'], 'degraded')

    def test_drug_dose_guard_keeps_word_boundaries(self):
        from conversation.safety import unsafe_answer
        self.assertTrue(unsafe_answer('Uống metformin 500 mg mỗi ngày.'))
        self.assertTrue(unsafe_answer('Dùng thuốc 500 mg.'))
        self.assertFalse(unsafe_answer('Glucose huyết tương lúc đói từ 126 mg/dL là mốc tham khảo.'))

    def test_candidate_citation_survives_sqlite_restart_without_retrieval(self):
        from test_phase47_history import HistoryTests
        history = HistoryTests(); history.setUp(); self.addCleanup(history.doCleanups)
        history.base.llm.settings = replace(history.base.llm.settings, enabled=False)
        history.base.coordinator.agents['kg_rag'] = KGRAGAgent(self.svc)
        history.send('Tôi có nên đi khám tiểu đường không?')
        response = history.send('Tôi năm nay 60 tuổi.').get_json()['payload']
        self.assertIn('f52-screen-niddk-age', json.dumps(response['sources']))
        before = history.details().get_json()['payload']['messages']
        history.factory()
        with patch.object(self.repo, 'list_topics', side_effect=AssertionError('Restore must use citation snapshot')):
            after = history.details().get_json()['payload']['messages']
        self.assertEqual(before, after)
        self.assertIn('July 2022', json.dumps(after))

    def test_deployment_rehearsal_idempotency_and_drift_rejection(self):
        from scripts.phase52_plan import manifest, simulate, rollback
        self.assertTrue(manifest()['in_memory_rehearsal']['rollback_exact'])
        base = json.loads(BASE.read_text(encoding='utf-8'))
        _, candidate = load_candidate()
        post, ledger = simulate(base, candidate)
        with self.assertRaises(ValueError): simulate(post, candidate)
        drifted = deepcopy(post); drifted['facts'][-1]['text'] += ' drift'
        with self.assertRaises(ValueError): rollback(drifted, ledger)
        with self.assertRaises(ValueError): simulate(drifted, candidate, ledger)

    def test_age_update_after_symptoms_keeps_symptomatic_evaluation_priority(self):
        chat = self.chat()
        chat.payload('Tôi có nên đi khám tiểu đường không?')
        chat.payload('Tôi thường xuyên khát nước và đi tiểu nhiều.')
        result = chat.payload('Tôi năm nay 60 tuổi.')
        sources = json.dumps(result['sources'])
        self.assertIn('f52-symptom-evaluation', sources)
        self.assertNotIn('f52-screen-uspstf', sources)
        self.assertEqual(chat.dl.calls, [])
