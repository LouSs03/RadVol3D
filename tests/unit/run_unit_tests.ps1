# ============================================================================
#  Ejecuta las pruebas UNITARIAS de RadVol3D y genera reportes.
#
#  Uso (desde la raiz del proyecto):
#      powershell -ExecutionPolicy Bypass -File tests\unit\run_unit_tests.ps1
#
#  Opcional, con reporte de cobertura HTML:
#      powershell -ExecutionPolicy Bypass -File tests\unit\run_unit_tests.ps1 -Coverage
#
#  Salida (en tests\unit\reports\):
#      - unit_results.xml   -> resultados JUnit XML (paso/fallo por prueba)
#      - cobertura\index.html (solo si usas -Coverage)
# ============================================================================

param(
    [switch]$Coverage
)

$ErrorActionPreference = "Stop"

# 1) Ubicarse en la raiz del proyecto (dos niveles arriba de este script)
$raiz = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $raiz
Write-Host "Proyecto: $raiz" -ForegroundColor Cyan

# 2) Elegir el Python del entorno virtual si existe, si no el del sistema
$python = Join-Path $raiz ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Host "No se encontro .venv, usando el Python del sistema." -ForegroundColor Yellow
    $python = "python"
}

# 3) Carpeta de reportes
$reportes = Join-Path $raiz "tests\unit\reports"
if (-not (Test-Path $reportes)) { New-Item -ItemType Directory -Path $reportes | Out-Null }
$junit = Join-Path $reportes "unit_results.xml"

# 4) Construir el comando de pytest (solo las pruebas marcadas como 'unit')
$args = @("-m", "pytest", "tests/unit", "-m", "unit", "-v", "--junitxml=$junit")

if ($Coverage) {
    $covDir = Join-Path $reportes "cobertura"
    $args += @("--cov=src/radvol3d", "--cov-report=term-missing", "--cov-report=html:$covDir")
    Write-Host "Cobertura activada -> $covDir\index.html" -ForegroundColor Cyan
}

# 5) Ejecutar
Write-Host "Ejecutando pruebas unitarias..." -ForegroundColor Green
& $python @args
$codigo = $LASTEXITCODE

# 6) Convertir el JUnit XML en un documento HTML ordenado
$conversor = Join-Path $PSScriptRoot "junit_a_html.py"
if (Test-Path $junit) {
    & $python $conversor $junit
}
$html = Join-Path $reportes "unit_results.html"

# 7) Resumen
Write-Host ""
if ($codigo -eq 0) {
    Write-Host "TODAS LAS PRUEBAS UNITARIAS PASARON." -ForegroundColor Green
} else {
    Write-Host "HUBO PRUEBAS FALLIDAS (codigo $codigo). Revisa el detalle arriba." -ForegroundColor Red
}
Write-Host "Reporte JUnit XML : $junit" -ForegroundColor Cyan
Write-Host "Documento HTML    : $html" -ForegroundColor Cyan

exit $codigo
