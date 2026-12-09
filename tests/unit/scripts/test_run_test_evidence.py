"""Verifica que las tablas reflejen JUnit y no oculten fallos ni secretos."""

import importlib.util
import json
from copy import deepcopy
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "scripts/run_test_evidence.py"
pytestmark = pytest.mark.unit


@pytest.fixture
def evidence():
    spec = importlib.util.spec_from_file_location("run_test_evidence", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_junit_preserves_all_statuses_and_properties(tmp_path, evidence):
    source = tmp_path / "results.xml"
    source.write_text(
        '<testsuites><testsuite><testcase classname="model" name="positive" time="1.2">'
        '<properties><property name="psnr" value="23.5"/></properties></testcase>'
        '<testcase name="negative"><failure message="wrong shape"/></testcase>'
        '<testcase name="setup"><error message="unavailable"/></testcase>'
        '<testcase name="external"><skipped message="no test environment"/></testcase>'
        "</testsuite></testsuites>",
        encoding="utf-8",
    )
    cases = evidence.read_cases(source)
    assert [case["status"] for case in cases] == ["passed", "failed", "error", "skipped"]
    assert cases[0]["properties"] == {"psnr": "23.5"}
    assert cases[0]["duration_sec"] == 1.2
    assert cases[1]["reason"] == "wrong shape"
    assert evidence.read_cases(tmp_path / "missing.xml") == []


def test_redaction_removes_known_keys_and_database_passwords(tmp_path, monkeypatch, evidence):
    (tmp_path / ".env.test").write_text("SUPABASE_SERVICE_KEY=test-only-key-123\n")
    monkeypatch.setattr(evidence, "ROOT", tmp_path)
    output = evidence.redact(
        "key=test-only-key-123 postgres://tester:private-password@localhost/db "
        "sb_secret_example123 harmless"
    )
    assert "test-only-key-123" not in output
    assert "private-password" not in output
    assert "sb_secret_example123" not in output
    assert "harmless" in output


def make_run():
    return {
        "suite": "ml",
        "repetition": 1,
        "exit_code": 0,
        "run_status": "passed",
        "wall_time_sec": 2.0,
        "collected_records": 1,
        "executed": 1,
        "counts": {"passed": 1, "failed": 0, "error": 0, "skipped": 0},
        "cases": [
            {
                "module": "model",
                "name": "case",
                "status": "passed",
                "duration_sec": 1.0,
                "reason": "",
                "properties": {"score": "0.9"},
            }
        ],
    }


@pytest.mark.parametrize("changed_score", [False, True])
def test_repeatability_ignores_duration_but_detects_numeric_changes(
    tmp_path, evidence, changed_score
):
    first = make_run()
    second = deepcopy(first)
    second["repetition"] = 2
    second["cases"][0]["duration_sec"] = 7.0
    if changed_score:
        second["cases"][0]["properties"]["score"] = "0.8"
    evidence.write_report(tmp_path, "ml", [first, second])
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["repeatable"] is not changed_score
    assert (tmp_path / "section_5_tables.md").is_file()


def test_all_skipped_results_are_not_reported_as_repeatable_execution(tmp_path, evidence):
    run = make_run()
    run["executed"] = 0
    run["run_status"] = "blocked"
    run["counts"] = {"passed": 0, "failed": 0, "error": 0, "skipped": 1}
    run["cases"][0].update(status="skipped", reason="<missing config>", properties={})
    evidence.write_report(tmp_path, "integration", [run, deepcopy(run)])
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["repeatable"] is False
    page = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert "&lt;missing config&gt;" in page
    assert "<missing config>" not in page
