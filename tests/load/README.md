# Pruebas de carga

Miden como se comporta RadVol3D cuando varias personas lo usan a la vez. No
verifican que una funcion devuelva el resultado correcto, de eso se encargan
`tests/unit`, `tests/integration` y `tests/architecture`: miden cuanto trabajo
simultaneo admite el sistema antes de degradarse y de que forma lo hace.

Cubren la caracteristica **Eficiencia de desempeno** de la ISO/IEC 25010:

| Subcaracteristica | Como se mide aqui |
|---|---|
| Comportamiento temporal | percentiles 50, 95 y 99 del tiempo de respuesta |
| Utilizacion de recursos | CPU y memoria del servidor, registradas con `vmstat` |
| Capacidad | peticiones por segundo y usuarios concurrentes admitidos |

## Requisitos

Locust no viene con las dependencias normales del proyecto:

```bash
pip install -e ".[load]"
```

**El generador de carga debe correr en una maquina distinta de la que se mide.**
En el propio servidor competiria por la misma CPU y los numeros no serviran.

## Escenarios

| Archivo | Que mide | Escalones | Pausa |
|---|---|---|---|
| `escenario_1_linea_base.py` | techo de nginx + Uvicorn, sin base de datos | 1, 10, 25, 50, 100 | ninguna |
| `escenario_2_base_datos.py` | techo con base de datos | 1, 4, 8, 16, 32 | ninguna |
| `escenario_3_navegacion.py` | capacidad con uso realista | 5, 15, 30, 50, 75 | 3 a 10 s |
| `escenario_4_punto_de_quiebre.py` | punto en que deja de dar servicio | 50, 100, 200, 400 | 3 a 10 s |

Los escenarios 1 y 2 no tienen pausa: sus usuarios no representan personas, solo
buscan el maximo. En los escenarios 3 y 4 cada usuario espera entre 3 y 10
segundos, asi que **ahi si** el numero de usuarios se lee como numero de personas.

Todas las operaciones son de solo lectura. Los endpoints de reconstruccion
quedan fuera a proposito: cada reconstruccion ocupa los cuatro nucleos del
servidor y someterla a concurrencia dejaria el sitio inutilizable sin aportar
informacion que no den estos escenarios.

## Como ejecutar

El perfil de carga esta definido dentro de cada archivo mediante una clase
`LoadTestShape`, de modo que no hay que ajustar nada en la interfaz: cualquiera
que clone el repositorio ejecuta exactamente la misma carga.

```bash
mkdir -p tests/load/results/$(date +%Y%m%d)/escenario_1

locust -f tests/load/escenario_1_linea_base.py \
  --host https://radvol3d.me \
  --html tests/load/results/$(date +%Y%m%d)/escenario_1/reporte.html \
  --csv tests/load/results/$(date +%Y%m%d)/escenario_1/datos \
  --csv-full-history
```

Abrir `http://localhost:8089` y pulsar **Start**. La prueba se detiene sola al
terminar el ultimo escalon. Despues, **Ctrl+C** en la terminal: es lo que hace
que Locust escriba el reporte HTML en disco.

En paralelo, en el servidor, para registrar el uso de recursos:

```bash
vmstat -t 2 | tee /tmp/recursos_escenario_1.txt
```

Arrancarlo **antes** que Locust, o la ventana de la prueba quedara sin cubrir.

> El escenario 4 deja el sitio inutilizable mientras corre.
> Avisar al equipo antes de ejecutarlo.

## Como leer los resultados

La columna mas informativa no aparece en la interfaz y hay que calcularla:
**peticiones por segundo dividido entre numero de usuarios**. Si se mantiene
constante al subir los escalones, el sistema tiene capacidad de sobra; si cae,
esta saturando, y ahi esta el limite que se busca.

El primer escalon, de un solo usuario, no carga el servidor: fija el piso de
latencia de la red. Todo aumento por encima de ese piso en los escalones
siguientes es encolamiento del servidor y no red.

## Resultados del 17 de diciembre de 2026

| Escenario | Resultado | Fallos |
|---|---|---|
| 1 | 223 peticiones/s | 0 de 35 353 |
| 2 | 9 peticiones/s; satura en 4 usuarios | 0 de 2 089 |
| 3 | 50 personas con holgura; limite ~65 | 0 de 1 520 |
| 4 | quiebre entre 100 y 200 personas | 1 665 de 3 035 |

El 4 del escenario 2 coincide con `POOL_MAX_SIZE = 4`. Los escenarios 2 y 3
llegan al mismo techo de 9 a 10 peticiones por segundo por caminos distintos.

En ninguno de los cuatro escenarios, ni con 400 personas simultaneas, la CPU del
servidor paso del 19 % ni la memoria libre bajo de 6,2 GB.

**El limite del sistema no es su hardware sino el acceso a datos.**

## Evidencia

Cada ejecucion deja en `results/<fecha>/<escenario>/`:

| Archivo | Contenido |
|---|---|
| `environment.txt` | fecha, sistema, versiones, commit y host evaluado |
| `datos_stats.csv` | resumen agregado |
| `datos_stats_history.csv` | medicion segundo a segundo |
| `datos_failures.csv` | fallos agrupados por motivo |
| `reporte.html` | reporte visual con graficas |
| `recursos_servidor.txt` | CPU y memoria del servidor durante la prueba |

`environment.txt` incluye el commit, de modo que cualquier resultado puede
asociarse a un estado concreto del codigo.

## Por que no hay marca de pytest

El comentario de `pyproject.toml` dice que cada marca corresponde a una carpeta
de `tests/`. Estas pruebas no corren bajo pytest sino bajo Locust, que es un
programa aparte: anadir una marca que pytest nunca usaria seria declarar algo
que no es cierto.
