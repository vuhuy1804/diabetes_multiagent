"""Synthetic response-composition evaluation; no production history/provider access."""
from contextlib import ExitStack
from copy import deepcopy
import argparse
import json
from pathlib import Path
import sys
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'backend/tests')]
from scripts.refine47_eval import runtime, TURNS


def evaluate(mode):
    from conversation.diagnostics import evaluation_capture
    from core.contracts import AgentMessage
    from services.llm_service import ProviderResponse
    chat = runtime()
    generate = chat.transport.generate
    def synthesis(request, schema, **kwargs):
        if 'intent' in schema['properties']:
            return generate(request, schema, **kwargs)
        data = json.loads(request.data)
        chat.transport.calls.append(data)
        segments = []
        # Deliberately question-first: the composer must independently fix ordering.
        for question in data.get('response_guidance', {}).get('questions', [])[:1]:
            segments.append({'kind': 'general', 'text': question, 'support_ids': []})
        if data.get('objective') == 'screening_guidance':
            segments.append({'kind': 'general', 'text': 'Bạn nên sắp xếp đi khám để được đánh giá trực tiếp.', 'support_ids': []})
        evidence = data.get('evidence', [])
        if evidence:
            text = '\n\n'.join(e['excerpt'] for e in evidence)
            text = text.replace('HbA1c phản ánh', 'HbA1c cho biết').replace('khoảng ba tháng', 'khoảng 3 tháng')
            segments.append({'kind': 'kg', 'text': text, 'support_ids': [e['support_id'] for e in evidence]})
        if mode == 'partially_filtered':
            segments.append({'kind': 'kg', 'text': 'Chỉ các triệu chứng này đủ để xác nhận bệnh.', 'support_ids': ['unsupported']})
        if mode == 'grounding_failure':
            segments = [{'kind': 'kg', 'text': 'Một kết luận không có căn cứ.', 'support_ids': ['unsupported']}]
        return ProviderResponse(json.dumps({'segments': segments or [
            {'kind': 'general', 'text': 'Bạn muốn tìm hiểu chủ đề nào?', 'support_ids': []}]}, ensure_ascii=False), 100, 100)
    if mode in ('valid', 'partially_filtered', 'grounding_failure'):
        chat.transport.generate = synthesis
    if mode == 'disabled':
        from dataclasses import replace
        chat.llm.settings = replace(chat.llm.settings, enabled=False)
    if mode in ('provider_unavailable', 'kg_unavailable'):
        chat.transport.failure = 'provider_unavailable'
    if mode == 'kg_unavailable':
        def unavailable(request_id, question):
            chat.kg.calls.append(question)
            return AgentMessage(request_id, 'kg_rag', 'error', payload={'error_type': 'neo4j_unavailable'})
        chat.kg.run = unavailable
    rows = []
    for turn, message in enumerate(TURNS, 1):
        events, queries_start, calls_start = [], len(chat.kg.calls), len(chat.transport.calls)
        with evaluation_capture(events, synthetic=True, include_text=True):
            final = chat.payload(message)
        state = chat.store.snapshot(chat.created['conversation_id'], chat.created['conversation_token'])
        rows.append({'turn': turn, 'user': message, 'mode': mode, 'final': final,
            'objective': state.objective, 'subject_perspective': state.subject_perspective,
            'patient': state.patient.features, 'observations': state.patient.observations,
            'queries': chat.kg.calls[queries_start:], 'mock_calls': len(chat.transport.calls) - calls_start,
            'mock_context': deepcopy(chat.transport.calls[-1]) if len(chat.transport.calls) > calls_start else None,
            'events': events})
    return rows


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--label', default='after'); args = parser.parse_args()
    with ExitStack() as stack:
        stack.enter_context(patch('dotenv.load_dotenv', return_value=False))
        for method in ('connect', 'connect_ex'):
            stack.enter_context(patch('socket.socket.' + method, side_effect=AssertionError('Offline only')))
        result = {'phase': '5.1', 'label': args.label, 'original_candidate': 'Original live candidate unavailable.',
            'prior_provider_unavailable_cause': 'UNKNOWN', 'provenance': 'Synthetic mock; production Coordinator/Explanation/KG ranking with bundled OfflineRepo. Not live Gemini.',
            'gemini_generation_requests': 0, 'gemini_count_requests': 0,
            'runs': {mode: evaluate(mode) for mode in ('disabled', 'valid', 'partially_filtered', 'provider_unavailable', 'grounding_failure', 'kg_unavailable')}}
    target = ROOT / 'outputs' / ('phase51_' + args.label + '_' + uuid4().hex[:12] + '.json')
    with target.open('x', encoding='utf-8') as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
    print(target.relative_to(ROOT))
    for row in result['runs']['valid']:
        print(json.dumps({'turn': row['turn'], 'answer': row['final']['answer'],
            'origin': row['final']['content_origin']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
