"""Exercise the actual Windows PowerShell helper/launchers without networking."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import ctypes

ROOT = Path(__file__).resolve().parents[2]


def ps(value):
    return "'" + str(value).replace("'", "''") + "'"


@unittest.skipUnless(os.name == 'nt', 'Windows PowerShell launcher contract')
class TlsBootstrapTests(unittest.TestCase):
    def setUp(self):
        self.work = Path(tempfile.mkdtemp(prefix='tls_unicode_đường dẫn ', dir=ROOT / 'outputs'))
        (self.work / 'scripts').mkdir()
        (self.work / 'backend/scripts').mkdir(parents=True)
        for name in ('start_backend.ps1', 'start_evaluation.ps1', 'start_neo4j.ps1',
                     'scripts/Initialize-TlsEnvironment.ps1'):
            shutil.copyfile(ROOT / name, self.work / name)
        self.env = os.environ.copy()
        for key in ('SSL_CERT_FILE', 'SSLKEYLOGFILE', 'PYTHONPATH'):
            self.env.pop(key, None)
        self.record = self.work / 'calls.jsonl'
        self.env['TLS_TEST_RECORD'] = str(self.record)
        stub = ('import json,os,sys\n'
                'with open(os.environ["TLS_TEST_RECORD"], "a", encoding="utf-8") as f:\n'
                ' f.write(json.dumps({"args":sys.argv,"ca":os.getenv("SSL_CERT_FILE")})+"\\n")\n'
                'sys.exit(int(os.getenv("TLS_TEST_EXIT", "0")))\n')
        for entry in ('backend/app.py', 'backend/scripts/neo4j_cli.py',
                      'backend/scripts/chat_quality_eval.py', 'backend/scripts/neo4j_tls_diagnostic.py',
                      'backend/scripts/verify_neo4j_tls_bootstrap.py'):
            (self.work / entry).write_text(stub, encoding='utf-8')

    def run_ps(self, body):
        script = self.work / 'test.ps1'
        script.write_text("$ErrorActionPreference='Stop'\n[Console]::OutputEncoding=[Text.Encoding]::UTF8\n" + body,
                          encoding='utf-8-sig')
        return subprocess.run(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(script)],
                              cwd=self.work, env=self.env, capture_output=True, encoding='utf-8', timeout=30)

    def tearDown(self):
        target = self.work.resolve()
        if target.parent != (ROOT / 'outputs').resolve() or not target.name.startswith('tls_unicode_'):
            raise RuntimeError('Refusing cleanup outside this test fixture')
        shutil.rmtree(target)

    def helper(self, action, policy='Preserve'):
        return (f'. {ps(self.work / "scripts/Initialize-TlsEnvironment.ps1")}\n'
                f'Invoke-WithProjectTlsEnvironment -ProjectRoot {ps(self.work)} '
                f'-PythonExecutable {ps(sys.executable)} -TlsPolicy {policy} -Action {{ {action} }}\n')

    def calls(self):
        return [json.loads(line) for line in self.record.read_text(encoding='utf-8').splitlines()]

    def test_restore_absent_success_and_scopes(self):
        body = "$u=[Environment]::GetEnvironmentVariable('SSL_CERT_FILE','User'); $m=[Environment]::GetEnvironmentVariable('SSL_CERT_FILE','Machine')\n"
        body += self.helper("param($p,$r,$t) if (-not (Test-Path -LiteralPath $env:SSL_CERT_FILE)) {throw 'CA missing'}")
        body += "if (Test-Path Env:SSL_CERT_FILE) {throw 'leak'}; if ($u -cne [Environment]::GetEnvironmentVariable('SSL_CERT_FILE','User') -or $m -cne [Environment]::GetEnvironmentVariable('SSL_CERT_FILE','Machine')) {throw 'scope changed'}"
        result = self.run_ps(body)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_restore_custom_after_throw_and_explicit_override(self):
        self.env['SSL_CERT_FILE'] = 'custom configuration sentinel'
        body = 'try {\n' + self.helper("throw 'expected'", 'Certifi') + "} catch {}\nif ($env:SSL_CERT_FILE -cne 'custom configuration sentinel') {throw 'leak'}"
        self.assertEqual(self.run_ps(body).returncode, 0)

    def test_restore_existing_empty_value(self):
        self.env['SSL_CERT_FILE'] = ''
        body = "if (-not [Environment]::GetEnvironmentVariables('Process').Contains('SSL_CERT_FILE')) {throw 'fixture absent'}\n"
        body += self.helper("param($p,$r,$t) if ($t.source -ne 'certifi') {throw 'wrong policy'}")
        body += "if (-not [Environment]::GetEnvironmentVariables('Process').Contains('SSL_CERT_FILE') -or $env:SSL_CERT_FILE -ne '') {throw 'empty state lost'}"
        result = self.run_ps(body)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_preserve_valid_custom_bundle(self):
        import certifi
        bundle = self.work / 'custom CA đường dẫn.pem'
        shutil.copyfile(certifi.where(), bundle)
        self.env['SSL_CERT_FILE'] = str(bundle)
        result = self.run_ps(self.helper("param($p,$r,$t) if ($t.source -ne 'existing') {throw 'overwritten'}"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_custom_ca_fails_without_fallback(self):
        self.env['SSL_CERT_FILE'] = str(self.work / 'missing.pem')
        result = self.run_ps(self.helper("throw 'action must not run'"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('ca_bundle_unreadable_or_missing', result.stderr)

    def test_invalid_ca_fails(self):
        bundle = self.work / 'invalid.pem'
        bundle.write_text('not a CA')
        self.env['SSL_CERT_FILE'] = str(bundle)
        result = self.run_ps(self.helper("throw 'action must not run'"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('ca_bundle_cannot_be_loaded', result.stderr)

    def test_directory_ca_fails(self):
        self.env['SSL_CERT_FILE'] = str(self.work)
        result = self.run_ps(self.helper("throw 'action must not run'"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('ca_bundle_not_file', result.stderr)

    def test_certifi_import_failure(self):
        (self.work / 'certifi.py').write_text("raise ImportError('test')")
        result = self.run_ps(self.helper("throw 'action must not run'"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('certifi_import_failed', result.stderr)

    def test_eval_exact_arguments_and_exit(self):
        args = ['--preflight-only', '--round-two', '--preflight-evidence', 'outputs/đường dẫn "quoted".json', '', 'trailing slash \\', '$literal']
        self.env['TLS_TEST_EXIT'] = '7'
        body = f'& {ps(self.work / "start_evaluation.ps1")} -PythonExecutable {ps(sys.executable)} ' + ' '.join(map(ps, args)) + '\nexit $LASTEXITCODE'
        result = self.run_ps(body)
        self.assertEqual(result.returncode, 7, result.stdout + result.stderr)
        self.assertEqual(self.calls()[0]['args'][1:], args)
        self.assertTrue(self.calls()[0]['ca'])

    def test_unreadable_ca(self):
        import certifi
        bundle = self.work / 'locked.pem'
        shutil.copyfile(certifi.where(), bundle)
        self.env['SSL_CERT_FILE'] = str(bundle)
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.CreateFileW.restype = ctypes.c_void_p
        kernel.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_ulong, ctypes.c_ulong,
                                     ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        handle = kernel.CreateFileW(str(bundle), 0x80000000, 0, None, 3, 0x80, None)
        self.assertNotEqual(handle, ctypes.c_void_p(-1).value)
        try:
            result = self.run_ps(self.helper("throw 'action must not run'"))
        finally:
            kernel.CloseHandle(handle)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('ca_bundle_unreadable_or_missing', result.stderr)

    def test_missing_interpreter(self):
        result = self.run_ps(f'& {ps(self.work / "start_backend.ps1")} -PythonExecutable missing.exe\nexit $LASTEXITCODE')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.record.exists())

    def test_child_nonzero_restores_environment(self):
        self.env['TLS_TEST_EXIT'] = '11'
        body = f'& {ps(self.work / "start_evaluation.ps1")} -PythonExecutable {ps(sys.executable)} --preflight-only\n'
        body += "if ($LASTEXITCODE -ne 11 -or (Test-Path Env:SSL_CERT_FILE)) {throw 'exit or restoration wrong'}\nexit 0"
        result = self.run_ps(body)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_backend_check_failure_stops_flask(self):
        self.env['TLS_TEST_EXIT'] = '9'
        result = self.run_ps(f'& {ps(self.work / "start_backend.ps1")} -PythonExecutable {ps(sys.executable)}\nexit $LASTEXITCODE')
        self.assertEqual(result.returncode, 9)
        self.assertEqual(len(self.calls()), 1)
        self.assertEqual(self.calls()[0]['args'][1:], ['check'])

    def test_backend_success_same_environment_and_restore(self):
        result = self.run_ps(f'& {ps(self.work / "start_backend.ps1")} -PythonExecutable {ps(sys.executable)}\nif (Test-Path Env:SSL_CERT_FILE) {{throw "leak"}}')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(self.calls()), 2)
        self.assertEqual(self.calls()[0]['ca'], self.calls()[1]['ca'])

    def test_neo4j_arguments(self):
        result = self.run_ps(f'& {ps(self.work / "start_neo4j.ps1")} -Tool cli -PythonExecutable {ps(sys.executable)} query {ps("Tiểu đường type 2 là gì?")}')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.calls()[0]['args'][1:], ['query', 'Tiểu đường type 2 là gì?'])

    def test_eval_no_args_safe_without_interpreter(self):
        result = self.run_ps(f'& {ps(self.work / "start_evaluation.ps1")} -PythonExecutable missing.exe')
        self.assertEqual(result.returncode, 0)
        self.assertFalse(self.record.exists())


if __name__ == '__main__':
    unittest.main()
