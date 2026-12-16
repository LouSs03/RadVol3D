# ============================================================================
#  Ejecuta las pruebas E2E (punta a punta) de RadVol3D y genera reportes.
#
#  Uso (desde la raiz del proyecto):
#      powershell -ExecutionPolicy Bypass -File tests\e2e\run_e2e_tests.ps1
#
#  Requisito:
#      Contar con .env.test en la raiz apuntando a un Supabase de prueba.
#
#  Salida (en tests\e2e\reports\):
#      - e2e_results.xml   -> resultados JUnit XML (paso/fallo por prueba)
#      - e2e_results.html  -> documento HTML ordenado para abrir en navegador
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
$reportes = Join-Path $raiz "tests\e2e\reports"
if (-not (Test-Path $reportes)) { New-Item -ItemType Directory -Path $reportes | Out-Null }
$junit = Join-Path $reportes "e2e_results.xml"

# 4) Construir el comando de pytest (solo las pruebas marcadas como 'e2e')
$args = @("-m", "pytest", "tests/e2e", "-m", "e2e", "-v", "--junitxml=$junit")

# 5) Ejecutar
Write-Host "Ejecutando pruebas E2E (punta a punta)..." -ForegroundColor Green
& $python @args
$codigo = $LASTEXITCODE

# 6) Convertir el JUnit XML en un documento HTML ordenado
$conversor = Join-Path $raiz "tests\unit\junit_a_html.py"
$html = Join-Path $reportes "e2e_results.html"
if (Test-Path $junit) {
    & $python $conversor $junit
    if (Test-Path $html) {
        $contenido = Get-Content -Path $html -Raw -Encoding UTF8
        $contenido = $contenido.Replace("Reporte de pruebas unitarias - RadVol3D", "Reporte de pruebas E2E - RadVol3D")
        $contenido = $contenido.Replace("Pruebas unitarias - RadVol3D", "Pruebas E2E - RadVol3D")
        [System.IO.File]::WriteAllText($html, $contenido, [System.Text.Encoding]::UTF8)
    }
}

# 7) Resumen
Write-Host ""
if ($codigo -eq 0) {
    Write-Host "TODAS LAS PRUEBAS E2E PASARON." -ForegroundColor Green
} else {
    Write-Host "HUBO PRUEBAS E2E FALLIDAS (codigo $codigo). Revisa el detalle arriba." -ForegroundColor Red
}
Write-Host "Reporte JUnit XML : $junit" -ForegroundColor Cyan
Write-Host "Documento HTML    : $html" -ForegroundColor Cyan

exit $codigo
