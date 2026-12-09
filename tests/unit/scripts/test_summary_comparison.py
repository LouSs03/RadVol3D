"""No permite que la tolerancia de confianza oculte cambios geométricos."""

from copy import deepcopy

import pytest

from tests.fixtures.summary_comparison import assert_summary_matches

pytestmark = pytest.mark.unit


def test_one_rounding_step_is_allowed_only_in_confidence_fields():
    expected = {"regions": [{"confidence_min": 0.3040, "voxels": 123}]}
    actual = {"regions": [{"confidence_min": 0.3039, "voxels": 123}]}
    assert assert_summary_matches(actual, expected) == pytest.approx(1e-4)


@pytest.mark.parametrize("field", ["voxels", "centroid_voxel", "volume_mm3", "location"])
def test_geometry_and_location_must_still_match_exactly(field):
    expected = {
        field: [1, 2, 3]
        if field == "centroid_voxel"
        else "position"
        if field == "location"
        else 123
    }
    actual = deepcopy(expected)
    actual[field] = (
        [1, 2, 4] if field == "centroid_voxel" else "other" if field == "location" else 124
    )
    with pytest.raises(AssertionError, match=field):
        assert_summary_matches(actual, expected)


@pytest.mark.parametrize("confidence", [0.3038, float("nan"), float("inf")])
def test_larger_or_nonfinite_confidence_changes_are_rejected(confidence):
    with pytest.raises(AssertionError, match="confidence"):
        assert_summary_matches({"confidence": confidence}, {"confidence": 0.3040})


def test_a_missing_region_or_field_is_rejected():
    with pytest.raises(AssertionError):
        assert_summary_matches({"regions": []}, {"regions": [{"voxels": 1}]})
    with pytest.raises(AssertionError):
        assert_summary_matches({}, {"has_lesion": False})
