# ============================================================================
#  Ejecuta las pruebas de validacion de FIXTURES de RadVol3D y genera reportes.
#
#  Uso (desde la raiz del proyecto):
#      powershell -ExecutionPolicy Bypass -File tests\fixtures\run_fixtures_tests.ps1
#
#  Salida (en tests\fixtures\reports\):
#      - fixtures_results.xml   -> resultados JUnit XML (paso/fallo por prueba)
#      - fixtures_results.html  -> documento HTML ordenado para abrir en navegador
# ============================================================================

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
$reportes = Join-Path $raiz "tests\fixtures\reports"
if (-not (Test-Path $reportes)) { New-Item -ItemType Directory -Path $reportes | Out-Null }
$junit = Join-Path $reportes "fixtures_results.xml"

# 4) Construir el comando de pytest (validacion directa de estrategias y dobles de fixtures)
$args = @("-m", "pytest", "tests/unit/services/test_fake_strategies.py", "-v", "--junitxml=$junit")

# 5) Ejecutar
Write-Host "Ejecutando pruebas de validacion de fixtures..." -ForegroundColor Green
& $python @args
$codigo = $LASTEXITCODE

# 6) Convertir el JUnit XML en un documento HTML ordenado
$conversor = Join-Path $raiz "tests\unit\junit_a_html.py"
$html = Join-Path $reportes "fixtures_results.html"
if (Test-Path $junit) {
    & $python $conversor $junit
    if (Test-Path $html) {
        $contenido = Get-Content -Path $html -Raw -Encoding UTF8
        $contenido = $contenido.Replace("Reporte de pruebas unitarias - RadVol3D", "Reporte de pruebas de fixtures - RadVol3D")
        $contenido = $contenido.Replace("Pruebas unitarias - RadVol3D", "Pruebas de fixtures - RadVol3D")
        [System.IO.File]::WriteAllText($html, $contenido, [System.Text.Encoding]::UTF8)
    }
}

# 7) Resumen
Write-Host ""
if ($codigo -eq 0) {
    Write-Host "TODAS LAS PRUEBAS DE FIXTURES PASARON." -ForegroundColor Green
} else {
    Write-Host "HUBO PRUEBAS DE FIXTURES FALLIDAS (codigo $codigo). Revisa el detalle arriba." -ForegroundColor Red
}
Write-Host "Reporte JUnit XML : $junit" -ForegroundColor Cyan
Write-Host "Documento HTML    : $html" -ForegroundColor Cyan

exit $codigo
