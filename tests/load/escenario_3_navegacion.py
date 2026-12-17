"""Escenario 3 de las pruebas de carga: navegacion realista.

Los escenarios 1 y 2 miden el techo del sistema: sus usuarios piden sin
descanso, lo que no se parece a nadie real pero deja ver el limite. Este mide
otra cosa: cuantas personas de verdad puede atender el sistema a la vez.

La diferencia es la pausa. Cada usuario espera entre 3 y 10 segundos entre una
accion y la siguiente, que es lo que tarda alguien en leer una pantalla. Por
eso aqui el numero de usuarios si se lee como numero de personas.

Se omiten a proposito los resultados y las mallas 3D: un estudio que aun no
termino de procesarse no los tiene y devolveria 404, que contaria como fallo y
falsearia la medicion. Todo lo que se pide es de solo lectura.

    locust -f tests/load/escenario_3_navegacion.py --host https://radvol3d.me
"""

import random

from locust import HttpUser, LoadTestShape, between, task


class CargaPorEscalones(LoadTestShape):
    """Escalones mas altos que en el escenario 2 porque cada usuario pide
    mucho menos: con pausas de 3 a 10 segundos, una persona genera alrededor
    de una peticion cada seis segundos y medio."""

    escalones = [(5, 60), (15, 60), (30, 60), (50, 60), (75, 60)]
    tasa_de_aparicion = 10

    def tick(self):
        acumulado = 0
        for usuarios, duracion in self.escalones:
            acumulado += duracion
            if self.get_run_time() < acumulado:
                return (usuarios, self.tasa_de_aparicion)
        return None


class MedicoQueConsulta(HttpUser):
    """Recorrido de quien revisa estudios: abre la pagina, mira el historial
    y consulta el estado de algunos casos."""

    wait_time = between(3, 10)

    def on_start(self):
        self.codigos = []
        r = self.client.get("/studies?limit=50", name="GET /studies (inicial)")
        if r.status_code == 200:
            self.codigos = [e["study_code"] for e in r.json().get("items", [])]

    @task(1)
    def abrir_la_pagina(self):
        self.client.get("/", name="GET / (pagina)")

    @task(1)
    def comprobar_modo_radiografia(self):
        self.client.get("/radiograph-mode", name="GET /radiograph-mode")

    @task(4)
    def listar_estudios(self):
        self.client.get("/studies?offset=0&limit=20", name="GET /studies")

    @task(3)
    def ver_estado(self):
        if not self.codigos:
            return
        codigo = random.choice(self.codigos)
        self.client.get(f"/studies/{codigo}/status", name="GET /studies/[codigo]/status")
