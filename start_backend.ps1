param(
    [string]$PythonExecutable = '',
    [ValidateSet('Preserve','Certifi')][string]$TlsPolicy = 'Preserve'
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'scripts\Initialize-TlsEnvironment.ps1')
try {
    $code = Invoke-WithProjectTlsEnvironment -ProjectRoot $PSScriptRoot -PythonExecutable $PythonExecutable -TlsPolicy $TlsPolicy -Action {
        param($python, $project, $tls)
        Write-Host "TLS policy: $($tls.source) (certificate and hostname verification required)."
        Write-Host 'Checking Neo4j connection...'
        $check = Invoke-ProjectPython -PythonExecutable $python -WorkingDirectory $project -NativeArguments @('backend/scripts/neo4j_cli.py', 'check')
        if ($check.ExitCode -ne 0) {
            Write-Host 'Neo4j check failed; Flask was not started. Use the TLS diagnostic launcher for details.'
            return $check.ExitCode
        }
        Write-Host 'Starting Flask Backend...'
        $backend = Invoke-ProjectPython -PythonExecutable $python -WorkingDirectory $project -NativeArguments @('backend/app.py')
        return $backend.ExitCode
    }
    exit ([int]$code)
} catch { Write-Host ('Backend launcher failed: ' + $_.Exception.Message); exit 1 }
