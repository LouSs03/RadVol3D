# Pruebas de arquitectura

Responden una sola pregunta: **¿alguien se saltó una capa?**

El sistema es un monolito organizado en capas cerradas, donde cada capa solo puede
invocar a la inmediatamente inferior. Esa regla no vive en un acuerdo verbal ni en un
diagrama: vive en estas pruebas, que fallan la integración continua si alguien la rompe.
Si una prueba falla, se corrige el import, nunca la prueba.

## 1. Escenario

Las pruebas leen el código fuente de `src/radvol3d/` con el analizador sintáctico de
Python (`ast`), extraen todos los imports de cada archivo y comprueban dos cosas: qué
capas del propio paquete puede importar cada capa, y qué librerías externas tiene
prohibidas cada una.

| Capa | Solo puede importar | Librerías prohibidas |
|---|---|---|
| `domain` | nada | `fastapi`, `starlette`, `psycopg`, `supabase`, `torch` |
| `persistence` | `domain`, `config` | `fastapi`, `starlette` |
| `services` | `persistence`, `domain`, `config` | `fastapi`, `starlette` |
| `api` | `services`, `domain`, `config` | `psycopg`, `psycopg_pool`, `storage3`, `supabase`, `torch` |

La lógica de la restricción es que la persistencia no debe saber que existe una web, y
la presentación no debe saber que existe una base de datos. El dominio es el piso: si
dependiera de otra capa habría un ciclo.

## 2. Datos técnicos

| Dato | Valor |
|---|---|
| Framework | pytest |
| Marcador | `architecture` (definido en `pyproject.toml`) |
| Archivo de pruebas | `tests/architecture/test_layer_boundaries.py` |
| Intérprete | `.venv\Scripts\python.exe` (lo elige el script automáticamente) |
| Script de ejecución | `tests/architecture/run_architecture_tests.ps1` |
| Conversor de reporte | `tests/unit/junit_a_html.py` (solo biblioteca estándar) |
| Dependencias externas | **Ninguna.** No necesita base de datos, red, servicio levantado ni PyTorch |
| Técnica | Análisis estático del árbol de sintaxis (`ast`), sin ejecutar el código analizado |

### Ejecutar con el script (recomendado)

```powershell
powershell -ExecutionPolicy Bypass -File tests\architecture\run_architecture_tests.ps1
```

Para comprobar además que el resultado es determinista:

```powershell
powershell -ExecutionPolicy Bypass -File tests\architecture\run_architecture_tests.ps1 -Repeticiones 3
```

### Ejecutar a mano (sin el script)

```powershell
.venv\Scripts\python.exe -m pytest tests/architecture -m architecture -v
```

## 3. Salidas

Los reportes se generan en `tests/architecture/reports/`.

| Archivo | Contenido |
|---|---|
| `architecture_results.html` | **Documento ordenado**: resumen (total, pasaron, fallaron, errores, omitidas) y tabla por prueba con su estado y el log de las fallidas. Ábrelo en el navegador. |
| `architecture_results.xml` | Resultados en formato JUnit XML (estándar para CI u otros visores) |
| `determinismo.txt` | Salida completa de cada repetición y el veredicto de determinismo (solo con `-Repeticiones`) |

## 4. Determinismo

Estas pruebas son **deterministas por construcción**, y es el punto que las distingue del
resto de la suite. No consultan la base de datos, no hacen peticiones de red, no cargan
modelos ni dependen de pesos entrenados, y no usan valores aleatorios ni la hora del
sistema. Se limitan a leer archivos `.py` y a recorrer su árbol sintáctico.

En consecuencia, **ante el mismo árbol de archivos la salida es siempre idéntica**: las
mismas pruebas, en el mismo orden, con el mismo veredicto. Lo único que varía entre
ejecuciones es la duración en segundos, que depende de la carga de la máquina y por eso
no se reporta como resultado.

El modo `-Repeticiones` del script comprueba esto de forma automática: ejecuta la suite
varias veces, normaliza la salida quitando los porcentajes de avance y compara. Solo
declara **DETERMINISTA** si todas las repeticiones coinciden exactamente.

## 5. Resultado documentado (ejecución de referencia)

> Completar con los datos de la ejecución real. No copiar valores de otra máquina.

| Métrica | Valor |
|---|---|
| Pruebas ejecutadas | 9 |
| Pasaron | 9 |
| Fallaron | 0 |
| Errores | 0 |
| Omitidas | 0 |
| Repeticiones para determinismo | 3 |
| Veredicto de determinismo | DETERMINISTA |
| Fecha de ejecución | 2026-12-09 |
| Entorno | WSL2 Ubuntu · Python 3.12.3 · pytest 9.2.0 |

### Detalle por prueba

| # | Prueba | Parámetro | Estado |
|---|---|---|---|
| 1 | `test_a_layer_only_imports_the_allowed_layers` | `api` | |
| 2 | `test_a_layer_only_imports_the_allowed_layers` | `domain` | |
| 3 | `test_a_layer_only_imports_the_allowed_layers` | `persistence` | |
| 4 | `test_a_layer_only_imports_the_allowed_layers` | `services` | |
| 5 | `test_a_layer_does_not_import_forbidden_libraries` | `api` | |
| 6 | `test_a_layer_does_not_import_forbidden_libraries` | `domain` | |
| 7 | `test_a_layer_does_not_import_forbidden_libraries` | `persistence` | |
| 8 | `test_a_layer_does_not_import_forbidden_libraries` | `services` | |
| 9 | `test_the_domain_does_not_depend_on_anything_in_the_package` | — | |
