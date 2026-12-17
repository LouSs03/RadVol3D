"""Escenario 4 de las pruebas de carga: punto de quiebre.

Los tres escenarios anteriores miden como se comporta el sistema dentro de lo
razonable. Este busca lo contrario: el punto en que deja de dar servicio.

Para que ese punto exista hay que definirlo: nginx esta configurado con
proxy_read_timeout 900s, asi que sin un limite propio las peticiones se
encolarian durante minutos sin fallar nunca. Aqui se fija un umbral de 10
segundos y lo que tarde mas se cuenta como fallo. Es una decision de la
prueba, no del sistema, y debe declararse al informar los resultados.

El recorrido es el mismo del escenario 3, con las mismas pausas, de modo que
los usuarios siguen representando personas. Lo que cambia es cuantas.

AVISO: este escenario deja el sitio inutilizable mientras corre.

    locust -f tests/load/escenario_4_punto_de_quiebre.py --host https://radvol3d.me
"""

import random

from locust import HttpUser, LoadTestShape, between, task

LIMITE = 10  # segundos; por encima de esto la peticion se considera fallida


class CargaPorEscalones(LoadTestShape):
    """Duplica la carga en cada escalon hasta mas de ocho veces lo que el
    escenario 3 atendio con holgura."""

    escalones = [(50, 60), (100, 60), (200, 60), (400, 60)]
    tasa_de_aparicion = 25

    def tick(self):
        acumulado = 0
        for usuarios, duracion in self.escalones:
            acumulado += duracion
            if self.get_run_time() < acumulado:
                return (usuarios, self.tasa_de_aparicion)
        return None


class MedicoQueConsulta(HttpUser):
    """Mismo recorrido que el escenario 3, con el umbral de 10 segundos."""

    wait_time = between(3, 10)

    def on_start(self):
        self.codigos = []
        r = self.client.get("/studies?limit=50", name="GET /studies (inicial)",
                            timeout=LIMITE)
        if r.status_code == 200:
            self.codigos = [e["study_code"] for e in r.json().get("items", [])]

    @task(1)
    def abrir_la_pagina(self):
        self.client.get("/", name="GET / (pagina)", timeout=LIMITE)

    @task(1)
    def comprobar_modo_radiografia(self):
        self.client.get("/radiograph-mode", name="GET /radiograph-mode", timeout=LIMITE)

    @task(4)
    def listar_estudios(self):
        self.client.get("/studies?offset=0&limit=20", name="GET /studies", timeout=LIMITE)

    @task(3)
    def ver_estado(self):
        if not self.codigos:
            return
        codigo = random.choice(self.codigos)
        self.client.get(f"/studies/{codigo}/status",
                        name="GET /studies/[codigo]/status", timeout=LIMITE)
