# Índice de pruebas y evidencias

Este índice reúne los grupos de pruebas del proyecto y enlaza sus escenarios,
código, scripts de ejecución y resultados publicados. Los conteos de cada fila
pertenecen al log enlazado: no se suman como si procedieran de una única ejecución.

| Grupo | Escenarios y código | Ejecutor | Evidencia publicada |
|---|---|---|---|
| Unitarias | [README y casos](unit/README.md) | [PowerShell](unit/run_unit_tests.ps1) | [Log del equipo: 1164 aprobadas y 1 omitida](unit/logs/ejecucion_pruebas_unitarias.log). Es una ejecución histórica anterior a nuevas pruebas auxiliares. |
| Caja blanca | [Alcance, casos y código](caja_blanca/README.md) | [PowerShell](caja_blanca/run_white_box_tests.ps1) | [22 aprobadas en cada ejecución y cobertura de ProcessingPipeline](caja_blanca/README.md#resultados). Reutiliza casos unitarios y de integración. |
| Integración | [README y casos](integration/README.md) | [PowerShell](integration/run_integration_tests.ps1) | [Tablas y registros: 9 aprobadas y 35 omitidas por repetición](integration/results/20261209_154137/section_5_tables.md), dos procesos. |
| ML | [README y casos](ml/README.md) | [PowerShell](ml/run_ml_tests.ps1) | [Tablas y registros: 8 aprobadas y 1 omitida por repetición](ml/results/20261209_153526/section_5_tables.md), dos procesos. |
| Arquitectura | [README](architecture/README.md) y [casos](architecture/CASOS_DE_PRUEBA.md) | [PowerShell](architecture/run_architecture_tests.ps1) o [Shell](architecture/run_architecture_tests.sh) | [JUnit: 9 aprobadas](architecture/logs/architecture_results.xml) y [registro de repeticiones](architecture/logs/determinismo.txt). |
| Concurrencia y carga | [Casos concurrentes](concurrency/README.md) y [escenario Locust](concurrency/load/README.md) | [Locust](concurrency/load/locustfile.py) | [Log: 183 solicitudes, 10 usuarios y 0 fallos](concurrency/load/logs/ejecucion_prueba_concurrencia.log). Los conteos son solicitudes HTTP. |
| E2E / caja negra | [README](e2e/README.md) y [casos](e2e/CASOS_DE_PRUEBA.md) | [PowerShell](e2e/run_e2e_tests.ps1) · [Selenium](e2e/run_selenium_e2e.ps1) | [Dobles: 1 aprobada (70.33 s)](e2e/logs/ejecucion_pruebas_e2e.log), [pesos reales: 1 aprobada (167.53 s)](e2e/logs/ejecucion_pruebas_e2e_pesos_reales.log) y [Selenium Chrome: 2 aprobadas (319.59 s)](e2e/logs/ejecucion_selenium_e2e.log). |
| Humo de despliegue | [README](humo/README.md) y [casos](humo/CASOS_DE_PRUEBA.md) | [PowerShell](humo/run_smoke_tests.ps1) | [6 aprobadas en cada ejecución contra https://radvol3d.me](humo/README.md#resultados), dos procesos. |

Los [dobles de prueba](fixtures/README.md) ([casos](fixtures/CASOS_DE_PRUEBA.md), [log: 11 aprobadas](fixtures/logs/ejecucion_pruebas_fixtures.log)) son recursos de apoyo para escenarios
controlados. Las pruebas del visor están en [unit/web](unit/web/) y se ejecutan
con `node --test "tests/unit/web/*.js"`.

## Resumen verificable de ML e integración

El 9 de diciembre de 2026 se ejecutó cada grupo dos veces en procesos independientes.
En ambas repeticiones se obtuvieron estos resultados:

| Grupo | Registros | Aprobadas | Fallidas | Errores | Omitidas |
|---|---:|---:|---:|---:|---:|
| ML | 9 | 8 | 0 | 0 | 1 |
| Integración | 44 | 9 | 0 | 0 | 35 |

Los estados y las propiedades numéricas fueron repetibles. Las 36 omisiones por
repetición corresponden al entorno externo de pruebas no configurado; no se
cuentan como aprobaciones. El [resumen de entrega](../docs/testing/ml_integration_delivery.md)
explica el alcance, la muestra V2 y el ajuste del comparador de confianza de EN-2.

El [ejecutor común](../scripts/run_test_evidence.py) genera logs, JUnit XML, JSON,
CSV, tablas y HTML. Cada entrega guarda versiones del entorno, hashes del código,
semillas y motivos de omisión. La repetibilidad de estados y propiedades se
distingue de la duración, que puede variar.

## Relación con las pruebas solicitadas para la evaluación

- Funcionalidad y caja negra: casos de API y recorrido E2E; la plantilla Excel de
  casos funcionales debe adjuntarse por separado en Notion cuando corresponda.
- Lógica interna y caja blanca: [rutas de éxito y error de ProcessingPipeline,
  cobertura de líneas y ramas, y evidencia de dos ejecuciones](caja_blanca/README.md).
- Integración, carga, arquitectura y ML: escenarios y evidencias de la tabla.
- Humo de un despliegue: [comprobación del servicio desplegado en https://radvol3d.me en dos procesos independientes](humo/README.md).
- Agentes de IA: los modelos de reconstrucción y segmentación no constituyen por
  sí mismos un sistema de agentes que ejecute herramientas autónomamente.

Los logs de otros grupos se conservan como evidencias del equipo. Este índice
no atribuye esas ejecuciones al responsable de ML e integración.
