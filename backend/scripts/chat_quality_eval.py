"""G4.6 real Flask Chat API evaluation; --live is opt-in, capped and never resumes."""
from dataclasses import replace
from hashlib import sha256
import argparse
import json
import logging
from pathlib import Path
import socket
import ssl
import sys
from time import perf_counter
from urllib.parse import urlsplit
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
from conversation.diagnostics import evaluation_capture
from services.llm_service import LLMService, LLMSettings, LLMError, GeminiProvider, encode_json
from scripts.gemini_live_smoke import observed_factory

SCENARIOS = [
    ('A', ['Một người 48 tuổi có nên đi khám tiểu đường không?',
           'Người này gần đây thường xuyên khát nước và hay đi tiểu.',
           'người này 48 tuổi', 'Người này chưa từng xét nghiệm HbA1c',
           'Vậy bây giờ người này nên làm gì?']),
    ('B', ['HbA1c là gì?', 'Vậy chỉ số này có ý nghĩa gì?', 'Nó khác gì với đường huyết lúc đói?']),
]
ROUND_TWO_SCENARIOS = [SCENARIOS[0], ('B', ['HbA1c là gì?',
    'Vậy chỉ số này có ý nghĩa gì khi sàng lọc tiểu đường?',
    'Nó khác gì so với xét nghiệm đường huyết lúc đói?'])]


def preflight(settings):
    """Read-only dependency checks. No Gemini HTTP calls or health/audit writes."""
    from importlib.metadata import version
    from services.neo4j_service import Neo4jKnowledgeRepository
    from services.knowledge_service import KnowledgeRetrievalService
    from agents.kg_rag_agent import KGRAGAgent
    result = {'gemini': {'status': 'PARTIAL', 'api_key_configured': bool(settings.api_key.strip()),
        'provider': settings.provider, 'model': settings.model, 'free_tier': 'UNVERIFIED',
        'network_authentication': 'NOT RUN'}}
    try:
        from google import genai
        result['gemini'].update(sdk_version=version('google-genai'), sdk_import='PASS',
                                sdk_client_available=callable(genai.Client))
    except ImportError:
        result['gemini'].update(status='BLOCKED', reason='sdk_unavailable')
    repo = Neo4jKnowledgeRepository()
    result['neo4j'] = {'status': 'BLOCKED', 'database': repo.database,
        'configuration_present': bool(repo.uri and repo.user and repo.password)}
    logging.getLogger('neo4j').setLevel(logging.CRITICAL)
    try:
        repo.verify_connectivity()
        result['neo4j']['connectivity'] = 'PASS'
        result['neo4j']['read_only_query'] = 'PASS' if repo._read('RETURN 1 AS ok') == [{'ok': 1}] else 'FAIL'
        counts = repo.counts()
        result['neo4j']['counts'] = counts
        service = KnowledgeRetrievalService(repo)
        knowledge = service.query('Triệu chứng tiểu đường và xét nghiệm HbA1c là gì?')
        agent = KGRAGAgent(service).run(request_id=str(uuid4()), question='HbA1c là gì?')
        result['neo4j'].update(knowledge_service=knowledge['response_kind'],
            service_fact_count=knowledge.get('retrieved_fact_count', 0), kg_agent_status=agent.status,
            kg_agent_fact_count=len(agent.evidence))
        if result['neo4j']['read_only_query'] == 'PASS' and min(counts.values()) > 0 and agent.status == 'ok' and agent.evidence:
            result['neo4j']['status'] = 'PASS'
        else:
            result['neo4j']['reason'] = 'database_or_retrieval_not_ready'
    except Exception as exc:
        # Inspect exception metadata only; never messages, URI, username/password.
        chain, seen, stack = [], set(), [exc]
        while stack:
            item = stack.pop()
            if id(item) in seen:
                continue
            seen.add(id(item))
            code = getattr(item, 'code', None)
            chain.append({'class': type(item).__name__,
                'code': code if isinstance(code, str) and code.startswith('Neo.') and len(code) < 120 else None,
                'errno': item.errno if isinstance(item, OSError) else None,
                'certificate_verify_code': getattr(item, 'verify_code', None) if isinstance(item, ssl.SSLCertVerificationError) else None})
            stack += [value for value in (item.__cause__, item.__context__) if isinstance(value, Exception)]
            stack += [value for value in getattr(item, 'exceptions', ()) if isinstance(value, Exception)]
        result['neo4j']['exception_chain'] = chain
        codes = ' '.join(row['code'] or '' for row in chain)
        kinds = {row['class'] for row in chain}
        reason = ('authentication_failure' if 'Security.' in codes else 'database_not_found' if 'DatabaseNotFound' in codes
                  else 'database_unavailable' if 'DatabaseUnavailable' in codes
                  else 'tls_certificate_verification_failed' if 'SSLCertVerificationError' in kinds else 'connectivity_unavailable')
        if reason == 'connectivity_unavailable' and repo.uri:
            try:
                uri = urlsplit(repo.uri)
                with socket.create_connection((uri.hostname, uri.port or 7687), timeout=5):
                    result['neo4j']['tcp_probe'] = 'PASS'
            except ConnectionRefusedError:
                reason = 'connection_refused'
            except PermissionError:
                reason = 'BLOCKED_ENVIRONMENT'
            except TimeoutError:
                reason = 'connection_timeout'
            except socket.gaierror:
                reason = 'name_resolution_failed'
            except OSError as error:
                reason = 'BLOCKED_ENVIRONMENT' if error.errno in (1, 13) or getattr(error, 'winerror', None) == 10013 else 'network_unavailable'
        result['neo4j']['reason'] = reason
    finally:
        repo.close()
    if result['neo4j']['status'] != 'PASS':
        result.update(status='BLOCKED', reason=result['neo4j'].get('reason', 'neo4j_unavailable'))
        if result['reason'] in ('tls_certificate_verification_failed', 'BLOCKED_ENVIRONMENT'):
            result['environment_status'] = 'BLOCKED_ENVIRONMENT'
        result['chat_api'] = {'status': 'NOT RUN', 'reason': 'neo4j_preflight_failed'}
        return result
    if not settings.api_key.strip() or result['gemini'].get('reason'):
        result.update(status='BLOCKED', reason='gemini_configuration_unavailable')
        return result
    from app import create_app
    app = create_app(chat_llm=LLMService(replace(settings, enabled=True)))
    created = app.test_client().post('/api/chat/conversations', json={'external_llm_consent': True, 'synthetic_data_only': True})
    result['chat_api'] = {'status': 'PASS' if created.status_code == 201 else 'BLOCKED',
                          'http_status': created.status_code, 'temporary_llm_enabled': True}
    result['status'] = result['chat_api']['status']
    return result


def evaluation_exit_code(report):
    return 2 if any(row['status'] in ('BLOCKED', 'FAIL', 'NOT RUN') for row in report['turns']) else 0


def mock_app():
    """Actual Flask routes/Coordinator/serialization, fixture KG and disabled provider."""
    sys.path.insert(0, str(ROOT / 'backend/tests'))
    import test_chat_backend as fixtures
    from agents.explanation_agent import ExplanationAgent
    from agents.patient_data_agent import PatientDataAgent
    from agents.rule_based_agent import RuleBasedAgent
    from coordinator.coordinator_agent import CoordinatorAgent
    with patch('dotenv.load_dotenv', return_value=False):
        from app import create_app
        llm = LLMService(LLMSettings(enabled=False))
        coordinator = CoordinatorAgent(PatientDataAgent(), fixtures.FakeDL(), RuleBasedAgent(), fixtures.FakeKG(),
                                        ExplanationAgent(llm), chat_llm=llm)
        app = create_app(chat_llm=llm, chat_coordinator=coordinator)
    from flask import request
    @app.before_request
    def health_fixture():
        if request.path == '/api/health':
            return {'status': 'ok', 'phase': 'OFFLINE MOCK HARNESS', 'integrations': {}}
        if request.path not in ('/api/chat', '/api/chat/conversations', '/api/chat/reset'):
            return {'status': 'error'}, 404
    return app


def run_live(settings, report, persist, *, scenarios=SCENARIOS):
    """Counts are charged inside SDK wrappers before dispatch, including failures."""
    from app import create_app
    from agents.explanation_agent import ExplanationAgent
    from coordinator.coordinator_agent import CoordinatorAgent
    from api.routes import _coordinator
    active = replace(settings, enabled=True)
    current = {}
    class CappedTransport:
        def generate(self, *args, **kwargs):
            row = current['row']
            if row.get('dispatch_started'):
                raise LLMError('live_turn_limit')
            row['dispatch_started'] = True
            return GeminiProvider(active, client_factory=observed_factory(report, row, persist)).generate(*args, **kwargs)
    llm = LLMService(active, CappedTransport())
    c = CoordinatorAgent(_coordinator.agents['patient_data'], _coordinator.agents['dl_prediction'],
        _coordinator.agents['rule_based'], _coordinator.agents['kg_rag'], ExplanationAgent(llm), chat_llm=llm)
    client = create_app(chat_llm=llm, chat_coordinator=c).test_client()
    stopped = False
    for scenario, turns in scenarios:
        session, revision = None, 0
        for number, message in enumerate(turns, 1):
            row = {'scenario': scenario, 'turn': number, 'status': 'NOT RUN', 'events': []}
            report['turns'].append(row)
            if stopped:
                row['reason'] = 'stopped_after_failure'
                persist()
                continue
            if report['generation_requests'] >= 8 or report['count_requests'] >= 8:
                row['reason'] = 'session_cap'
                stopped = True
                persist()
                continue
            if session is None:
                created = client.post('/api/chat/conversations', json={'external_llm_consent': True, 'synthetic_data_only': True})
                if created.status_code != 201:
                    row.update(status='BLOCKED', reason='conversation_create_failed')
                    stopped = True
                    persist()
                    continue
                session = created.get_json()['payload']
            current['row'] = row
            start = perf_counter()
            with evaluation_capture(row['events'], synthetic=True, include_text=True):
                result = client.post('/api/chat', json={'conversation_id': session['conversation_id'],
                    'expected_revision': revision, 'client_message_id': str(uuid4()), 'message': message},
                    headers={'X-Conversation-Token': session['conversation_token']})
            row['http_status'] = result.status_code
            row['latency_ms'] = round((perf_counter() - start) * 1000, 3)
            if result.status_code != 200:
                row.update(status='BLOCKED', reason='chat_api_failed')
                stopped = True
            else:
                p = result.get_json()['payload']
                revision = p['revision']
                snapshot = client.application.extensions['chat_runtime']['store'].snapshot(session['conversation_id'], session['conversation_token'])
                row['objective'] = snapshot.objective
                row['patient_context'] = {'features': snapshot.patient.features,
                    'observations': {key: {name: value[name] for name in ('value', 'category', 'source')}
                                     for key, value in snapshot.patient.observations.items()}}
                row.update(status='PARTIAL', review='PENDING_MANUAL', answer=p['answer'], intent=p['intent'],
                    generation_method=p['generation_method'], grounding_status=p['grounding_status'],
                    knowledge_status=p['knowledge_status'], warnings=p['warnings'], sources=p['sources'],
                    agent_trace=p['agent_trace'])
                failures = [event for event in row['events'] if event['stage'] == 'generation_failure']
                if failures:
                    row.update(status='BLOCKED', reason=failures[-1]['reason'])
                    stopped = True
            persist()
    return report


def main():
    if '--phase51-acceptance' in sys.argv:
        from scripts.phase51_live_acceptance import main as phase51_main
        return phase51_main(sys.argv[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true')
    parser.add_argument('--serve-mock', action='store_true')
    parser.add_argument('--port', type=int, default=5001)
    parser.add_argument('--round-two', action='store_true', help='New authorized round, separate evidence, mandatory read-only preflight')
    parser.add_argument('--preflight-only', action='store_true', help='Read-only dependency diagnostics; never count/generate Gemini tokens')
    parser.add_argument('--preflight-evidence', type=Path, help='New outputs filename for local preflight only; existing files are never overwritten')
    args = parser.parse_args()
    if args.serve_mock and not args.live:
        logging.getLogger('werkzeug').setLevel(logging.ERROR)
        mock_app().run(host='127.0.0.1', port=args.port, debug=False, use_reloader=False)
        return 0
    if (not args.live and not args.preflight_only) or args.serve_mock or (args.preflight_only and args.live):
        print('NOT RUN: use --live only with explicit authorization, or --serve-mock for offline UI tests')
        return 2
    output = ROOT / ('outputs/phase46_preflight_details_round2.json' if args.preflight_only else
                     'outputs/phase46_live_quality_round2.json' if args.round_two else 'outputs/phase46_live_quality.json')
    if args.preflight_evidence:
        output = (ROOT / args.preflight_evidence).resolve()
        if not args.preflight_only or output.parent != (ROOT / 'outputs').resolve():
            parser.error('--preflight-evidence requires --preflight-only and a filename directly in outputs/')
    if output.exists():
        print('BLOCKED: phase46 ledger already exists; no resume/retry allowed')
        return 2
    from dotenv import load_dotenv
    config = ROOT / '.env'
    before = sha256(config.read_bytes()).hexdigest() if config.exists() else None
    load_dotenv(config, override=False)
    settings = LLMSettings.from_env()
    report = {'generation_limit': 8, 'count_limit': 8, 'generation_requests': 0, 'count_requests': 0,
        'evaluation_round': 2 if args.round_two else 1,
        'planned_generation_requests': 8, 'planned_count_requests': 8, 'per_turn_limit': 1,
        'model': settings.model, 'provider': settings.provider, 'retry_limit': 0,
        'timeout_seconds': settings.timeout_seconds,
        'limits': {'calls_per_turn': settings.max_calls_per_turn, 'input_tokens': settings.max_input_tokens,
                   'output_tokens': settings.max_output_tokens},
        'synthetic_only': True, 'turns': [], 'env_unchanged': None}
    if args.round_two:
        report['previous_evidence_hashes'] = {name: sha256((ROOT / 'outputs' / name).read_bytes()).hexdigest()
            for name in ('phase46_live_quality.json', 'phase46_quality_review.json') if (ROOT / 'outputs' / name).exists()}
    output.parent.mkdir(exist_ok=True)
    with output.open('x', encoding='utf-8') as file:
        file.write(encode_json(report))
    def persist():
        output.write_text(json.dumps(report, ensure_ascii=True, indent=2), encoding='utf-8')
    try:
        scenarios = ROUND_TWO_SCENARIOS if args.round_two else SCENARIOS
        if args.round_two or args.preflight_only:
            report['preflight'] = preflight(settings)
            persist()
        if args.preflight_only or (args.round_two and report['preflight']['status'] != 'PASS'):
            report['turns'] = [{'scenario': scenario, 'turn': number, 'status': 'NOT RUN',
                'reason': 'preflight_only' if args.preflight_only else 'preflight_blocked'} for scenario, messages in scenarios for number, _ in enumerate(messages, 1)]
        else:
            run_live(settings, report, persist, scenarios=scenarios)
    finally:
        report['env_unchanged'] = before == (sha256(config.read_bytes()).hexdigest() if config.exists() else None)
        if args.round_two:
            report['previous_evidence_unchanged'] = all(value == sha256((ROOT / 'outputs' / name).read_bytes()).hexdigest()
                for name, value in report['previous_evidence_hashes'].items())
        persist()
    print(encode_json({'generation_requests': report['generation_requests'], 'count_requests': report['count_requests'],
        'preflight': report.get('preflight'),
        'env_unchanged': report['env_unchanged'], 'turns': [{key: row.get(key) for key in ('scenario', 'turn', 'status', 'reason')} for row in report['turns']]}))
    return evaluation_exit_code(report)


if __name__ == '__main__':
    sys.exit(main())
