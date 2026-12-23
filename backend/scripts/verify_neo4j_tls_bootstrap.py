"""Fresh-process, read-only bootstrap verification; never initializes an LLM."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
import logging
import os
import socket
import subprocess
import sys
import time
from urllib.request import Request, urlopen
from uuid import uuid4

from neo4j_tls_diagnostic import (
    ROOT, driver_metadata, endpoint_metadata, exception_metadata, verified_tls_probe,
)


def verify_application(row):
    """Launch the real backend, avoid occupied ports, stop only our own process tree."""
    from dotenv import load_dotenv
    from services.llm_service import LLMSettings
    load_dotenv(ROOT / '.env', override=False)
    if os.getenv('SSLKEYLOGFILE'):
        return {'status': 'BLOCKED', 'reason': 'tls_key_logging_configured'}
    if LLMSettings.from_env().enabled:
        return {'status': 'BLOCKED', 'reason': 'LLM_must_already_be_disabled'}
    host, port = os.getenv('FLASK_HOST', '127.0.0.1'), int(os.getenv('FLASK_PORT', '5000'))
    if host not in ('127.0.0.1', 'localhost'):
        return {'status': 'BLOCKED', 'reason': 'verification_requires_existing_loopback_host'}
    with socket.socket() as probe:
        probe.settimeout(1)
        if probe.connect_ex((host, port)) == 0:
            return {'status': 'BLOCKED', 'reason': 'port_already_in_use_no_existing_process_touched'}
    child = subprocess.Popen(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass',
                              '-File', str(ROOT / 'start_backend.ps1')], cwd=ROOT,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             creationflags=subprocess.CREATE_NO_WINDOW)
    result = {'launcher_pid': child.pid, 'llm_enabled': False, 'consent': False,
              'fresh_process': True, 'fresh_conversation': True, 'fresh_message_id': True,
              'launcher_parent_ssl_cert_file_present': bool(os.getenv('SSL_CERT_FILE'))}
    row['application'] = result
    try:
        deadline = time.monotonic() + 35
        while True:
            if child.poll() is not None:
                return result | {'status': 'BLOCKED', 'reason': 'backend_launcher_exited', 'exit_code': child.returncode}
            with socket.socket() as probe:
                probe.settimeout(.2)
                if probe.connect_ex((host, port)) == 0:
                    break
            if time.monotonic() >= deadline:
                return result | {'status': 'BLOCKED', 'reason': 'startup_timeout'}
            time.sleep(.2)
        def post(path, payload, token=None):
            headers = {'Content-Type': 'application/json'}
            if token:
                headers['X-Conversation-Token'] = token
            request = Request(f'http://{host}:{port}{path}', data=json.dumps(payload).encode(), headers=headers)
            with urlopen(request, timeout=20) as response:
                return response.status, json.load(response)['payload']
        status, conversation = post('/api/chat/conversations', {'external_llm_consent': False, 'synthetic_data_only': True})
        result['create_http_status'] = status
        status, payload = post('/api/chat', {'conversation_id': conversation['conversation_id'],
            'client_message_id': str(uuid4()), 'expected_revision': 0,
            'message': 'Tiểu đường type 2 là gì?'}, conversation['conversation_token'])
        result['chat_http_status'] = status
        result['chat'] = {key: payload.get(key) for key in ('revision', 'answer', 'sources', 'agent_trace',
            'knowledge_status', 'grounding_status', 'generation_method', 'availability', 'warnings')}
        result['status'] = 'PASS' if (status == 200 and payload.get('sources')
            and payload.get('knowledge_status') == 'evidence'
            and payload.get('grounding_status') == 'grounded_kg'
            and payload.get('generation_method') == 'deterministic_fallback'
            and any(t.get('agent') == 'kg_rag' and t.get('status') == 'ok'
                    for t in payload.get('agent_trace', []))) else 'PARTIAL'
        return result
    finally:
        # PID comes exclusively from Popen above, never from an existing listener.
        if child.poll() is None:
            stopped = subprocess.run(['taskkill.exe', '/PID', str(child.pid), '/T', '/F'],
                capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=30)
            result['owned_process_tree_stop_exit_code'] = stopped.returncode
        child.wait(timeout=10)


def main() -> int:
    logging.disable(logging.CRITICAL)
    row = {'run_id': uuid4().hex[:16], 'started_at_utc': datetime.now(timezone.utc).isoformat(),
           'pid': os.getpid(), 'gemini_generation_requests': 0, 'gemini_token_count_requests': 0}
    watched = [ROOT / '.env', *sorted((ROOT / 'outputs').glob('*.json')),
               *sorted((ROOT / 'outputs').glob('*.png'))]
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in watched if p.is_file()}
    repo = None
    try:
        if os.getenv('SSLKEYLOGFILE'):
            raise ValueError('TLS key logging must be disabled')
        if sys.argv[1:] == ['--application-only']:
            application = verify_application(row)
            row.update(application=application, status=application['status'])
            return finish(row, hashes)
        if sys.argv[1:]:
            raise ValueError('Unsupported verification arguments')
        from services.neo4j_service import Neo4jKnowledgeRepository
        from services.knowledge_service import KnowledgeRetrievalService
        from agents.kg_rag_agent import KGRAGAgent
        repo = Neo4jKnowledgeRepository()
        if os.getenv('SSLKEYLOGFILE'):
            raise ValueError('TLS key logging must be disabled')
        row['endpoint'] = endpoint_metadata(repo.uri)
        row['configured_database'] = repo.database
        row['ssl_cert_file_present'] = bool(os.getenv('SSL_CERT_FILE'))
        row['driver'] = driver_metadata(repo)
        host, port = row['endpoint']['hostname'], row['endpoint']['port']
        socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        row['dns'] = 'PASS'
        row['tls'] = verified_tls_probe(host, port, repo._get_driver()._pool.pool_config.get_ssl_context())
        repo.verify_connectivity()
        row['driver_connectivity_and_authentication'] = 'PASS'
        row['return_one'] = repo._read('RETURN 1 AS connection_test')
        row['counts'] = repo.counts()
        response = KGRAGAgent(KnowledgeRetrievalService(repo)).run(uuid4().hex, 'Tiểu đường type 2 là gì?')
        row['type2'] = {'agent_status': response.status, 'evidence': response.evidence,
                        'payload': response.payload}
        row['status'] = 'PASS' if (row['tls']['status'] == 'PASS'
            and row['return_one'] == [{'connection_test': 1}]
            and response.status == 'ok' and response.evidence) else 'PARTIAL'
    except Exception as error:
        row.update(status='BLOCKED', exception_chain=exception_metadata(error))
    finally:
        if repo is not None:
            repo.close()
    return finish(row, hashes)


def finish(row, hashes):
    row['protected_files_unchanged'] = all((ROOT / name).is_file()
        and sha256((ROOT / name).read_bytes()).hexdigest() == digest for name, digest in hashes.items())
    row['protected_file_hashes'] = hashes
    path = ROOT / 'outputs' / f'neo4j_bootstrap_verification_{row["run_id"]}.json'
    with path.open('x', encoding='utf-8') as stream:
        json.dump(row, stream, ensure_ascii=False, indent=2)
    print(json.dumps({'status': row['status'], 'evidence': str(path.relative_to(ROOT)),
                      'exception_chain': row.get('exception_chain', [])}))
    return 0 if row['status'] == 'PASS' and row['protected_files_unchanged'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
