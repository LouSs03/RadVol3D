"""Comprueba la regla de nombre y apellido de personas."""

import pytest

from radvol3d.domain.patient_rules import is_person_name


@pytest.mark.unit
@pytest.mark.parametrize(
    "value",
    ["Juan", "Ana María", "José", "Núñez", "De la Cruz", "Müller", "  Ana  "],
)
def test_letters_and_spaces_are_a_valid_name(value: str) -> None:
    assert is_person_name(value) is True


@pytest.mark.unit
@pytest.mark.parametrize(
    "value",
    ["Juan@", "Ana1", "O'Brien", "García-López", "@-$:#}£°©}~°", "", "   ", "a_b", "C.A."],
)
def test_symbols_digits_and_blanks_are_not_a_valid_name(value: str) -> None:
    assert is_person_name(value) is False
