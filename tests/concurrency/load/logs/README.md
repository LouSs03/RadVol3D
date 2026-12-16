# Evidencia de ejecución — Prueba de concurrencia (carga)

Se incluyen, como exige el requisito, el **caso de prueba** y los **logs de
ejecución** de la prueba de concurrencia con Locust.

## Caso de prueba
El escenario está definido en `tests/concurrency/load/locustfile.py`: usuarios de
solo lectura (health, historial) y usuarios de escritura (crear → estado → borrar un
estudio, sin dejar basura en la base). Se ejecuta siempre igual con:

```
locust -f tests/concurrency/load/locustfile.py --headless -u 10 -r 2 -t 1m --html reporte_concurrencia.html
```

## Logs de ejecución
- `ejecucion_prueba_concurrencia.log` — resumen en texto de la corrida real
  (comando, parámetros y estadísticas por endpoint).
- `reporte_carga_10_usuarios.html` — reporte completo de Locust con gráficas
  (RPS, tiempos de respuesta y distribución de peticiones).

**Resultado:** 10 usuarios, 59 s, 183 peticiones, 0 fallos (100% de éxito), 3.08 req/s.
