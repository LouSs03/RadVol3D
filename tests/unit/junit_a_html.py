"""Convierte el reporte JUnit XML de pytest en un documento HTML ordenado.

Uso:
    python tests/unit/junit_a_html.py tests/unit/reports/unit_results.xml

Genera, junto al XML, un archivo unit_results.html con:
  - Resumen general (total, pasaron, fallaron, omitidas, errores, duracion).
  - Tabla por modulo con cada prueba, su estado y su duracion.
  - El log (mensaje y salida) de cada prueba fallida o con error.

No necesita ninguna libreria externa: usa solo la biblioteca estandar.
"""

import datetime
import html
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ESTILO = """
body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f4f6fa;color:#1f2a44}
header{background:#1f4e78;color:#fff;padding:24px 32px}
header h1{margin:0 0 4px;font-size:22px}
header .sub{opacity:.85;font-size:13px}
.wrap{padding:24px 32px}
.cards{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:24px}
.card{background:#fff;border-radius:10px;padding:14px 20px;min-width:110px;
      box-shadow:0 1px 3px rgba(0,0,0,.08);text-align:center}
.card .n{font-size:26px;font-weight:700}
.card .l{font-size:12px;color:#6b7280;text-transform:uppercase;letter-spacing:.5px}
.ok .n{color:#15803d}.fail .n{color:#b91c1c}.skip .n{color:#b45309}.err .n{color:#7c2d12}
.mod{background:#fff;border-radius:10px;margin-bottom:16px;overflow:hidden;
     box-shadow:0 1px 3px rgba(0,0,0,.08)}
.mod h2{margin:0;padding:12px 18px;font-size:14px;background:#e8eef7;color:#1f4e78}
table{width:100%;border-collapse:collapse}
td,th{padding:8px 18px;text-align:left;font-size:13px;border-top:1px solid #eef1f6}
th{color:#6b7280;font-weight:600;font-size:11px;text-transform:uppercase}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-size:11px;font-weight:600}
.b-ok{background:#dcfce7;color:#15803d}.b-fail{background:#fee2e2;color:#b91c1c}
.b-skip{background:#fef3c7;color:#b45309}.b-err{background:#ffedd5;color:#7c2d12}
.dur{color:#6b7280;text-align:right;white-space:nowrap}
.log{background:#1e1e1e;color:#e6e6e6;padding:12px 16px;margin:0;font-family:Consolas,monospace;
     font-size:12px;white-space:pre-wrap;border-radius:6px}
.logcell{padding:0 18px 14px}
"""


def clasificar(case):
    if case.find("failure") is not None:
        return "fail"
    if case.find("error") is not None:
        return "err"
    if case.find("skipped") is not None:
        return "skip"
    return "ok"


ETIQUETA = {"ok": "PASO", "fail": "FALLO", "skip": "OMITIDA", "err": "ERROR"}


def main() -> int:
    if len(sys.argv) < 2:
        print("Falta la ruta al XML. Uso: python junit_a_html.py <unit_results.xml>")
        return 2
    xml_path = Path(sys.argv[1])
    if not xml_path.exists():
        print(f"No existe el archivo: {xml_path}")
        return 2

    root = ET.parse(xml_path).getroot()
    suites = root.findall("testsuite") or [root]

    por_modulo: dict[str, list] = defaultdict(list)
    total = {"ok": 0, "fail": 0, "skip": 0, "err": 0}
    duracion_total = 0.0

    for suite in suites:
        for case in suite.findall("testcase"):
            estado = clasificar(case)
            total[estado] += 1
            modulo = case.get("classname", "sin_modulo")
            dur = float(case.get("time", 0) or 0)
            duracion_total += dur
            por_modulo[modulo].append((case, estado, dur))

    fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    n = sum(total.values())

    partes = [
        "<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'>",
        "<title>Pruebas unitarias - RadVol3D</title>",
        f"<style>{ESTILO}</style></head><body>",
        "<header><h1>Reporte de pruebas unitarias - RadVol3D</h1>",
        f"<div class='sub'>Generado el {fecha} &middot; "
        f"duracion total {duracion_total:.2f} s &middot; origen: {html.escape(xml_path.name)}</div></header>",
        "<div class='wrap'><div class='cards'>",
        f"<div class='card'><div class='n'>{n}</div><div class='l'>Total</div></div>",
        f"<div class='card ok'><div class='n'>{total['ok']}</div><div class='l'>Pasaron</div></div>",
        f"<div class='card fail'><div class='n'>{total['fail']}</div><div class='l'>Fallaron</div></div>",
        f"<div class='card err'><div class='n'>{total['err']}</div><div class='l'>Errores</div></div>",
        f"<div class='card skip'><div class='n'>{total['skip']}</div><div class='l'>Omitidas</div></div>",
        "</div>",
    ]

    for modulo in sorted(por_modulo):
        casos = por_modulo[modulo]
        partes.append(f"<div class='mod'><h2>{html.escape(modulo)} &middot; {len(casos)} pruebas</h2><table>")
        partes.append("<tr><th>Prueba</th><th>Estado</th><th style='text-align:right'>Duracion</th></tr>")
        for case, estado, dur in casos:
            nombre = html.escape(case.get("name", ""))
            partes.append(
                f"<tr><td>{nombre}</td>"
                f"<td><span class='badge b-{estado}'>{ETIQUETA[estado]}</span></td>"
                f"<td class='dur'>{dur*1000:.0f} ms</td></tr>"
            )
            if estado in ("fail", "err"):
                nodo = case.find("failure") if estado == "fail" else case.find("error")
                msg = nodo.get("message", "") if nodo is not None else ""
                detalle = (nodo.text or "") if nodo is not None else ""
                salida = case.find("system-out")
                if salida is not None and salida.text:
                    detalle += "\n\n--- stdout ---\n" + salida.text
                log = html.escape((msg + "\n\n" + detalle).strip())
                partes.append(f"<tr><td colspan='3' class='logcell'><pre class='log'>{log}</pre></td></tr>")
        partes.append("</table></div>")

    partes.append("</div></body></html>")

    salida = xml_path.with_suffix(".html")
    salida.write_text("".join(partes), encoding="utf-8")
    print(f"Documento HTML generado: {salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
