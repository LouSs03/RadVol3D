# Pruebas de modelos de aprendizaje automático

Código, escenarios y evidencia de ejecuciones reales de `pytest`. Las tablas de la
sección 5 se generan desde JUnit con [el ejecutor](../../scripts/run_test_evidence.py).

## Escenarios

| Código | Escenario y comprobación | Datos |
|---|---|---|
| `test_en1_regression.py` | EN-1 V1 conserva su salida original; diferencia máxima ≤ `1e-5`, forma y tipo correctos. | Phantom y referencia históricos con SHA-256 verificado. |
| `test_en2_regression.py` | EN-2 conserva máscara, probabilidades y resumen; el adaptador alinea los identificadores. | Volumen gaussiano y reconstrucción del phantom; referencias históricas verificadas. |
| `test_current_reconstruction_models.py`, caso V2 | Conserva la inferencia previa y calcula MAE, MSE, PSNR y SSIM contra la tomografía objetivo. | Una muestra proporcionada de LUNA16 y una predicción previa independiente de esta prueba. |
| Mismo archivo, caso X2CT | Dos cargas limpias producen el mismo volumen y los cuatro archivos estándar; forma, tipo y rango HU válidos. | PNG sintético y pesos oficiales con prefijo SHA-256 `9d9241a5062f`. |
| `test_lung_organ_mesh.py` | Región compatible con aire/pulmón en la tomografía original; tamaño y GLB no vacío. | Casos TA-2 con cuatro proyecciones y volumen original. |
| `test_example_study.py` | Estudio completo con modelos reales, persistencia y almacenamiento. | Necesita además Supabase exclusivo de pruebas. |

La regresión comprueba que se conserva la salida; no demuestra exactitud clínica.
Las métricas V2 corresponden **a un solo caso con referencia**, no a cualquier
estudio nuevo del usuario ni a todo el conjunto de prueba. El caso sintético X2CT
verifica el adaptador y la exportación, no la calidad anatómica ni la carga DICOM web.

### Precisión del resumen de EN-2

La máscara se exige idéntica y el error máximo de probabilidades sigue limitado a
`1e-5`. Los campos `confidence`, `confidence_min`, `confidence_max` y
`global_confidence` se publican redondeados a cuatro decimales: se admite una
diferencia de un paso (`1e-4`, más margen de representación binaria). El resto
del resumen —regiones, volúmenes, centroides, localización e identificadores—
se compara exactamente. El comparador tiene pruebas que rechazan cambios de dos
pasos, valores no finitos, regiones ausentes y cambios geométricos.

El primer ensayo con igualdad estricta queda conservado en
[results/20261209_152332](results/20261209_152332/section_5_tables.md): detectó
`confidence_min` de `0.3040` frente a `0.3039` en una región, con máscara idéntica y
error de probabilidades `4.529953e-6`. No se modificaron pesos ni referencias.

## Datos técnicos y preparación

Desde la raíz del repositorio, preparar un entorno compatible con PyTorch:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install -e ".[ml]"
```

Para PyTorch solo CPU, consultar [el despliegue X2CT](../../docs/x2ct/DESPLIEGUE.md).
Se usan CPU, cuatro hilos, semilla 42 en Python/NumPy/PyTorch y algoritmos
deterministas. Cada repetición arranca un proceso nuevo. Las versiones exactas
quedan en `environment.json`. El CI ordinario no instala los modelos.
Volúmenes: `128 × 128 × 128`, `float32` para EN-1/V2 e `int16` HU para el NIfTI X2CT.

Los pesos y datos no se incluyen en Git. Preparar estos artefactos:

| Ruta o manifiesto | Contenido |
|---|---|
| [reference/manifest.json](reference/manifest.json) | SHA-256 de EN-1, EN-2 y referencias originales. Ubicar bajo `.cache/models/` respetando las rutas `object`. Las fixtures pueden descargarlos si `.env.test` configura acceso al bucket de modelos del proyecto de pruebas. |
| [reference/luna16_case.json](reference/luna16_case.json) | SHA-256 de pesos V2, vistas combinadas, tomografía y predicción previa. Las rutas `object` son relativas a `.cache/models/`; no garantizan que estos archivos estén publicados en un bucket. Solicitar al equipo los artefactos exactos. |
| `.cache/models/reconstruction_x2ct/1.0.0/weights.pth` | Pesos X2CT unidos, aproximadamente 118 MB; ver documentación X2CT del proyecto. |
| `RADVOL3D_LUNG_CASES_DIR` | Por cada caso TA-2: `<case>_angle_0.npy`, `_angle_45.npy`, `_angle_90.npy`, `_angle_135.npy` y `<case>_vol.npy`. |

La muestra V2 usa matrices ZYX; el test transpone la referencia a XYZ, como el
adaptador. El SSIM se calcula en 3D con `data_range=1.0`; no mezclar con promedios
por cortes sin indicarlo. No se regeneran referencias para hacer aprobar pruebas.
Archivos ausentes producen omisión explícita; un hash incorrecto produce fallo.
El estudio completo requiere [configuración externa de pruebas](../integration/README.md).

## Ejecución

```powershell
$env:RADVOL3D_LUNG_CASES_DIR='.cache/ml_lung_cases'
.\tests\ml\run_ml_tests.ps1
```

Alternativa multiplataforma, usando el intérprete del entorno:

```text
python scripts/run_test_evidence.py --suite ml --repetitions 2
```

El script PowerShell acepta `-Python <ruta-del-interprete>` y `-Repetitions <n>`.
El ejecutor devuelve código distinto de cero ante fallos de pytest.

## Salidas para la ficha técnica, sección 5

Cada ejecución crea `tests/ml/results/<fecha_hora_Lima>/`:

- `environment.json`: revisión base, versiones, semilla y hashes del código de prueba.
- `run_01/` y `run_02/`: `pytest.log`, `results.xml`, `results.json` y `test_cases.csv`.
- `section_5_tables.md`: tablas derivadas de JUnit.
- `summary.json`: conteos y repetibilidad entre procesos.
- `report.html`: consulta de casos, motivos y tablas.

Los hashes identifican el código local respecto al commit base. `skipped` significa
pendiente de ejecutar, nunca aprobado. Se comparan estados y propiedades numéricas;
las duraciones pueden variar. Los tiempos de pruebas CPU no son latencia de producción.
El ejecutor retira claves conocidas y contraseñas antes de guardar los registros.
Pesos, datos, `.env` y `.env.test` permanecen fuera de Git.

## Evidencia final del 9 de diciembre de 2026

Dos ejecuciones: **8 aprobadas y 1 omitida por repetición**, sin fallos.
Los estados, hashes de salidas y propiedades numéricas fueron repetibles.
El caso omitido es el estudio completo que necesita Supabase de pruebas.

- [Tablas de la sección 5](results/20261209_153526/section_5_tables.md).
- [Reporte HTML](results/20261209_153526/report.html).
- [Resumen JSON](results/20261209_153526/summary.json).
- [Log de la primera ejecución](results/20261209_153526/run_01/pytest.log).
- [Log de la segunda ejecución](results/20261209_153526/run_02/pytest.log).
- [Entrega conjunta e interpretación](../../docs/testing/ml_integration_delivery.md).
