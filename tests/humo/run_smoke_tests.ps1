param(
    [Parameter(Mandatory = $true)][string]$OutputDirectory,
    [string]$BaseUrl = 'https://radvol3d.me',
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

$env:SMOKE_BASE_URL = $BaseUrl
$conversor = Join-Path $root 'tests/unit/junit_a_html.py'

Push-Location $root
try {
    @(
        "Commit: $(git rev-parse HEAD)"
        "BaseUrl: $BaseUrl"
        (& $Python -c "import platform; from importlib.metadata import version; print(platform.platform()); print(platform.python_version()); print('pytest=' + version('pytest'))")
    ) | Set-Content -Encoding utf8 -LiteralPath (Join-Path $output 'environment.txt')

    foreach ($repeat in 1..2) {
        $session = Join-Path $output ('run_{0:D2}' -f $repeat)
        $null = New-Item -ItemType Directory -Path $session
        $junit = Join-Path $session 'results.xml'
        $log = Join-Path $session 'pytest.log'
        & $Python -m pytest tests/humo/test_smoke_deployment.py -v "--junitxml=$junit" 2>&1 | Tee-Object -FilePath $log
        if ($LASTEXITCODE -ne 0) {
            throw "pytest failed for smoke repetition $repeat (exit $LASTEXITCODE)"
        }
        if (Test-Path -LiteralPath $conversor) {
            & $Python $conversor $junit | Out-Null
            $html = Join-Path $session 'results.html'
            if (Test-Path -LiteralPath $html) {
                $contenido = Get-Content -Path $html -Raw -Encoding UTF8
                $contenido = $contenido.Replace('Reporte de pruebas unitarias - RadVol3D', 'Reporte de pruebas de humo - RadVol3D')
                $contenido = $contenido.Replace('Pruebas unitarias - RadVol3D', 'Pruebas de humo - RadVol3D')
                [System.IO.File]::WriteAllText($html, $contenido, [System.Text.Encoding]::UTF8)
            }
        }
    }
} finally {
    Pop-Location
}
