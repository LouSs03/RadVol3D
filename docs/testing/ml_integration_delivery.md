# Aplicación de pruebas de ML e integración

Fecha de ejecución: **9 de diciembre de 2026**, hora de Lima. Revisión base:
`9219f9d849eba587e2e90392f0a64a0d664f805c`. Los manifiestos de entorno guardan los
hashes del código de pruebas ejecutado sobre esa base, antes de crear el commit
de entrega. Los escenarios y datos se detallan en los README de
[ML](../../tests/ml/README.md) e [integración](../../tests/integration/README.md).

## Texto para la sección 5 de la ficha técnica

Se implementó un ejecutor automatizado con pytest para verificar los modelos de
reconstrucción y segmentación, la generación de mallas y la interacción entre
componentes de la tubería. Cada suite se ejecutó dos veces en procesos separados.
Se conservaron los logs y los resultados JUnit; a partir de estos se generaron
archivos JSON, CSV, tablas y reportes HTML. Las semillas y el número de hilos se
fijaron para comprobar la repetibilidad de estados y propiedades numéricas.

Las pruebas ML verificaron EN-1 V1, la versión LUNA16 V2, X2CT y EN-2 con sus pesos
reales. También se comprobó el mallado en tres casos pulmonares TA-2. En integración
local se verificaron el cargador de proyecciones, las cuatro etapas, los filtros
y la exportación GLB mediante casos con y sin lesión, orden de archivos invertido
y un error preparado de guardado. Estas pruebas locales utilizan estrategias
controladas y un puerto de persistencia en memoria. Se verificó además el manejo
de conexiones PostgreSQL no disponibles.

En la entrega final se obtuvieron los siguientes resultados por repetición:

| Suite | Registros | Ejecutadas | Aprobadas | Fallidas | Errores | Omitidas | Repeticiones |
|---|---:|---:|---:|---:|---:|---:|---:|
| ML | 9 | 8 | 8 | 0 | 0 | 1 | 2 |
| Integración | 44 | 9 | 9 | 0 | 0 | 35 | 2 |

Los estados y las propiedades registradas coincidieron entre las dos ejecuciones
de cada suite. Los tiempos variaron y se conservan en las tablas originales.
Los 36 casos omitidos por repetición requieren un Supabase exclusivo de pruebas
configurado en `.env.test`. Por ello, la persistencia remota y el estudio completo
con modelos reales y servicios externos permanecen pendientes de ejecutar.

## Resultados cuantitativos de la muestra V2

El caso V2 dispone de su tomografía de referencia y permite calcular estas
métricas. Los valores provienen de las propiedades JUnit de ambas ejecuciones:

| Métrica | Valor de un caso |
|---|---:|
| MAE | 0.0462056451 |
| MSE | 0.0087326716 |
| PSNR | 20.5885286981 dB |
| SSIM 3D, rango de datos 1.0 | 0.6790634620 |
| Diferencia máxima frente a la predicción previa | 0.0 |

Estas cifras corresponden a una muestra pareada; no son un promedio del conjunto
de prueba ni métricas de nuevos estudios sin referencia. Las máscaras históricas
de EN-2 se usan para regresión numérica, no como anotaciones clínicas independientes.
La prueba X2CT verifica formato y repetibilidad con una imagen sintética: obtuvo
diferencia máxima de **0 HU** entre dos cargas limpias de los pesos en cada proceso.

## Hallazgo y ajuste de la prueba de EN-2

El primer ensayo se conservó completo, incluyendo un fallo repetido del comparador
estricto del resumen. La máscara coincidió exactamente y la diferencia máxima de
probabilidades fue `4.5299530029296875e-6`, inferior a la tolerancia original `1e-5`.
El único campo diferente fue `confidence_min` de una región: `0.3040` frente a
`0.3039`. El resumen publica cuatro decimales; una pequeña variación de inferencia
puede cruzar el límite de redondeo.

Se ajustó únicamente el comparador de los campos de confianza para admitir un
paso de esa precisión (`1e-4`). Máscara, geometría, volúmenes, centroides, ubicación
e identificadores siguen con igualdad exacta, y el límite original de probabilidades
se conserva. Se añadieron pruebas que rechazan cambios geométricos, valores no
finitos y diferencias mayores de confianza. No se regeneraron las referencias.

La repetibilidad del primer ensayo también fue positiva: repitió el mismo fallo.
**Repetible no significa aprobado**. La tabla principal corresponde al ensayo final
posterior al ajuste del comparador.

## Evidencia y código

| Entrega | Tablas derivadas de logs | Registro estructurado |
|---|---|---|
| ML final | [Tablas](../../tests/ml/results/20261209_153526/section_5_tables.md) | [Resumen](../../tests/ml/results/20261209_153526/summary.json) |
| Integración final | [Tablas](../../tests/integration/results/20261209_154137/section_5_tables.md) | [Resumen](../../tests/integration/results/20261209_154137/summary.json) |
| ML inicial, con el fallo conservado | [Tablas](../../tests/ml/results/20261209_152332/section_5_tables.md) | [Resumen](../../tests/ml/results/20261209_152332/summary.json) |

Cada carpeta incluye el entorno, `run_01` y `run_02` con sus logs, XML, JSON y CSV,
y un reporte HTML. El [ejecutor](../../scripts/run_test_evidence.py) genera las
tablas desde JUnit; no estima casos ausentes. Las instrucciones de preparación,
los escenarios y sus dependencias están en los dos README.

Los tiempos incluyen la ejecución de pytest y no deben presentarse como tiempos
de reconstrucción del servicio desplegado. La validación clínica y la calidad en
todo el conjunto de prueba requieren una evaluación independiente más amplia.
