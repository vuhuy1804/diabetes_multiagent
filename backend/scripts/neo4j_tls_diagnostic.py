"""Read-only Aura diagnostics. Separate workers, verified TLS only, no Gemini calls."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import inspect
import json
import logging
import os
from pathlib import Path
import socket
import ssl
import subprocess
import sys
from time import perf_counter
from urllib.parse import urlsplit
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
TLS_ENV = ('SSL_CERT_FILE', 'SSL_CERT_DIR', 'SSLKEYLOGFILE', 'REQUESTS_CA_BUNDLE',
           'CURL_CA_BUNDLE', 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY')
CONFIG = ('NEO4J_URI', 'NEO4J_USER', 'NEO4J_USERNAME', 'NEO4J_PASSWORD', 'NEO4J_DATABASE')


def exception_metadata(error):
    rows, seen, stack = [], set(), [error]
    messages = {'self-signed certificate in certificate chain', 'self-signed certificate',
                'unable to get local issuer certificate', 'certificate has expired',
                'unable to verify the first certificate', 'certificate is not yet valid'}
    while stack:
        current = stack.pop()
        if id(current) in seen:
            continue
        seen.add(id(current))
        code = getattr(current, 'code', None)
        row = {'class': type(current).__name__}
        if isinstance(code, str) and code.startswith('Neo.') and len(code) < 120:
            row['code'] = code
        if isinstance(current, ssl.SSLCertVerificationError):
            row['certificate_verify_code'] = getattr(current, 'verify_code', None)
            message = getattr(current, 'verify_message', '')
            row['certificate_verify_message'] = message if message in messages else 'not_allowlisted'
        if isinstance(current, OSError):
            row['errno'] = current.errno
            row['winerror'] = getattr(current, 'winerror', None)
        rows.append(row)
        stack += [item for item in (current.__cause__, current.__context__) if isinstance(item, Exception)]
        stack += [item for item in getattr(current, 'exceptions', ()) if isinstance(item, Exception)]
    return rows


def endpoint_metadata(uri):
    parts = urlsplit(uri)
    return {'scheme': parts.scheme, 'hostname': parts.hostname, 'port': parts.port or 7687,
            'userinfo_present': parts.username is not None or parts.password is not None,
            'query_present': bool(parts.query), 'path_present': bool(parts.path.strip('/'))}


def context_metadata(context):
    return {'class': type(context).__module__ + '.' + type(context).__qualname__,
            'verify_mode': int(context.verify_mode), 'check_hostname': context.check_hostname,
            'minimum_version': context.minimum_version.name, 'verify_flags': int(context.verify_flags),
            'store_stats': context.cert_store_stats(), 'key_logging_enabled': bool(context.keylog_filename)}


def require_verified_context(context):
    if context.verify_mode != ssl.CERT_REQUIRED or not context.check_hostname or context.keylog_filename:
        raise ValueError('Diagnostic requires certificate/hostname verification and no key logging')


def certificate_metadata(info, der):
    return {key: info.get(key) for key in ('subject', 'issuer', 'notBefore', 'notAfter', 'subjectAltName')} | {
        'sha256_fingerprint': sha256(der).hexdigest()}


def verified_tls_probe(host, port, context):
    require_verified_context(context)
    row = {'context': context_metadata(context)}
    started = perf_counter()
    try:
        with socket.create_connection((host, port), timeout=5) as raw:
            row['tcp'] = 'PASS'
            with context.wrap_socket(raw, server_hostname=host) as secured:
                row.update(status='PASS', protocol=secured.version(),
                    leaf=certificate_metadata(secured.getpeercert(), secured.getpeercert(binary_form=True)))
                # Public 3.13 chain is DER; private get_info is metadata-only and optional.
                chain = secured.get_verified_chain() if hasattr(secured, 'get_verified_chain') else []
                info = secured._sslobj.get_verified_chain() if hasattr(secured._sslobj, 'get_verified_chain') else []
                row['verified_chain'] = [certificate_metadata(info[i].get_info() if i < len(info) else {}, der)
                                         for i, der in enumerate(chain)]
    except Exception as error:
        row.update(status='BLOCKED', exception_chain=exception_metadata(error),
                   certificate_collection='Unavailable: verified handshake failed; verification was not disabled')
    row['latency_ms'] = round((perf_counter() - started) * 1000, 3)
    return row


def runtime_metadata(before, repo):
    from importlib.metadata import version
    from dotenv import dotenv_values
    values = dotenv_values(ROOT / '.env')
    inherited = {key: {'present_before_dotenv': bool(before.get(key)),
                      'present_in_dotenv': bool(values.get(key)),
                      'matches_dotenv_when_both_present': before[key] == values[key]
                      if key in before and values.get(key) is not None else None} for key in CONFIG}
    return {'python': sys.executable, 'python_version': sys.version, 'openssl': ssl.OPENSSL_VERSION,
        'cwd': str(Path.cwd()), 'sys_path': sys.path, 'neo4j_version': version('neo4j'),
        'certifi_version': version('certifi'), 'endpoint': endpoint_metadata(repo.uri), 'database': repo.database,
        'environment_presence_before_dotenv': {key: bool(before.get(key)) for key in TLS_ENV},
        'environment_presence_after_dotenv': {key: bool(os.getenv(key)) for key in TLS_ENV},
        'config_precedence': inherited, 'configuration_present': bool(repo.uri and repo.user and repo.password),
        'factory': type(repo).__module__ + '.' + type(repo).__qualname__,
        'factory_source_sha256': sha256(inspect.getsource(type(repo)._get_driver).encode()).hexdigest(),
        'dotenv_override': False, 'credentials_persisted': False}


def driver_metadata(repo):
    driver = repo._get_driver()
    pool = driver._pool
    config = pool.pool_config
    context = config.get_ssl_context()
    require_verified_context(context)
    return {'driver_class': type(driver).__name__, 'encrypted': config.encrypted,
        'trusted_certificates': type(config.trusted_certificates).__name__,
        'custom_ssl_context': config.ssl_context is not None,
        'connection_timeout': config.connection_timeout,
        'connection_acquisition_timeout': driver._default_workspace_config.connection_acquisition_timeout,
        'max_pool_size': config.max_connection_pool_size,
        'ssl_context': context_metadata(context),
        'ssl_factory_source_sha256': sha256(inspect.getsource(type(config).get_ssl_context).encode()).hexdigest()}


def _run_worker(mode):
    before = {key: os.environ[key] for key in (*CONFIG, *TLS_ENV) if key in os.environ}
    if os.getenv('SSLKEYLOGFILE'):
        return {'status': 'BLOCKED', 'reason': 'key_logging_environment_present_no_connections_attempted'}
    logging.disable(logging.CRITICAL)
    from dotenv import load_dotenv
    if mode == 'application':
        # Match python backend/app.py import order without launching a server/health/DL.
        import app
        app.create_app()
        from api.routes import _kg_repo as repo, _kg_service as service, _kg_agent as agent
    else:
        # Exact same repository initialization as chat_quality_eval.main -> preflight.
        load_dotenv(ROOT / '.env', override=False)
        from services.neo4j_service import Neo4jKnowledgeRepository
        repo = Neo4jKnowledgeRepository()
        from services.knowledge_service import KnowledgeRetrievalService
        from agents.kg_rag_agent import KGRAGAgent
        service = KnowledgeRetrievalService(repo)
        agent = KGRAGAgent(service)
    row = {'mode': mode, 'runtime': runtime_metadata(before, repo), 'gemini_generation_requests': 0,
           'gemini_token_count_requests': 0, 'started_at_utc': datetime.now(timezone.utc).isoformat()}
    if os.getenv('SSLKEYLOGFILE'):
        repo.close()
        return row | {'status': 'BLOCKED', 'reason': 'key_logging_environment_present_no_connections_attempted'}
    try:
        row['driver'] = driver_metadata(repo)
        if mode == 'tls':
            import certifi
            endpoint = row['runtime']['endpoint']
            host, port = endpoint['hostname'], endpoint['port']
            try:
                resolved = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
                row['dns'] = {'status': 'PASS', 'addresses': sorted({record[4][0] for record in resolved})}
            except OSError as error:
                row['dns'] = {'status': 'BLOCKED', 'exception_chain': exception_metadata(error)}
                return row | {'status': 'BLOCKED'}
            contexts = {'python_default': ssl.create_default_context(),
                'certifi_only': ssl.create_default_context(cafile=certifi.where()),
                'neo4j_actual': repo._get_driver()._pool.pool_config.get_ssl_context()}
            row['tls'] = {name: verified_tls_probe(host, port, context) for name, context in contexts.items()}
            trusted = {name: {sha256(der).hexdigest() for der in context.get_ca_certs(binary_form=True)}
                       for name, context in contexts.items()}
            for outcome in row['tls'].values():
                chain = outcome.get('verified_chain', [])
                if chain:
                    last = chain[-1]['sha256_fingerprint']
                    outcome['last_verified_chain_cert_in_ca_sets'] = {name: last in fingerprints for name, fingerprints in trusted.items()}
            row['status'] = 'PASS' if all(item['status'] == 'PASS' for item in row['tls'].values()) else 'PARTIAL'
        else:
            row['driver_initially_fresh'] = True
            calls = []
            original = repo._read
            def observed_read(query, params=None):
                result = original(query, params)
                calls.append({'rows': len(result), 'fact_ids': [item['fact_id'] for item in result if isinstance(item.get('fact_id'), str)]})
                return result
            repo._read = observed_read
            repo.verify_connectivity()
            row['connectivity'] = 'PASS'
            row['read_only_query'] = original('RETURN 1 AS connection_test')
            try:
                row['server_database'] = original('CALL db.info() YIELD name RETURN name')
            except Exception as error:
                row['server_database'] = {'status': 'PARTIAL', 'exception_chain': exception_metadata(error)}
            response = agent.run(request_id=str(uuid4()), question='Tiểu đường type 2 là gì?')
            row['retrieval'] = {'agent_status': response.status, 'fact_ids': [item['fact_id'] for item in response.evidence],
                'response_kind': response.payload.get('response_kind'), 'evidence_count': len(response.evidence),
                'service_class': type(service).__name__, 'repository_is_same': service.repository is repo}
            row['f05'] = original('MATCH (f:Fact {id: $fact_id})-[:SUPPORTED_BY]->(s:Source) RETURN f.id AS fact_id, f.text AS text, s.id AS source_id, s.title AS source_title LIMIT 2', {'fact_id': 'f05'})
            row['observed_repository_reads'] = calls
            row['status'] = 'PASS' if response.status == 'ok' and response.evidence else 'PARTIAL'
    except Exception as error:
        row.update(status='BLOCKED', exception_chain=exception_metadata(error))
    finally:
        repo.close()
    return row


def run_worker(mode):
    from unittest.mock import patch
    # Guards only this diagnostic process; no production method/source is changed.
    with patch('services.llm_service.LLMService.generate', side_effect=RuntimeError('Gemini forbidden in TLS diagnostics')), \
         patch('services.llm_service.GeminiProvider.generate', side_effect=RuntimeError('Gemini forbidden in TLS diagnostics')):
        return _run_worker(mode)


def artifact_hashes():
    names = set()
    for pattern in ('phase46*.json', 'phase46*.png', 'neo4j_*diagnostic*.json', 'neo4j_*comparison*.json', 'neo4j_*review*.json'):
        names.update((ROOT / 'outputs').glob(pattern))
    return {path.name: sha256(path.read_bytes()).hexdigest() for path in names}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker', choices=('tls', 'application', 'evaluation'))
    args = parser.parse_args()
    if args.worker:
        try:
            data = run_worker(args.worker)
        except Exception as error:
            data = {'status': 'BLOCKED', 'exception_chain': exception_metadata(error)}
        print(json.dumps(data, ensure_ascii=True))
        return 0
    run_id = uuid4().hex[:16]
    before = artifact_hashes()
    config = ROOT / '.env'
    env_hash = sha256(config.read_bytes()).hexdigest() if config.exists() else None
    results = {}
    for mode in ('tls', 'application', 'evaluation'):
        try:
            completed = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--worker', mode],
                cwd=ROOT, capture_output=True, text=True, encoding='utf-8', timeout=55)
            # Never echo raw stdout/stderr on an unexpected failure.
            results[mode] = json.loads(completed.stdout) if completed.returncode == 0 else {'status': 'BLOCKED', 'reason': 'worker_exit', 'exit_code': completed.returncode}
        except subprocess.TimeoutExpired:
            results[mode] = {'status': 'BLOCKED', 'reason': 'worker_timeout'}
        except (ValueError, OSError) as error:
            results[mode] = {'status': 'BLOCKED', 'exception_chain': exception_metadata(error)}
    unchanged = before == {name: sha256((ROOT / 'outputs' / name).read_bytes()).hexdigest() for name in before}
    report = {'run_id': run_id, 'execution_environment': 'diagnostic host; compare separately with user-supplied Windows observations',
        'operation_limits': {'raw_tls_handshakes': 3, 'driver_paths': 2, 'retry_loops': 0},
        'gemini_generation_requests': 0, 'gemini_token_count_requests': 0,
        'env_unchanged': env_hash == (sha256(config.read_bytes()).hexdigest() if config.exists() else None),
        'previous_evidence_unchanged': unchanged, 'workers': results}
    path = ROOT / 'outputs' / f'neo4j_tls_diagnostic_{run_id}.json'
    with path.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=True, indent=2)
    print(json.dumps({'artifact': str(path.relative_to(ROOT)), 'statuses': {key: value.get('status') for key, value in results.items()},
        'env_unchanged': report['env_unchanged'], 'previous_evidence_unchanged': unchanged,
        'gemini_generation_requests': 0, 'gemini_token_count_requests': 0}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
