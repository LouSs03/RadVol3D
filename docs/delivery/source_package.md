# Entrega de código fuente y datasets: punto 1.4

Los lineamientos del examen final exigen adjuntar el código directamente en Notion
como ZIP o RAR. El enlace GitHub complementa la evidencia de pruebas; no sustituye
el archivo de código fuente.

## Código del sistema

El proyecto utiliza un repositorio único. El backend está en `src/radvol3d/` y la
interfaz del navegador en `src/radvol3d/web/`. El ZIP generado con `git archive`
incluye ambos, la configuración de ejemplo, las migraciones, los scripts y las
pruebas y sus logs versionados. Registrar el commit exacto del archivo entregado.

```text
git archive --format=zip --prefix=RadVol3D/ --output=<ruta-de-entrega.zip> HEAD
```

Las dependencias, entornos virtuales, credenciales, cachés y archivos personales
no forman parte de la entrega. Los pesos y datos se distribuyen por separado,
con las rutas y condiciones descritas en los README correspondientes.

## Datos identificados en la copia local del proyecto

Los tamaños siguientes corresponden a los archivos ZIP disponibles, en MB decimales.

| Recurso | Tamaño | Contenido comprobado | Tratamiento en Notion |
|---|---:|---|---|
| `processed-20261007T070729Z-1-001.zip` | 430560880 bytes; 430.56 MB | Archivo histórico de datos procesados, con carpetas de pulmón e hígado. | Supera 100 MB: indicar esta condición o facilitar su enlace de Google Drive. La aplicación final está centrada en pulmón. |
| `drive-download-20261108T175651Z-1-001.zip` | 7810804 bytes; 7.81 MB | Una muestra LUNA16: cuatro vistas, vistas combinadas y tomografía objetivo, seis archivos NPY. | Se puede adjuntar directamente como muestra de prueba V2. No identificarla como dataset completo de entrenamiento. |

El conjunto completo utilizado para entrenar V2 no se puede reconstruir a partir de
esta muestra. Su ubicación de Drive debe confirmarse con el responsable de los datos
si se presenta como parte del material de entrenamiento. Un archivo `.pth` contiene
pesos del modelo; no constituye un dataset.

## Notebook disponible

[reconstruction_luna16_v2.ipynb](../../notebooks/reconstruction_luna16_v2.ipynb)
es la copia del cuaderno proporcionado por el responsable de V2, titulado
`EN1_Reconstruccion_Pulmon_Sprint2_v3.ipynb`. Su configuración identifica la corrida
`v3_fbp_residual_cbam_ssim`. El entrenamiento llamado v3 corresponde a la versión
V2 integrada en el producto. Se conserva el código original sin volver a ejecutarlo;
las rutas de Drive y las dependencias deben prepararse antes de reproducirlo.

El cuaderno no contiene salidas de ejecución. Su inclusión documenta el código de
entrenamiento disponible, sin acreditar métricas agregadas ni sustituir sus logs.

## Relación con el informe y los anexos

En Notion, adjuntar el ZIP en «Código fuente» y vincular el [índice de pruebas](../../tests/README.md)
en el resumen del informe técnico. El [resumen de ML e integración](../testing/ml_integration_delivery.md)
contiene los resultados derivados de logs para actualizar el Capstone.

Conservar la limitación de 36 casos externos omitidos por repetición y distinguir
las métricas de una muestra V2 de las medias del dataset. El Capstone debe indicar
la versión exacta de código entregada y el nombre real del archivo adjunto.
