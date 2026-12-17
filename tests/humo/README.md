# Pruebas de humo de RadVol3D

## Alcance

Se evaluó el despliegue operativo de RadVol3D en `https://radvol3d.me` mediante
pruebas rápidas y no destructivas sobre los puntos de entrada públicos del sistema.
A diferencia de una prueba unitaria aislada de `/health`, esta suite consulta el
servidor real en producción (Nginx con certificado TLS, FastAPI sobre Uvicorn y
PostgreSQL en Supabase) para confirmar que la aplicación responde correctamente
tras un despliegue.

## Justificación de la selección

En un sistema web desplegado con proxy inverso HTTPS, vistas estáticas, visor 3D
y base de datos externa en Supabase, los fallos de configuración (certificados TLS,
variables de entorno, rutas estáticas o credenciales de base de datos) no se
detectan con pruebas unitarias locales. Las pruebas de humo permiten validar en
~5 segundos que el despliegue vivo está sano antes de ejecutar pruebas E2E o
demostraciones clínicas.

## Escenarios y casos

| Caso | Escenario | Entrada o condición | Resultado esperado | Resultado observado en ambas ejecuciones |
|---|---|---|---|---|
| `CP-HUMO-01` | Salud del servicio | `GET /health` sobre HTTPS | `200 OK`, JSON con `status="ok"`, `grid_size=128`, `mm_per_voxel=2.5` y ángulos `[0, 45, 90, 135]` | Aprobado en ambas repeticiones |
| `CP-HUMO-02` | Redirección HTTPS / TLS | `GET http://radvol3d.me/health` | Redirección automática a `https://` con certificado TLS válido y `200 OK` | Aprobado en ambas repeticiones |
| `CP-HUMO-03` | Interfaz web principal | `GET /static/` | `200 OK`, `text/html` con título `RadVol 3D` y selectores `projections` y `radiograph` | Aprobado en ambas repeticiones |
| `CP-HUMO-04` | Visor de 1 radiografía | `GET /static/radiograph_viewer.html` | `200 OK`, `text/html` válido | Aprobado en ambas repeticiones |
| `CP-HUMO-05` | Lectura real en Supabase | `GET /studies` | `200 OK`, JSON con lista `items` leída desde PostgreSQL | Aprobado en ambas repeticiones |
| `CP-HUMO-06` | Error 404 controlado | `GET /studies/smoke_no_existe/status` | `404 Not Found`, JSON con campo `detail` (sin error 500) | Aprobado en ambas repeticiones |

- [Código de las pruebas de humo](test_smoke_deployment.py)
- [Casos de prueba detallados](CASOS_DE_PRUEBA.md)

## Ejecución

Desde la raíz del repositorio, con el entorno virtual activo:

```powershell
powershell -ExecutionPolicy Bypass -File tests\humo\run_smoke_tests.ps1 -OutputDirectory tests/humo/results/repeticion
```

El [ejecutor](run_smoke_tests.ps1) corre dos procesos independientes de `pytest`
contra `https://radvol3d.me` (configurable con `-BaseUrl`) y guarda el entorno,
logs de consola, JUnit XML y reportes HTML.

## Resultados

El 17 de diciembre de 2026 aprobaron **6 casos de 6 en cada uno de dos procesos
independientes** contra `https://radvol3d.me`:

| Ejecución | Aprobadas | Fallidas | Omitidas | Duración | Evidencia |
|---|---:|---:|---:|---:|---|
| 1 | 6 | 0 | 0 | 5,34 s | [Log](results/20261217/run_01/pytest.log) · [JUnit](results/20261217/run_01/results.xml) · [HTML](results/20261217/run_01/results.html) |
| 2 | 6 | 0 | 0 | 5,09 s | [Log](results/20261217/run_02/pytest.log) · [JUnit](results/20261217/run_02/results.xml) · [HTML](results/20261217/run_02/results.html) |

[Commit base, URL objetivo y versiones del entorno](results/20261217/environment.txt).
Los estados HTTP y contratos verificados fueron 100 % repetibles; solo varía la
latencia de red.
