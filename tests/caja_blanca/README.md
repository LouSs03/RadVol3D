# Pruebas de caja blanca de RadVol3D

## Alcance

Se evaluó [`ProcessingPipeline`](../../src/radvol3d/services/pipeline/processing_pipeline.py).
Este componente coordina las cuatro etapas, decide cuándo persistir datos y
registra el resultado de cada etapa. Los casos ejercitan el flujo de ejecución,
la condición de guardado y el manejo de excepciones, incluidos los errores
que pueden ocurrir al registrar un fallo.

## Escenarios y casos

| Escenario | Entrada o condición | Resultado esperado | Resultado observado en ambas ejecuciones |
|---|---|---|---|
| Ejecución normal | Cuatro proyecciones NPY, con y sin lesión, en orden normal e inverso | Completar las etapas 1 a 4, conservar el volumen y exportar un GLB legible. La geometría de la lesión corresponde a la segmentación controlada. | Aprobado en las cuatro combinaciones. |
| Fallo de cada etapa | El filtro de una de las etapas 1 a 4 lanza una excepción | Registrar el fallo, propagar `StageFailedError` e interrumpir el flujo. | Aprobado para las cuatro etapas. |
| Fallo al guardar | Inyectar un error en `save_volume` o `save_result` | Marcar como fallida la etapa asociada. Si falla el guardado final, conservar el volumen anterior y dejar el resultado final sin guardar. | Aprobados los dos fallos unitarios y el fallo de guardado final en integración local. |
| Fallo al registrar un error | El filtro falla y el registro de etapa fallida también lanza una excepción | Propagar `StageFailedError` con la etapa original. | Aprobado. |
| Modo de radiografía | Entrada DICOM y reconstrucción remota controladas | Ejecutar las cuatro etapas y transmitir estados. Ante una entrada inválida o un fallo de reconstrucción, registrar el error en la etapa correspondiente. | Aprobados los cuatro casos. |

Los archivos enlazados incluyen los casos de orden de ejecución, persistencia,
aislamiento de corridas y contenido de los mensajes de error. Los XML y logs
identifican individualmente los 22 casos.

- [Código de las pruebas unitarias del flujo](../unit/services/test_processing_pipeline.py)
- [Código de las pruebas unitarias del modo de radiografía](../unit/services/test_radiograph_pipeline.py)
- [Código de las pruebas de integración local y exportación GLB](../integration/services/test_local_pipeline_artifacts.py)

## Ejecución

Desde la raíz del repositorio, con el proyecto y las dependencias de
`requirements-dev.txt` instalados en el entorno virtual:

```powershell
.\tests\caja_blanca\run_white_box_tests.ps1 -OutputDirectory tests/caja_blanca/results/repeticion
```

El [ejecutor](run_white_box_tests.ps1) inicia dos procesos de pytest y registra
el entorno, el log, JUnit XML y la cobertura de ramas en JSON. Usamos entradas
controladas, proyecciones con semilla 42 en integración local y archivos en
memoria. Esta comprobación se reproduce sin Supabase, pesos de modelos ni Colab.

## Resultados

El 16 de diciembre de 2026 aprobaron **22 casos en cada uno de dos procesos
independientes**. En ambos se ejecutaron las mismas **53 líneas ejecutables de
53** y las mismas **4 ramas de 4** del módulo `processing_pipeline.py`.
La medición corresponde a ese archivo.

| Ejecución | Aprobadas | Fallidas | Líneas | Ramas | Evidencia |
|---|---:|---:|---:|---:|---|
| 1 | 22 | 0 | 53/53 (100 %) | 4/4 (100 %) | [Log](results/20261216/run_01/pytest.log) · [JUnit](results/20261216/run_01/results.xml) · [Cobertura](results/20261216/run_01/coverage.json) |
| 2 | 22 | 0 | 53/53 (100 %) | 4/4 (100 %) | [Log](results/20261216/run_02/pytest.log) · [JUnit](results/20261216/run_02/results.xml) · [Cobertura](results/20261216/run_02/coverage.json) |

[Commit base y versiones del entorno](results/20261216/environment.txt). En las
evidencias publicadas se sustituyeron la ruta local del repositorio y el nombre
del equipo.
