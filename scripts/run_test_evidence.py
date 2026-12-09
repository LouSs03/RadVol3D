"""Ejecuta pytest y genera evidencia y tablas exclusivamente desde sus resultados."""

import argparse
import csv
import hashlib
import html
import importlib.metadata
import json
import os
import platform
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITES = {"ml": "tests/ml", "integration": "tests/integration"}
STATUSES = ("passed", "failed", "error", "skipped")


def redact(text: str) -> str:
    """Retira secretos del entorno y contrasenas antes de guardar evidencia."""
    from dotenv import dotenv_values

    secrets = []
    for source in (ROOT / ".env", ROOT / ".env.test"):
        if source.is_file():
            for key, value in dotenv_values(source).items():
                if value and any(
                    token in key.upper() for token in ("SECRET", "KEY", "PASSWORD", "DATABASE_URL")
                ):
                    secrets.append(value)
    for value in sorted(set(secrets), key=len, reverse=True):
        text = text.replace(value, "[REDACTED]")
    text = re.sub(r"(postgres(?:ql)?://[^:\s<>]+:)[^@\s<>]+@", r"\1[REDACTED]@", text)
    text = re.sub(r"sb_secret_[A-Za-z0-9_-]+", "[REDACTED]", text)
    return text


def read_cases(xml_file: Path) -> list[dict]:
    """Lee casos, estados, propiedades y motivos desde el JUnit real."""
    cases = []
    if not xml_file.is_file():
        return cases
    for case in ET.parse(xml_file).iter("testcase"):
        state, reason = "passed", ""
        for tag, result in (("failure", "failed"), ("error", "error"), ("skipped", "skipped")):
            node = case.find(tag)
            if node is not None:
                state = result
                reason = (node.get("message") or node.text or "").strip()
                break
        properties = {
            p.get("name"): p.get("value", "") for p in case.findall("./properties/property")
        }
        cases.append(
            {
                "module": case.get("classname", ""),
                "name": case.get("name", ""),
                "status": state,
                "duration_sec": float(case.get("time", "0")),
                "reason": reason,
                "properties": properties,
            }
        )
    return cases


def package_versions() -> dict:
    versions = {}
    for name in ("pytest", "torch", "numpy", "scipy", "scikit-image", "psycopg", "supabase"):
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def source_hashes() -> dict:
    files = [
        ROOT / "scripts/run_test_evidence.py",
        *sorted((ROOT / "tests/ml").rglob("*.py")),
        *sorted((ROOT / "tests/integration").rglob("*.py")),
        *sorted((ROOT / "tests/fixtures").rglob("*.py")),
    ]
    return {
        p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files
    }


def save_run(directory: Path, suite: str, repetition: int) -> dict:
    xml_file = directory / "results.xml"
    command = [
        sys.executable,
        "-m",
        "pytest",
        SUITES[suite],
        "-m",
        suite,
        "-v",
        "-ra",
        "--tb=short",
        "--capture=tee-sys",
        "-o",
        "junit_family=xunit1",
        f"--junitxml={xml_file}",
    ]
    environment = os.environ.copy()
    environment.update(
        PYTHONHASHSEED="42", PYTHONUTF8="1", OMP_NUM_THREADS="4", MKL_NUM_THREADS="4"
    )
    started = time.perf_counter()
    result = subprocess.run(
        command,
        cwd=ROOT,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    elapsed = time.perf_counter() - started
    output = redact(result.stdout)
    (directory / "pytest.log").write_text(output, encoding="utf-8")
    print(output, flush=True)
    if xml_file.is_file():
        xml_file.write_text(redact(xml_file.read_text(encoding="utf-8")), encoding="utf-8")
    cases = read_cases(xml_file)
    counts = dict.fromkeys(STATUSES, 0)
    counts.update(Counter(case["status"] for case in cases))
    executed = sum(counts[s] for s in ("passed", "failed", "error"))
    if result.returncode:
        state = "failed" if executed else "error"
    else:
        state = "passed" if executed else "blocked"
    record = {
        "suite": suite,
        "repetition": repetition,
        "exit_code": result.returncode,
        "run_status": state,
        "wall_time_sec": elapsed,
        "collected_records": len(cases),
        "executed": executed,
        "counts": counts,
        "cases": cases,
        "command": ["python", *command[1:-1], "--junitxml=results.xml"],
    }
    (directory / "results.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with (directory / "test_cases.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=["module", "name", "status", "duration_sec", "reason", "properties"]
        )
        writer.writeheader()
        for case in cases:
            writer.writerow(
                case | {"properties": json.dumps(case["properties"], ensure_ascii=False)}
            )
    return record


def write_report(folder: Path, suite: str, runs: list[dict]) -> None:
    """Produce tablas de la seccion 5 sin estimar resultados ausentes."""
    lines = [
        f"# Evidencia de pruebas {suite}",
        "",
        "Resultados obtenidos mediante ejecuciones reales de pytest. "
        "Cada repetición conserva su log, JUnit XML, JSON y CSV.",
        "",
        "| Repetición | Registros | Ejecutadas | Aprobadas | Fallidas | "
        "Errores | Omitidas | Tiempo total s | Estado |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for run in runs:
        c = run["counts"]
        lines.append(
            f"| {run['repetition']} | {run['collected_records']} | {run['executed']} | "
            f"{c['passed']} | {c['failed']} | {c['error']} | {c['skipped']} | "
            f"{run['wall_time_sec']:.3f} | {run['run_status']} |"
        )
    signatures = [
        sorted(
            (c["module"], c["name"], c["status"], json.dumps(c["properties"], sort_keys=True))
            for c in run["cases"]
        )
        for run in runs
    ]
    repeatable = (
        bool(runs[0]["executed"])
        and len(runs) > 1
        and all(s == signatures[0] for s in signatures[1:])
    )
    lines.extend(
        [
            "",
            "## Repetibilidad",
            "",
            "Estados y propiedades de los casos repetibles entre procesos: "
            f"**{'sí' if repeatable else 'no demostrada'}**.",
            "Las duraciones, las marcas temporales y los identificadores aleatorios de estudios "
            "no se exigen idénticos. Las propiedades numéricas publicadas por las pruebas "
            "sí se comparan. Esto no equivale a validar exactitud clínica.",
            "",
            "## Resultados por módulo de la primera repetición",
            "",
            "| Módulo | Aprobadas | Fallidas | Errores | Omitidas |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    modules = defaultdict(Counter)
    for case in runs[0]["cases"]:
        modules[case["module"]][case["status"]] += 1
    for module, counts in sorted(modules.items()):
        lines.append(
            f"| {module} | {counts['passed']} | {counts['failed']} | "
            f"{counts['error']} | {counts['skipped']} |"
        )
    reasons = Counter(
        c["reason"].replace("\n", " ").replace("|", "/")
        for c in runs[0]["cases"]
        if c["status"] != "passed"
    )
    lines.extend(
        [
            "",
            "## Casos fallidos u omitidos",
            "",
            "| Motivo registrado por pytest | Casos |",
            "|---|---:|",
        ]
    )
    lines += [f"| {reason} | {count} |" for reason, count in reasons.items()] or [
        "| Sin fallos ni omisiones | 0 |"
    ]
    lines.extend(
        [
            "",
            "## Propiedades registradas en los casos",
            "",
            "| Caso | Propiedad | Valor |",
            "|---|---|---|",
        ]
    )
    for case in runs[0]["cases"]:
        for name, value in case["properties"].items():
            lines.append(f"| {case['name']} | {name} | {value} |")
    text = "\n".join(lines) + "\n"
    (folder / "section_5_tables.md").write_text(text, encoding="utf-8")
    # El HTML refleja los mismos registros estructurados, no una tabla manual.
    rows = "".join(
        f"<tr><td>{html.escape(c['module'] + '::' + c['name'])}</td>"
        f"<td>{c['status']}</td><td>{c['duration_sec']:.3f}</td>"
        f"<td>{html.escape(c['reason'])}</td></tr>"
        for c in runs[0]["cases"]
    )
    page = (
        f'<!doctype html><html lang="es"><meta charset="utf-8">'
        f"<title>Pruebas {suite}</title><style>"
        "body{font:15px Arial;margin:32px;color:#172a3a}"
        "table{border-collapse:collapse;width:100%}"
        "th,td{border:1px solid #cbd5df;padding:8px;text-align:left;overflow-wrap:anywhere}"
        "th{background:#eaf1f5}pre{white-space:pre-wrap}</style>"
        f"<h1>Resultados de pruebas {suite}</h1><pre>{html.escape(text)}</pre>"
        "<h2>Detalle de la primera repetición</h2><table><tr>"
        "<th>Caso</th><th>Estado</th><th>Segundos</th><th>Motivo</th></tr>"
        f"{rows}</table></html>"
    )
    (folder / "report.html").write_text(page, encoding="utf-8")
    (folder / "summary.json").write_text(
        json.dumps(
            {
                "suite": suite,
                "repeatable": repeatable,
                "runs": [{k: v for k, v in r.items() if k != "cases"} for r in runs],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=SUITES, required=True)
    parser.add_argument("--repetitions", type=int, default=2)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.repetitions < 1:
        parser.error("--repetitions debe ser al menos 1")
    stamp = datetime.now(timezone(timedelta(hours=-5))).strftime("%Y%m%d_%H%M%S")
    folder = args.output or ROOT / SUITES[args.suite] / "results" / stamp
    folder.mkdir(parents=True, exist_ok=False)
    revision = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
    ).stdout.strip()
    metadata = {
        "created_at_lima": stamp,
        "base_commit": revision,
        "python": sys.version,
        "platform": platform.platform(),
        "packages": package_versions(),
        "seed": 42,
        "torch_threads": 4,
        "torch_deterministic_algorithms": True,
        "test_source_sha256": source_hashes(),
        "supabase_test_config_present": (ROOT / ".env.test").is_file(),
        "lung_case_directory": os.environ.get("RADVOL3D_LUNG_CASES_DIR"),
    }
    (folder / "environment.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    runs = []
    for repetition in range(1, args.repetitions + 1):
        directory = folder / f"run_{repetition:02d}"
        directory.mkdir()
        print(f"Ejecutando {args.suite}, repetición {repetition}/{args.repetitions}", flush=True)
        runs.append(save_run(directory, args.suite, repetition))
    write_report(folder, args.suite, runs)
    print(f"Evidencia guardada en {folder}")
    return 1 if any(r["exit_code"] for r in runs) else 0


if __name__ == "__main__":
    raise SystemExit(main())
