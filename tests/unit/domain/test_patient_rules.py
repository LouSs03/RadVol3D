"""Comprueba la regla de nombre y apellido de personas."""

import pytest

from radvol3d.domain.patient_rules import is_person_name


@pytest.mark.unit
@pytest.mark.parametrize(
    "value",
    ["Juan", "Ana María", "José", "Núñez", "De la Cruz", "Müller", "  Ana  "],
)
def test_letters_and_spaces_are_a_valid_name(value: str) -> None:
    """Escenario: se valida un nombre formado solo por letras y espacios, incluidas
    tildes, la eñe, la diéresis y espacios al inicio o al final.
    Resultado esperado: `is_person_name` lo reconoce como válido y devuelve True.
    """
    assert is_person_name(value) is True


@pytest.mark.unit
@pytest.mark.parametrize(
    "value",
    ["Juan@", "Ana1", "O'Brien", "García-López", "@-$:#}£°©}~°", "", "   ", "a_b", "C.A."],
)
def test_symbols_digits_and_blanks_are_not_a_valid_name(value: str) -> None:
    """Escenario: se valida un texto que contiene símbolos, dígitos, apóstrofo,
    guion, un valor vacío o solo espacios.
    Resultado esperado: `is_person_name` lo rechaza y devuelve False.
    """
    assert is_person_name(value) is False
