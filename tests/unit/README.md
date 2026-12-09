# Pruebas unitarias

Pruebas que verifican una pieza aislada del sistema (una clase, una función, un
esquema), sin servicios externos. Las ejecutas tú con un comando y generan un
documento ordenado con el resultado de cada prueba.

---

## 1. Escenario

Se ejercita cada componente del backend de forma aislada, sin base de datos, sin red
y sin los modelos de IA: entradas controladas y dobles de prueba donde hace falta.
Están marcadas con `@pytest.mark.unit` y cubren las capas del sistema:

| Carpeta | Qué comprueba |
|---|---|
| `tests/unit/domain/` | Reglas de negocio y entidades (p. ej. validación de nombre/apellido y DNI) |
| `tests/unit/api/` | Esquemas HTTP de entrada y salida (validación, serialización) |
| `tests/unit/persistence/` | Repositorios con una conexión guionada (parámetros y traducción de errores) |
| `tests/unit/services/` | Lógica de los servicios y estrategias (reconstrucción, mallado, etc.) |
| `tests/unit/web/` · `scripts/` | Utilidades del frontend servido y de los scripts de apoyo |

El objetivo es detectar errores de lógica al instante, sin depender de que Supabase o
los pesos de los modelos estén disponibles.

---

## 2. Datos técnicos

| Dato | Valor |
|---|---|
| Framework | pytest |
| Marcador | `unit` (definido en `pyproject.toml`) |
| Intérprete | `.venv\Scripts\python.exe` (lo elige el script automáticamente) |
| Script de ejecución | `tests/unit/run_unit_tests.ps1` |
| Conversor de reporte | `tests/unit/junit_a_html.py` (solo biblioteca estándar) |
| Dependencia opcional | `pytest-cov` (ya instalada) para la cobertura |

### Ejecutar con el script (recomendado)

Desde la **raíz del proyecto** (`RadVol3D`), en PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File tests\unit\run_unit_tests.ps1
```

Con reporte de **cobertura** en HTML:

```powershell
powershell -ExecutionPolicy Bypass -File tests\unit\run_unit_tests.ps1 -Coverage
```

El script se ubica en la raíz, usa el Python de `.venv`, corre solo las pruebas
marcadas como `unit`, genera los reportes y convierte el resultado en un documento
HTML ordenado.

### Ejecutar a mano (sin el script)

```powershell
.venv\Scripts\python.exe -m pytest tests/unit -m unit -v
```

---

## 3. Salidas

Los reportes se generan en `tests\unit\reports\`:

| Archivo | Contenido |
|---|---|
| `unit_results.html` | **Documento ordenado**: resumen (total, pasaron, fallaron, errores, omitidas) + tabla por módulo con el estado, la duración y el log de cada prueba fallida. Ábrelo en el navegador. |
| `unit_results.xml` | Resultados en formato JUnit XML (estándar para CI u otros visores) |
| `cobertura\index.html` | Cobertura de código (solo con `-Coverage`) |

El HTML lo arma `junit_a_html.py` a partir del XML, usando solo la biblioteca estándar
de Python (no necesita instalar nada).

> La carpeta `tests/unit/reports/` está en `.gitignore`: son resultados de ejecución,
> no código, por eso no se suben al repositorio.

### Resultado documentado (ejecución de referencia)

Ejecutando `run_unit_tests.ps1` sobre toda la suite unitaria:

| Métrica | Valor |
|---|---|
| Pruebas ejecutadas | 1165 |
| Pasaron | **1164** |
| Fallaron | 0 |
| Errores | 0 |
| Omitidas | 1 |
| Duración | ~36 s |

**Lectura:** la suite unitaria pasa al 100 % (la única omitida es una prueba que
requiere PyTorch/pesos y se salta a propósito fuera del entorno de IA). Cualquier
fallo futuro aparece en `unit_results.html` con su log completo para diagnosticarlo.
