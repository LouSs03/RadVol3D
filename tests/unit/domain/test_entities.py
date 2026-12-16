"""Comprueba las entidades nuevas y los campos agregados al dominio."""

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from radvol3d.domain.entities import (
    Model,
    Patient,
    PatientDetails,
    ProcessingStage,
    SegmentationResult,
    StoredResult,
    Study,
    StudyHistoryEntry,
    StudyHistoryPage,
)
from radvol3d.domain.enums import OrganName, StageNumber, StageStatus, StudyStatus

FIRST_NAME = "Rosa"
LAST_NAME = "Quispe"
NATIONAL_ID = "12345678"


@pytest.mark.unit
def test_study_and_stage_still_build_without_the_new_fields() -> None:
    """Escenario: se crean un estudio y una etapa sin indicar los campos nuevos
    (paciente, modelo, tamaño de grilla).
    Resultado esperado: esos campos quedan en None, manteniendo la compatibilidad.
    """
    study = Study(study_code="it_a", organ=OrganName.LUNG, status=StudyStatus.PENDING)
    stage = ProcessingStage(stage_number=StageNumber.PREPROCESSING, status=StageStatus.WAITING)

    assert study.patient is None
    assert study.model is None
    assert study.grid_size is None
    assert stage.model is None


@pytest.mark.unit
def test_patient_representation_hides_personal_data() -> None:
    """Escenario: se obtiene la representación de texto de un paciente con nombre,
    apellido y DNI.
    Resultado esperado: muestra el código del paciente pero nunca sus datos
    personales, protegiendo la privacidad.
    """
    patient = Patient(
        patient_code="PAC000001",
        first_name=FIRST_NAME,
        last_name=LAST_NAME,
        national_id=NATIONAL_ID,
    )

    shown = f"{patient!r} {patient!s}"

    assert "PAC000001" in shown
    for secret in (FIRST_NAME, LAST_NAME, NATIONAL_ID):
        assert secret not in shown


@pytest.mark.unit
def test_patient_details_representation_hides_personal_data() -> None:
    """Escenario: se obtiene la representación de texto de unos datos de paciente.
    Resultado esperado: no expone el nombre, el apellido ni el DNI.
    """
    details = PatientDetails(first_name=FIRST_NAME, last_name=LAST_NAME, national_id=NATIONAL_ID)

    shown = f"{details!r} {details!s}"

    for secret in (FIRST_NAME, LAST_NAME, NATIONAL_ID):
        assert secret not in shown


@pytest.mark.unit
def test_patient_details_fields_are_all_optional() -> None:
    """Escenario: se crean unos datos de paciente sin indicar ningún campo.
    Resultado esperado: nombre, apellido y DNI quedan en None (todos opcionales).
    """
    details = PatientDetails()

    assert details.first_name is None
    assert details.last_name is None
    assert details.national_id is None


@pytest.mark.unit
def test_study_keeps_patient_model_and_grid_size() -> None:
    """Escenario: se crea un estudio indicando paciente, modelo y tamaño de grilla.
    Resultado esperado: el estudio conserva esos tres valores tal como se pasaron.
    """
    patient = Patient(patient_code="PAC000000")
    model = Model(model_name="reconstruction_en1", version="1.0.0", trained_on=date(2026, 1, 2))

    study = Study(
        study_code="it_a",
        organ=OrganName.LIVER,
        status=StudyStatus.COMPLETED,
        patient=patient,
        model=model,
        grid_size=128,
    )

    assert study.patient is patient
    assert study.model is model
    assert study.grid_size == 128


@pytest.mark.unit
def test_stage_keeps_the_model_that_ran_it() -> None:
    """Escenario: se crea una etapa de procesamiento indicando el modelo que la
    ejecutó.
    Resultado esperado: la etapa conserva la referencia a ese modelo.
    """
    model = Model(model_name="segmentation_lung", version="1.0.0")

    stage = ProcessingStage(
        stage_number=StageNumber.SEGMENTATION, status=StageStatus.COMPLETED, model=model
    )

    assert stage.model is model


@pytest.mark.unit
def test_stored_result_built_with_only_the_code_is_empty() -> None:
    """Escenario: se crea un resultado almacenado indicando solo el código del estudio.
    Resultado esperado: no tiene lesiones ni rutas de archivos (todo vacío o None).
    """
    result = StoredResult("it_x")

    assert result.study_code == "it_x"
    assert result.lesions == []
    assert result.mask_path is None
    assert result.probability_path is None
    assert result.summary_path is None
    assert result.organ_mesh_path is None
    assert result.tumor_mesh_path is None


@pytest.mark.unit
def test_stored_results_do_not_share_the_lesion_list() -> None:
    """Escenario: se crean dos resultados distintos y se agrega una lesión a uno.
    Resultado esperado: el otro resultado sigue sin lesiones (no comparten la lista).
    """
    first = StoredResult("it_a")
    second = StoredResult("it_b")

    first.lesions.append(object())

    assert second.lesions == []


@pytest.mark.unit
def test_segmentation_result_still_builds_without_a_summary() -> None:
    """Escenario: se crea un resultado de segmentación sin pasar el resumen.
    Resultado esperado: el resumen queda como un diccionario vacío.
    """
    result = SegmentationResult(mask="mascara", probability="probabilidad", global_confidence=0.9)

    assert result.summary == {}


@pytest.mark.unit
def test_segmentation_result_keeps_the_summary_it_receives() -> None:
    """Escenario: se crea un resultado de segmentación pasándole un resumen.
    Resultado esperado: el resultado conserva ese resumen tal cual.
    """
    summary = {"study_code": "it_a", "regions": []}

    result = SegmentationResult(
        mask="mascara", probability="probabilidad", global_confidence=0.9, summary=summary
    )

    assert result.summary == summary


@pytest.mark.unit
def test_segmentation_results_do_not_share_the_summary() -> None:
    """Escenario: se crean dos resultados de segmentación sin resumen.
    Resultado esperado: cada uno tiene su propio diccionario de resumen (no comparten
    la misma instancia).
    """
    first = SegmentationResult(mask=None, probability=None, global_confidence=0.0)
    second = SegmentationResult(mask=None, probability=None, global_confidence=0.0)

    assert first.summary is not second.summary


@pytest.mark.unit
def test_a_lesion_has_no_organ_until_the_persistence_fills_it() -> None:
    """Escenario: se crea una lesión con y sin órgano asignado.
    Resultado esperado: sin órgano queda en None, y con órgano conserva el valor; el
    órgano lo completa la capa de persistencia.
    """
    from radvol3d.domain.entities import Lesion

    lesion = Lesion(location="centro", volume_mm3=10.0, confidence=0.5)
    with_organ = Lesion(
        location="centro", volume_mm3=10.0, confidence=0.5, organ=OrganName.LUNG
    )

    assert lesion.organ is None
    assert with_organ.organ is OrganName.LUNG


@pytest.mark.unit
def test_an_empty_result_has_no_volume_path() -> None:
    """Escenario: se consulta la ruta del volumen de un resultado vacío.
    Resultado esperado: es None, porque todavía no hay volumen almacenado.
    """
    assert StoredResult("it_a").volume_path is None


def history_entry(**overrides) -> StudyHistoryEntry:
    values = {
        "study_code": "it_a",
        "organ": OrganName.LUNG,
        "status": StudyStatus.COMPLETED,
        "created_at": None,
        "lesion_count": 2,
        "total_lesion_volume_mm3": 42.75,
        "national_id": NATIONAL_ID,
    }
    values.update(overrides)
    return StudyHistoryEntry(**values)


@pytest.mark.unit
def test_history_entry_representation_hides_the_national_id() -> None:
    """Escenario: se obtiene la representación de texto de una entrada del historial.
    Resultado esperado: muestra el código del estudio pero oculta el DNI del paciente.
    """
    entry = history_entry()

    shown = f"{entry!r} {entry!s}"

    assert "it_a" in shown
    assert NATIONAL_ID not in shown


@pytest.mark.unit
def test_history_entry_and_page_are_frozen() -> None:
    """Escenario: se intenta modificar una entrada y una página del historial después
    de creadas.
    Resultado esperado: ambas son inmutables (frozen) y lanzan `FrozenInstanceError`.
    """
    entry = history_entry()
    page = StudyHistoryPage(entries=[entry], offset=0, limit=50, has_more=False)

    with pytest.raises(FrozenInstanceError):
        entry.status = StudyStatus.FAILED  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        page.has_more = True  # type: ignore[misc]


@pytest.mark.unit
def test_history_page_keeps_its_entries_and_position() -> None:
    """Escenario: se crea una página de historial con una entrada y datos de
    paginación (offset, limit, has_more).
    Resultado esperado: la página conserva sus entradas y su posición tal como se
    indicaron.
    """
    entry = history_entry(national_id=None)

    page = StudyHistoryPage(entries=[entry], offset=50, limit=25, has_more=True)

    assert page.entries == [entry]
    assert (page.offset, page.limit, page.has_more) == (50, 25, True)
    assert entry.national_id is None
