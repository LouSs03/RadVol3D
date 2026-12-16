param([string]$Python = '', [int]$Repetitions = 2)

$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
if (-not $Python) {
    $Python = Join-Path $projectRoot '.venv/Scripts/python.exe'
}
Push-Location $projectRoot
try {
    & $Python scripts/run_test_evidence.py --suite integration --repetitions $Repetitions
    $testExitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
exit $testExitCode
