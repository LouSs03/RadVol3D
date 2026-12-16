# Pruebas de integración

Código y evidencia para verificar interacciones entre componentes. Aprobar los casos
locales no demuestra que PostgreSQL/Supabase funcionen. Las pruebas que necesitan
servicios externos mantienen sus fixtures y requisitos originales.

## Escenarios

| Archivo o grupo | Escenario | Componentes y dependencias |
|---|---|---|
| `services/test_local_pipeline_artifacts.py` | Cuatro etapas, archivos en orden normal/inverso y casos con/sin lesión; GLB legible y región correspondiente. | Cargador NPY, tubería, filtros, mallado y exportación reales; reconstrucción analítica, segmentación controlada y guardado en memoria. |
| Mismo archivo, fallo de guardado | Error preparado al guardar resultados; etapa cuatro fallida y no completada. | Tubería real y puerto en memoria que falla deliberadamente. |
| `persistence/test_startup_failures_integration.py` | Host inexistente y puerto cerrado; indisponibilidad y conexión reutilizable. | Adaptador PostgreSQL y biblioteca de conexión reales, sin base disponible. |
| `persistence/test_study_registration_integration.py` | Registro, identificación, duplicados y altas simultáneas. | PostgreSQL y almacenamiento de pruebas. |
| `persistence/test_study_lifecycle_integration.py` | Carga, reclamo único y estudios interrumpidos. | PostgreSQL y almacenamiento de pruebas. |
| `persistence/test_processing_progress_integration.py` | Etapas, tiempos, modelos y rechazo de estudios desconocidos. | PostgreSQL y almacenamiento de pruebas. |
| `persistence/test_result_storage_integration.py` | Resultados, lesiones, archivos y rechazo de valores inválidos. | PostgreSQL y almacenamiento de pruebas. |
| `persistence/test_study_history_integration.py` | Historial, volúmenes y filtros por identificación. | PostgreSQL y almacenamiento de pruebas. |
| `services/test_pipeline*_integration.py` | Flujo completo, fallos y compensación. | Servicio y persistencia reales; estrategias controladas según fixtures. |
| `services/test_delete_study_integration.py` | Eliminación y restricciones durante el procesamiento. | Servicio y persistencia reales. |
| `services/test_organ_mesh_regeneration_integration.py` | Regeneración preservando el resto de resultados. | Servicio y persistencia reales. |

Un caso negativo aprueba cuando detecta correctamente el error esperado; no significa
que pytest haya fallado.

## Datos técnicos

Desde la raíz del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install -e .
```

La integración local no necesita PyTorch: usa cuatro NPY de `128 × 128`, semilla 42,
un volumen elipsoidal analítico y máscaras controladas. Marching Cubes exporta las
geometrías y trimesh vuelve a abrirlas. Vértices y etapas se registran en JUnit.
Para inferencia con modelos reales, ver [ML](../ml/README.md).

## Configuración externa cuando esté disponible

Las fixtures leen **solo `.env.test`**. Si falta, omiten los casos que lo requieren.
No copiar `.env`: las pruebas remotas crean y borran sus propios estudios.

1. Disponer de un proyecto Supabase exclusivo de pruebas y su bucket.
2. Aplicar el esquema y migraciones de [docs/database/schema](../../docs/database/schema).
3. Copiar `.env.test.example` a `.env.test` y configurar `DATABASE_URL`,
   `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` y `STORAGE_BUCKET` de ese proyecto.
4. Ejecutar la suite; la limpieza usa el prefijo de sesión `it_<token>_`.

Claves y archivos de entorno no forman parte de esta entrega.

## Ejecución y salidas

```powershell
.\tests\integration\run_integration_tests.ps1
```

Alternativa multiplataforma, usando el intérprete del entorno:

```text
python scripts/run_test_evidence.py --suite integration --repetitions 2
```

El script PowerShell acepta `-Python <ruta-del-interprete>` y `-Repetitions <n>`.
Se ejecutan dos procesos independientes. Los resultados quedan en
`tests/integration/results/<fecha_hora_Lima>/`:

| Archivo | Utilidad |
|---|---|
| `environment.json` | Versiones, commit base y hashes del código. |
| `run_*/pytest.log` | Salida real de pytest, motivos y advertencias. |
| `run_*/results.xml` | JUnit, fuente de estados y propiedades. |
| `run_*/results.json`, `run_*/test_cases.csv` | Casos, duración y motivo. |
| `section_5_tables.md` | Tablas para la ficha técnica derivadas de JUnit. |
| `summary.json`, `report.html` | Comparación entre ejecuciones y consulta visual. |

Omitidas no significa ejecutadas ni aprobadas. Los registros incluyen todos los
estados. La repetibilidad compara estados y propiedades, no duraciones ni códigos
aleatorios. Los tiempos de pruebas no son latencia del sistema desplegado.

## Evidencia del 9 de diciembre de 2026

Dos ejecuciones: **9 aprobadas y 35 omitidas por repetición**, sin fallos. Los
estados y las propiedades fueron repetibles. Los 35 casos que requieren `.env.test`
siguen pendientes; esta entrega no declara verificada la persistencia remota.

- [Tablas de la sección 5](results/20261209_154137/section_5_tables.md).
- [Reporte HTML](results/20261209_154137/report.html).
- [Resumen JSON](results/20261209_154137/summary.json).
- [Log de la primera ejecución](results/20261209_154137/run_01/pytest.log).
- [Log de la segunda ejecución](results/20261209_154137/run_02/pytest.log).
- [Entrega conjunta e interpretación](../../docs/testing/ml_integration_delivery.md).
