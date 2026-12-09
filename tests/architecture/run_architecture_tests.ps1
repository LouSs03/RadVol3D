# ============================================================================
#  Ejecuta las pruebas de ARQUITECTURA de RadVol3D y genera reportes.
#
#  Uso (desde la raiz del proyecto):
#      powershell -ExecutionPolicy Bypass -File tests\architecture\run_architecture_tests.ps1
#
#  Opcional, para comprobar que el resultado es determinista:
#      powershell -ExecutionPolicy Bypass -File tests\architecture\run_architecture_tests.ps1 -Repeticiones 3
#
#  Salida (en tests\architecture\reports\):
#      - architecture_results.xml   -> resultados JUnit XML (paso/fallo por prueba)
#      - architecture_results.html  -> documento ordenado para abrir en el navegador
#      - determinismo.txt           -> salida de cada repeticion (solo con -Repeticiones)
# ============================================================================

param(
    [int]$Repeticiones = 1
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
$reportes = Join-Path $raiz "tests\architecture\reports"
if (-not (Test-Path $reportes)) { New-Item -ItemType Directory -Path $reportes | Out-Null }
$junit = Join-Path $reportes "architecture_results.xml"

# 4) Ejecutar las pruebas marcadas como 'architecture'
Write-Host "Ejecutando pruebas de arquitectura..." -ForegroundColor Green
$argumentos = @("-m", "pytest", "tests/architecture", "-m", "architecture", "-v", "--junitxml=$junit")
& $python @argumentos
$codigo = $LASTEXITCODE

# 5) Convertir el JUnit XML en un documento HTML ordenado
$conversor = Join-Path $raiz "tests\unit\junit_a_html.py"
$html = Join-Path $reportes "architecture_results.html"
if ((Test-Path $junit) -and (Test-Path $conversor)) {
    & $python $conversor $junit
    if (Test-Path $html) {
        $contenido = Get-Content -Path $html -Raw -Encoding UTF8
        $contenido = $contenido -replace "Pruebas unitarias", "Pruebas de arquitectura"
        [System.IO.File]::WriteAllText($html, $contenido, [System.Text.Encoding]::UTF8)
    }
}

# 6) Comprobacion de determinismo: repetir y verificar que la lista de
#    resultados por prueba es identica en todas las repeticiones.
if ($Repeticiones -gt 1) {
    Write-Host ""
    Write-Host "Comprobando determinismo con $Repeticiones repeticiones..." -ForegroundColor Green
    $registro = Join-Path $reportes "determinismo.txt"
    "Comprobacion de determinismo - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" |
        Out-File -FilePath $registro -Encoding UTF8
    "Repeticiones solicitadas: $Repeticiones" | Out-File -FilePath $registro -Append -Encoding UTF8
    "" | Out-File -FilePath $registro -Append -Encoding UTF8

    $huellas = @()
    for ($i = 1; $i -le $Repeticiones; $i++) {
        # -p no:cacheprovider evita que la cache de pytest cambie entre corridas
        $salida = & $python -m pytest tests/architecture -m architecture -v -p no:cacheprovider 2>&1

        # Quedarse solo con las lineas de resultado por prueba, sin tiempos
        $lineas = $salida | Select-String -Pattern "::" | ForEach-Object {
            ($_ -replace "\s+\[\s*\d+%\]\s*$", "").Trim()
        }
        $huella = ($lineas -join "`n")
        $huellas += $huella

        "===== REPETICION $i =====" | Out-File -FilePath $registro -Append -Encoding UTF8
        $salida | Out-File -FilePath $registro -Append -Encoding UTF8
        "" | Out-File -FilePath $registro -Append -Encoding UTF8
        Write-Host "  Repeticion $i completada ($($lineas.Count) pruebas)" -ForegroundColor Gray
    }

    $identicas = $true
    for ($i = 1; $i -lt $huellas.Count; $i++) {
        if ($huellas[$i] -ne $huellas[0]) { $identicas = $false }
    }

    Write-Host ""
    if ($identicas) {
        Write-Host "DETERMINISTA: las $Repeticiones repeticiones dieron resultados identicos." -ForegroundColor Green
        "RESULTADO: DETERMINISTA. Las $Repeticiones repeticiones dieron resultados identicos." |
            Out-File -FilePath $registro -Append -Encoding UTF8
    } else {
        Write-Host "NO DETERMINISTA: hubo diferencias entre repeticiones. Revisa $registro" -ForegroundColor Red
        "RESULTADO: NO DETERMINISTA. Hubo diferencias entre repeticiones." |
            Out-File -FilePath $registro -Append -Encoding UTF8
    }
    Write-Host "Registro de determinismo: $registro" -ForegroundColor Cyan
}

# 7) Resumen
Write-Host ""
if ($codigo -eq 0) {
    Write-Host "TODAS LAS PRUEBAS DE ARQUITECTURA PASARON." -ForegroundColor Green
} else {
    Write-Host "HUBO PRUEBAS FALLIDAS (codigo $codigo). Revisa el detalle arriba." -ForegroundColor Red
}
Write-Host "Reporte JUnit XML : $junit" -ForegroundColor Cyan
Write-Host "Documento HTML    : $html" -ForegroundColor Cyan

exit $codigo
