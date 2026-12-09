"""Compara resúmenes: geometría exacta y confianza con precisión publicada."""

import math

CONFIDENCE_FIELDS = {"confidence", "confidence_min", "confidence_max", "global_confidence"}
# La inferencia ya exige error <= 1e-5. Al redondear a cuatro decimales,
# cruzar una frontera puede cambiar el resultado en un paso de 1e-4.
CONFIDENCE_QUANTUM = 1e-4


def assert_summary_matches(actual, expected, path="summary") -> float:
    """Devuelve la mayor diferencia de confianza; exige el resto idéntico."""
    if isinstance(expected, dict):
        assert isinstance(actual, dict) and actual.keys() == expected.keys(), path
        return max(
            (assert_summary_matches(actual[k], v, f"{path}.{k}") for k, v in expected.items()),
            default=0.0,
        )
    if isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected), path
        return max(
            (
                assert_summary_matches(a, e, f"{path}[{index}]")
                for index, (a, e) in enumerate(zip(actual, expected, strict=True))
            ),
            default=0.0,
        )
    if path.rsplit(".", 1)[-1] in CONFIDENCE_FIELDS:
        assert math.isfinite(actual) and math.isfinite(expected), path
        difference = abs(actual - expected)
        assert difference <= CONFIDENCE_QUANTUM + 1e-12, (
            f"{path}: {actual} != {expected}; diferencia {difference}"
        )
        return difference
    assert actual == expected, f"{path}: {actual!r} != {expected!r}"
    return 0.0
