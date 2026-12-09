# Prueba de concurrencia (carga) con Locust

Prueba de carga que simula varios usuarios usando la API REST al mismo tiempo, para
medir cuántas peticiones por segundo aguanta el servidor, cuánto tardan y cuántas
fallan. La ejecutas tú con un comando y genera el reporte.

---

## 1. Escenario

Se simulan usuarios concurrentes contra la API de RadVol3D ejecutando el camino que
de verdad recibe muchas peticiones a la vez. **No** sube proyecciones ni manda a
procesar (eso usaría el modelo y llenaría el almacenamiento). Los usuarios simulados
son de dos tipos:

| Perfil | Acciones | Peso |
|---|---|---|
| **UsuarioConsulta** (solo lectura) | `GET /health` | 5 |
| | `GET /studies?limit=50&offset=0` (historial) | 3 |
| **UsuarioRegistro** (escritura) | `POST /studies` → `GET /studies/{código}/status` → `DELETE /studies/{código}` | 1 |

Las tareas de escritura crean el estudio **sin datos de paciente** (usan el paciente
de referencia, no acumulan filas) y lo **borran al terminar**, así que correr la
prueba muchas veces no deja basura en la base de datos ni en Storage. Cada usuario
espera entre 1 y 3 s entre peticiones.

---

## 2. Datos técnicos

| Dato | Valor |
|---|---|
| Herramienta | Locust |
| Archivo de prueba | `tests/concurrency/load/locustfile.py` |
| Host por omisión | `http://127.0.0.1:8000` |
| Endpoints ejercidos | `GET /health`, `GET /studies`, `POST /studies`, `GET /studies/{código}/status`, `DELETE /studies/{código}` |
| Protocolo | HTTP/1.1 (API REST) |
| Pre-requisito | El servidor FastAPI debe estar levantado antes de correr la prueba |

### Instalar Locust (una sola vez)

```
.venv\Scripts\activate
pip install locust
```

### Levantar el servidor (terminal 1)

```
uvicorn radvol3d.main:app --host 127.0.0.1 --port 8000
```

Déjala abierta. Comprueba que responde en http://127.0.0.1:8000/health

### Ejecutar la prueba (terminal 2)

**Opción A · con interfaz web** (abre http://localhost:8089 y configuras usuarios ahí):

```
locust -f tests/concurrency/load/locustfile.py
```

**Opción B · sin interfaz, con reporte en archivo** (la usada para documentar):

```
locust -f tests/concurrency/load/locustfile.py --headless -u 10 -r 2 -t 1m --html reporte_concurrencia.html --csv reporte_concurrencia
```

Parámetros: `-u` usuarios en paralelo · `-r` cuántos entran por segundo · `-t`
duración (`30s`, `1m`, `2m`) · `--host http://IP:PUERTO` para probar otro servidor.
Para solo lectura, añade `UsuarioConsulta` al final del comando.

---

## 3. Salidas

Cada ejecución genera (en la carpeta desde donde corres el comando):

| Archivo | Contenido |
|---|---|
| `reporte_concurrencia.html` | Reporte con gráficas, para abrir en el navegador |
| `reporte_concurrencia_stats.csv` | Una fila por endpoint: nº de peticiones, fallos, tiempos (media, mín, máx, percentiles) y peticiones/segundo |
| `reporte_concurrencia_failures.csv` | Los fallos, si los hubo |
| `reporte_concurrencia_stats_history.csv` | Evolución de las métricas a lo largo del tiempo |

> Estos archivos de resultado están en `.gitignore` (`reporte_concurrencia*`): son
> salida de ejecución, no código, por eso no se suben al repositorio.

### Qué mirar en el reporte

- **Requests/s (RPS):** peticiones por segundo atendidas.
- **Fails:** cuántas fallaron. En condiciones normales debe ser **0**.
- **p50 / p95 / p99 (ms):** la mitad / el 95 % / el 99 % de las peticiones respondieron
  en ese tiempo o menos. El p95 es la medida más honesta de la latencia bajo carga.
- **Average / Min / Max (ms):** tiempos de respuesta.

### Resultado documentado (ejecución de referencia)

Configuración: `-u 10 -r 2 -t 1m` · host `http://127.0.0.1:8000` · duración 59 s ·
**183 peticiones · 0 fallos · 0 excepciones (100 % de éxito)** · throughput 3.08 req/s.

| Endpoint | Peticiones | Fallos | Mediana p50 | Promedio | Mín | Máx | RPS |
|---|---:|---:|---:|---:|---:|---:|---:|
| `GET /health` | 61 | 0 | 5 ms | 5.3 ms | 3 ms | 19 ms | 1.03 |
| `GET /studies` (historial) | 47 | 0 | 1 800 ms | 1 876.8 ms | 531 ms | 3 830 ms | 0.79 |
| `GET /studies/{código}/status` | 25 | 0 | 2 400 ms | 2 372.0 ms | 1 056 ms | 4 470 ms | 0.42 |
| `POST /studies` | 25 | 0 | 4 000 ms | 3 948.3 ms | 2 458 ms | 7 309 ms | 0.42 |
| `DELETE /studies/{código}` | 25 | 0 | 2 800 ms | 2 861.3 ms | 1 765 ms | 4 545 ms | 0.42 |
| **Agregado** | **183** | **0** | **1 800 ms** | **1 738.1 ms** | **3 ms** | **7 309 ms** | **3.08** |

**Lectura:** con 10 usuarios concurrentes el sistema responde al 100 % sin errores.
`GET /health` es casi instantáneo (~5 ms) por no tocar la base; `POST /studies` es el
más lento (mediana 4 s) por crear el estudio y escribir en la base. Al subir a 50
usuarios con el pool de conexiones actual (máx. 4, timeout 10 s) aparecen errores 503
por saturación del pool: ese es el límite del servidor en su configuración actual.
