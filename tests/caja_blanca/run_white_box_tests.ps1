param(
    [Parameter(Mandatory = $true)][string]$OutputDirectory,
    [string]$Python = ''
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
if (-not $Python) {
    $Python = Join-Path $root '.venv/Scripts/python.exe'
}
$output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
if (Test-Path -LiteralPath $output) {
    throw "Output directory already exists: $output"
}
$null = New-Item -ItemType Directory -Path $output
$cases = @(
    'tests/unit/services/test_processing_pipeline.py'
    'tests/unit/services/test_radiograph_pipeline.py'
    'tests/integration/services/test_local_pipeline_artifacts.py'
)
$module = 'radvol3d.services.pipeline.processing_pipeline'

Push-Location $root
try {
    @(
        "Commit: $(git rev-parse HEAD)"
        (& $Python -c "import platform; from importlib.metadata import version; print(platform.platform()); print(platform.python_version()); print(', '.join(p+'='+version(p) for p in ('pytest','pytest-cov','coverage','numpy','trimesh','scipy','scikit-image')))")
    ) | Set-Content -Encoding utf8 -LiteralPath (Join-Path $output 'environment.txt')
    foreach ($repeat in 1..2) {
        $session = Join-Path $output ('run_{0:D2}' -f $repeat)
        $null = New-Item -ItemType Directory -Path $session
        $json = Join-Path $session 'coverage.json'
        $junit = Join-Path $session 'results.xml'
        $options = @('-v', "--cov=$module", '--cov-branch', '--cov-report=term-missing', "--cov-report=json:$json", "--junitxml=$junit")
        & $Python -m pytest @cases @options 2>&1 | Tee-Object -FilePath (Join-Path $session 'pytest.log')
        if ($LASTEXITCODE -ne 0) {
            throw "pytest failed for repetition $repeat (exit $LASTEXITCODE)"
        }
    }
} finally {
    Pop-Location
}
