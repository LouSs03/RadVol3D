# RadVol3D

Sistema web de reconstrucción volumétrica y visualización pulmonar. Este repositorio
contiene el backend Python/FastAPI y el frontend HTML/CSS/JavaScript en
`src/radvol3d/web/`; ambos se incluyen en un único archivo de código fuente.

## Documentación y entrega

- [Índice de todas las pruebas: código, scripts y logs](tests/README.md).
- [Resumen de pruebas ML e integración para el informe técnico](docs/testing/ml_integration_delivery.md).
- [Preparación del código y los datasets para el punto 1.4](docs/delivery/source_package.md).
- [Documentación técnica](docs/README.md).
- [Configuración de LUNA16 V2](docs/reconstruction_luna16_v2.md).

## Preparación del entorno

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install -e .
```

Los modelos reales requieren además PyTorch y sus pesos; consultar la documentación
de cada motor y el [README de ML](tests/ml/README.md). Completar la configuración
local desde los archivos de ejemplo del repositorio. Las credenciales, los pesos y
los datasets se gestionan por separado.

```text
uvicorn radvol3d.main:app
```

Las pruebas remotas utilizan un proyecto exclusivo configurado en `.env.test`.
Los resultados omitidos por falta de este entorno se declaran como pendientes.

## Licencia

Este proyecto usa un doble licenciamiento:

- **Código:** [MIT](LICENSE).
- **Datos:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE-DATA).

© 2026 Lourdes Bautista Reyes, Piero Alejandro Leyva, Oscar Morán Zapata, Bray Vargas Pérez.
