# Ensayo inicial conservado

Este ensayo ejecutó dos veces el comparador original de resúmenes con igualdad
estricta: **7 aprobadas, 1 fallida y 1 omitida por repetición**. Los logs no se han
reescrito para ocultar el fallo. La repetibilidad positiva refleja que el mismo
resultado, incluido el fallo, apareció en ambos procesos.

El fallo correspondió al redondeo de `confidence_min` en EN-2; su máscara era
idéntica y sus probabilidades estaban dentro de la tolerancia original. El código
de prueba se ajustó para la precisión publicada de confianza, conservando los
controles exactos de geometría.

Consultar el [ensayo final](../20261209_153526/section_5_tables.md) y la
[interpretación del hallazgo](../../../../docs/testing/ml_integration_delivery.md).
