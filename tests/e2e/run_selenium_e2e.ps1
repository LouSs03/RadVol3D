# ============================================================================
#  Ejecuta las pruebas E2E automatizadas con SELENIUM (Chrome) de RadVol3D
#  sobre ambos modos (1 radiografia DICOM y 4 proyecciones .npy).
#
#  Uso (desde la raiz del proyecto):
#      powershell -ExecutionPolicy Bypass -File tests\e2e\run_selenium_e2e.ps1
#
#  Opciones por variable de entorno:
#      $env:E2E_BASE_URL = "https://radvol3d.me"   # o "http://127.0.0.1:8000"
#      $env:E2E_HEADLESS = "0"                     # "0" Chrome visible (para grabar), "1" oculto
#
#  Salida (en tests\e2e\reports\):
#      - selenium_e2e_results.xml
#      - selenium_e2e_results.html
#      - selenium_screenshots\*.png
# ============================================================================

$ErrorActionPreference = "Stop"

$raiz = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $raiz
Write-Host "Proyecto: $raiz" -ForegroundColor Cyan

$python = Join-Path $raiz ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Host "No se encontro .venv, usando el Python del sistema." -ForegroundColor Yellow
    $python = "python"
}

$reportes = Join-Path $raiz "tests\e2e\reports"
if (-not (Test-Path $reportes)) { New-Item -ItemType Directory -Path $reportes | Out-Null }
$junit = Join-Path $reportes "selenium_e2e_results.xml"
$logFile = Join-Path $reportes "ejecucion_selenium_e2e.log"

$args = @("-m", "pytest", "tests/e2e/test_selenium_ui.py", "-v", "-s", "--junitxml=$junit")

Write-Host "Ejecutando pruebas E2E con Selenium WebDriver (Chrome)..." -ForegroundColor Green
& $python @args 2>&1 | Tee-Object -FilePath $logFile
$codigo = $LASTEXITCODE

$conversor = Join-Path $raiz "tests\unit\junit_a_html.py"
$html = Join-Path $reportes "selenium_e2e_results.html"
if (Test-Path $junit) {
    & $python $conversor $junit
    if (Test-Path $html) {
        $contenido = Get-Content -Path $html -Raw -Encoding UTF8
        $contenido = $contenido.Replace("Reporte de pruebas unitarias - RadVol3D", "Reporte de pruebas E2E Selenium - RadVol3D")
        $contenido = $contenido.Replace("Pruebas unitarias - RadVol3D", "Pruebas E2E Selenium - RadVol3D")
        [System.IO.File]::WriteAllText($html, $contenido, [System.Text.Encoding]::UTF8)
    }
}

Write-Host ""
if ($codigo -eq 0) {
    Write-Host "TODAS LAS PRUEBAS E2E DE SELENIUM PASARON." -ForegroundColor Green
} else {
    Write-Host "HUBO FALLOS EN SELENIUM (codigo $codigo). Revisa el detalle arriba." -ForegroundColor Red
}
Write-Host "Log de consola    : $logFile" -ForegroundColor Cyan
Write-Host "Reporte JUnit XML : $junit" -ForegroundColor Cyan
Write-Host "Documento HTML    : $html" -ForegroundColor Cyan
Write-Host "Capturas PNG      : $reportes\selenium_screenshots" -ForegroundColor Cyan

exit $codigo
