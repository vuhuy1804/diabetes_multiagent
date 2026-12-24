"""Evaluation harness guard tests only; never import .env or contact a provider."""
import json
from pathlib import Path
import socket
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
from scripts.phase51_live_acceptance import Ledger, client_factory, execute, mark_started
from services.llm_service import LLMError


class LedgerTests(unittest.TestCase):
    def setUp(self):
        handle = patch.object(socket.socket, 'connect', side_effect=AssertionError('Network forbidden'))
        handle.start(); self.addCleanup(handle.stop)
        temp = tempfile.TemporaryDirectory(dir=ROOT / 'outputs'); self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'ledger.json'
        self.data = {'generation_requests': 0, 'count_requests': 0, 'request_halted': False, 'requests': []}
        self.ledger = Ledger(self.path, self.data); self.row = {'turn': 1}
        self.ledger.persist()

    def test_reservation_is_durable_before_operation(self):
        def operation(**params):
            saved = json.loads(self.path.read_text(encoding='utf-8'))
            self.assertEqual(saved['count_requests'], 1)
            self.assertEqual(saved['requests'][0]['status'], 'RESERVED_BEFORE_DISPATCH')
            self.assertTrue(self.ledger.journal.read_text().strip())
            return SimpleNamespace(total_tokens=12)
        self.ledger.invoke('count', self.row, operation, {})
        self.assertEqual(self.row['provider_count_tokens'], 12)

    def test_failed_request_charged_and_halts_all_further_calls(self):
        class Failure(Exception):
            code = 503
        operation = Mock(side_effect=Failure('DO_NOT_CAPTURE_RAW_BODY'))
        with self.assertRaises(Failure): self.ledger.invoke('generation', self.row, operation, {})
        self.assertEqual(self.data['generation_requests'], 1)
        with self.assertRaises(LLMError): self.ledger.invoke('count', self.row, operation, {})
        self.assertEqual(operation.call_count, 1)
        self.assertNotIn('DO_NOT_CAPTURE', self.path.read_text())

    def test_generation_cap_cannot_be_raised_by_ledger_metadata(self):
        self.data.update(generation_requests=7, generation_limit=999)
        operation = Mock()
        with self.assertRaises(LLMError): self.ledger.invoke('generation', self.row, operation, {})
        operation.assert_not_called()

    def test_count_cap_cannot_be_raised_by_ledger_metadata(self):
        self.data.update(count_requests=7, count_limit=999)
        operation = Mock()
        with self.assertRaises(LLMError): self.ledger.invoke('count', self.row, operation, {})
        operation.assert_not_called()

    def test_client_retry_must_remain_one_attempt(self):
        factory = Mock()
        create = client_factory(self.ledger, self.row, factory)
        with self.assertRaises(LLMError):
            create(vertexai=False, http_options=SimpleNamespace(retry_options=SimpleNamespace(attempts=2)))
        factory.assert_not_called()

    def test_no_execution_without_free_tier_attestation(self):
        with self.assertRaises(ValueError): execute(self.path, False)
        self.assertEqual(self.data['generation_requests'], 0)

    def test_started_marker_prevents_reexecution(self):
        mark_started(self.path)
        with self.assertRaises(FileExistsError): mark_started(self.path)


if __name__ == '__main__': unittest.main()
