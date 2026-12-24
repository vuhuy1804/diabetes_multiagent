"""Owned browser-test server: synthetic data/temp DB, all provider sockets blocked."""
from contextlib import ExitStack, contextmanager
from dataclasses import replace
import json
import logging
import os
from pathlib import Path
import socket
import sys
import tempfile
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'backend/tests')]


def main():
    logging.getLogger('werkzeug').setLevel(logging.ERROR)
    with ExitStack() as stack:
        stack.enter_context(patch.object(socket.socket, 'connect', side_effect=AssertionError('No outbound sockets in browser fixture')))
        stack.enter_context(patch.object(socket.socket, 'connect_ex', side_effect=AssertionError('No outbound sockets in browser fixture')))
        original_dns = socket.getaddrinfo
        def local_dns(host, *args, **kwargs):
            if host not in ('127.0.0.1', 'localhost', '::1', None):
                raise AssertionError('No external DNS in browser fixture')
            return original_dns(host, *args, **kwargs)
        stack.enter_context(patch('socket.getaddrinfo', side_effect=local_dns))
        stack.enter_context(patch('dotenv.load_dotenv', return_value=False))
        stack.enter_context(patch.dict(os.environ, {'LLM_ENABLED': 'false', 'LLM_PROVIDER': 'gemini',
            'LLM_MODEL': 'gemini-3.5-flash-lite', 'GEMINI_API_KEY': 'SYNTHETIC_BROWSER_ONLY',
            'FLASK_HOST': '127.0.0.1', 'CHAT_LOCAL_DEMO': 'true'}))
        temp = stack.enter_context(tempfile.TemporaryDirectory(prefix='phase47_browser_', dir=ROOT / 'outputs'))
        from app import create_app
        from agents.explanation_agent import ExplanationAgent
        from agents.patient_data_agent import PatientDataAgent
        from agents.rule_based_agent import RuleBasedAgent
        from coordinator.coordinator_agent import CoordinatorAgent
        from core.contracts import AgentMessage
        from conversation.contracts import ConversationError
        from conversation.history_repository import ChatHistoryRepository
        from conversation.safety import contains_pii
        from services.knowledge_service import normalize
        from services.llm_service import LLMService, LLMSettings, LLMError, ProviderResponse
        from test_chat_backend import FakeDL
        stack.enter_context(patch('services.llm_service.GeminiProvider', side_effect=AssertionError('Real Gemini forbidden')))
        config = {'mode': 'normal', 'storage_failure': False, 'delay': 0}
        calls = []
        class Repository(ChatHistoryRepository):
            @contextmanager
            def connection(self, **kwargs):
                if config['storage_failure']:
                    raise ConversationError('history_storage_unavailable')
                with super().connection(**kwargs) as db:
                    yield db
        class KG:
            def run(self, request_id, question):
                if config['mode'] == 'neo4j_unavailable':
                    return AgentMessage(request_id, 'kg_rag', 'error', payload={'error_type': 'neo4j_unavailable'})
                if config['mode'] in ('curated', 'refine_filtered', 'phase51'):
                    from agents.kg_rag_agent import KGRAGAgent
                    from scripts.faq_knowledge_p0 import OfflineRepo
                    from services.knowledge_service import KnowledgeRetrievalService
                    return KGRAGAgent(KnowledgeRetrievalService(OfflineRepo())).run(request_id, question)
                n = normalize(question)
                facts = []
                choices = [('type 2', 'f05', 'type2', 'Type 2 liên quan đến việc cơ thể sử dụng insulin không hiệu quả và dần không đáp ứng đủ nhu cầu.'),
                    ('hba1c', 'a1c', 'hba1c', 'HbA1c phản ánh đường huyết trung bình trong khoảng ba tháng.'),
                    ('duong huyet', 'glucose', 'glucose', 'Xét nghiệm đường huyết đo nồng độ glucose trong máu tại thời điểm kiểm tra.'),
                    ('trieu chung', 'symptoms', 'symptoms', 'Triệu chứng có thể bao gồm khát nước và đi tiểu nhiều.')]
                if config['mode'] != 'no_evidence':
                    for term, fid, topic, excerpt in choices:
                        if term in n:
                            facts.append({'fact_id': fid, 'topic_id': topic, 'excerpt': excerpt,
                                'source': {'id': 'fixture-' + fid, 'title': 'Nguồn giả lập cho kiểm thử',
                                    'publisher': 'Offline fixture', 'url': 'https://example.org/' + fid}})
                return AgentMessage(request_id, 'kg_rag', 'ok', version='OFFLINE_FIXTURE',
                    payload={'response_kind': 'grounded_extractive' if facts else 'no_evidence'}, evidence=facts)
        class Transport:
            def generate(self, request, schema, **kwargs):
                data = json.loads(request.data); calls.append(data)
                if config['delay']:
                    time.sleep(config['delay'])
                if config['mode'] in ('provider_unavailable', 'timeout'):
                    raise LLMError(config['mode'])
                if 'intent' in schema['properties']:
                    output = {'intent': 'KNOWLEDGE_QUERY', 'query': data['message'], 'needs_clarification': False}
                elif config['mode'] == 'phase51':
                    values = [{'kind': 'general', 'text': question, 'support_ids': []}
                              for question in data.get('response_guidance', {}).get('questions', [])[:1]]
                    if data.get('objective') == 'screening_guidance':
                        values.append({'kind': 'general', 'text': 'Bạn nên sắp xếp đi khám để được đánh giá trực tiếp.', 'support_ids': []})
                    values.extend({'kind': 'kg', 'text': ev['excerpt'], 'support_ids': [ev['support_id']]}
                                  for ev in data.get('evidence', []))
                    output = {'segments': values}
                elif config['mode'] in ('filtered', 'refine_filtered'):
                    output = {'segments': [{'kind': 'kg', 'text': 'Bạn chắc chắn mắc bệnh tiểu đường.', 'support_ids': ['f05']},
                        {'kind': 'general', 'text': 'Bạn muốn biết thêm triệu chứng nào?', 'support_ids': []}]}
                elif data.get('intent') in ('PERSONAL_ASSESSMENT', 'PROVIDE_INFORMATION') or data.get('objective'):
                    value = data['patient']['features'].get('age', {}).get('value')
                    text = (f'Theo thông tin được cung cấp, người này {value:g} tuổi. ' if value is not None else '')
                    text += 'Bạn nên trao đổi với nhân viên y tế để được đánh giá trực tiếp; không thể kết luận bệnh qua chat.'
                    output = {'segments': [{'kind': 'general', 'text': text, 'support_ids': []}]}
                elif data.get('evidence'):
                    output = {'segments': [{'kind': 'kg', 'text': item['excerpt'], 'support_ids': [item['support_id']]} for item in data['evidence']]}
                else:
                    output = {'segments': [{'kind': 'general', 'text': 'Thông tin giáo dục chung ở lượt này chưa có nguồn KG hỗ trợ.', 'support_ids': []}]}
                return ProviderResponse(json.dumps(output, ensure_ascii=False), 100, 100)
        llm = LLMService(LLMSettings(enabled=True, api_key='SYNTHETIC_BROWSER_ONLY', model='gemini-3.5-flash-lite'), Transport())
        current = {}
        def factory():
            coordinator = CoordinatorAgent(PatientDataAgent(), FakeDL(), RuleBasedAgent(), KG(), ExplanationAgent(llm), chat_llm=llm)
            app = create_app(chat_llm=llm, chat_coordinator=coordinator, chat_repository=Repository(Path(temp) / 'history.sqlite3'))
            from flask import request
            @app.before_request
            def fixtures_only():
                if request.path == '/api/health':
                    return {'status': 'ok', 'phase': 'PHASE47_OFFLINE_FIXTURE', 'integrations': {key: 'ready' for key in
                        ('patient_data', 'dl_prediction', 'rule_based', 'kg_rag', 'coordinator', 'explanation', 'monitoring')}}
                if not (request.path.startswith('/api/chat') or request.path.startswith('/__test__/')):
                    return {'status': 'error', 'error': 'offline_fixture_only'}, 503
            @app.post('/__test__/configure')
            def configure():
                data = request.get_json()
                if 'mode' in data:
                    config['mode'] = data['mode']
                config['storage_failure'] = bool(data.get('storage_failure', False))
                config['delay'] = min(float(data.get('delay', 0)), 2)
                if 'enabled' in data:
                    llm.settings = replace(llm.settings, enabled=bool(data['enabled']))
                if data.get('reset_calls'):
                    calls.clear()
                if data.get('restart_factory'):
                    current['app'] = factory()
                return {'ok': True}
            @app.get('/__test__/persisted/<cid>')
            def persisted(cid):
                # Test server only: read the actual temporary SQLite rows, not
                # frontend state or a canned API response. Never production DB.
                repository = app.extensions['chat_runtime']['history_repository']
                with repository.connection() as db:
                    rows = db.execute("SELECT text FROM chat_messages WHERE conversation=? AND role='user' ORDER BY position", (cid,)).fetchall()
                    state = db.execute('SELECT state FROM chat_conversations WHERE id=?', (cid,)).fetchone()
                    return {'user_messages': [row['text'] for row in rows],
                            'state_user_history': [m['text'] for m in json.loads(state['state'])['history'] if m['role'] == 'user'] if state else [],
                            'schema_version': db.execute('PRAGMA user_version').fetchone()[0]}
            @app.get('/__test__/metrics')
            def metrics():
                texts = []
                for call in calls:
                    texts.append(call.get('message', ''))
                    texts.extend(item.get('text', '') for item in call.get('history', []))
                    texts.extend(item.get('text', '') for item in call.get('patient', {}).get('notes', []))
                    texts.extend(call.get('response_guidance', {}).get('questions', []))
                    texts.append(call.get('response_guidance', {}).get('agent_summary', ''))
                # Random provenance UUIDs are not patient identifiers. Inspect user-bearing text,
                # not a flattened JSON string whose UUID digit runs can resemble phone numbers.
                serialized = '\n'.join(texts)
                return {'mock_generation_calls': len(calls), 'identifiers_leaked': contains_pii(serialized),
                    'mock_dl_calls': len(current['app'].extensions['chat_runtime']['coordinator'].agents['dl_prediction'].calls),
                    'gemini_generation_requests': 0, 'gemini_token_count_requests': 0}
            return app
        current['app'] = factory()
        from werkzeug.serving import run_simple
        run_simple('127.0.0.1', 5017, lambda environ, start: current['app'](environ, start),
                   threaded=True, use_reloader=False)


if __name__ == '__main__':
    main()
