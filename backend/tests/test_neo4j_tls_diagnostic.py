import importlib.util
import json
from pathlib import Path
import ssl
import unittest
from unittest.mock import Mock, patch

SPEC = importlib.util.spec_from_file_location('neo4j_tls_diag', Path(__file__).parents[1] / 'scripts/neo4j_tls_diagnostic.py')
diag = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(diag)


class Neo4jTLSDiagnosticTests(unittest.TestCase):
    def test_endpoint_does_not_emit_uri_credentials(self):
        result = diag.endpoint_metadata('neo4j+s://private_user:private_password@example.test:7687')
        self.assertTrue(result['userinfo_present'])
        self.assertEqual(result['hostname'], 'example.test')
        self.assertNotIn('private_', json.dumps(result))

    def test_nested_tls_errors_only_emit_allowlisted_metadata(self):
        error = ssl.SSLCertVerificationError('PRIVATE_MESSAGE')
        error.verify_code = 19
        error.verify_message = 'self-signed certificate in certificate chain'
        result = diag.exception_metadata(ExceptionGroup('PRIVATE_GROUP', [error]))
        self.assertEqual(result[-1]['certificate_verify_code'], 19)
        self.assertEqual(result[-1]['certificate_verify_message'], error.verify_message)
        self.assertNotIn('PRIVATE_', json.dumps(result))

    def test_tls_security_gate_runs_before_network(self):
        context = Mock(verify_mode=ssl.CERT_REQUIRED, check_hostname=False, keylog_filename=None)
        with patch.object(diag.socket, 'create_connection') as connection:
            with self.assertRaises(ValueError):
                diag.verified_tls_probe('example.test', 7687, context)
        connection.assert_not_called()

    def test_key_logging_environment_prevents_connections(self):
        with patch.dict(diag.os.environ, {'SSLKEYLOGFILE': 'PRIVATE_FILE'}), patch.object(diag.socket, 'create_connection') as connection:
            result = diag.run_worker('tls')
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertNotIn('PRIVATE_', json.dumps(result))
        connection.assert_not_called()

    def test_actual_driver_configuration_is_verified_and_lazy(self):
        import sys
        sys.path.insert(0, str(Path(__file__).parents[1]))
        from services.neo4j_service import Neo4jKnowledgeRepository
        with patch('services.neo4j_service.load_dotenv'), patch.dict('os.environ',
                {'NEO4J_URI': 'neo4j+s://example.test', 'NEO4J_USER': 'synthetic', 'NEO4J_PASSWORD': 'synthetic', 'SSLKEYLOGFILE': ''}):
            repo = Neo4jKnowledgeRepository()
            try:
                with patch.object(diag.socket, 'create_connection', side_effect=AssertionError('Network forbidden')):
                    result = diag.driver_metadata(repo)
                self.assertTrue(result['encrypted'])
                self.assertEqual(result['trusted_certificates'], 'TrustSystemCAs')
                self.assertTrue(result['ssl_context']['check_hostname'])
                self.assertEqual(result['ssl_context']['verify_mode'], int(ssl.CERT_REQUIRED))
                self.assertFalse(result['custom_ssl_context'])
            finally:
                repo.close()
