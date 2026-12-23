[CmdletBinding(PositionalBinding=$false)]
param(
    [string]$PythonExecutable = '',
    [ValidateSet('Preserve','Certifi')][string]$TlsPolicy = 'Preserve',
    [Parameter(ValueFromRemainingArguments=$true)][string[]]$HarnessArguments
)
$ErrorActionPreference = 'Stop'
if (-not $HarnessArguments -or $HarnessArguments.Count -eq 0) {
    Write-Host 'No evaluation was started. Example (no Gemini):'
    Write-Host '.\start_evaluation.ps1 --preflight-only --round-two --preflight-evidence outputs/<new-file>.json'
    exit 0
}
. (Join-Path $PSScriptRoot 'scripts\Initialize-TlsEnvironment.ps1')
try {
    $code = Invoke-WithProjectTlsEnvironment -ProjectRoot $PSScriptRoot -PythonExecutable $PythonExecutable -TlsPolicy $TlsPolicy -Action {
        param($python, $project, $tls)
        $result = Invoke-ProjectPython -PythonExecutable $python -WorkingDirectory $project -NativeArguments (@('backend/scripts/chat_quality_eval.py') + $HarnessArguments)
        return $result.ExitCode
    }
    exit ([int]$code)
} catch { Write-Host ('Evaluation launcher failed: ' + $_.Exception.Message); exit 1 }
