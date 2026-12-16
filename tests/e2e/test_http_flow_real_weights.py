"""Recorrido completo por HTTP con los pesos reales (EN-1 + EN-2 + MarchingCubes).

Usa radvol3d.main:create_app() con .env, Supabase real y los pesos reales
descargados desde MODEL_BUCKET (radvol3d-models). Se omite automaticamente en
entornos sin .env, sin MODEL_BUCKET o sin PyTorch para no romper CI.
"""

from __future__ import annotations

import importlib.util
import io
import uuid
from pathlib import Path

import numpy as np
import pytest
from dotenv import dotenv_values
from fastapi.testclient import TestClient

from radvol3d.main import create_app
from tests.fixtures.projection_files import valid_array

pytestmark = [pytest.mark.e2e, pytest.mark.ml]

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
FIELDS = {0: "angle_000", 45: "angle_045", 90: "angle_090", 135: "angle_135"}


def _npy_bytes(arr: np.ndarray) -> bytes:
    buf = io.BytesIO()
    np.save(buf, arr.astype(np.float32), allow_pickle=False)
    return buf.getvalue()


def _load_four_projections() -> np.ndarray:
    """Usa un estudio real de D:\\LUNA16_processed si existe, o proyecciones validas 128x128."""
    luna_dir = Path(r"D:\LUNA16_processed\projections")
    if luna_dir.is_dir():
        candidates = sorted(luna_dir.glob("*_proj.npy"))
        if candidates:
            projs = np.load(candidates[0]).astype(np.float32)
            if projs.shape == (4, 128, 128):
                return projs
    return np.stack([valid_array(angle) for angle in FIELDS], axis=0).astype(np.float32)


def test_a_study_runs_end_to_end_with_real_weights() -> None:
    if importlib.util.find_spec("torch") is None:
        pytest.skip("PyTorch no esta instalado en este entorno.")
    if not ENV_FILE.is_file():
        pytest.skip("Falta .env con credenciales de Supabase y MODEL_BUCKET.")
    env_vals = dotenv_values(ENV_FILE)
    if not env_vals.get("MODEL_BUCKET"):
        pytest.skip("Falta MODEL_BUCKET en .env para descargar los pesos reales.")

    app = create_app()
    code = f"it_real_{uuid.uuid4().hex[:10]}"
    projs = _load_four_projections()

    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200, health.text

        try:
            created = client.post("/studies", json={"study_code": code, "organ": "lung"})
            assert created.status_code == 201, created.text
            assert created.json()["status"] == "pending"

            files = {
                field: (f"{field}.npy", _npy_bytes(projs[i]), "application/octet-stream")
                for i, field in enumerate(FIELDS.values())
            }
            uploaded = client.post(f"/studies/{code}/projections", files=files)
            assert uploaded.status_code == 201, uploaded.text
            assert uploaded.json()["angles"] == [0, 45, 90, 135]

            accepted = client.post(f"/studies/{code}/process")
            assert accepted.status_code == 202, accepted.text

            status = client.get(f"/studies/{code}/status")
            assert status.status_code == 200, status.text
            body = status.json()
            assert body["status"] == "completed", body
            assert [stage["status"] for stage in body["stages"]] == ["completed"] * 4
            assert body["total_time_sec"] is not None

            result = client.get(f"/studies/{code}/result")
            assert result.status_code == 200, result.text
            res_body = result.json()

            for url in (res_body["organ_mesh_url"], res_body["tumor_mesh_url"]):
                mesh = client.get(url)
                assert mesh.status_code == 200, url
                assert mesh.headers["content-type"] == "model/gltf-binary"
                assert mesh.content.startswith(b"glTF"), url

            volume = client.get(res_body["volume_url"])
            assert volume.status_code == 200
            assert volume.content.startswith(b"\x93NUMPY")

            viewer = client.get(f"/viewer/{code}")
            assert viewer.status_code == 200
            assert viewer.headers["content-type"].startswith("text/html")

            deleted = client.delete(f"/studies/{code}")
            assert deleted.status_code == 204
            assert client.get(f"/studies/{code}/status").status_code == 404
        finally:
            client.delete(f"/studies/{code}")
