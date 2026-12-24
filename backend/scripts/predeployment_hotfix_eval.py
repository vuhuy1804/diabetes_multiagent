"""Offline-only synthetic transcript capture; never connects to provider/Aura."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'backend/tests')]
from test_predeployment_hotfix import run_scenario, LECTURER, TURNS


def main():
    target = ROOT / 'outputs' / ('hotfix_evaluation_' + uuid4().hex[:12])
    target.mkdir()
    results = {'scope': 'SYNTHETIC_OFFLINE_ONLY', 'historical_filtering_root_cause': 'UNKNOWN',
               'gemini_generation': 0, 'gemini_count': 0, 'aura_writes': 0, 'modes': {}}
    with ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, {'LLM_ENABLED': 'false'}))
        stack.enter_context(patch('dotenv.load_dotenv', return_value=False))
        for name in ('socket.socket.connect', 'socket.socket.connect_ex', 'socket.getaddrinfo'):
            stack.enter_context(patch(name, side_effect=AssertionError('Offline only')))
        for candidate in (False, True):
            for mock in (False, True):
                label = ('candidate_v2' if candidate else 'baseline') + ('_mock' if mock else '_disabled')
                results['modes'][label] = {}
                for scenario, turns in [('lecturer', LECTURER), ('original_seven', TURNS)]:
                    rows, payloads = run_scenario(turns, candidate, mock)
                    results['modes'][label][scenario] = {'turns': rows, 'mock_payloads': payloads}
                if mock:
                    rows, payloads = run_scenario(LECTURER[:2], candidate, True, {'segments': [
                        {'kind': 'kg', 'text': 'Bạn chắc chắn mắc bệnh tiểu đường.', 'support_ids': ['f11']},
                        {'kind': 'general', 'text': 'Người được hỏi có triệu chứng gì?', 'support_ids': []}]})
                    results['modes'][label]['filtered_mock'] = {'turns': rows, 'mock_payloads': payloads}
    (target / 'evaluation.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf8')
    lines = ['# Hotfix — synthetic offline transcripts', '', 'Không phải live Aura/Gemini hoặc clinical acceptance.', '']
    for mode, scenarios in results['modes'].items():
        lines += ['## ' + mode, '']
        for scenario, result in scenarios.items():
            lines += ['### ' + scenario, '']
            for i, row in enumerate(result['turns'], 1):
                p = row['final']
                lines += [f"T{i} — {row['user']}", '', p['answer'], '',
                          f"Intent={p['intent']}; sources={[s['fact_id'] for s in p['sources']]}; subject={row['subject']}; objective={row['objective']}", '']
    (target / 'transcripts.md').write_text('\n'.join(lines), encoding='utf8')
    print(target.relative_to(ROOT))


if __name__ == '__main__':
    main()
