"""Fixed fictional fixtures; captures real temporary SQLite/API persistence only."""
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'backend/tests')]
from test_original_messages import sql_originals
from test_phase47_history import HistoryTests
from test_predeployment_hotfix import LECTURER


def evaluate(mock):
    h = HistoryTests(); h.setUp()
    h.base.llm.settings = replace(h.base.llm.settings, enabled=mock)
    rows = []
    try:
        for text in LECTURER:
            response = h.send(text)
            assert response.status_code == 200
            p = response.get_json()['payload']
            assert p['user_message_display'] == text
            rows.append({'submitted': text, 'reply': p})
        persisted = sql_originals(h)
        expected = LECTURER[:]
        assert [row['text'] for row in persisted['rows']] == expected
        h.factory()
        resumed = h.client.post('/api/chat/conversations/' + h.handle['conversation_id'] + '/resume', json={}, headers=h.headers).get_json()['payload']
        assert [m['text'] for m in resumed['messages'] if m['role'] == 'user'] == expected
        after = sql_originals(h)
        assert persisted == after
        payloads = h.base.transport.calls
        for forbidden in ('Quế', 'subject_display_labels', 'subject_aliases'):
            assert forbidden not in json.dumps(payloads, ensure_ascii=False)
        assert not h.base.dl.calls
        return {'mode': 'MOCK_LLM_BASELINE_FIXTURE' if mock else 'LLM_DISABLED_BASELINE_FIXTURE',
                'turns': rows, 'sqlite_before_restart': persisted, 'sqlite_after_restart': after,
                'restored_messages': resumed['messages'], 'mock_provider_payloads': payloads,
                'exact_originals_in_SQLite_API_resume': True, 'gemini_calls': 0, 'Aura_writes': 0}
    finally:
        h.doCleanups()


def main():
    output = ROOT / 'outputs' / ('original_messages_evaluation_' + uuid4().hex[:12])
    output.mkdir()
    with patch.dict(os.environ, {'LLM_ENABLED': 'false'}):
        results = [evaluate(False), evaluate(True)]
    (output / 'sqlite_api_provider_evidence.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf8')
    lines = ['# Original messages revision — synthetic offline evidence', '']
    for result in results:
        lines += ['## ' + result['mode'], '']
        for row in result['turns']:
            lines += [row['submitted'], '', row['reply']['answer'], '']
        lines += ['Exact SQLite/API/restart/resume: PASS; Gemini calls=0; Aura writes=0.', '']
    (output / 'transcripts.md').write_text('\n'.join(lines), encoding='utf8')
    print(output.relative_to(ROOT))


if __name__ == '__main__':
    main()
