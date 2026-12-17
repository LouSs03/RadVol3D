# Casos de prueba — Pruebas de humo (Smoke Testing)

Tipo de prueba: **prueba de humo de caja negra sobre el servicio desplegado**
Archivo de pruebas: `tests/humo/test_smoke_deployment.py`
URL verificada: `https://radvol3d.me` (configurable vía `SMOKE_BASE_URL`)
Total de casos: **6**

## Justificación de la selección

Las pruebas de humo validan en pocos segundos que los componentes críticos del
despliegue en producción (Nginx con HTTPS/TLS, FastAPI/Uvicorn, vistas HTML del
frontend y conexión con Supabase PostgreSQL) están operativos después de una
publicación. Su ejecución es completamente no destructiva (solo peticiones `GET`)
y evita invertir tiempo en pruebas E2E o demostraciones si el servidor presenta
un fallo básico de arranque o conectividad.

## Casos de prueba

| ID | Escenario | Entrada | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| CP-HUMO-01 | Salud y configuración del backend | `GET https://radvol3d.me/health` | `200 OK`, JSON con `status="ok"`, `grid_size=128`, `mm_per_voxel=2.5`, `projection_angles=[0,45,90,135]` | Verificado en 2 corridas (`run_01` y `run_02`) | PASSED |
| CP-HUMO-02 | Redirección HTTP a HTTPS y TLS | `GET http://radvol3d.me/health` | Redirección a `https://` y `200 OK` con certificado válido | Redirección y TLS válidos en 2 corridas | PASSED |
| CP-HUMO-03 | Carga de la interfaz principal | `GET https://radvol3d.me/static/` | `200 OK`, `text/html` con `RadVol 3D` y selectores de ambos modos | Verificado en 2 corridas | PASSED |
| CP-HUMO-04 | Carga del visor de 1 radiografía | `GET https://radvol3d.me/static/radiograph_viewer.html` | `200 OK`, `text/html` válido | Verificado en 2 corridas | PASSED |
| CP-HUMO-05 | Conectividad real con Supabase | `GET https://radvol3d.me/studies` | `200 OK`, JSON con lista `items` | Verificado en 2 corridas | PASSED |
| CP-HUMO-06 | Manejo controlado de estudio inexistente | `GET https://radvol3d.me/studies/smoke_no_existe/status` | `404 Not Found`, JSON con clave `detail` | Verificado en 2 corridas | PASSED |

## Determinismo y reproducibilidad

Las 6 pruebas son de solo lectura y no modifican registros en Supabase. Se
ejecutaron en dos procesos independientes (`run_01` y `run_02`) obteniendo
exactamente el mismo veredicto (`6 passed, 0 failed` en `5,34 s` y `5,09 s`).
La evidencia congelada está en `tests/humo/results/20261217/`.
