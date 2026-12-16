"""Comprueba los esquemas HTTP de estudios (data-model.md §5)."""

import pytest
from pydantic import ValidationError

from radvol3d.api.schemas.projection_schema import ProjectionsUploaded
from radvol3d.api.schemas.study_schema import (
    PatientInput,
    ProcessingAccepted,
    StageStatusResponse,
    StudyCreate,
    StudyResponse,
    StudyStatusResponse,
)
from radvol3d.domain.enums import OrganName

PERSONAL_FIELDS = {"first_name", "last_name", "national_id"}


@pytest.mark.unit
@pytest.mark.parametrize("code", ["lung_028", "A-1", "x" * 64])
def test_a_valid_study_code_is_accepted(code: str) -> None:
    """Escenario: se crea un estudio con un código válido (letras, dígitos, guion o
    guion bajo, hasta 64 caracteres).
    Resultado esperado: el esquema lo acepta y conserva el código tal cual.
    """
    assert StudyCreate(study_code=code, organ="lung").study_code == code


@pytest.mark.unit
@pytest.mark.parametrize("code", ["", "x" * 65, "con espacio", "../otro", "a/b", "ñandu"])
def test_a_study_code_outside_the_pattern_is_rejected(code: str) -> None:
    """Escenario: se crea un estudio con un código fuera del patrón (vacío, demasiado
    largo, con espacios, barras o caracteres no permitidos).
    Resultado esperado: lanza error de validación.
    """
    with pytest.raises(ValidationError):
        StudyCreate(study_code=code, organ="lung")


@pytest.mark.unit
def test_the_organ_is_lung_or_liver() -> None:
    """Escenario: se indica el órgano del estudio.
    Resultado esperado: acepta los valores válidos del enumerado (p. ej. liver) y
    rechaza uno desconocido (kidney) con error de validación.
    """
    assert StudyCreate(study_code="a", organ="liver").organ is OrganName.LIVER
    with pytest.raises(ValidationError):
        StudyCreate(study_code="a", organ="kidney")


@pytest.mark.unit
def test_the_patient_is_optional_and_so_is_each_field() -> None:
    """Escenario: se crea un estudio sin paciente y unos datos de paciente sin DNI.
    Resultado esperado: el paciente es opcional (queda en None) y cada campo del
    paciente también lo es.
    """
    assert StudyCreate(study_code="a", organ="lung").patient is None
    assert PatientInput().national_id is None


@pytest.mark.unit
def test_first_and_last_name_accept_up_to_80_characters() -> None:
    """Escenario: se indican nombre y apellido de distintos largos.
    Resultado esperado: acepta hasta 80 caracteres y rechaza (error de validación) a
    partir de 81.
    """
    PatientInput(first_name="a" * 80, last_name="b" * 80)
    with pytest.raises(ValidationError):
        PatientInput(first_name="a" * 81)
    with pytest.raises(ValidationError):
        PatientInput(last_name="b" * 81)


@pytest.mark.unit
@pytest.mark.parametrize("name", ["Ana María", "José", "Núñez", "De la Cruz", "Müller"])
def test_a_name_with_letters_and_spaces_is_accepted(name: str) -> None:
    """Escenario: se indican nombre y apellido formados solo por letras y espacios
    (con tildes, eñe y diéresis).
    Resultado esperado: el esquema los acepta y los conserva.
    """
    assert PatientInput(first_name=name, last_name=name).first_name == name


@pytest.mark.unit
@pytest.mark.parametrize("name", ["Juan@", "Ana1", "O'Brien", "García-López", "#", "a_b"])
def test_a_name_with_symbols_or_digits_is_rejected(name: str) -> None:
    """Escenario: se indica un nombre o apellido con símbolos, dígitos, apóstrofo o
    guion.
    Resultado esperado: lanza error de validación, tanto en el nombre como en el
    apellido.
    """
    with pytest.raises(ValidationError):
        PatientInput(first_name=name, last_name="Pérez")
    with pytest.raises(ValidationError):
        PatientInput(first_name="Ana", last_name=name)


@pytest.mark.unit
@pytest.mark.parametrize("national_id", ["1234567", "123456789", "1234567X", "abcdefgh"])
def test_the_national_id_needs_eight_digits(national_id: str) -> None:
    """Escenario: se indica un DNI que no son ocho dígitos (siete, nueve, con letra o
    solo letras).
    Resultado esperado: lanza error de validación.
    """
    with pytest.raises(ValidationError):
        PatientInput(national_id=national_id)


@pytest.mark.unit
def test_an_eight_digit_national_id_is_accepted() -> None:
    """Escenario: se indica un DNI de exactamente ocho dígitos.
    Resultado esperado: el esquema lo acepta y lo conserva.
    """
    assert PatientInput(national_id="12345678").national_id == "12345678"


@pytest.mark.unit
@pytest.mark.parametrize(
    "schema", [StudyResponse, StudyStatusResponse, ProcessingAccepted, ProjectionsUploaded]
)
def test_no_response_has_personal_data_of_the_patient(schema: type) -> None:
    """Escenario: se inspeccionan los esquemas de respuesta de estudio (creación,
    estado, procesamiento, proyecciones subidas).
    Resultado esperado: ninguno expone datos personales del paciente (nombre, apellido
    ni DNI).
    """
    assert PERSONAL_FIELDS.isdisjoint(schema.model_fields)


@pytest.mark.unit
def test_a_stage_name_is_one_of_the_four_stages() -> None:
    """Escenario: se indica el nombre de una etapa del procesamiento.
    Resultado esperado: acepta las cuatro etapas válidas (preprocessing,
    reconstruction, segmentation, meshing) y rechaza un nombre o número de etapa
    inválido.
    """
    for name in ("preprocessing", "reconstruction", "segmentation", "meshing"):
        StageStatusResponse(stage_number=1, stage_name=name, status="waiting")
    with pytest.raises(ValidationError):
        StageStatusResponse(stage_number=1, stage_name="otra", status="waiting")
    with pytest.raises(ValidationError):
        StageStatusResponse(stage_number=5, stage_name="meshing", status="waiting")
