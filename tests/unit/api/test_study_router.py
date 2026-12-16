"""Pruebas de las rutas de estudios con el servicio simulado (contracts/http_api.md)."""

from datetime import UTC, datetime

import pytest

from radvol3d.domain.entities import Model, Patient, PatientDetails, ProcessingStage, Study
from radvol3d.domain.enums import (
    InputMode,
    OrganName,
    RemoteJobState,
    StageNumber,
    StageStatus,
    StudyStatus,
)
from radvol3d.domain.exceptions import InvalidStudyStateError, ModelNotAvailableError

CODE = "lung_028"
CREATED_AT = datetime(2026, 10, 9, 15, 4, 5, tzinfo=UTC)
FIRST_NAME = "Rosa"
LAST_NAME = "Quispe"
NATIONAL_ID = "12345678"


def study(status: StudyStatus = StudyStatus.PENDING, **overrides) -> Study:
    values = {
        "study_code": CODE,
        "organ": OrganName.LUNG,
        "status": status,
        "created_at": CREATED_AT,
        "patient": Patient("PAC000001", FIRST_NAME, LAST_NAME, NATIONAL_ID),
        "stages": [
            ProcessingStage(StageNumber.PREPROCESSING, StageStatus.COMPLETED, CREATED_AT, CREATED_AT),
            ProcessingStage(StageNumber.RECONSTRUCTION, StageStatus.RUNNING, CREATED_AT),
            ProcessingStage(StageNumber.SEGMENTATION, StageStatus.WAITING),
            ProcessingStage(StageNumber.MESHING, StageStatus.WAITING),
        ],
    }
    values.update(overrides)
    return Study(**values)


@pytest.fixture
def service(client):
    return client.app.state.services.study_service


def assert_no_personal_data(text: str) -> None:
    for value in (FIRST_NAME, LAST_NAME, NATIONAL_ID):
        assert value not in text


@pytest.mark.unit
def test_creating_a_study_answers_201_with_its_location(client, service) -> None:
    """Escenario: se crea un estudio enviando los datos del paciente.
    Resultado esperado: responde 201 con la cabecera Location al estado del estudio y
    un cuerpo con sus datos públicos (sin datos personales), y el servicio recibe el
    paciente.
    """
    service.create_study.return_value = study()

    response = client.post(
        "/studies",
        json={
            "study_code": CODE,
            "organ": "lung",
            "patient": {
                "first_name": FIRST_NAME,
                "last_name": LAST_NAME,
                "national_id": NATIONAL_ID,
            },
        },
    )

    assert response.status_code == 201
    assert response.headers["location"] == f"/studies/{CODE}/status"
    assert response.json() == {
        "study_code": CODE,
        "organ": "lung",
        "status": "pending",
        "created_at": "2026-10-09T15:04:05Z",
        "patient_code": "PAC000001",
        "input_mode": "projections",
    }
    service.create_study.assert_called_once_with(
        CODE,
        OrganName.LUNG,
        PatientDetails(first_name=FIRST_NAME, last_name=LAST_NAME, national_id=NATIONAL_ID),
    )
    assert_no_personal_data(response.text)


@pytest.mark.unit
def test_creating_a_study_without_patient_passes_none(client, service) -> None:
    """Escenario: se crea un estudio sin enviar datos de paciente.
    Resultado esperado: el servicio se llama con el paciente en None.
    """
    service.create_study.return_value = study()

    client.post("/studies", json={"study_code": CODE, "organ": "lung"})

    service.create_study.assert_called_once_with(CODE, OrganName.LUNG, None)


@pytest.mark.unit
def test_the_status_has_the_four_stages_in_order_and_no_personal_data(client, service) -> None:
    """Escenario: se consulta el estado de un estudio en procesamiento.
    Resultado esperado: responde 200 con las cuatro etapas en orden, su estado y
    tiempos, y sin exponer datos personales del paciente.
    """
    service.get_study.return_value = study(StudyStatus.PROCESSING)

    response = client.get(f"/studies/{CODE}/status")

    body = response.json()
    assert response.status_code == 200
    assert body["status"] == "processing"
    assert body["total_time_sec"] is None
    assert [s["stage_number"] for s in body["stages"]] == [1, 2, 3, 4]
    assert [s["stage_name"] for s in body["stages"]] == [
        "preprocessing",
        "reconstruction",
        "segmentation",
        "meshing",
    ]
    assert body["stages"][1] == {
        "stage_number": 2,
        "stage_name": "reconstruction",
        "status": "running",
        "started_at": "2026-10-09T15:04:05Z",
        "finished_at": None,
    }
    assert_no_personal_data(response.text)
    service.get_study.assert_called_once_with(CODE)


@pytest.mark.unit
def test_processing_answers_202_and_runs_the_pipeline_once_in_the_background(
    client, service
) -> None:
    """Escenario: se manda a procesar un estudio listo.
    Resultado esperado: responde 202 con la URL de estado, reserva el estudio y lanza
    el procesamiento una sola vez en segundo plano.
    """
    service.start_processing.return_value = study(StudyStatus.PROCESSING)

    response = client.post(f"/studies/{CODE}/process")

    assert response.status_code == 202
    assert response.json() == {
        "study_code": CODE,
        "status": "processing",
        "status_url": f"/studies/{CODE}/status",
    }
    service.start_processing.assert_called_once_with(CODE)
    service.run_processing.assert_called_once_with(CODE)


@pytest.mark.unit
def test_a_rejected_claim_does_not_launch_the_pipeline(client, service) -> None:
    """Escenario: se manda a procesar un estudio que ya está en procesamiento (la
    reserva se rechaza).
    Resultado esperado: responde 409 y no se lanza el procesamiento.
    """
    service.start_processing.side_effect = InvalidStudyStateError(
        f"El estudio '{CODE}' esta en processing: solo se procesa un estudio en pending."
    )

    response = client.post(f"/studies/{CODE}/process")

    assert response.status_code == 409
    service.run_processing.assert_not_called()


@pytest.mark.unit
@pytest.mark.parametrize("reconstruction", ["en1", "en1_luna16"])
def test_processing_passes_the_requested_reconstruction_to_the_job(
    client, service, reconstruction
) -> None:
    """Escenario: se manda a procesar indicando el modelo de reconstrucción a usar.
    Resultado esperado: responde 202 y ese modelo se pasa tanto a la reserva como al
    trabajo de procesamiento.
    """
    response = client.post(f"/studies/{CODE}/process", params={"reconstruction": reconstruction})

    assert response.status_code == 202
    service.start_processing.assert_called_once_with(CODE, reconstruction)
    service.run_processing.assert_called_once_with(CODE, reconstruction)


@pytest.mark.unit
def test_unknown_reconstruction_is_rejected_before_claiming(client, service) -> None:
    """Escenario: se manda a procesar con un modelo de reconstrucción desconocido.
    Resultado esperado: responde 422 antes de reservar o lanzar nada.
    """
    response = client.post(f"/studies/{CODE}/process", params={"reconstruction": "unknown"})

    assert response.status_code == 422
    service.start_processing.assert_not_called()
    service.run_processing.assert_not_called()


@pytest.mark.unit
def test_unavailable_v2_does_not_launch_a_fallback_job(client, service) -> None:
    """Escenario: se pide la reconstrucción v2 (LUNA16) pero el modelo no está
    disponible.
    Resultado esperado: responde 503 y no se lanza un procesamiento alternativo.
    """
    service.start_processing.side_effect = ModelNotAvailableError("LUNA16 no está disponible.")
    response = client.post(f"/studies/{CODE}/process", params={"reconstruction": "en1_luna16"})

    assert response.status_code == 503
    service.run_processing.assert_not_called()


@pytest.mark.unit
def test_status_reports_the_reconstruction_model_from_stage_two(client, service) -> None:
    """Escenario: se consulta el estado de un estudio completado cuya etapa de
    reconstrucción usó un modelo concreto.
    Resultado esperado: el estado informa el nombre de ese modelo de reconstrucción.
    """
    service.get_study.return_value = study(
        StudyStatus.COMPLETED,
        stages=[
            ProcessingStage(
                StageNumber.RECONSTRUCTION, StageStatus.COMPLETED,
                model=Model("reconstruction_en1_luna16", "2.0.0"),
            ),
            ProcessingStage(
                StageNumber.SEGMENTATION, StageStatus.COMPLETED,
                model=Model("segmentation_lung", "1.0.0"),
            ),
        ],
    )
    assert client.get(f"/studies/{CODE}/status").json()["reconstruction_model"] == (
        "reconstruction_en1_luna16"
    )


# --- Borrar (historia 4) ---


@pytest.mark.unit
def test_deleting_a_study_answers_204_without_body(client, service) -> None:
    """Escenario: se borra un estudio.
    Resultado esperado: responde 204 sin cuerpo y el servicio recibe la orden de
    borrado con el código.
    """
    response = client.delete(f"/studies/{CODE}")

    assert response.status_code == 204
    assert response.content == b""
    service.delete_study.assert_called_once_with(CODE)


@pytest.mark.unit
def test_deleting_a_study_in_processing_is_a_conflict(client, service) -> None:
    """Escenario: se intenta borrar un estudio que se está procesando.
    Resultado esperado: responde 409 (conflicto) con el mensaje correspondiente.
    """
    from radvol3d.domain.exceptions import StudyInProgressError

    message = f"El estudio '{CODE}' se esta procesando y no se puede borrar."
    service.delete_study.side_effect = StudyInProgressError(message)

    response = client.delete(f"/studies/{CODE}")

    assert response.status_code == 409
    assert response.json() == {"detail": message}


@pytest.mark.unit
def test_deleting_an_unknown_study_is_not_found(client, service) -> None:
    """Escenario: se intenta borrar un estudio que no existe.
    Resultado esperado: responde 404 (no encontrado).
    """
    from radvol3d.domain.exceptions import StudyNotFoundError

    service.delete_study.side_effect = StudyNotFoundError(f"No existe el estudio '{CODE}'.")

    response = client.delete(f"/studies/{CODE}")

    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Modo de una radiografia
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_creating_a_radiograph_study_passes_the_input_mode(client, service) -> None:
    """Escenario: se crea un estudio en modo de una radiografía.
    Resultado esperado: responde 201 informando ese modo de entrada y el servicio lo
    recibe como `radiograph`.
    """
    service.create_study.return_value = study(input_mode=InputMode.RADIOGRAPH)

    response = client.post(
        "/studies", json={"study_code": CODE, "organ": "lung", "input_mode": "radiograph"}
    )

    assert response.status_code == 201
    assert response.json()["input_mode"] == "radiograph"
    service.create_study.assert_called_once_with(
        CODE, OrganName.LUNG, None, input_mode=InputMode.RADIOGRAPH
    )


@pytest.mark.unit
def test_an_unknown_input_mode_is_a_validation_error(client, service) -> None:
    """Escenario: se crea un estudio con un modo de entrada desconocido (pdf).
    Resultado esperado: responde 422 y no se llama al servicio.
    """
    response = client.post(
        "/studies", json={"study_code": CODE, "organ": "lung", "input_mode": "pdf"}
    )

    assert response.status_code == 422
    service.create_study.assert_not_called()


@pytest.mark.unit
def test_the_status_of_a_radiograph_study_says_whether_it_is_queued(client, service) -> None:
    """Escenario: se consulta el estado de un estudio en modo radiografía que está en
    cola remota.
    Resultado esperado: el estado informa el modo radiografía y el estado remoto
    (queued), consultándolo al servicio.
    """
    service.get_study.return_value = study(
        StudyStatus.PROCESSING, input_mode=InputMode.RADIOGRAPH
    )
    service.remote_state.return_value = RemoteJobState.QUEUED

    body = client.get(f"/studies/{CODE}/status").json()

    assert body["input_mode"] == "radiograph"
    assert body["remote_state"] == "queued"
    service.remote_state.assert_called_once_with(CODE)


@pytest.mark.unit
def test_the_status_of_a_projections_study_does_not_ask_for_a_remote_state(
    client, service
) -> None:
    """Escenario: se consulta el estado de un estudio en modo de cuatro proyecciones.
    Resultado esperado: el estado remoto es None y no se consulta el estado remoto (no
    aplica a este modo).
    """
    service.get_study.return_value = study(StudyStatus.PROCESSING)

    body = client.get(f"/studies/{CODE}/status").json()

    assert body["remote_state"] is None
    service.remote_state.assert_not_called()
