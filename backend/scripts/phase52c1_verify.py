"""Capture synthetic regression evidence; never invokes migration writes or Gemini."""
import json
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]


def main():
    kg = ['test_kg_phase2', 'test_kg_nutrition_patch', 'test_kg_p0_expanded',
          'test_kg_p1_expanded', 'test_kg_retrieval_v2', 'test_neo4j_tls_diagnostic']
    guarded = ("import sys,unittest; from unittest.mock import patch; from contextlib import ExitStack; "
               "sys.path[:0]=['backend','backend/tests']; stack=ExitStack(); "
               "stack.enter_context(patch('dotenv.load_dotenv',return_value=False)); "
               "stack.enter_context(patch('socket.socket.connect',side_effect=AssertionError('Offline'))); "
               "stack.enter_context(patch('socket.socket.connect_ex',side_effect=AssertionError('Offline'))); "
               "result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromNames(%r)); "
               "stack.close(); sys.exit(not result.wasSuccessful())") % kg
    commands = [
        ('backend', ['backend/scripts/check_chat_backend.py']),
        ('kg_readonly_diagnostic', ['-c', guarded]),
        ('tls_bootstrap', ['-m', 'unittest', 'discover', '-s', 'backend/tests', '-p', 'test_tls_bootstrap.py']),
        ('seed_check', ['backend/scripts/build_kg_seed.py', '--check']),
        ('default_migration_dry_run', ['backend/scripts/phase52_migrate.py']),
    ]
    checks = []
    for name, args in commands:
        cmd = [sys.executable, '-X', 'utf8', '-B', *args]
        result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', timeout=180)
        checks.append({'name': name, 'command': args, 'exit_code': result.returncode,
                       'stdout': result.stdout, 'stderr': result.stderr})
        print(name, 'PASS' if result.returncode == 0 else 'FAIL', flush=True)
    target = ROOT / 'outputs' / ('phase52c1_checks_' + uuid4().hex[:12] + '.json')
    evidence = {'scope': 'Offline synthetic/mock tests; TLS uses existing Windows test harness; no real migration transaction',
                'generation_calls': 0, 'count_calls': 0, 'aura_writes': 0, 'checks': checks,
                'not_run': ['real Neo4j apply/rollback', 'real database restore', 'Aura snapshot/restore',
                            'frontend browser/build (no UI change)', 'Gemini live acceptance (remains BLOCKED)']}
    with target.open('x', encoding='utf-8') as file:
        json.dump(evidence, file, ensure_ascii=False, indent=2)
    print(target.relative_to(ROOT))
    return 0 if all(c['exit_code'] == 0 for c in checks) else 1


if __name__ == '__main__':
    raise SystemExit(main())
