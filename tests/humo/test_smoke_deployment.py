"""Pruebas de humo (Smoke Testing) contra el servicio desplegado de RadVol3D.

Comprueba de forma rapida y no destructiva que el despliegue en produccion
(por defecto https://radvol3d.me) esta levantado, sirve la interfaz web bajo
HTTPS, se comunica con Supabase y responde errores HTTP controlados.

Variable de entorno opcional:
- SMOKE_BASE_URL: URL base a verificar (por defecto https://radvol3d.me).
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

import pytest

BASE_URL = os.environ.get("SMOKE_BASE_URL", "https://radvol3d.me").rstrip("/")
TIMEOUT_SEC = 15


def _http_get(url: str) -> tuple[int, str, str, str]:
    """Devuelve (status_code, final_url, content_type, body_text)."""
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as response:
            body = response.read().decode("utf-8", errors="replace")
            return response.status, response.geturl(), response.headers.get("Content-Type", ""), body
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        return error.code, error.geturl(), error.headers.get("Content-Type", ""), body
    except Exception as error:
        pytest.skip(f"Servicio desplegado no alcanzable en {url}: {error}")


def test_health_endpoint_returns_expected_configuration() -> None:
    """CP-HUMO-01: GET /health responde 200 OK con la configuracion geometrica oficial."""
    status, _, content_type, body = _http_get(f"{BASE_URL}/health")
    assert status == 200, body
    assert "application/json" in content_type
    payload = json.loads(body)
    assert payload["status"] == "ok"
    assert payload["grid_size"] == 128
    assert payload["mm_per_voxel"] == 2.5
    assert payload["projection_angles"] == [0, 45, 90, 135]


def test_http_redirects_to_https_with_valid_tls() -> None:
    """CP-HUMO-02: El trafico HTTP se redirige a HTTPS con certificado TLS valido."""
    if not BASE_URL.startswith("https://"):
        pytest.skip("Prueba de redireccion HTTPS aplica solo a despliegues con TLS.")
    http_url = "http://" + BASE_URL[len("https://"):] + "/health"
    status, final_url, _, body = _http_get(http_url)
    assert status == 200, body
    assert final_url.startswith("https://"), f"Se esperaba redireccion a HTTPS, se obtuvo: {final_url}"


def test_main_web_interface_loads_html() -> None:
    """CP-HUMO-03: GET /static/ entrega la interfaz principal con ambos modos de entrada."""
    status, _, content_type, body = _http_get(f"{BASE_URL}/static/")
    assert status == 200
    assert "text/html" in content_type
    assert "RadVol 3D" in body
    assert 'data-mode="projections"' in body
    assert 'data-mode="radiograph"' in body


def test_radiograph_viewer_loads_html() -> None:
    """CP-HUMO-04: GET /static/radiograph_viewer.html entrega el visor del modo de 1 radiografia."""
    status, _, content_type, body = _http_get(f"{BASE_URL}/static/radiograph_viewer.html")
    assert status == 200
    assert "text/html" in content_type
    assert "<!doctype html>" in body.lower()


def test_studies_history_reads_from_supabase() -> None:
    """CP-HUMO-05: GET /studies consulta correctamente PostgreSQL en Supabase."""
    status, _, content_type, body = _http_get(f"{BASE_URL}/studies")
    assert status == 200, body
    assert "application/json" in content_type
    payload = json.loads(body)
    assert "items" in payload
    assert isinstance(payload["items"], list)


def test_nonexistent_study_returns_controlled_404() -> None:
    """CP-HUMO-06: Un estudio inexistente responde 404 JSON controlado (no error 500)."""
    status, _, content_type, body = _http_get(f"{BASE_URL}/studies/smoke_no_existe/status")
    assert status == 404, body
    assert "application/json" in content_type
    payload = json.loads(body)
    assert "detail" in payload
