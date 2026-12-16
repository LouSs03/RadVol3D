# Evidencia de ejecución — Pruebas unitarias

Se incluyen, como exige el requisito, los **casos de prueba** y los **logs de
ejecución** de las pruebas unitarias.

## Casos de prueba
El código de los casos está en las carpetas de `tests/unit/` (dominio, api,
persistence, services, web…), con 1165 pruebas marcadas como `unit`. Se ejecutan
siempre igual (deterministas), de forma aislada y sin servicios externos, con:

```powershell
powershell -ExecutionPolicy Bypass -File tests\unit\run_unit_tests.ps1
```

## Log de ejecución
- `ejecucion_pruebas_unitarias.log` — salida completa de una corrida real
  (`pytest tests/unit -m unit -v`).

**Resultado:** 1164 pasaron, 0 fallaron, 0 errores, 1 omitida (una prueba que
depende de datos de ejemplo que no se versionan en el repositorio).
