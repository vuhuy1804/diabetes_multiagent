"""Regression/quality mock đến G4.5; không .env, cloud/model/Neo4j hoặc audit DB thật."""
from contextlib import ExitStack
import argparse
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
UNIT_MODULES = ['test_chat_backend', 'test_llm_runtime_activation', 'test_phase47_intelligence', 'test_phase47_history', 'test_phase47_refinement', 'test_phase51_composition', 'test_phase52_knowledge', 'test_phase52_migration', 'test_conversation_quality', 'test_response_quality', 'test_gemini_live_smoke', 'test_conversation_store',
    'test_chat_patient_context', 'test_chat_context', 'test_llm_service', 'test_llm_legacy_compatibility',
    'test_contracts', 'test_patient_data_phase3', 'test_coordinator_phase5',
    'test_explanation_phase6', 'test_report_workflow_phase6']
API_MODULES = ['test_api', 'test_unicode_api', 'test_patient_data_api_phase3',
    'test_rule_based_api_phase4', 'test_coordinator_api_phase5',
    'test_explanation_api_phase6', 'test_monitoring_api_phase8']
UNIT_MODULES += ['test_predeployment_hotfix', 'test_phase52_preflight', 'test_original_messages']
UNIT_MODULES += ['test_final_limited_fix']


def main(*, quality_only=False):
    sys.path.insert(0, str(ROOT / 'backend'))
    sys.path.insert(0, str(ROOT / 'backend/tests'))
    target = (ROOT / 'outputs/chat_test_tmp').resolve()
    if ROOT not in target.parents:
        raise RuntimeError('Test directory outside workspace')
    target.mkdir(parents=True, exist_ok=True)
    previous_temp = tempfile.tempdir
    tempfile.tempdir = str(target)
    try:
        with ExitStack() as stack:
            stack.enter_context(patch('dotenv.load_dotenv', return_value=False))
            stack.enter_context(patch('socket.socket.connect', side_effect=AssertionError('Network forbidden in mock tests')))
            temp = stack.enter_context(tempfile.TemporaryDirectory(dir=target))
            from api import routes
            from agents.monitoring_agent import MonitoringAgent
            from monitoring.audit_repository import AuditRepository
            stack.enter_context(patch.object(routes, '_monitor_agent', MonitoringAgent(AuditRepository(Path(temp) / 'audit.sqlite3'))))
            stack.enter_context(patch.object(routes._dl_service, 'readiness', return_value='ready'))
            stack.enter_context(patch.object(routes._kg_service, 'readiness', return_value='not_configured'))
            modules = ['test_conversation_quality'] if quality_only else UNIT_MODULES + API_MODULES
            result = unittest.TextTestRunner(verbosity=1).run(
                unittest.defaultTestLoader.loadTestsFromNames(modules))
            print('RESULT tests=%s failures=%s errors=%s skipped=%s' % (
                result.testsRun, len(result.failures), len(result.errors), len(result.skipped)))
            return 0 if result.wasSuccessful() else 1
    finally:
        tempfile.tempdir = previous_temp


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--quality-only', action='store_true', help='Synthetic conversation quality mocks only')
    sys.exit(main(quality_only=parser.parse_args().quality_only))
