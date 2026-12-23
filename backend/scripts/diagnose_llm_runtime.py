"""Inspect a fresh production factory without generating/counting or public endpoints."""
from contextlib import ExitStack
from hashlib import sha256
import argparse
from datetime import datetime, timezone
import importlib
import json
import os
from pathlib import Path
import re
import runpy
import socket
import subprocess
import sys
from unittest.mock import patch
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))


def inspect_factory():
    inherited = 'LLM_ENABLED' in os.environ
    with ExitStack() as stack:
        for method in ('connect', 'connect_ex'):
            stack.enter_context(patch.object(socket.socket, method, side_effect=AssertionError('Network forbidden')))
        stack.enter_context(patch('socket.getaddrinfo', side_effect=AssertionError('DNS forbidden')))
        module = runpy.run_path(str(ROOT / 'backend/app.py'), run_name='llm_factory_diagnostic')
        app = module['create_app']()
        runtime = app.extensions['chat_runtime']
        service, coordinator = runtime['llm'], runtime['coordinator']
        if service is None:
            return {'initialization_stage': 'invalid_configuration', 'service_enabled': False,
                    'disabled_reason_code': 'invalid_configuration'}
        cfg = service.settings
        try:
            importlib.import_module('google.genai')
            sdk = 'PASS'
        except ImportError:
            sdk = 'UNAVAILABLE'
        response = app.test_client().post('/api/chat/conversations', json={
            'external_llm_consent': True, 'synthetic_data_only': True})
        return {'effective_enabled': cfg.enabled, 'service_enabled': cfg.enabled,
            'provider': cfg.provider if cfg.provider == 'gemini' else 'unsupported',
            'model': cfg.model if cfg.model in ('gemini-3.5-flash-lite', 'gemini-2.5-flash-lite') else 'unsupported',
            'api_key_configured': bool(cfg.api_key.strip()), 'sdk_import_status': sdk,
            'adapter_initialized': service._transport is not None,
            'initialization_stage': 'factory_ready_adapter_lazy',
            'service_injected': coordinator is not None and coordinator.chat_llm is service
                and coordinator.explanation_agent.llm_service is service,
            'configuration_source': 'inherited_process_environment' if inherited else 'project_dotenv_or_defaults',
            'dotenv_path': str(ROOT / '.env'), 'python_executable': sys.executable,
            'working_directory': str(Path.cwd()),
            'consent_granted': response.status_code == 201,
            'conversation_external_processing': response.get_json().get('payload', {}).get('external_processing'),
            'disabled_reason_code': 'not_configured' if not cfg.enabled else
                'missing_api_key' if not cfg.api_key.strip() else 'sdk_unavailable' if sdk != 'PASS' else None}


def compare_local():
    # Only the existing public create route. It does not invoke any provider.
    request = Request('http://127.0.0.1:5000/api/chat/conversations',
        data=b'{"external_llm_consent":true,"synthetic_data_only":true}',
        headers={'Content-Type': 'application/json'})
    try:
        with build_opener(ProxyHandler({})).open(request, timeout=4) as response:
            payload = json.load(response)['payload']
            result = {'status': 'PASS', 'external_processing': payload.get('external_processing'),
                'provider': 'gemini' if payload.get('provider') == 'gemini' else 'unsupported',
                'model': payload.get('model') if payload.get('model') in
                    ('gemini-3.5-flash-lite', 'gemini-2.5-flash-lite') else 'unsupported'}
            if os.name == 'nt':
                try:
                    listing = subprocess.run(['netstat.exe', '-ano', '-p', 'tcp'],
                        capture_output=True, text=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
                    pids = sorted({int(match.group(1)) for line in listing.stdout.splitlines()
                        if (match := re.match(r'^\s*TCP\s+127\.0\.0\.1:5000\s+\S+\s+LISTENING\s+(\d+)\s*$', line))})
                    if listing.returncode == 0:
                        result.update(listener_count=len(pids), listener_pids=pids)
                except (OSError, subprocess.TimeoutExpired):
                    pass
            return result
    except Exception:
        return {'status': 'UNAVAILABLE'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compare-local', action='store_true', help='Compare consent metadata from existing loopback port5000; no chat turn/provider call')
    args = parser.parse_args()
    protected = [ROOT / '.env', ROOT / 'start_backend.ps1', ROOT / 'start_evaluation.ps1',
        ROOT / 'start_neo4j.ps1', ROOT / 'scripts/Initialize-TlsEnvironment.ps1',
        *sorted((ROOT / 'outputs').glob('*.json')), *sorted((ROOT / 'outputs').glob('*.png'))]
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in protected if p.is_file()}
    row = {'started_at_utc': datetime.now(timezone.utc).isoformat(), 'factory': inspect_factory(),
        'gemini_generation_requests': 0, 'gemini_token_count_requests': 0}
    if args.compare_local:
        row['existing_listener'] = compare_local()
        row['runtime_mismatch_confirmed'] = (row['existing_listener'].get('status') == 'PASS'
            and row['existing_listener'].get('external_processing') is False
            and row['factory'].get('conversation_external_processing') is True)
    row['protected_files_unchanged'] = all(sha256((ROOT / name).read_bytes()).hexdigest() == value
        for name, value in hashes.items())
    row['protected_file_hashes'] = hashes
    path = ROOT / 'outputs' / f'llm_runtime_diagnostic_{uuid4().hex[:16]}.json'
    with path.open('x', encoding='utf-8') as file:
        json.dump(row, file, ensure_ascii=False, indent=2)
    print(json.dumps({'evidence': str(path.relative_to(ROOT)), 'factory': row['factory'],
        'existing_listener': row.get('existing_listener'),
        'runtime_mismatch_confirmed': row.get('runtime_mismatch_confirmed'),
        'gemini_generation_requests': 0, 'gemini_token_count_requests': 0,
        'protected_files_unchanged': row['protected_files_unchanged']}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
