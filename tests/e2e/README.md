# Pruebas E2E (punta a punta)

Pruebas de caja negra que verifican el recorrido completo del sistema a través de
su API HTTP, desde el registro de un estudio hasta la descarga de sus mallas 3D,
la apertura del visor y su eliminación final.

---

## 1. Escenario

La prueba ingresa únicamente por HTTP mediante `TestClient` sobre la aplicación
real levantada con `tests/e2e/app_with_fakes.py`, conectada a la instancia de
prueba de Supabase (`.env.test`) y con las estrategias dobles de
`tests/fixtures/fake_strategies.py` para evitar la dependencia de PyTorch y pesos.
Está marcada con `@pytest.mark.e2e` y valida de punta a punta:

| Archivo | Qué comprueba |
|---|---|
| `tests/e2e/app_with_fakes.py` | Levanta `FastAPI` con su `lifespan`, routers, repositorios y almacenamiento reales contra `.env.test`, inyectando estrategias dobles |
| `tests/e2e/test_http_flow.py` | Ciclo completo con estrategias dobles: `POST /studies` (201) → `POST /projections` (201, 4 ángulos) → `POST /process` (202) → `GET /status` (4 etapas `completed`) → `GET /result` (1 lesión pulmonar) → descarga de 3 mallas `.glb` (`glTF`) y volumen `.npy` → `GET /viewer/{code}` (`text/html`) → `DELETE /studies/{code}` (204) y verificación `404` |
| `tests/e2e/test_http_flow_real_weights.py` | Recorrido completo por HTTP usando `radvol3d.main:create_app()` y los **pesos reales** (`EN-1` + `EN-2` + `MarchingCubes`) descargados desde `MODEL_BUCKET` (`@pytest.mark.e2e`, `@pytest.mark.ml`) |
| `tests/e2e/test_selenium_ui.py` | Automatización E2E de interfaz web en navegador Google Chrome real con **Selenium WebDriver** sobre `https://radvol3d.me` (Modo 1 radiografía DICOM + Modo 4 proyecciones `.npy`, visor 3D y borrado) |

El estudio temporal usa el prefijo `it_`, no envía datos personales (emplea el
paciente de referencia) y se elimina automáticamente en un bloque `finally`.

---

## 2. Datos técnicos

| Dato | Valor |
|---|---|
| Framework | pytest + FastAPI `TestClient` |
| Marcador | `e2e` (definido en `pyproject.toml`) |
| Requisito previo | Archivo `.env.test` en la raíz con las 4 variables de Supabase de prueba |
| Intérprete | `.venv\Scripts\python.exe` (lo elige el script automáticamente) |
| Script de ejecución | `tests/e2e/run_e2e_tests.ps1` |
| Conversor de reporte | `tests/unit/junit_a_html.py` (solo biblioteca estándar) |

### Ejecutar con el script (recomendado)

Desde la **raíz del proyecto** (`RadVol3D`), en PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File tests\e2e\run_e2e_tests.ps1
```

El script se ubica en la raíz, usa el Python de `.venv`, corre las pruebas
marcadas como `e2e`, genera el JUnit XML y lo convierte en un documento HTML
ordenado.

### Ejecutar a mano (sin el script)

```powershell
.venv\Scripts\python.exe -m pytest tests/e2e -m e2e -v
```

> Si no existe `.env.test` en la raíz del proyecto, la prueba se omite de forma
> segura (`SKIPPED`) para nunca tocar la base de datos de producción definida en `.env`.

---

## 3. Salidas

Los reportes se generan en `tests\e2e\reports\`:

| Archivo | Contenido |
|---|---|
| `e2e_results.html` | **Documento ordenado**: resumen (total, pasaron, fallaron, errores, omitidas) + tabla con estado, duración y log en caso de fallo. Ábrelo en el navegador. |
| `e2e_results.xml` | Resultados en formato JUnit XML (estándar para CI u otros visores) |

> La carpeta `tests/e2e/reports/` está en `.gitignore`: son resultados de ejecución,
> no código, por eso no se suben al repositorio.

### Resultado documentado (ejecución de referencia)

Ejecutando `run_e2e_tests.ps1` contra la instancia de Supabase de prueba:

| Métrica | Valor |
|---|---|
| Pruebas ejecutadas | 1 |
| Pasaron | **1** |
| Fallaron | 0 |
| Errores | 0 |
| Omitidas | 0 |
| Duración | ~242.09 s (4 min 02 s) |

**Lectura:** el flujo HTTP completo pasa al 100 %, verificando la integración real
de FastAPI, PostgreSQL, Supabase Storage, descarga de archivos binarios (`.glb` y
`.npy`), renderizado de la ruta del visor y borrado limpio del estudio temporal.

### Resultado documentado con pesos reales (`test_http_flow_real_weights.py`)

Ejecutando `pytest tests/e2e/test_http_flow_real_weights.py -v` con `EN-1` (22.47 MB),
`EN-2` (23.70 MB), `MarchingCubes` y proyecciones reales de `LUNA16`:

| Métrica | Valor |
|---|---|
| Pruebas ejecutadas | 1 |
| Pasaron | **1** |
| Fallaron / Errores | 0 |
| Tiempo de procesamiento (`total_time_sec`) | 117.06 s (`reconstruction_en1`) |
| Duración total de prueba | 167.53 s (2 min 47 s) |
| Artefactos descargados y verificados | `organ.glb` (540,804 B), `tumor.glb` (172 B), `volume.npy` (8,388,736 B) |

### Resultado documentado con Selenium WebDriver (`test_selenium_ui.py`)

Ejecutando `powershell -ExecutionPolicy Bypass -File tests\e2e\run_selenium_e2e.ps1`
en Google Chrome visible contra `https://radvol3d.me`:

| Métrica | Valor |
|---|---|
| Pruebas ejecutadas | 2 (`single_radiograph_mode` y `four_projections_mode`) |
| Pasaron | **2** |
| Fallaron / Errores | 0 |
| Duración total | 319.59 s (5 min 19 s, con pausas visuales y 15 s en cada visor 3D) |
| Evidencia versionada | [Log](logs/ejecucion_selenium_e2e.log) · [JUnit XML](logs/selenium_e2e_results.xml) · [HTML](logs/selenium_e2e_results.html) |
