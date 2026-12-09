#!/usr/bin/env bash
# ============================================================================
#  Ejecuta las pruebas de ARQUITECTURA de RadVol3D y genera reportes.
#
#  Uso (desde cualquier carpeta):
#      bash tests/architecture/run_architecture_tests.sh
#
#  Para comprobar que el resultado es determinista:
#      bash tests/architecture/run_architecture_tests.sh 3
#
#  Salida (en tests/architecture/reports/):
#      - architecture_results.xml   -> resultados JUnit XML (paso/fallo por prueba)
#      - architecture_results.html  -> documento ordenado para abrir en el navegador
#      - determinismo.txt           -> salida de cada repeticion y el veredicto
# ============================================================================

set -u

REPETICIONES="${1:-1}"

# 1) Ubicarse en la raiz del proyecto (dos niveles arriba de este script)
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
cd "$RAIZ"
echo "Proyecto: $RAIZ"

# 2) Elegir el Python del entorno virtual si existe, si no el del sistema
if [ -x "$RAIZ/venv/bin/python" ]; then
    PYTHON="$RAIZ/venv/bin/python"
elif [ -x "$RAIZ/.venv/bin/python" ]; then
    PYTHON="$RAIZ/.venv/bin/python"
else
    echo "No se encontro un entorno virtual, usando el Python del sistema."
    PYTHON="python3"
fi
echo "Interprete: $PYTHON"

# 3) Carpeta de reportes
REPORTES="$RAIZ/tests/architecture/reports"
mkdir -p "$REPORTES"
JUNIT="$REPORTES/architecture_results.xml"
HTML="$REPORTES/architecture_results.html"

# 4) Ejecutar las pruebas marcadas como 'architecture'
echo
echo "Ejecutando pruebas de arquitectura..."
"$PYTHON" -m pytest tests/architecture -m architecture -v --junitxml="$JUNIT"
CODIGO=$?

# 5) Convertir el JUnit XML en un documento HTML ordenado
CONVERSOR="$RAIZ/tests/unit/junit_a_html.py"
if [ -f "$JUNIT" ] && [ -f "$CONVERSOR" ]; then
    "$PYTHON" "$CONVERSOR" "$JUNIT"
    if [ -f "$HTML" ]; then
        sed -i 's/Pruebas unitarias/Pruebas de arquitectura/g' "$HTML"
    fi
fi

# 6) Comprobacion de determinismo
if [ "$REPETICIONES" -gt 1 ]; then
    echo
    echo "Comprobando determinismo con $REPETICIONES repeticiones..."
    REGISTRO="$REPORTES/determinismo.txt"
    {
        echo "Comprobacion de determinismo - $(date '+%Y-%m-%d %H:%M:%S')"
        echo "Maquina: $(uname -srm) | $(hostname)"
        echo "Python: $($PYTHON --version 2>&1)"
        echo "Commit: $(git rev-parse --short HEAD 2>/dev/null || echo 'desconocido')"
        echo "Repeticiones solicitadas: $REPETICIONES"
        echo
    } > "$REGISTRO"

    HUELLA_BASE=""
    IDENTICAS=1
    for i in $(seq 1 "$REPETICIONES"); do
        SALIDA="$("$PYTHON" -m pytest tests/architecture -m architecture -v -p no:cacheprovider 2>&1)"

        # Quedarse solo con las lineas de resultado por prueba, sin el porcentaje de avance
        HUELLA="$(echo "$SALIDA" | grep '::' | sed -E 's/[[:space:]]*\[[[:space:]]*[0-9]+%\][[:space:]]*$//')"

        if [ "$i" -eq 1 ]; then
            HUELLA_BASE="$HUELLA"
        elif [ "$HUELLA" != "$HUELLA_BASE" ]; then
            IDENTICAS=0
        fi

        {
            echo "===== REPETICION $i ====="
            echo "$SALIDA"
            echo
        } >> "$REGISTRO"
        echo "  Repeticion $i completada ($(echo "$HUELLA" | grep -c '::') pruebas)"
    done

    N_PRUEBAS="$(echo "$HUELLA_BASE" | grep -c '::' || true)"

    echo
    if [ "$N_PRUEBAS" -eq 0 ]; then
        echo "NO SE PUDO COMPROBAR: pytest no llego a ejecutar ninguna prueba."
        echo "Revisa el error de arriba (suele ser el entorno virtual sin dependencias)."
        echo "RESULTADO: NO COMPROBADO. pytest no ejecuto ninguna prueba." >> "$REGISTRO"
    elif [ "$IDENTICAS" -eq 1 ]; then
        echo "DETERMINISTA: las $REPETICIONES repeticiones dieron $N_PRUEBAS pruebas con resultados identicos."
        echo "Pruebas por repeticion: $N_PRUEBAS" >> "$REGISTRO"
        echo "RESULTADO: DETERMINISTA. Las $REPETICIONES repeticiones dieron resultados identicos." >> "$REGISTRO"
    else
        echo "NO DETERMINISTA: hubo diferencias entre repeticiones. Revisa $REGISTRO"
        echo "RESULTADO: NO DETERMINISTA. Hubo diferencias entre repeticiones." >> "$REGISTRO"
    fi
    echo "Registro de determinismo: $REGISTRO"
fi

# 7) Resumen
echo
if [ "$CODIGO" -eq 0 ]; then
    echo "TODAS LAS PRUEBAS DE ARQUITECTURA PASARON."
else
    echo "HUBO PRUEBAS FALLIDAS (codigo $CODIGO). Revisa el detalle arriba."
fi
echo "Reporte JUnit XML : $JUNIT"
echo "Documento HTML    : $HTML"

exit "$CODIGO"
