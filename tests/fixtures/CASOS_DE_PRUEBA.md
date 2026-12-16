# Casos de prueba — Dobles de prueba (Fixtures)

Tipo de prueba: **contractual / unitaria de caja blanca sobre recursos de apoyo (dobles de prueba)**
Archivo de pruebas: `tests/unit/services/test_fake_strategies.py`
Módulos verificados: `tests/fixtures/fake_strategies.py`, `tests/fixtures/fake_progress.py`, `tests/fixtures/projection_files.py`
Marcador pytest: `unit`
Total de casos: **11**

## Justificación de la selección

En RadVol3D, la inferencia real con modelos profundos (`EN-1`, `EN-2`, `X2CT-GAN`) y la descarga de pesos (~160 MB desde Supabase Storage) requieren varios minutos de cómputo y dependencias de PyTorch. Para que las suites de pruebas unitarias, de concurrencia y E2E rápidas puedan ejecutarse en segundos dentro de integración continua (CI) sin GPU ni acceso externo, el proyecto utiliza un conjunto de **dobles de prueba determinísticos** en `tests/fixtures/` (`FakeReconstructionStrategy`, `FakeSegmentationStrategy`, `FakeMeshingStrategy`, `RecordingProgress`, `FakeDatabase`, `FakeObjectStorage`, `projection_files`).

Si un doble de prueba deja de respetar el contrato real del dominio (por ejemplo, dimensiones de volumen `128³`, rangos `[0, 1]`, claves de `summary`, formato binario `glTF` o seguridad entre hilos), las pruebas que dependen de él producen falsos positivos. Por ello se seleccionó una suite dedicada que valida directamente los contratos de los fixtures antes de confiar en cualquier resultado derivado de ellos.

## Escenario y técnica

Las pruebas ejercitan de forma aislada y en memoria cada doble de prueba y generador de entradas sin tocar base de datos, red ni disco:
- Verificación de formas (`shape`), tipos (`dtype`), rangos numéricos (`[0, 1]`, valores finitos) y dependencia respecto a las entradas.
- Verificación de coherencia estructural entre `SegmentationResult.mask`, `summary["regions"]` y el divisor real `split_lesion_masks`.
- Verificación de salidas binarias `glTF` válidas y distintas por malla (`organ`, `tumor`, lesiones).
- Verificación de orden de eventos, inyección controlada de fallos y concurrencia multi-hilo (`4 hilos × 200 eventos = 800 eventos`) en `RecordingProgress`.

## Casos de prueba

| ID | Escenario | Entrada | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| CP-FIX-01 | `FakeReconstructionStrategy` devuelve volumen con forma, tipo y rango válidos | Proyecciones `(4, 128, 128)` en `float32` | Volumen `(128, 128, 128)` `float32` con valores en `[0.0, 1.0]` | Forma, dtype y rango verificados | PASSED |
| CP-FIX-02 | `FakeReconstructionStrategy` varía su salida según las proyecciones de entrada | Dos arreglos `(4, 8, 8)` distintos (`0.2` vs `0.7`) | Los volúmenes reconstruidos son diferentes (necesario para pruebas de concurrencia) | Volúmenes distintos confirmados | PASSED |
| CP-FIX-03 | `FakeSegmentationStrategy` entrega máscara binaria y mapa de probabilidad válidos | Volumen `(128, 128, 128)` `float32` y código `"it_a"` | `mask` en `uint8` con valores en `{0, 1}`, `probability` en `[0, 1]` de igual forma y `global_confidence` en `[0, 1]` | Contrato de máscara y probabilidades cumplido | PASSED |
| CP-FIX-04 | El resumen de `FakeSegmentationStrategy` contiene los campos exigidos por la persistencia | Volumen `(128, 128, 128)` y código `"it_a"` | `summary` incluye `study_code`, `organ="lung"`, `model_name`, `model_version` y 1 región coherente con `lesions[0]` | Todos los campos coinciden exactamente | PASSED |
| CP-FIX-05 | Las regiones de `FakeSegmentationStrategy` coinciden con su máscara al igual que `EN-2` | Volumen `(128, 128, 128)` y código `"it_a"` | `voxels == 512`, `centroid_voxel == [64, 64, 64]` y `split_lesion_masks` reconstruye exactamente `mask > 0` | Máscara y región coinciden al 100 % | PASSED |
| CP-FIX-06 | `FakeMeshingStrategy` genera mallas `glTF` válidas y distintas para órgano, tumor y lesiones | Volumen y máscara `(8, 8, 8)` + 2 regiones | `MeshSet` con `organ`, `tumor` y 2 `lesions`, todos iniciando en `b"glTF"` y los 4 binarios distintos entre sí | 4 binarios `glTF` válidos y distintos | PASSED |
| CP-FIX-07 | `FakeMeshingStrategy` sin regiones no genera mallas de lesiones | Máscara `(8, 8, 8)` y lista vacía `[]` | `meshes.lesions == ()` | Tupla vacía confirmada | PASSED |
| CP-FIX-08 | `RecordingProgress` registra los eventos de etapas en orden estricto | Secuencia `started(2)` → `completed(2)` → `failed(3)` | `events` conserva exactamente las 3 tuplas en el orden de llegada | Orden exacto verificado | PASSED |
| CP-FIX-09 | `RecordingProgress` permite inyectar un fallo en un evento específico | `fail_on=("save_volume", "it_a")` seguido de `save_volume("it_b")` | Lanza `RuntimeError` para `"it_a"` y registra normalmente `"it_b"` | Fallo controlado e independencia verificados | PASSED |
| CP-FIX-10 | `RecordingProgress` es seguro entre hilos (*thread-safe*) | 4 hilos registrando 200 eventos `stage_started` cada uno | Exactamente `800` eventos registrados sin pérdida por condición de carrera | `len(progress.events) == 800` | PASSED |
| CP-FIX-11 | `four_valid_files(seed=1)` genera 4 archivos `.npy` sin pickle, uno por ángulo | Semilla fija `seed=1` | 4 archivos con ángulos `[0, 45, 90, 135]`, forma `(128, 128)`, `float32`, todos finitos y legibles con `allow_pickle=False` | 4 proyecciones `.npy` válidas | PASSED |

### Correspondencia con las funciones de prueba

| Caso | Función de prueba (`tests/unit/services/test_fake_strategies.py`) |
|---|---|
| CP-FIX-01 | `test_fake_reconstruction_returns_the_expected_volume` |
| CP-FIX-02 | `test_fake_reconstruction_depends_on_the_projections` |
| CP-FIX-03 | `test_fake_segmentation_delivers_confidence_per_voxel` |
| CP-FIX-04 | `test_fake_segmentation_summary_has_what_the_result_store_requires` |
| CP-FIX-05 | `test_fake_segmentation_regions_match_their_mask_like_en2` |
| CP-FIX-06 | `test_fake_meshing_returns_organ_tumor_and_one_glb_per_region` |
| CP-FIX-07 | `test_fake_meshing_without_regions_has_no_lesion_meshes` |
| CP-FIX-08 | `test_recording_progress_keeps_the_events_in_order` |
| CP-FIX-09 | `test_recording_progress_can_fail_on_a_chosen_event` |
| CP-FIX-10 | `test_recording_progress_is_safe_between_threads` |
| CP-FIX-11 | `test_four_valid_files_are_npy_without_pickle_one_per_angle` |

## Criterio de fallo

Si cualquiera de los 11 casos falla, los dobles de prueba quedan invalidados respecto a los contratos del dominio y se debe actualizar el doble correspondiente en `tests/fixtures/` antes de aceptar cambios en las suites unitarias o E2E.

## Determinismo y reproducibilidad

Las 11 pruebas son **100 % deterministas**: se ejecutan completamente en memoria, sin red, sin base de datos, sin pesos de IA y con semilla fija (`seed=1`) en la generación de proyecciones. Ante el mismo código producen siempre los mismos 11 resultados aprobados en menos de un segundo.

### Comando de reproducción

```powershell
powershell -ExecutionPolicy Bypass -File tests\fixtures\run_fixtures_tests.ps1
```

## Evidencia de ejecución

Los logs y reportes congelados de la ejecución documentada están versionados en `tests/fixtures/logs/`:

| Archivo | Contenido |
|---|---|
| `ejecucion_pruebas_fixtures.log` | Salida completa de consola (`11 passed in 0.33s`) |
| `fixtures_results.xml` | Resultado JUnit XML de los 11 casos |
| `fixtures_results.html` | Reporte HTML estructurado de los 11 casos |

La carpeta `tests/fixtures/reports/` permanece en `.gitignore` porque se sobreescribe en cada ejecución local; `tests/fixtures/logs/` conserva la evidencia congelada de la entrega.
