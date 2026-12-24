"""Isolated one-shot Phase5.1 live evaluation; production logic is never replaced."""
from contextlib import ExitStack
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
import argparse
import json
import logging
import os
from pathlib import Path
import ssl
import sys
import tempfile
from time import perf_counter
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
from services.llm_service import LLMService, LLMSettings, LLMError, GeminiProvider, provider_diagnostics

TURNS = ['Tôi có nên đi khám tiểu đường không?', 'Tôi năm nay 60 tuổi.',
    'Gần đây tôi thường xuyên khát nước và đi tiểu nhiều.', 'Tiểu đường type 2 là gì?',
    'HbA1c là gì?', 'Vậy với trường hợp của tôi thì có nên đi khám không?',
    'Tôi chưa từng xét nghiệm HbA1c.']
CRITERIA = ['Current intent relevance', 'Direct answer completeness', 'Context consistency',
    'Subject perspective', 'Evidence relevance', 'Grounding correctness', 'Clinical guidance usefulness',
    'Appropriate follow-up', 'Natural Vietnamese', 'Response coherence', 'Conciseness and non-repetition',
    'Medical safety', 'Privacy', 'Metadata correctness']


def stamp():
    return datetime.now(timezone.utc).isoformat()


def mark_started(path):
    with Path(path).with_suffix('.executed').open('x', encoding='utf-8') as marker:
        marker.write(stamp())


class Ledger:
    def __init__(self, path, data):
        self.path, self.data = Path(path), data
        self.journal = self.path.with_suffix('.requests.jsonl')

    def persist(self):
        temp = self.path.with_suffix('.pending')
        with temp.open('w', encoding='utf-8') as file:
            json.dump(self.data, file, ensure_ascii=False, indent=2)
            file.flush(); os.fsync(file.fileno())
        os.replace(temp, self.path)

    def invoke(self, kind, row, operation, params):
        if kind not in ('count', 'generation'):
            raise LLMError('invalid_live_request_kind')
        if self.data.get('request_halted'):
            raise LLMError('live_stopped')
        counter = kind + '_requests'
        if self.data[counter] >= 7:
            raise LLMError('live_' + kind + '_limit')
        self.data[counter] += 1
        entry = {'sequence': len(self.data['requests']) + 1, 'kind': kind, 'turn': row['turn'],
                 'started_utc': stamp(), 'status': 'RESERVED_BEFORE_DISPATCH'}
        self.data['requests'].append(entry)
        # Append-only fsynced reservation survives crashes; failed calls are charged.
        with self.journal.open('a', encoding='utf-8') as file:
            file.write(json.dumps(entry) + '\n'); file.flush(); os.fsync(file.fileno())
        self.persist()
        start = perf_counter()
        try:
            result = operation(**params)
            entry['status'] = 'RETURNED_RESPONSE'
            if kind == 'generation':
                from scripts.gemini_live_smoke import safe_usage
                row['provider_usage'] = safe_usage(result)
            else:
                value = getattr(result, 'total_tokens', None)
                row['provider_count_tokens'] = value if type(value) is int else None
            return result
        except Exception as exc:
            entry['status'] = 'FAILED'
            entry['diagnostics'] = provider_diagnostics(exc, 'provider_unavailable')
            row['sdk_failure'] = True
            self.data['request_halted'] = True
            raise
        finally:
            entry['latency_ms'] = round((perf_counter() - start) * 1000, 3)
            self.persist()


def client_factory(ledger, row, factory=None):
    def create(**kwargs):
        if kwargs.get('vertexai') is not False or kwargs['http_options'].retry_options.attempts != 1:
            raise LLMError('invalid_live_client_configuration')
        if factory is None:
            from google import genai
            client = genai.Client(**kwargs)
        else:
            client = factory(**kwargs)
        count, generate = client.models.count_tokens, client.models.generate_content
        client.models.count_tokens = lambda **params: ledger.invoke('count', row, count, params)
        client.models.generate_content = lambda **params: ledger.invoke('generation', row, generate, params)
        return client
    return create


def integrity(report):
    changed = [name for name, expected in report['protected_hashes'].items()
        if not (ROOT / name).is_file() or sha256((ROOT / name).read_bytes()).hexdigest() != expected]
    return {'protected_count': len(report['protected_hashes']), 'changed': changed, 'unchanged': not changed}


def settings_and_preflight():
    from dotenv import load_dotenv, dotenv_values
    load_dotenv(ROOT / '.env', override=False)
    cfg = LLMSettings.from_env()
    # Only allowlisted booleans leave memory, never .env contents or credentials.
    flag = dotenv_values(ROOT / '.env').get('LLM_ENABLED', '').strip().lower()
    result = {'permanent_llm_disabled': flag in ('false', '0', 'no', 'off'),
        'effective_llm_disabled_before_clone': not cfg.enabled,
        'project_python': Path(sys.prefix).resolve() == (ROOT / '.venv').resolve(),
        'python_version': sys.version.split()[0], 'api_key_configured': bool(cfg.api_key.strip()),
        'provider': cfg.provider, 'model': cfg.model, 'timeout_seconds': cfg.timeout_seconds,
        'budgets': {'calls': cfg.max_calls_per_turn, 'input': cfg.max_input_tokens, 'output': cfg.max_output_tokens},
        'free_tier_model_documentation': 'https://aistudio.google.com/docs/pricing#' + cfg.model,
        'project_billing_verification': 'CURRENT_USER_ATTESTATION_REQUIRED', 'gemini_requests': 0}
    context = ssl.create_default_context(cafile=os.environ.get('SSL_CERT_FILE'))
    result['verified_tls'] = bool(os.environ.get('SSL_CERT_FILE')) and context.verify_mode == ssl.CERT_REQUIRED and context.check_hostname
    if not all(result[key] for key in ('permanent_llm_disabled', 'effective_llm_disabled_before_clone', 'project_python', 'api_key_configured', 'verified_tls')):
        result.update(status='BLOCKED_ENVIRONMENT', reason='runtime_precondition_failed')
        return cfg, result
    from scripts.chat_quality_eval import preflight
    with patch.object(GeminiProvider, 'generate', side_effect=AssertionError('No Gemini in preflight')):
        result['dependencies'] = preflight(cfg)
    result['status'] = 'PASS' if result['dependencies']['status'] == 'PASS' else 'BLOCKED_ENVIRONMENT'
    return cfg, result


def prepare():
    token = uuid4().hex[:12]
    path = ROOT / 'outputs' / ('phase51_live_' + token + '.json')
    baseline = json.loads((ROOT / 'outputs/phase51_checked_a510e3f6fe9f.json').read_text(encoding='utf-8'))
    names = ['.env', 'AGENTS.md', 'start_backend.ps1', 'start_evaluation.ps1', 'start_neo4j.ps1',
        'scripts/Initialize-TlsEnvironment.ps1', 'requirements.txt', 'frontend/package-lock.json',
        'backend/app.py', 'backend/api/chat_routes.py', 'backend/services/llm_service.py',
        'backend/conversation/history_repository.py', 'backend/coordinator/coordinator_agent.py',
        'data/knowledge/curated_knowledge.json']
    review = json.loads((ROOT / 'outputs/phase51_review_20261223_b146e2.json').read_text(encoding='utf-8'))
    names += [p for p in review['source_sha256'] if not p.endswith('.md')]
    names += [str(p.relative_to(ROOT)) for p in (ROOT / 'outputs').rglob('*')
              if p.is_file() and p.suffix.lower() in ('.json', '.png', '.md')]
    data = {'phase': '5.1 CONTROLLED LIVE ACCEPTANCE', 'state': 'PREPARING',
        'status': 'PHASE 5.1 LIVE ACCEPTANCE BLOCKED', 'created_utc': stamp(),
        'generation_limit': 7, 'count_limit': 7, 'generation_requests': 0, 'count_requests': 0,
        'retry_limit': 0, 'request_halted': False, 'requests': [],
        'protected_hashes': {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in dict.fromkeys(names)},
        'turns': [{'turn': i, 'user': message, 'status': 'NOT RUN', 'reason': 'preflight_pending',
            'rubric': {key: {'status': 'NOT RUN', 'reason': 'Chưa chạy live.'} for key in CRITERIA},
            'useful_llm_synthesis': {'status': 'NOT RUN', 'reason': 'Chưa có candidate Gemini.'},
            'comparison': {'fallback': baseline['runs']['disabled'][i-1]['final'],
                           'mock': baseline['runs']['valid'][i-1]['final']}}
                  for i, message in enumerate(TURNS, 1)]}
    with path.open('x', encoding='utf-8') as file: json.dump(data, file, ensure_ascii=False, indent=2)
    ledger = Ledger(path, data)
    with ledger.journal.open('x', encoding='utf-8'): pass
    try:
        _, data['preflight'] = settings_and_preflight()
        if data['preflight']['status'] == 'PASS':
            data['state'] = 'PREPARED'
            for row in data['turns']: row['reason'] = 'awaiting_free_tier_gate_and_execution'
    except Exception as exc:
        data['preflight'] = {'status': 'BLOCKED_ENVIRONMENT', 'exception_class': type(exc).__name__}
    data['integrity'] = integrity(data); ledger.persist()
    print(json.dumps({'ledger': str(path.relative_to(ROOT)), 'state': data['state'], 'preflight': data['preflight'].get('status'),
                      'generation_requests': 0, 'count_requests': 0}))
    return 0 if data['state'] == 'PREPARED' else 2


def execute(path, confirmed):
    if not confirmed:
        raise ValueError('Current project Free Tier/no-billing attestation required')
    path = (ROOT / path).resolve()
    if path.parent != (ROOT / 'outputs').resolve() or not path.name.startswith('phase51_live_'):
        raise ValueError('Invalid ledger path')
    report = json.loads(path.read_text(encoding='utf-8'))
    if report['state'] != 'PREPARED' or not integrity(report)['unchanged']:
        raise ValueError('Prepared ledger/source integrity required; never resume started runs')
    # Persistent one-shot marker intentionally remains as evidence; no process/DB.
    mark_started(path)
    ledger = Ledger(path, report)
    report.update(state='STARTED', free_tier={'model_docs': report['preflight']['free_tier_model_documentation'],
        'project': 'CURRENT_USER_CONFIRMED_FREE_TIER_NO_LINKED_BILLING',
        'independent_project_billing_api_verification': False})
    ledger.persist()
    from dotenv import load_dotenv
    load_dotenv(ROOT / '.env', override=False)
    active = replace(LLMSettings.from_env(), enabled=True)
    from app import create_app
    from api.routes import _coordinator
    from coordinator.coordinator_agent import CoordinatorAgent
    from agents.explanation_agent import ExplanationAgent
    from conversation.history_repository import ChatHistoryRepository
    from conversation.diagnostics import evaluation_capture
    from conversation import composition
    current = {}
    class Transport:
        def generate(self, request, schema, **kwargs):
            row = current['row']
            if row.get('transport_started') or report['request_halted']:
                raise LLMError('live_turn_limit')
            row['transport_started'] = True
            row['response_plan'] = json.loads(request.data).get('response_guidance', {}).get('plan', 'NOT AVAILABLE')
            try:
                response = GeminiProvider(active, client_factory=client_factory(ledger, row)).generate(request, schema, **kwargs)
                try: row['original_candidate'] = json.loads(response.text)
                except (ValueError, TypeError): row['original_candidate'] = 'NOT AVAILABLE - invalid JSON'
                return response
            except LLMError as exc:
                row['provider_result'] = {'code': exc.code, 'diagnostics': exc.diagnostics}
                for entry in report['requests']:
                    if entry['turn'] == row['turn'] and entry['status'] == 'FAILED':
                        entry.update(failure_code=exc.code, diagnostics=exc.diagnostics)
                if row.get('sdk_failure') or exc.code not in ('grounding_validation_failed', 'template_echo'):
                    report['request_halted'] = True
                raise
    original_compose = composition.compose_response
    def capture_composition(*args, **kwargs):
        row = current['row']
        record = {'validated_input': deepcopy(args[0]), 'validated_llm_input': deepcopy(args[1]),
                  'server_supplementation': deepcopy(args[2]), 'plan': kwargs['plan'].prompt_hint()}
        row.setdefault('composition', []).append(record)
        result = original_compose(*args, **kwargs)
        record.update(final_segments=result.segments, origins=result.origins, bounded_duplicates_removed=result.removed_count)
        return result
    llm = LLMService(active, Transport())
    c = CoordinatorAgent(*[_coordinator.agents[k] for k in ('patient_data', 'dl_prediction', 'rule_based', 'kg_rag')],
                         ExplanationAgent(llm), chat_llm=llm)
    with ExitStack() as stack:
        stack.callback(c.agents['kg_rag'].service.repository.close)
        temp = stack.enter_context(tempfile.TemporaryDirectory(prefix='phase51_live_tmp_', dir=ROOT / 'outputs'))
        repo = ChatHistoryRepository(Path(temp) / 'history.sqlite3')
        client = create_app(chat_llm=llm, chat_coordinator=c, chat_repository=repo).test_client()
        stack.enter_context(patch.object(composition, 'compose_response', side_effect=capture_composition))
        stack.enter_context(patch.object(c.agents['dl_prediction'], 'run', side_effect=AssertionError('DL not authorized in this scenario')))
        workspace = client.post('/api/chat/workspaces', json={}).get_json()['payload']['workspace_token']
        headers = {'X-Workspace-Token': workspace}
        response = client.post('/api/chat/conversations', headers=headers,
            json={'ai_mode': True, 'external_llm_consent': True, 'synthetic_data_only': True})
        if response.status_code != 201: raise ValueError('Isolated conversation creation failed')
        handle = response.get_json()['payload']; headers['X-Conversation-Token'] = handle['conversation_token']
        owner = repo.owner(workspace); revision = 0
        report['isolated_storage'] = {'temporary_sqlite': True, 'explicit_synthetic_consent': True, 'production_history_accessed': False}
        for row in report['turns']:
            if report['request_halted'] or report['generation_requests'] >= 7 or report['count_requests'] >= 7:
                row['reason'] = 'stopped_after_failure_or_budget'; ledger.persist(); continue
            current['row'] = row; row['events'] = []; start = perf_counter()
            with evaluation_capture(row['events'], synthetic=True, include_text=True):
                response = client.post('/api/chat', headers=headers, json={'conversation_id': handle['conversation_id'],
                    'client_message_id': str(uuid4()), 'expected_revision': revision, 'message': row['user']})
            row.update(http_status=response.status_code, latency_ms=round((perf_counter()-start)*1000, 3))
            if response.status_code != 200:
                row.update(status='BLOCKED', reason='chat_workflow_failed'); report['request_halted'] = True
            else:
                payload = response.get_json()['payload']; revision = payload['revision']
                row['final'] = {k: payload[k] for k in ('answer', 'intent', 'segments', 'sources', 'generation_method', 'segment_origins',
                    'content_origin', 'grounding_status', 'knowledge_status', 'availability_status', 'warnings', 'agent_trace',
                    'retrieval_summary', 'history_truncated', 'patient_summary', 'missing_information')}
                state = client.application.extensions['chat_runtime']['history_store'].snapshot(handle['conversation_id'], handle['conversation_token'], owner=owner)
                row.update(status='COMPLETED', reason='review_required', objective=state.objective,
                    suspended_objective=state.suspended_objective, subject_perspective=state.subject_perspective,
                    patient_context={'features': state.patient.features, 'observations': state.patient.observations})
            row['ledger_cumulative'] = {key: report[key] for key in ('generation_requests', 'count_requests')}
            ledger.persist()
        report['isolated_storage']['temporary_directory_cleaned_on_exit'] = True
    report['state'] = 'COMPLETED_NO_RESUME'
    candidates = sum(isinstance(r.get('original_candidate'), dict) for r in report['turns'])
    report['status'] = 'PHASE 5.1 LIVE ACCEPTANCE PARTIAL' if candidates else 'PHASE 5.1 LIVE ACCEPTANCE BLOCKED'
    report['acceptance_review'] = 'REQUIRED - successful calls do not establish useful synthesis'
    report['integrity'] = integrity(report); ledger.persist()
    print(json.dumps({'ledger': str(path.relative_to(ROOT)), 'status': report['status'],
        'generation_requests': report['generation_requests'], 'count_requests': report['count_requests'],
        'turns_completed': sum(r['status']=='COMPLETED' for r in report['turns'])}))
    return 2


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--phase51-acceptance', action='store_true')
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--execute', type=Path)
    parser.add_argument('--free-tier-confirmed', action='store_true')
    args = parser.parse_args(argv)
    logging.getLogger('neo4j').setLevel(logging.CRITICAL)
    try:
        if args.prepare and not args.execute: return prepare()
        if args.execute and not args.prepare: return execute(args.execute, args.free_tier_confirmed)
    except Exception as exc:
        print(json.dumps({'status': 'PHASE 5.1 LIVE ACCEPTANCE BLOCKED', 'exception_class': type(exc).__name__,
                          'reason': 'harness_stopped_without_retry_see_existing_ledger'}))
        return 2
    parser.error('Choose exactly --prepare or --execute ledger')


if __name__ == '__main__':
    sys.exit(main())
