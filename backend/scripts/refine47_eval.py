"""Opt-in synthetic evaluation: real Coordinator/KG ranking, no provider/network/DB."""
from contextlib import ExitStack
from copy import deepcopy
import json
from pathlib import Path
import sys
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'backend/tests')]

TURNS = ['Tôi có nên đi khám tiểu đường không?', 'Tôi năm nay 60 tuổi.',
    'Gần đây tôi thường xuyên khát nước và đi tiểu nhiều.', 'Tiểu đường type 2 là gì?',
    'HbA1c là gì?', 'Vậy với trường hợp của tôi thì có nên đi khám không?',
    'Tôi chưa từng xét nghiệm HbA1c.']


def runtime():
    import test_chat_backend as fixtures
    from agents.kg_rag_agent import KGRAGAgent
    from scripts.faq_knowledge_p0 import OfflineRepo
    from services.knowledge_service import KnowledgeRetrievalService
    chat = fixtures.ChatBackendTests()
    chat.setUp()
    class KG(KGRAGAgent):
        def __init__(self):
            super().__init__(KnowledgeRetrievalService(OfflineRepo()))
            self.calls = []
        def run(self, request_id, question):
            self.calls.append(question)
            return super().run(request_id, question)
    chat.kg = KG()
    chat.coordinator.agents['kg_rag'] = chat.kg
    return chat


def evaluate(*, mode='grounded'):
    from conversation.diagnostics import evaluation_capture
    chat = runtime()
    if mode == 'kg_unavailable':
        from core.contracts import AgentMessage
        def unavailable(request_id, question):
            chat.kg.calls.append(question)
            return AgentMessage(request_id, 'kg_rag', 'error', payload={'error_type': 'neo4j_unavailable'})
        chat.kg.run = unavailable
        chat.transport.failure = 'provider_unavailable'
    if mode == 'questions_only':
        chat.transport.override = {'segments': [
            {'kind': 'general', 'text': 'Bạn đã từng kiểm tra đường huyết chưa?', 'support_ids': []}]}
    elif mode == 'filtered':
        chat.transport.override = {'segments': [
            {'kind': 'kg', 'text': 'Bạn chắc chắn mắc bệnh tiểu đường.', 'support_ids': ['f08']},
            {'kind': 'general', 'text': 'Bạn đã từng kiểm tra đường huyết chưa?', 'support_ids': []}]}
    elif mode == 'provider_unavailable':
        chat.transport.failure = 'provider_unavailable'
    elif mode == 'disabled':
        from dataclasses import replace
        chat.llm.settings = replace(chat.llm.settings, enabled=False)
    rows = []
    for number, message in enumerate(TURNS, 1):
        events, previous = [], len(chat.kg.calls)
        with evaluation_capture(events, synthetic=True, include_text=True):
            final = chat.payload(message)
        state = chat.store.snapshot(chat.created['conversation_id'], chat.created['conversation_token'])
        rows.append({'turn': number, 'user': message, 'mode': mode,
            'retrieval_queries': chat.kg.calls[previous:], 'intent': final['intent'],
            'subject_reference': state.subject_reference, 'objective': state.objective,
            'suspended_objective': state.suspended_objective,
            'patient_features': state.patient.features, 'observations': state.patient.observations,
            'final': final, 'events': events,
            'mock_input': deepcopy(chat.transport.calls[-1]) if chat.transport.calls else None})
    return rows


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--label', default='after')
    args = parser.parse_args()
    with ExitStack() as stack:
        stack.enter_context(patch('dotenv.load_dotenv', return_value=False))
        for method in ('connect', 'connect_ex'):
            stack.enter_context(patch('socket.socket.' + method, side_effect=AssertionError('Offline only')))
        result = {'label': args.label, 'original_live_candidate': 'Original live candidate unavailable.',
            'provenance': 'Synthetic mock candidates, production Coordinator/Explanation and KG service with bundled OfflineRepo; not live Gemini.',
            'generation_requests': 0, 'count_requests': 0,
            'runs': {mode: evaluate(mode=mode) for mode in
                ('grounded', 'questions_only', 'filtered', 'disabled', 'provider_unavailable', 'kg_unavailable')}}
    path = ROOT / 'outputs' / ('phase47_refine_' + args.label + '_' + uuid4().hex[:12] + '.json')
    with path.open('x', encoding='utf-8') as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
    print(path.relative_to(ROOT))
    for row in result['runs']['grounded']:
        final = row['final']
        print(json.dumps({'turn': row['turn'], 'intent': row['intent'], 'objective': row['objective'],
            'retrieval': final['retrieval_summary'], 'method': final['generation_method'],
            'answer': final['answer']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
