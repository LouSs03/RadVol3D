"""Inferencia real de V2 y X2CT; las metricas de un caso no son un benchmark clinico."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image
from skimage.metrics import structural_similarity

from radvol3d.services.reconstruction.luna16_strategy import Luna16Strategy
from tests.ml.conftest import ROOT

pytestmark = pytest.mark.ml
CACHE = ROOT / ".cache" / "models"


def required_file(relative: str, expected_hash: str | None = None) -> Path:
    path = CACHE / relative
    if not path.is_file():
        pytest.skip(f"Falta el artefacto local {relative}; consultar tests/ml/README.md.")
    if expected_hash:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash
    return path


def test_luna16_v2_matches_the_prior_prediction_and_records_paired_metrics(record_property):
    manifest_path = ROOT / "tests/ml/reference/luna16_case.json"
    if not manifest_path.is_file():
        pytest.skip("Falta el manifiesto de la muestra LUNA16 V2.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = {
        name: required_file(entry["object"], entry["sha256"])
        for name, entry in manifest.items()
        if isinstance(entry, dict) and "object" in entry
    }
    strategy = Luna16Strategy.from_weights(files["weights"])
    views = np.load(files["projections"], allow_pickle=False)
    result = strategy.reconstruct(views)
    # La muestra original y la prediccion previa usan ZYX; el adaptador entrega XYZ.
    expected = np.load(files["previous_prediction"], allow_pickle=False).transpose(2, 1, 0)
    reference = np.load(files["reference"], allow_pickle=False).transpose(2, 1, 0)
    assert result.shape == reference.shape == (128, 128, 128)
    assert result.dtype == np.float32 and np.isfinite(result).all()
    assert result.min() >= 0 and result.max() <= 1
    difference = float(np.abs(result - expected).max())
    assert difference <= 1e-5
    error = result.astype(np.float64) - reference.astype(np.float64)
    mse = float(np.square(error).mean())
    assert mse > 0
    values = {
        "max_abs_difference": difference,
        "mae_one_case": float(np.abs(error).mean()),
        "mse_one_case": mse,
        "psnr_db_one_case": -10 * np.log10(mse),
        "ssim_3d_one_case": float(structural_similarity(reference, result, data_range=1.0)),
        "volume_sha256": hashlib.sha256(result.tobytes()).hexdigest(),
    }
    for name, value in values.items():
        record_property(name, value)


def test_x2ct_clean_weight_reloads_produce_the_same_standard_package(tmp_path, record_property):
    nibabel = pytest.importorskip("nibabel")
    pytest.importorskip("pydicom")
    from radvol3d.services.reconstruction.x2ct.x2ct_sistema import ReconstructorX2CT

    weights = required_file("reconstruction_x2ct/1.0.0/weights.pth")
    digest = hashlib.sha256(weights.read_bytes()).hexdigest()
    assert digest.startswith("9d9241a5062f")
    row, column = np.indices((128, 128))
    pixels = (255 * (0.3 + 0.6 * np.exp(-((row - 64) ** 2 + (column - 64) ** 2) / 1200))).astype(
        np.uint8
    )
    source = tmp_path / "synthetic_chest.png"
    Image.fromarray(pixels).save(source)
    volumes = []
    for index in range(2):
        folder = tmp_path / f"reload_{index}"
        model = ReconstructorX2CT(weights, dispositivo="cpu")
        model.reconstruir(source, folder)
        nifti = nibabel.load(folder / "volumen.nii.gz")
        volume = np.asarray(nifti.dataobj)
        assert volume.shape == (128, 128, 128) and volume.dtype == np.int16
        assert volume.min() >= -1000 and volume.max() <= 1000
        normalized = np.load(folder / "entrada_modelo_128.npy", allow_pickle=False)
        assert normalized.shape == (128, 128) and normalized.dtype == np.float32
        assert np.isfinite(normalized).all() and normalized.min() >= 0 and normalized.max() <= 1
        assert (folder / "entrada_modelo_128.png").is_file()
        assert json.loads((folder / "metadatos.json").read_text(encoding="utf-8"))
        volumes.append(volume.copy())
        del model
    difference = int(np.abs(volumes[0].astype(np.int32) - volumes[1]).max())
    assert difference == 0
    record_property("weights_sha256", digest)
    record_property("max_hu_difference_after_reload", difference)
    record_property("volume_sha256", hashlib.sha256(volumes[0].tobytes()).hexdigest())
