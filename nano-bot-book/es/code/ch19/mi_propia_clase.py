"""Capítulo 19 · ¿Y ahora qué? · Ejemplo 1 de 2

Playground: 06_production_line
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch19/mi_propia_clase.py
Windows: run --book nano-bot-book/es/code/ch19/mi_propia_clase.py

Qué pasa: la línea de producción del capítulo 10, escrita de otra forma.
Cada recolector recibe un Cargador: un objeto de una clase que escribimos
nosotros, que recuerda su propio trabajo, su nodo y sus viajes.
"""
from nanobot.api.nano_strategy import NanoStrategy



def buscar(my_bots, tipo):
    """El primer bot vivo de este tipo, o None si no hay ninguno."""
    for bot in my_bots:
        if bot.type == tipo and bot.is_alive:
            return bot
    return None


def distancia(a, b):
    """Pasos entre dos casillas, a lo ancho y hacia abajo (sin diagonales)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def casilla_libre_junto_a(bot, map_info):
    """Una casilla junto al bot donde se puede construir algo, o None.
    Se salta el hueso y los Habitas Points (esos son para las agujas)."""
    x, y = bot.position
    puntos = [sitio.position for sitio in map_info.habitas_points]
    for casilla in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
        info = map_info.get_cell(casilla[0], casilla[1])
        if info is not None and not info.is_bone and casilla not in puntos:
            return casilla
    return None


COSTO_RECOLECTOR = 20


class Cargador:
    """El cerebro de un recolector: qué está haciendo y dónde trabaja."""

    def __init__(self, nodo):
        self.trabajo = "recolectando"
        self.nodo = nodo
        self.viajes = 0

    def actuar(self, recolector, punto):
        """Dale a este recolector su orden para este turno."""
        if self.trabajo == "recolectando" and recolector.azn == 20:
            self.trabajo = "entregando"
        elif self.trabajo == "entregando" and recolector.azn == 0:
            self.trabajo = "recolectando"
            self.viajes = self.viajes + 1

        if self.trabajo == "recolectando":
            if recolector.position == self.nodo:
                recolector.collect_from(self.nodo)
            else:
                recolector.move_to(self.nodo)
        else:
            if recolector.position == punto:
                recolector.transfer_to(punto)
            else:
                recolector.move_to(punto)
        recolector.say(f"{self.trabajo}, {self.viajes} viajes")


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.cargadores = {}             # id del recolector -> su Cargador

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        aguja = buscar(my_bots, "NanoNeedle")
        punto = map_info.habitas_points[0].position
        nodos = [nodo.position for nodo in map_info.azn_nodes]
        recolectores = [bot for bot in my_bots if bot.type == "NanoCollector"]

        if aguja is None:
            if distancia(nano_ai.position, punto) == 1:
                nano_ai.build("NanoNeedle", punto)
            else:
                nano_ai.move_to(punto)
            return

        if len(recolectores) < 3:
            lugar = casilla_libre_junto_a(nano_ai, map_info)
            if lugar is not None and map_info.azn_bank >= COSTO_RECOLECTOR:
                nano_ai.build("NanoCollector", lugar)
        else:
            nano_ai.stop()

        for recolector in recolectores:
            if recolector.id not in self.cargadores:           # un recolector nuevo:
                nodo = nodos[len(self.cargadores) % len(nodos)]  # dale el siguiente nodo
                self.cargadores[recolector.id] = Cargador(nodo)  # y un cerebro propio
            self.cargadores[recolector.id].actuar(recolector, punto)
