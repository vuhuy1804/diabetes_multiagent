"""Reproducible synthetic candidate evaluation. Socket/provider calls prohibited."""
from contextlib import ExitStack
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'backend/tests')]
from scripts.phase52_candidate import CandidateRepository, load_candidate, BASE, CANDIDATE
from scripts.refine47_eval import runtime, TURNS
from services.knowledge_service import KnowledgeRetrievalService

# Expected IDs are fixtures, NEVER imported by production routing/ranking.
CASES = [
    ('B-age-20', 'Sàng lọc và yếu tố nguy cơ theo tuổi', {'needs': ['age_screening', 'age_risk'], 'patient': {'age': 20}}, {'f52-risk-age'}, 'Age association remains relevant below routine screening age; not a rule of ineligibility.'),
    ('B-age-35', 'Sàng lọc', {'needs': ['age_screening'], 'patient': {'age': 35}}, {'f52-screen-niddk-age'}, 'NIDDK routine-age packet; unknown pregnancy/status stays conditional.'),
    ('B-age-60', 'Sàng lọc', {'needs': ['age_screening'], 'patient': {'age': 60}}, {'f52-screen-niddk-age'}, 'Same routing across ages, no 60-year hardcode.'),
    ('B-age-80', 'Sàng lọc', {'needs': ['age_screening'], 'patient': {'age': 80}}, {'f52-screen-niddk-age'}, 'Do not use USPSTF upper-bound failure as no-testing advice.'),
    ('B-unknown', 'Sàng lọc', {}, {'f52-screen-niddk-age', 'f52-screen-uspstf', 'f52-screen-interval'}, 'Conditional education, not evidence of eligibility.'),
    ('C-family', 'Yếu tố nguy cơ tiểu đường: tiền sử gia đình', {'needs': ['family_history']}, {'f52-risk-family', 'f23'}, 'Targeted family-history packets, including the relevant legacy fact; general age/activity are not target evidence.'),
    ('C-weight', 'Yếu tố nguy cơ tiểu đường: BMI và ít vận động', {'needs': ['weight_activity']}, {'f52-risk-bmi', 'f52-risk-weight-activity', 'f26'}, 'Weight/activity association and population-specific BMI; legacy inactivity fact is also relevant.'),
    ('D-asymptomatic', 'Sàng lọc', {'needs': ['screening_eligibility'], 'patient': {'age': 50, 'bmi': 28, 'symptomatic': False, 'pregnant': False, 'known_diabetes': False}}, {'f52-screen-uspstf', 'f52-screen-niddk-age'}, 'Explicit matching scope; interval requires prior normal test.'),
    ('D-symptomatic', 'Sàng lọc và triệu chứng tiểu đường', {'needs': ['symptom_meaning'], 'patient': {'symptomatic': True}}, {'f08', 'f10', 'f52-symptom-evaluation'}, 'Symptoms and evaluation rather than routine asymptomatic screening.'),
    ('D-test-role', 'HbA1c là gì?', {}, {'f13', 'f14'}, 'Definition stays focused and old citation IDs remain.'),
    ('D-a1c-threshold', 'Ngưỡng HbA1c', {}, {'f52-lab-a1c', 'f52-confirmation', 'f52-lab-purpose'}, 'A1c threshold, purpose and confirmation; unrelated tests count against precision.'),
    ('D-random', 'Glucose ngẫu nhiên', {'patient': {'symptomatic': True, 'pregnant': False}}, {'f52-lab-rpg', 'f52-confirmation'}, 'Random plasma test has a symptom/crisis condition; no diagnosis inference.'),
    ('D-numeric-a1c', 'HbA1c 6.8% có ý nghĩa gì?', {}, {'f52-lab-a1c', 'f52-confirmation', 'f52-lab-purpose'}, 'Numeric question selects conditional education, without inferring a diagnosis.'),
    ('D-numeric-fpg', 'Glucose lúc đói 126 mg/dL có ý nghĩa gì?', {}, {'f52-lab-fpg', 'f52-confirmation'}, 'Preserve fasting/lab/confirmation requirements; no individual diagnostic conclusion.'),
    ('D-ogtt', 'Ngưỡng OGTT', {}, {'f52-lab-ogtt', 'f52-confirmation'}, 'OGTT packet must retain preparation, load, time, units and confirmation.'),
    ('E-comparison', 'So sánh sàng lọc ADA và USPSTF', {'needs': ['guideline_comparison']}, {'f52-screen-uspstf'}, 'USPSTF scope can be tested; formal ADA2027 comparison remains SOURCE_VERIFICATION_BLOCKED.'),
    ('E-interval', 'Khi nào xét nghiệm lại', {'needs': ['screening_interval'], 'patient': {'age': 50, 'bmi': 28, 'symptomatic': False, 'pregnant': False, 'known_diabetes': False, 'normal_prior_test': True}}, {'f52-screen-interval', 'f52-screen-uspstf', 'f52-screen-niddk-age'}, 'Qualified USPSTF interval and population preserved.'),
    ('F-definition', 'Tiểu đường type 2 là gì?', {}, {'f05'}, 'No patient history or screening facts in direct definition.'),
    ('G-no-evidence', 'Quỹ đạo Sao Hỏa', {}, set(), 'No sourced medical result expected.'),
]

TURN_EXPECTED = [
    ({'f11', 'f12'}, 'General testing choices and clinician interpretation.'),
    ({'f52-risk-age', 'f52-screen-niddk-age'}, 'Age-specific evidence; generic testing alone does not satisfy this need.'),
    ({'f08', 'f10', 'f52-symptom-evaluation'}, 'Symptom explanation, uncertainty and evaluation; selected budget is two.'),
    ({'f05'}, 'Direct definition, despite suspended personal objective.'),
    ({'f13', 'f14'}, 'Test role and limitations, not diagnostic cutoffs.'),
    ({'f08', 'f10', 'f52-symptom-evaluation'}, 'Resume symptoms and clinical next step.'),
    ({'f13', 'f14'}, 'HbA1c role without inventing prior glucose-test status.'),
]


def metrics(ids, expected):
    got = set(ids)
    return {'precision': len(got & expected) / len(got) if got else (1.0 if not expected else 0.0),
            'recall': len(got & expected) / len(expected) if expected else (1.0 if not got else 0.0),
            'hit': bool(got & expected) if expected else not got}


def conversation(enhanced):
    from agents.kg_rag_agent import KGRAGAgent
    from conversation.diagnostics import evaluation_capture
    chat = runtime()
    chat.llm.settings = replace(chat.llm.settings, enabled=False)
    chat.kg = KGRAGAgent(KnowledgeRetrievalService(CandidateRepository(enhanced)))
    chat.coordinator.agents['kg_rag'] = chat.kg
    rows = []
    try:
        for number, text in enumerate(TURNS, 1):
            events = []
            with evaluation_capture(events, synthetic=True, include_text=True):
                final = chat.payload(text)
            state = chat.store.snapshot(chat.created['conversation_id'], chat.created['conversation_token'])
            rows.append({'turn': number, 'user': text, 'final': final, 'events': events,
                         'objective': state.objective, 'patient': state.patient.features,
                         'observations': state.patient.observations})
        assert not chat.transport.calls and not chat.dl.calls
    finally:
        chat.doCleanups()
    return rows


def evaluate():
    merged, candidate = load_candidate()
    result = {'phase': '5.2', 'scope': 'OFFLINE_CANDIDATE_NOT_AURA',
              'generation_requests': 0, 'count_requests': 0, 'aura_writes': 0,
              'clinical_expert_validation': False,
              'hashes': {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in (BASE, CANDIDATE)},
              'counts': {k: len(merged[k]) for k in ('topics', 'facts', 'sources', 'relations')},
              'seven_turns': {}, 'scenarios': []}
    with ExitStack() as stack:
        stack.enter_context(patch('dotenv.load_dotenv', return_value=False))
        for method in ('connect', 'connect_ex'):
            stack.enter_context(patch('socket.socket.' + method, side_effect=AssertionError('Offline only')))
        for label, enhanced in [('baseline', False), ('candidate', True)]:
            result['seven_turns'][label] = conversation(enhanced)
            for row, (expected, reason) in zip(result['seven_turns'][label], TURN_EXPECTED):
                retrieval = next(e for e in row['events'] if e['stage'] == 'retrieval')
                row['expected_relevant'] = sorted(expected)
                row['expected_reason'] = reason
                row['retrieval_metrics'] = metrics(retrieval['retrieved_ids'], expected)
                row['selection_metrics'] = metrics(retrieval['selected_ids'], expected)
            svc = KnowledgeRetrievalService(CandidateRepository(enhanced))
            for name, question, context, expected, reason in CASES:
                answer = svc.query(question, context=context)
                ids = [ev['fact_id'] for ev in answer.get('_evidence', [])]
                result['scenarios'].append({'name': name, 'dataset': label, 'question': question,
                    'typed_context': context, 'expected': sorted(expected), 'reason': reason,
                    'retrieved': ids, 'metrics': metrics(ids, expected),
                    'applicability': {ev['fact_id']: ev.get('applicability', 'LEGACY_NOT_ANNOTATED') for ev in answer.get('_evidence', [])}})
    # These raw retrieval metrics are diagnostic, not a medical gold standard.
    result['metric_limitations'] = 'Manually authored expected sets; fixed top-4 retrieval, top-2 clinical selection. Alternate relevant legacy facts may lower measured precision. No claim of clinical recall.'
    return result


def main():
    result = evaluate()
    target = ROOT / 'outputs' / ('phase52_eval_' + uuid4().hex[:12] + '.json')
    with target.open('x', encoding='utf-8') as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
    report = target.with_suffix('.md')
    lines = ['# Phase5.2 — deterministic candidate KG evaluation', '',
             'Synthetic offline; không phải Aura/live Gemini. Full responses và citations giữ trong JSON cùng tên.', '']
    for label, rows in result['seven_turns'].items():
        lines += ['## ' + label, '']
        for row in rows:
            selection = next(e for e in row['events'] if e['stage'] == 'retrieval')
            lines += [f"### T{row['turn']}: {row['user']}", '', row['final']['answer'], '',
                      'Selected: ' + ', '.join(selection['selected_ids']), '']
    lines += ['## Retrieval diagnostics', '', '| Scenario | Dataset | Precision | Recall | Hit |', '|---|---|---:|---:|---|']
    for row in result['scenarios']:
        m = row['metrics']
        lines.append(f"| {row['name']} | {row['dataset']} | {m['precision']:.2f} | {m['recall']:.2f} | {m['hit']} |")
    lines += ['', result['metric_limitations']]
    with report.open('x', encoding='utf-8') as file:
        file.write('\n'.join(lines) + '\n')
    print(target.relative_to(ROOT)); print(report.relative_to(ROOT))
    for row in result['seven_turns']['candidate']:
        print(row['turn'], next(e for e in row['events'] if e['stage'] == 'retrieval')['selected_ids'])


if __name__ == '__main__':
    main()
