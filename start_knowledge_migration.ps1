[CmdletBinding(PositionalBinding=$false)]
param(
    [string]$PythonExecutable = '',
    [ValidateSet('Preserve','Certifi')][string]$TlsPolicy = 'Preserve',
    [Parameter(ValueFromRemainingArguments=$true)][string[]]$MigrationArguments
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'scripts\Initialize-TlsEnvironment.ps1')
try {
    $code = Invoke-WithProjectTlsEnvironment -ProjectRoot $PSScriptRoot -PythonExecutable $PythonExecutable -TlsPolicy $TlsPolicy -Action {
        param($python, $project, $tls)
        $result = Invoke-ProjectPython -PythonExecutable $python -WorkingDirectory $project -NativeArguments (@('-X', 'utf8', '-B', 'backend/scripts/phase52_migrate.py') + $MigrationArguments)
        return $result.ExitCode
    }
    exit ([int]$code)
} catch { Write-Host 'Knowledge migration launcher failed; inspect local configuration without exposing secrets.'; exit 1 }
