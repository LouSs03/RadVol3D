"""Comprueba la jerarquia de los errores nuevos del dominio."""

import pytest

from radvol3d.domain import exceptions
from radvol3d.domain.enums import StageNumber
from radvol3d.domain.exceptions import RadVol3DError, StorageError

NEW_ERRORS = [
    "ConfigurationError",
    "DuplicateStudyError",
    "InvalidPatientDataError",
    "PatientCodeExhaustedError",
    "UnknownOrganError",
    "InvalidLesionError",
    "PersistenceError",
]


@pytest.mark.unit
@pytest.mark.parametrize("name", NEW_ERRORS)
def test_new_errors_inherit_from_the_root_error(name: str) -> None:
    """Escenario: se toma cada error nuevo del dominio (configuración, estudio
    duplicado, datos de paciente inválidos, etc.).
    Resultado esperado: todos heredan del error raíz `RadVol3DError`, para poder
    capturarlos de forma uniforme.
    """
    error_type = getattr(exceptions, name)

    assert issubclass(error_type, RadVol3DError)


@pytest.mark.unit
def test_object_not_found_is_a_storage_error() -> None:
    """Escenario: se revisa el error de objeto no encontrado en el almacenamiento.
    Resultado esperado: es a la vez un `StorageError` y un `RadVol3DError`, de modo
    que se trata como un fallo de almacenamiento del dominio.
    """
    assert issubclass(exceptions.StorageObjectNotFoundError, StorageError)
    assert issubclass(exceptions.StorageObjectNotFoundError, RadVol3DError)


@pytest.mark.unit
@pytest.mark.parametrize("name", [*NEW_ERRORS, "StorageObjectNotFoundError"])
def test_new_errors_carry_a_spanish_message(name: str) -> None:
    """Escenario: se construye cada error con un mensaje en español.
    Resultado esperado: el error conserva ese mensaje tal cual al convertirlo a texto.
    """
    error = getattr(exceptions, name)("Mensaje en espanol")

    assert str(error) == "Mensaje en espanol"


# ---------------------------------------------------------------------------
# Errores de la capa de servicios (funcionalidad 002).
# ---------------------------------------------------------------------------


@pytest.mark.unit
@pytest.mark.parametrize("name", ["StageFailedError", "StudyInProgressError"])
def test_service_errors_inherit_from_the_root_error(name: str) -> None:
    """Escenario: se toman los errores de la capa de servicios (etapa fallida y
    estudio en proceso).
    Resultado esperado: ambos heredan del error raíz `RadVol3DError`.
    """
    assert issubclass(getattr(exceptions, name), RadVol3DError)


@pytest.mark.unit
def test_stage_failed_error_names_the_stage_and_the_study() -> None:
    """Escenario: una etapa del procesamiento (segmentación) de un estudio falla.
    Resultado esperado: el error guarda el código del estudio y el número de etapa, y
    su mensaje en español nombra la etapa (3, segmentation) y el estudio.
    """
    error = exceptions.StageFailedError(
        study_code="it_a", stage_number=StageNumber.SEGMENTATION
    )

    assert error.study_code == "it_a"
    assert error.stage_number is StageNumber.SEGMENTATION
    assert str(error) == "La etapa 3 (segmentation) del estudio it_a falló."


@pytest.mark.unit
def test_stage_failed_error_does_not_repeat_the_text_of_its_cause() -> None:
    """Escenario: una etapa falla a causa de otra excepción con un detalle interno.
    Resultado esperado: el mensaje y la representación del error no exponen ese
    detalle interno, pero sí conservan la causa original encadenada.
    """
    try:
        try:
            raise RuntimeError("detalle interno")
        except RuntimeError as cause:
            raise exceptions.StageFailedError("it_a", StageNumber.MESHING) from cause
    except exceptions.StageFailedError as error:
        assert "detalle interno" not in str(error)
        assert "detalle interno" not in repr(error)
        assert isinstance(error.__cause__, RuntimeError)


@pytest.mark.unit
def test_study_in_progress_error_carries_a_spanish_message() -> None:
    """Escenario: se crea el error de estudio en proceso con un mensaje en español.
    Resultado esperado: el error conserva ese mensaje tal cual.
    """
    error = exceptions.StudyInProgressError("El estudio it_a se esta procesando.")

    assert str(error) == "El estudio it_a se esta procesando."


@pytest.mark.unit
def test_an_invalid_study_state_is_a_domain_error() -> None:
    """Escenario: se revisa el error de estado de estudio inválido.
    Resultado esperado: hereda del error raíz `RadVol3DError`.
    """
    assert issubclass(exceptions.InvalidStudyStateError, RadVol3DError)



@pytest.mark.unit
@pytest.mark.parametrize(
    "name",
    [
        "InvalidRadiographError",
        "RadiographTooLargeError",
        "ReconstructionServiceUnavailableError",
        "RemoteReconstructionError",
        "TooManyActiveStudiesError",
    ],
)
def test_the_radiograph_mode_errors_inherit_from_the_root_error(name: str) -> None:
    """Escenario: se toman los errores del modo de una radiografía (radiografía
    inválida, demasiado grande, servicio no disponible, etc.).
    Resultado esperado: todos heredan del error raíz `RadVol3DError`.
    """
    assert issubclass(getattr(exceptions, name), RadVol3DError)


@pytest.mark.unit
def test_a_radiograph_too_large_is_also_an_invalid_radiograph() -> None:
    """Escenario: se revisa el error de radiografía demasiado grande.
    Resultado esperado: es también un `InvalidRadiographError`, de modo que el tamaño
    excesivo se trata como un caso de radiografía inválida.
    """
    assert issubclass(exceptions.RadiographTooLargeError, exceptions.InvalidRadiographError)
