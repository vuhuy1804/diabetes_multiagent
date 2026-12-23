# Shared process-scoped TLS bootstrap. Dot-source; no action runs at import.
function ConvertTo-ProjectNativeArguments {
    param([string[]]$NativeArguments)
    $quoted = foreach ($argument in $NativeArguments) {
        if ($null -eq $argument) { $argument = '' }
        if ($argument.Length -gt 0 -and $argument -notmatch '[\s"]') { $argument; continue }
        $escaped = [regex]::Replace($argument, '(\\*)"', '$1$1\"')
        $escaped = [regex]::Replace($escaped, '(\\+)$', '$1$1')
        '"' + $escaped + '"'
    }
    return ($quoted -join ' ')
}

function Invoke-ProjectPython {
    param([string]$PythonExecutable, [string[]]$NativeArguments, [string]$WorkingDirectory,
          [switch]$CaptureOutput)
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = $PythonExecutable
    $info.Arguments = ConvertTo-ProjectNativeArguments $NativeArguments
    $info.WorkingDirectory = $WorkingDirectory
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    $info.StandardOutputEncoding = [System.Text.Encoding]::UTF8
    $info.StandardErrorEncoding = [System.Text.Encoding]::UTF8
    $info.EnvironmentVariables['PYTHONIOENCODING'] = 'utf-8'
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $info
    try {
        if (-not $process.Start()) { throw 'Python process could not start.' }
        if ($CaptureOutput) {
            $stdoutTask = $process.StandardOutput.ReadToEndAsync()
            $stderrTask = $process.StandardError.ReadToEndAsync()
        } else {
            $stdoutTask = $process.StandardOutput.ReadLineAsync()
            $stderrTask = $process.StandardError.ReadLineAsync()
            while ($null -ne $stdoutTask -or $null -ne $stderrTask) {
                if ($null -ne $stdoutTask -and $stdoutTask.IsCompleted) {
                    $line = $stdoutTask.Result
                    if ($null -eq $line) { $stdoutTask = $null }
                    else { Write-Host $line; $stdoutTask = $process.StandardOutput.ReadLineAsync() }
                }
                if ($null -ne $stderrTask -and $stderrTask.IsCompleted) {
                    $line = $stderrTask.Result
                    if ($null -eq $line) { $stderrTask = $null }
                    else { Write-Host $line; $stderrTask = $process.StandardError.ReadLineAsync() }
                }
                if ($null -ne $stdoutTask -or $null -ne $stderrTask) { Start-Sleep -Milliseconds 20 }
            }
        }
        $process.WaitForExit()
        $stdout = ''; $stderr = ''
        if ($CaptureOutput) { $stdout = $stdoutTask.Result; $stderr = $stderrTask.Result }
        return [pscustomobject]@{ ExitCode = $process.ExitCode; Stdout = $stdout; Stderr = $stderr }
    } finally { $process.Dispose() }
}

function Invoke-WithProjectTlsEnvironment {
    param([Parameter(Mandatory=$true)][string]$ProjectRoot,
          [string]$PythonExecutable = '',
          [ValidateSet('Preserve','Certifi')][string]$TlsPolicy = 'Preserve',
          [Parameter(Mandatory=$true)][scriptblock]$Action)
    if (-not $PythonExecutable) { $PythonExecutable = Join-Path $ProjectRoot '.venv\Scripts\python.exe' }
    if (-not (Test-Path -LiteralPath $PythonExecutable -PathType Leaf)) {
        throw 'Project Python executable was not found. Select an existing virtual environment.'
    }
    $PythonExecutable = (Resolve-Path -LiteralPath $PythonExecutable).ProviderPath
    $hadPrevious = [Environment]::GetEnvironmentVariables('Process').Contains('SSL_CERT_FILE')
    $previous = [Environment]::GetEnvironmentVariable('SSL_CERT_FILE', 'Process')
    # .NET Framework removes a variable when passed ''. Win32 distinguishes an
    # existing empty value from null (absent), so preserve that rare input too.
    if ($hadPrevious -and $previous -eq '' -and -not ('ProjectTls.NativeEnvironment' -as [type])) {
        Add-Type -TypeDefinition @'
using System.Runtime.InteropServices;
namespace ProjectTls {
    public static class NativeEnvironment {
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool SetEnvironmentVariable(string name, string value);
    }
}
'@ -ErrorAction Stop
    }
    $selected = ''
    if ($TlsPolicy -eq 'Preserve' -and $hadPrevious -and $previous) { $selected = $previous }
    $probe = @'
import json, os, pathlib, ssl, sys
def fail(code):
    print(json.dumps({'ok': False, 'reason': code})); sys.exit(2)
if os.getenv('SSLKEYLOGFILE'): fail('tls_key_logging_configured')
source = 'existing' if sys.argv[1] else 'certifi'
if sys.argv[1]:
    path = sys.argv[1]
else:
    try:
        import certifi
        path = certifi.where()
    except Exception: fail('certifi_import_failed')
try:
    file = pathlib.Path(path).resolve(strict=True)
    if not file.is_file(): fail('ca_bundle_not_file')
    with file.open('rb') as stream: stream.read(1)
except Exception: fail('ca_bundle_unreadable_or_missing')
try:
    context = ssl.create_default_context(cafile=str(file))
    if context.verify_mode != ssl.CERT_REQUIRED or not context.check_hostname: fail('tls_verification_not_enabled')
except Exception: fail('ca_bundle_cannot_be_loaded')
print(json.dumps({'ok': True, 'cafile': str(file), 'source': source}, ensure_ascii=True))
'@
    $validation = Invoke-ProjectPython -PythonExecutable $PythonExecutable -NativeArguments @('-c', $probe, $selected) -WorkingDirectory $ProjectRoot -CaptureOutput
    if ($validation.ExitCode -ne 0) {
        $reason = 'python_validation_failed'
        try {
            $detail = $validation.Stdout | ConvertFrom-Json
            if ($detail.reason -in @('tls_key_logging_configured','certifi_import_failed','ca_bundle_not_file','ca_bundle_unreadable_or_missing','tls_verification_not_enabled','ca_bundle_cannot_be_loaded')) { $reason = $detail.reason }
        } catch { }
        throw "TLS bootstrap failed: $reason. No dependency was installed and no trust setting was changed."
    }
    try { $tls = $validation.Stdout | ConvertFrom-Json } catch { throw 'TLS bootstrap returned invalid metadata.' }
    if (-not $tls.ok -or -not $tls.cafile) { throw 'TLS bootstrap did not return a readable CA bundle.' }
    try {
        [Environment]::SetEnvironmentVariable('SSL_CERT_FILE', $tls.cafile, 'Process')
        return (& $Action $PythonExecutable $ProjectRoot $tls)
    } finally {
        if ($hadPrevious -and $previous -eq '') {
            if (-not [ProjectTls.NativeEnvironment]::SetEnvironmentVariable('SSL_CERT_FILE', '')) {
                throw 'Could not restore the original empty process TLS environment variable.'
            }
        }
        elseif ($hadPrevious) { [Environment]::SetEnvironmentVariable('SSL_CERT_FILE', $previous, 'Process') }
        else { [Environment]::SetEnvironmentVariable('SSL_CERT_FILE', $null, 'Process') }
    }
}
