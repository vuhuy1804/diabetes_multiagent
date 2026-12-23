[CmdletBinding(PositionalBinding=$false)]
param(
    [ValidateSet('cli','diagnostic','verify')][string]$Tool = 'cli',
    [string]$PythonExecutable = '',
    [ValidateSet('Preserve','Certifi')][string]$TlsPolicy = 'Preserve',
    [Parameter(ValueFromRemainingArguments=$true)][string[]]$ToolArguments
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'scripts\Initialize-TlsEnvironment.ps1')
$entry = @{cli='backend/scripts/neo4j_cli.py'; diagnostic='backend/scripts/neo4j_tls_diagnostic.py'; verify='backend/scripts/verify_neo4j_tls_bootstrap.py'}[$Tool]
if ($Tool -eq 'cli' -and -not $ToolArguments) { $ToolArguments = @('check') }
try {
    $code = Invoke-WithProjectTlsEnvironment -ProjectRoot $PSScriptRoot -PythonExecutable $PythonExecutable -TlsPolicy $TlsPolicy -Action {
        param($python, $project, $tls)
        $result = Invoke-ProjectPython -PythonExecutable $python -WorkingDirectory $project -NativeArguments (@($entry) + $ToolArguments)
        return $result.ExitCode
    }
    exit ([int]$code)
} catch { Write-Host ('Neo4j launcher failed: ' + $_.Exception.Message); exit 1 }
