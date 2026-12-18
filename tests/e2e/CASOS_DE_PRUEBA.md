# Casos de prueba — End-to-End (E2E / Caja negra)

Tipo de prueba: **funcional de sistema de caja negra (End-to-End sobre HTTP)**
Archivos de pruebas: `tests/e2e/test_http_flow.py`, `tests/e2e/test_http_flow_real_weights.py` y `tests/e2e/test_selenium_ui.py`
Marcador pytest: `e2e` (y `ml` adicionalmente en el caso con pesos reales)
Total de casos: **4** (2 recorridos HTTP y 2 recorridos automatizados en navegador Google Chrome con Selenium WebDriver)

## Justificación de la selección

En RadVol3D, un estudio clínico atraviesa múltiples capas y servicios externos acoplados: validación HTTP de las 4 proyecciones `.npy` (`0°, 45°, 90°, 135°`), persistencia relacional de estados y etapas en PostgreSQL (Supabase), almacenamiento y descarga binaria de mallas `.glb` y volúmenes `.npy` en Object Storage, inferencia de reconstrucción 3D (`EN-1`), segmentación tumoral (`EN-2`), extracción de superficies (*Marching Cubes*), renderizado de la ruta del visor (`/viewer/{code}`) y borrado en cascada del estudio.

Las pruebas unitarias aisladas verifican cada pieza por separado, pero no detectan fallos de integración entre contratos HTTP, serialización binaria (`glTF`, `\x93NUMPY`), transacciones reales en Supabase ni limpieza de archivos en el bucket. Por ello se seleccionó una **prueba E2E de caja negra** que entra exclusivamente por los endpoints públicos de FastAPI y ejercita el ciclo de vida completo de un estudio de principio a fin (`FR-031`, `SC-001`).

Se complementa en dos niveles:
1. **Con dobles determinísticos de IA (`app_with_fakes.py`)**: valida la aplicación real y el Supabase real sin depender de GPU ni de la descarga de ~160 MB de pesos.
2. **Con pesos reales (`create_app()`)**: valida la tubería real completa de producción (`EN-1` + `EN-2` + `MarchingCubes`) sobre proyecciones reales de LUNA16, confirmando que no existen discrepancias de tensores, formatos ni umbrales al integrar los modelos reales.

## Escenario y técnica

Las pruebas utilizan `fastapi.testclient.TestClient` sobre la aplicación real. Dado que `TestClient` ejecuta las tareas en segundo plano (`BackgroundTasks`) antes de devolver el control tras `POST /studies/{code}/process`, al finalizar esa llamada el procesamiento ya terminó y el estado del estudio puede consultarse de manera síncrona y determinista.

Cada ejecución recorre secuencialmente los 8 pasos del flujo clínico HTTP:

| Paso | Endpoint HTTP | Acción verificada |
|---:|---|---|
| 1 | `GET /health` | Servicio operativo (verificado en el flujo con pesos reales) |
| 2 | `POST /studies` | Creación del estudio temporal (`it_*`, órgano `lung`) en estado `pending` (`201`) |
| 3 | `POST /studies/{code}/projections` | Carga multipart de las 4 proyecciones `.npy` (`0°, 45°, 90°, 135°`) (`201`) |
| 4 | `POST /studies/{code}/process` | Encolado y ejecución completa de las 4 etapas del pipeline (`202`) |
| 5 | `GET /studies/{code}/status` | Estado final `completed`, las 4 etapas en `completed` y `total_time_sec` registrado (`200`) |
| 6 | `GET /studies/{code}/result` + descargas | Descarga de `organ.glb` y `tumor.glb` (`model/gltf-binary`, cabecera `glTF`) y `volume.npy` (cabecera `\x93NUMPY`) (`200`) |
| 7 | `GET /viewer/{code}` | Entrega del HTML del visor 3D (`200`, `text/html`) |
| 8 | `DELETE /studies/{code}` + `GET /status` | Borrado en cascada (`204`) y verificación posterior de inexistencia (`404`) |

## Casos de prueba

| ID | Escenario | Entrada | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| CP-E2E-01 | Recorrido HTTP completo con aplicación real, Supabase real y estrategias dobles de IA (`app_with_fakes.py`) | Código único `it_<uuid>`, órgano `lung`, 4 proyecciones `.npy` válidas (`128×128`, `float32`) generadas por `valid_npy(angle)` | `201` creación → `201` carga de 4 ángulos → `202` proceso → `200` `completed` (4 etapas) → `200` resultado con 1 lesión en `lung` sin `region_id` → mallas `glTF` y volumen `\x93NUMPY` válidos → `200` visor HTML → `204` borrado y `404` posterior | Flujo completo validado en **70.33 s** contra Supabase real; registro temporal eliminado (`204 → 404`) | PASSED |
| CP-E2E-02 | Recorrido HTTP completo con aplicación real (`create_app()`), Supabase real y pesos reales de producción (`EN-1` 22.47 MB + `EN-2` 23.70 MB + `MarchingCubes`) | Código único `it_real_<uuid>`, órgano `lung`, 4 proyecciones reales de LUNA16 (`4×128×128`, `float32`) | `200` `/health` → `201` creación → `201` carga → `202` inferencia real → `200` `completed` (4 etapas, `total_time_sec` no nulo) → descarga binaria válida de `organ.glb`, `tumor.glb` y `volume.npy` → `200` visor HTML → `204` borrado y `404` posterior | Flujo completo validado en **167.53 s** (`total_time_sec=117.06 s`, `organ.glb=540,804 B`, `tumor.glb=172 B`, `volume.npy=8,388,736 B`); registro eliminado (`204 → 404`) | PASSED |
| CP-E2E-SEL-01 | Automatización E2E en Google Chrome con Selenium WebDriver — Modo 1 Radiografía DICOM real sobre `https://radvol3d.me` | Código `it_sel_rx_<uuid>`, paciente `Prueba Selenium`, archivo DICOM real `torax_pa_real_test1.dcm` | Login → creación de estudio en modo 1 radiografía → subida DICOM → procesamiento `X2CT-GAN` → apertura de `radiograph_viewer.html` con canvas WebGL visible → limpieza temporal | Flujo UI completo validado en Chrome real contra producción; estudio temporal eliminado | PASSED |
| CP-E2E-SEL-02 | Automatización E2E en Google Chrome con Selenium WebDriver — Modo 4 Proyecciones `.npy` sobre `https://radvol3d.me` | Código `it_sel_4v_<uuid>`, paciente `Prueba Selenium`, 4 `.npy` reales (`0°, 45°, 90°, 135°`) | Login → creación de estudio en modo 4 proyecciones → carga múltiple de 4 `.npy` → procesamiento `EN-1`/`EN-2` → apertura del visor 3D (`#cv3d`, mallas y lesiones cargadas) → clic en `Eliminar estudio` + confirmación → retorno al historial | Flujo UI completo validado en Chrome real (suite Selenium completa: **2 passed en 319.59 s**) | PASSED |

### Correspondencia con las funciones de prueba

| Caso | Archivo | Función de prueba |
|---|---|---|
| CP-E2E-01 | `tests/e2e/test_http_flow.py` | `test_a_study_goes_from_creation_to_the_viewer_and_is_deleted` |
| CP-E2E-02 | `tests/e2e/test_http_flow_real_weights.py` | `test_a_study_runs_end_to_end_with_real_weights` |
| CP-E2E-SEL-01 | `tests/e2e/test_selenium_ui.py` | `test_selenium_e2e_single_radiograph_mode` |
| CP-E2E-SEL-02 | `tests/e2e/test_selenium_ui.py` | `test_selenium_e2e_four_projections_mode` |

## Criterio de fallo

Cualquier desviación en los códigos HTTP esperados (`201`, `202`, `200`, `204`, `404`), en el estado de cualquiera de las 4 etapas, en las cabeceras mágicas binarias (`glTF`, `\x93NUMPY`) o en la eliminación final provoca el fallo inmediato de la prueba. En todos los casos el bloque `finally` invoca `DELETE /studies/{code}` para garantizar que no queden registros ni objetos huérfanos en Supabase.

## Determinismo y reproducibilidad

- **Aislamiento de datos:** Cada corrida genera un identificador único (`it_<uuid>` / `it_real_<uuid>`) y elimina el estudio al finalizar, evitando colisiones entre ejecuciones consecutivas.
- **Entradas reproducibles:** `CP-E2E-01` usa proyecciones determinísticas generadas por `valid_npy(angle)` y estrategias dobles sin aleatoriedad; `CP-E2E-02` usa el primer estudio ordenado alfabéticamente de `D:\LUNA16_processed\projections\` (o el respaldo determinístico `valid_array(angle)`) y pesos congelados (`reconstruction_en1/1.0.0`, `segmentation_lung/1.0.0`).
- **Sincronización determinista:** `TestClient` espera la finalización de `BackgroundTasks` antes de retornar el `202`, eliminando condiciones de carrera y esperas arbitrarias (`sleep`).
- **Distinción entre veredicto y duración:** Los códigos de estado HTTP, la estructura JSON y las cabeceras binarias son estrictamente repetibles; únicamente la duración total en segundos varía según la latencia de red con Supabase y la carga de CPU/GPU del equipo.

### Comandos de reproducción

```powershell
# CP-E2E-01 (dobles determinísticos + Supabase real)
powershell -ExecutionPolicy Bypass -File tests\e2e\run_e2e_tests.ps1

# CP-E2E-02 (pesos reales EN-1 + EN-2 + Supabase real)
.venv\Scripts\python.exe -m pytest tests/e2e/test_http_flow_real_weights.py -v -s
```

## Evidencia de ejecución

Los logs y reportes congelados de las ejecuciones documentadas están versionados en `tests/e2e/logs/`:

| Archivo | Contenido |
|---|---|
| `ejecucion_pruebas_e2e.log` | Salida completa de consola de `CP-E2E-01` (`1 passed in 70.33s`) |
| `e2e_results.xml` | Resultado JUnit XML de `CP-E2E-01` |
| `e2e_results.html` | Reporte HTML estructurado de `CP-E2E-01` |
| `ejecucion_pruebas_e2e_pesos_reales.log` | Salida completa de consola de `CP-E2E-02` con pesos reales (`1 passed in 167.53s`) |
| `e2e_real_weights_results.xml` | Resultado JUnit XML de `CP-E2E-02` |
| `e2e_real_weights_results.html` | Reporte HTML estructurado de `CP-E2E-02` |
| `ejecucion_selenium_e2e.log` | Salida completa de consola de Selenium WebDriver (`2 passed in 319.59s`) |
| `selenium_e2e_results.xml` | Resultado JUnit XML de `CP-E2E-SEL-01` y `CP-E2E-SEL-02` |
| `selenium_e2e_results.html` | Reporte HTML estructurado de `CP-E2E-SEL-01` y `CP-E2E-SEL-02` |

La carpeta `tests/e2e/reports/` permanece en `.gitignore` porque se sobreescribe en cada corrida local; `tests/e2e/logs/` conserva la evidencia verificable de la entrega.
