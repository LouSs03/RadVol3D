"""Escenario 2 de las pruebas de carga: consultas contra la base de datos.

A diferencia del escenario 1, cada peticion necesita aqui una conexion a
Supabase. El grupo de conexiones de la aplicacion admite cuatro simultaneas
(POOL_MAX_SIZE = 4), de modo que a partir de ese numero de usuarios las
peticiones tienen que esperar turno. El proposito es medir esa espera.

Los escalones llegan solo hasta 32 usuarios, ocho veces el tamano del grupo
de conexiones: suficiente para que la saturacion sea visible sin dejar el
sitio inutilizable para el resto del equipo. Llevarlo hasta la rotura es
tarea del escenario 4.

Todas las operaciones son de solo lectura: ninguna crea, modifica ni borra.

    locust -f tests/load/escenario_2_base_datos.py --host https://radvol3d.me
"""

import random

from locust import HttpUser, LoadTestShape, constant, task


class CargaPorEscalones(LoadTestShape):
    """Escalones centrados en el grupo de conexiones: uno por debajo, uno
    igual al tamano del grupo y tres por encima."""

    escalones = [(1, 60), (4, 60), (8, 60), (16, 60), (32, 60)]
    tasa_de_aparicion = 10

    def tick(self):
        acumulado = 0
        for usuarios, duracion in self.escalones:
            acumulado += duracion
            if self.get_run_time() < acumulado:
                return (usuarios, self.tasa_de_aparicion)
        return None


class UsuarioQueConsulta(HttpUser):
    """Imita a quien revisa el historial clinico: lista estudios y abre el
    estado de alguno."""

    wait_time = constant(0)

    def on_start(self):
        """Toma del propio servidor los codigos de estudio que existen.

        Escribir codigos a mano daria 404, que Locust contaria como fallo y
        ensuciaria la medicion.
        """
        self.codigos = []
        r = self.client.get("/studies?limit=50", name="GET /studies (inicial)")
        if r.status_code == 200:
            self.codigos = [e["study_code"] for e in r.json().get("items", [])]

    @task(3)
    def listar_historial(self):
        self.client.get("/studies?offset=0&limit=20", name="GET /studies")

    @task(2)
    def consultar_estado(self):
        if not self.codigos:
            return
        codigo = random.choice(self.codigos)
        self.client.get(f"/studies/{codigo}/status", name="GET /studies/[codigo]/status")
