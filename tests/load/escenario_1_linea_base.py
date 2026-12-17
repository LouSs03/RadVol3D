"""Escenario 1 de las pruebas de carga: linea base del servidor web.

Mide el techo de nginx + Uvicorn + FastAPI sin que intervengan la base de datos
ni los modelos de reconstruccion. El unico endpoint consultado es GET /health,
que no abre ninguna conexion a Supabase, de modo que lo que queda medido es el
costo de atender una peticion HTTP y nada mas.

El primer escalon, de un solo usuario, no busca cargar el servidor: fija el piso
de latencia de la red. Todo aumento por encima de ese piso en los escalones
siguientes es encolamiento del servidor y no de la red.

El generador de carga corre en una maquina distinta de la que se mide; si
corriera en el propio servidor competiria por la misma CPU.

    locust -f tests/load/escenario_1_linea_base.py --host https://radvol3d.me
"""

from locust import HttpUser, LoadTestShape, constant, task


class CargaPorEscalones(LoadTestShape):
    """Sube la carga por escalones sostenidos y detiene la prueba al terminar.

    Por omision Locust mantiene fijo el numero de usuarios indicado al arrancar.
    Con esta forma la carga sube sola: cada escalon se sostiene un tiempo fijo
    antes de pasar al siguiente, de modo que en la grafica se puede leer el
    nivel exacto en el que el tiempo de respuesta empieza a degradarse.

    Definir los escalones en el codigo, y no moviendo el control de la interfaz
    a mano, es lo que hace que la prueba sea repetible por cualquiera.
    """

    # (usuarios concurrentes, segundos que se sostiene el escalon)
    escalones = [
        (1, 60),
        (10, 60),
        (25, 60),
        (50, 60),
        (100, 60),
    ]
    tasa_de_aparicion = 10  # usuarios nuevos por segundo al cambiar de escalon

    def tick(self):
        transcurrido = self.get_run_time()
        acumulado = 0
        for usuarios, duracion in self.escalones:
            acumulado += duracion
            if transcurrido < acumulado:
                return (usuarios, self.tasa_de_aparicion)
        return None


class UsuarioDeLineaBase(HttpUser):
    """Consulta el estado del servicio de forma continua.

    No hay tiempo de espera entre peticiones: el objetivo de este escenario no
    es imitar a una persona sino medir cuantas peticiones por segundo soporta
    el servidor.
    """

    wait_time = constant(0)

    @task
    def consultar_estado(self):
        self.client.get("/health", name="GET /health")
