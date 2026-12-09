"""Integra cargador, filtros y mallado reales; los modelos y puertos son dobles.

No verifica PostgreSQL ni Supabase. Es complementaria a las pruebas con servicios
externos, que mantienen sus fixtures y requisitos originales.
"""

import io
from dataclasses import replace

import numpy as np
import pytest
import trimesh

from radvol3d.domain.exceptions import StageFailedError
from radvol3d.services.meshing.marching_cubes_strategy import MarchingCubesStrategy
from radvol3d.services.pipeline.processing_pipeline import ProcessingPipeline
from radvol3d.services.pipeline.projection_loader import ProjectionLoader
from radvol3d.services.strategy_factory import StrategySet
from tests.fixtures.fake_progress import RecordingProgress
from tests.fixtures.fake_strategies import FakeSegmentationStrategy
from tests.fixtures.projection_files import four_valid_files

pytestmark = pytest.mark.integration


class PhantomReconstruction:
    """Entrega una geometria fija, sin pretender ejecutar una red neuronal."""

    model_name = "analytical_test_fixture"
    model_version = "1.0.0"

    def reconstruct(self, projections):
        assert projections.shape == (4, 128, 128)
        x, y, z = np.indices((128, 128, 128))
        region = ((x - 64) / 36) ** 2 + ((y - 64) / 30) ** 2 + ((z - 64) / 40) ** 2 <= 1
        return np.where(region, 0.8, 0.1).astype(np.float32)


class ControlledSegmentation(FakeSegmentationStrategy):
    def __init__(self, has_lesion):
        self.has_lesion = has_lesion

    def segment(self, volume, study_code):
        result = super().segment(volume, study_code)
        if self.has_lesion:
            return result
        summary = result.summary | {
            "has_lesion": False,
            "lesion_count": 0,
            "regions": [],
            "global_confidence": 0.0,
        }
        return replace(
            result,
            mask=np.zeros_like(result.mask),
            probability=np.zeros_like(result.probability),
            lesions=[],
            summary=summary,
            global_confidence=0.0,
        )


def run_pipeline(has_lesion, reverse, progress):
    files = four_valid_files(seed=42)
    if reverse:
        files.reverse()
    loader = ProjectionLoader()
    strategies = StrategySet(
        reconstruction=PhantomReconstruction(),
        segmentation=ControlledSegmentation(has_lesion),
        meshing=MarchingCubesStrategy(),
    )
    return ProcessingPipeline(loader).run(
        "it_local_fixed", loader.parse(files), strategies, progress
    )


@pytest.mark.parametrize("reverse", [False, True], ids=["ordered_files", "reversed_files"])
@pytest.mark.parametrize("has_lesion", [False, True], ids=["without_lesion", "with_lesion"])
def test_loader_pipeline_and_real_glb_export_work_together(has_lesion, reverse, record_property):
    progress = RecordingProgress()
    result = run_pipeline(has_lesion, reverse, progress)
    np.testing.assert_array_equal(progress.volumes["it_local_fixed"], result.volume)
    assert [e[2] for e in progress.events if e[0] == "completed"] == [1, 2, 3, 4]
    scene = trimesh.load(io.BytesIO(result.meshes.organ), file_type="glb")
    vertices = sum(len(g.vertices) for g in scene.geometry.values())
    assert vertices > 0
    assert len(result.meshes.lesions) == int(has_lesion)
    tumor = trimesh.load(io.BytesIO(result.meshes.tumor), file_type="glb")
    tumor_vertices = sum(len(g.vertices) for g in tumor.geometry.values())
    assert (tumor_vertices > 0) == has_lesion
    record_property("organ_vertices", vertices)
    record_property("tumor_vertices", tumor_vertices)
    record_property("completed_stages", 4)


def test_real_pipeline_records_a_result_port_failure_without_completing_stage_four():
    progress = RecordingProgress(fail_on=("save_result", "it_local_fixed"))
    with pytest.raises(StageFailedError):
        run_pipeline(True, False, progress)
    assert ("failed", "it_local_fixed", 4) in progress.events
    assert not any(e[0] == "completed" and e[2] == 4 for e in progress.events)
    assert "it_local_fixed" in progress.volumes
    assert "it_local_fixed" not in progress.results
