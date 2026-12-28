"""Capítulo 10 · Muchos bots a la vez · Respuesta del reto

Playground: 06_production_line
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch10_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch10_reto.py

Qué pasa: linea_de_produccion.py, más una lista de asistencia. En cada
turno el NanoAI cuenta cuántos recolectores están recolectando y cuántos
están entregando, y dice los dos números.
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


COSTO_AGUJA = 40
COSTO_RECOLECTOR = 20


def hacer_trabajo(recolector, trabajo, nodo, punto):
    """Mueve a un recolector durante un turno. Devuelve su trabajo (quizás uno nuevo)."""
    if trabajo == "recolectando" and recolector.azn == 20:
        trabajo = "entregando"
    elif trabajo == "entregando" and recolector.azn == 0:
        trabajo = "recolectando"

    if trabajo == "recolectando":
        if recolector.position == nodo:
            recolector.collect_from(nodo)
        else:
            recolector.move_to(nodo)
    else:
        if recolector.position == punto:
            recolector.transfer_to(punto)
        else:
            recolector.move_to(punto)
    return trabajo


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.trabajos = {}               # id del recolector -> su trabajo

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        aguja = buscar(my_bots, "NanoNeedle")
        punto = map_info.habitas_points[0].position
        nodos = [nodo.position for nodo in map_info.azn_nodes]
        recolectores = [bot for bot in my_bots if bot.type == "NanoCollector"]

        # Paso 1: planta la aguja.
        if aguja is None:
            if distancia(nano_ai.position, punto) == 1:
                nano_ai.build("NanoNeedle", punto)
            else:
                nano_ai.move_to(punto)
            return

        # Paso 2: construye recolectores hasta tener tres.
        if len(recolectores) < 3:
            lugar = casilla_libre_junto_a(nano_ai, map_info)
            if lugar is not None and map_info.azn_bank >= COSTO_RECOLECTOR:
                nano_ai.build("NanoCollector", lugar)
        else:
            nano_ai.stop()

        # Paso 3: cada recolector hace su propio trabajo, en su propio nodo.
        numero = 0
        recolectando = 0
        entregando = 0
        for recolector in recolectores:
            nodo = nodos[numero % len(nodos)]
            trabajo = self.trabajos.get(recolector.id, "recolectando")
            trabajo = hacer_trabajo(recolector, trabajo, nodo, punto)
            self.trabajos[recolector.id] = trabajo
            recolector.say(trabajo)
            numero = numero + 1
            if trabajo == "recolectando":
                recolectando = recolectando + 1
            else:
                entregando = entregando + 1

        nano_ai.say(f"{recolectando} recolectando, {entregando} entregando")
