"""Prueba de concurrencia de RadVol3D con Locust.

Simula varios usuarios al mismo tiempo contra la API REST y mide cuantas peticiones
por segundo aguanta el servidor y cuanto tardan. No sube proyecciones ni manda a
procesar (eso usaria el modelo y llenaria el almacenamiento): mide el camino que de
verdad recibe muchas peticiones a la vez: consultar el estado, el historial y
crear/borrar estudios.

Las tareas de escritura crean el estudio SIN datos de paciente, asi que usan el
paciente de referencia y no acumulan filas, y borran el estudio al terminar. Correr
la prueba muchas veces no deja basura en la base.

Requisitos:
    pip install locust

Uso rapido (con interfaz web, abre http://localhost:8089):
    locust -f tests/concurrency/load/locustfile.py

Uso sin interfaz (50 usuarios, llegan de a 10 por segundo, durante 2 minutos),
con reporte en CSV y en HTML:
    locust -f tests/concurrency/load/locustfile.py --headless -u 50 -r 10 -t 2m \
        --csv reporte_concurrencia --html reporte_concurrencia.html

El servidor debe estar corriendo antes (ver tests/concurrency/load/README.md).
"""

import uuid

from locust import HttpUser, between, task

# A donde apunta la prueba si no se pasa --host. Cambialo si tu servidor usa otra
# direccion o puerto, o pasa --host http://127.0.0.1:8000 al ejecutar locust.
HOST_POR_OMISION = "http://127.0.0.1:8000"


class UsuarioConsulta(HttpUser):
    """Consulta el servicio como la interfaz: salud, historial y estado de un estudio.

    Son peticiones de solo lectura: no cambian nada en la base ni en el almacenamiento.
    """

    host = HOST_POR_OMISION
    wait_time = between(1, 3)  # cada usuario espera de 1 a 3 s entre peticiones

    @task(5)
    def estado_del_servicio(self) -> None:
        self.client.get("/health", name="GET /health")

    @task(3)
    def historial(self) -> None:
        self.client.get("/studies?limit=50&offset=0", name="GET /studies (historial)")


class UsuarioRegistro(HttpUser):
    """Crea un estudio, consulta su estado y lo borra. Prueba el camino de escritura
    y el candado que serializa el alta de pacientes, sin dejar datos guardados.
    """

    host = HOST_POR_OMISION
    wait_time = between(1, 3)

    @task
    def crear_consultar_borrar(self) -> None:
        # Codigo unico por intento: letras, digitos y guion, como pide el sistema.
        codigo = "LOAD-" + uuid.uuid4().hex[:16]
        cuerpo = {"study_code": codigo, "organ": "lung"}  # sin paciente: no crea filas de paciente

        with self.client.post(
            "/studies", json=cuerpo, name="POST /studies", catch_response=True
        ) as respuesta:
            if respuesta.status_code != 201:
                respuesta.failure(f"crear devolvio {respuesta.status_code}")
                return

        self.client.get(f"/studies/{codigo}/status", name="GET /studies/{codigo}/status")

        with self.client.delete(
            f"/studies/{codigo}", name="DELETE /studies/{codigo}", catch_response=True
        ) as respuesta:
            # 204 = borrado; 404 = ya no estaba. Cualquiera de los dos deja la base limpia.
            if respuesta.status_code not in (204, 404):
                respuesta.failure(f"borrar devolvio {respuesta.status_code}")
