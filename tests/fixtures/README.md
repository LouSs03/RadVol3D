# Fixtures y dobles de prueba

Módulos de soporte que proveen dobles de prueba (*test doubles*) y generadores de
archivos sintéticos en memoria para las suites unitaria, de integración y E2E,
eliminando la dependencia de PyTorch, pesos de modelos, base de datos real o datos
personales de pacientes.

---

## 1. Escenario

Los fixtures permiten aislar cada capa del backend con entradas deterministas y
respuestas controladas (incluyendo escenarios de fallo). Su consistencia con los
contratos reales del sistema se valida directamente mediante
`tests/unit/services/test_fake_strategies.py`:

| Archivo | Qué provee |
|---|---|
| `tests/fixtures/fake_container.py` | `FakeServiceContainer`: doble del contenedor de servicios para pruebas de la aplicación |
| `tests/fixtures/fake_database.py` | `FakeDatabase`, `FakeConnection`, `FakeCursor` y excepciones simuladas de PostgreSQL (`UniqueViolation`, `CheckViolation`, `OperationalError`, etc.) |
| `tests/fixtures/fake_object_storage.py` | `InMemoryBucket`: simulación en memoria del bucket de Supabase Storage |
| `tests/fixtures/fake_progress.py` | `RecordingProgress`: registra en orden los eventos de progreso del pipeline y permite simular fallos controlados |
| `tests/fixtures/fake_strategies.py` | Estrategias dobles (`Fake*` y `Failing*`) para reconstrucción, segmentación, mallado y modo radiografía |
| `tests/fixtures/projection_files.py` | Generadores en memoria de archivos `.npy` válidos e inválidos (`NaN`, `Inf`, `pickle`, PNG, forma o tipo erróneo) |
| `tests/fixtures/radiograph_files.py` | Generadores de archivos `DICOM` mínimos (`fake_dicom`) y volúmenes `NIfTI` (`nifti_bytes`) |
| `tests/fixtures/x2ct_fakes.py` | `FakeX2ctReconstructor`, `nifti_bytes`, `png_bytes` y `metadata` para probar X2CT-GAN sin PyTorch ni pesos |

---

## 2. Datos técnicos

| Dato | Valor |
|---|---|
| Framework | pytest |
| Suite de validación directa | `tests/unit/services/test_fake_strategies.py` |
| Intérprete | `.venv\Scripts\python.exe` (lo elige el script automáticamente) |
| Script de ejecución | `tests/fixtures/run_fixtures_tests.ps1` |
| Conversor de reporte | `tests/unit/junit_a_html.py` (solo biblioteca estándar) |

### Ejecutar con el script (recomendado)

Desde la **raíz del proyecto** (`RadVol3D`), en PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File tests\fixtures\run_fixtures_tests.ps1
```

El script se ubica en la raíz, usa el Python de `.venv`, ejecuta las pruebas que
verifican los dobles de `tests/fixtures/`, genera el JUnit XML y lo convierte en
un documento HTML ordenado.

### Ejecutar a mano (sin el script)

```powershell
.venv\Scripts\python.exe -m pytest tests/unit/services/test_fake_strategies.py -v
```

---

## 3. Salidas

Los reportes se generan en `tests\fixtures\reports\`:

| Archivo | Contenido |
|---|---|
| `fixtures_results.html` | **Documento ordenado**: resumen (total, pasaron, fallaron, errores, omitidas) + tabla con estado y duración de cada prueba de validación de fixtures. Ábrelo en el navegador. |
| `fixtures_results.xml` | Resultados en formato JUnit XML (estándar para CI u otros visores) |

> La carpeta `tests/fixtures/reports/` está en `.gitignore`: son resultados de
> ejecución, no código, por eso no se suben al repositorio.

### Resultado documentado (ejecución de referencia)

Ejecutando `run_fixtures_tests.ps1` sobre los dobles de estrategias, progreso y
archivos de proyección:

| Métrica | Valor |
|---|---|
| Pruebas ejecutadas | 11 |
| Pasaron | **11** |
| Fallaron | 0 |
| Errores | 0 |
| Omitidas | 0 |
| Duración | ~0.28 s |

**Lectura:** los 11 casos de verificación pasan al 100 %, confirmando que las
estrategias simuladas respetan los mismos contratos de salida, concurrencia entre
hilos y estructura de regiones que los modelos reales del sistema.
