# Casos de prueba — Arquitectura

Tipo de prueba: **estructural de caja blanca (análisis estático)**
Archivo de pruebas: `tests/architecture/test_layer_boundaries.py`
Marcador pytest: `architecture`
Total de casos: **9**

## Justificación de la selección

RadVol3D es un monolito organizado en **capas cerradas**, donde cada capa solo puede
invocar a la inmediatamente inferior. Esa restricción es el principal atributo de
mantenibilidad del sistema y es lo que permite que los motores de reconstrucción sean
intercambiables (ADR-03) y que la persistencia pueda sustituirse sin tocar la API.

Una regla de arquitectura que solo vive en un diagrama se incumple en la primera
entrega apurada y nadie se entera hasta que el sistema ya es rígido. Por eso se eligió
verificarla con pruebas automáticas: **convierten el diagrama de arquitectura en una
condición ejecutable** que detiene la integración continua antes de que un import
indebido llegue a la rama principal.

Se clasifican como **caja blanca** porque requieren conocimiento de la estructura interna
del código. Se distinguen de las pruebas de cobertura en que no ejecutan el código: lo
analizan de forma estática con el árbol de sintaxis de Python (`ast`), leyendo los imports
de cada archivo. Esa diferencia es la que las hace **deterministas por construcción**.

## Escenario y técnica

Las pruebas recorren los archivos `.py` de `src/radvol3d/`, los parsean con `ast`,
extraen todos los imports (incluidos los relativos, que se resuelven a su ruta absoluta)
y los contrastan contra dos matrices de reglas.

### Matriz de dependencias permitidas entre capas

| Capa | Solo puede importar |
|---|---|
| `domain` | nada |
| `persistence` | `domain`, `config` |
| `services` | `persistence`, `domain`, `config` |
| `api` | `services`, `domain`, `config` |

### Matriz de librerías externas prohibidas

| Capa | Librerías prohibidas | Razón |
|---|---|---|
| `domain` | `fastapi`, `starlette`, `psycopg`, `supabase`, `torch` | El dominio es tecnología-agnóstico |
| `persistence` | `fastapi`, `starlette` | La persistencia no debe saber que existe una web |
| `services` | `fastapi`, `starlette` | La lógica de negocio no depende del transporte HTTP |
| `api` | `psycopg`, `psycopg_pool`, `storage3`, `supabase`, `torch` | La presentación no debe saber que existe una base de datos ni un modelo |

## Casos de prueba

| ID | Escenario | Entrada | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| CP-ARQ-01 | La capa `api` solo importa capas permitidas | Todos los `.py` de `src/radvol3d/api/` | Ningún import a capas distintas de `services`, `domain` o `config` | Sin violaciones | PASSED |
| CP-ARQ-02 | La capa `domain` solo importa capas permitidas | Todos los `.py` de `src/radvol3d/domain/` | Ningún import a otra capa del paquete | Sin violaciones | PASSED |
| CP-ARQ-03 | La capa `persistence` solo importa capas permitidas | Todos los `.py` de `src/radvol3d/persistence/` | Ningún import a capas distintas de `domain` o `config` | Sin violaciones | PASSED |
| CP-ARQ-04 | La capa `services` solo importa capas permitidas | Todos los `.py` de `src/radvol3d/services/` | Ningún import a capas distintas de `persistence`, `domain` o `config` | Sin violaciones | PASSED |
| CP-ARQ-05 | La capa `api` no importa librerías prohibidas | Todos los `.py` de `src/radvol3d/api/` | Ningún import de `psycopg`, `psycopg_pool`, `storage3`, `supabase` ni `torch` | Sin violaciones | PASSED |
| CP-ARQ-06 | La capa `domain` no importa librerías prohibidas | Todos los `.py` de `src/radvol3d/domain/` | Ningún import de `fastapi`, `starlette`, `psycopg`, `supabase` ni `torch` | Sin violaciones | PASSED |
| CP-ARQ-07 | La capa `persistence` no importa librerías prohibidas | Todos los `.py` de `src/radvol3d/persistence/` | Ningún import de `fastapi` ni `starlette` | Sin violaciones | PASSED |
| CP-ARQ-08 | La capa `services` no importa librerías prohibidas | Todos los `.py` de `src/radvol3d/services/` | Ningún import de `fastapi` ni `starlette` | Sin violaciones | PASSED |
| CP-ARQ-09 | El dominio no depende de ninguna otra capa del paquete | Todos los `.py` de `src/radvol3d/domain/` | Ningún import que empiece por `radvol3d` y no sea `domain`, evitando ciclos | Sin violaciones | PASSED |

### Correspondencia con las funciones de prueba

| Casos | Función de prueba | Parametrización |
|---|---|---|
| CP-ARQ-01 a 04 | `test_a_layer_only_imports_the_allowed_layers` | `api`, `domain`, `persistence`, `services` |
| CP-ARQ-05 a 08 | `test_a_layer_does_not_import_forbidden_libraries` | `api`, `domain`, `persistence`, `services` |
| CP-ARQ-09 | `test_the_domain_does_not_depend_on_anything_in_the_package` | — |

## Criterio de fallo

Si una capa importa algo no permitido, la prueba falla indicando el archivo y el módulo
exacto. **Se corrige el import, nunca la prueba.** La regla es inviolable por diseño: la
integración continua ejecuta `pytest -m architecture` en cada pull request y bloquea la
fusión si falla.

## Determinismo y reproducibilidad

Estas pruebas son deterministas por construcción. No consultan la base de datos, no hacen
peticiones de red, no cargan modelos ni pesos entrenados, y no usan valores aleatorios ni
la hora del sistema. Ante el mismo árbol de archivos producen siempre la misma salida: los
mismos 9 casos, en el mismo orden, con el mismo veredicto.

La comprobación está automatizada en el script de ejecución, que repite la suite N veces,
normaliza la salida quitando los porcentajes de avance y compara las corridas entre sí:

```
bash tests/architecture/run_architecture_tests.sh 3
```

Lo único que varía entre ejecuciones es la duración en segundos, que depende de la carga
de la máquina y por eso no se reporta como resultado.

## Evidencia de ejecución

Los logs de la ejecución documentada están versionados en `tests/architecture/logs/`:

| Archivo | Contenido |
|---|---|
| `architecture_results.xml` | Resultados en formato JUnit XML |
| `architecture_results.html` | Documento con el resumen y el estado de cada caso |
| `determinismo.txt` | Salida completa de las 3 repeticiones, con máquina, versión de Python, commit evaluado y veredicto |

La carpeta `tests/architecture/reports/` queda en el `.gitignore` porque se regenera en
cada ejecución; `logs/` contiene la evidencia congelada de la ejecución documentada.
