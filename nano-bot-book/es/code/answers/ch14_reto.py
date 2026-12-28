"""Capítulo 14 · El otro equipo · Respuesta del reto

Playground: 10_hold_the_line
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch14_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch14_reto.py

Qué pasa: defender_la_linea.py, más una cuenta. El código guarda una
lista con el id de cada atacante que vio, y el NanoAI dice cuántos vinieron.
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
VIGIA = (13, 3)                          # delante de la aguja, hacia el rival


def enemigo_mas_cercano(aqui, enemigos):    # todavía no se usa: es para un Pruébalo
    """El enemigo más cercano a aqui, o None si no hay ninguno."""
    mejor = None
    for enemigo in enemigos:
        if mejor is None or distancia(aqui, enemigo["position"]) < distancia(aqui, mejor["position"]):
            mejor = enemigo
    return mejor


def enemigo_mas_debil(enemigos):
    """El enemigo con menos vida, o None si no hay ninguno."""
    mejor = None
    for enemigo in enemigos:
        if mejor is None or enemigo["hp"] < mejor["hp"]:
            mejor = enemigo
    return mejor


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.vistos = []                 # el id de cada atacante que vimos

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        aguja = buscar(my_bots, "NanoNeedle")
        punto = map_info.habitas_points[0].position
        recolectores = [bot for bot in my_bots if bot.type == "NanoCollector"]
        atacantes = [e for e in map_info.visible_enemies if e["type"] == "NanoCollector"]

        for atacante in atacantes:
            if atacante["id"] not in self.vistos:
                self.vistos.append(atacante["id"])

        # Prioridad 1: disparar. Cada recolector, cada turno con un atacante a la vista.
        for recolector in recolectores:
            blanco = enemigo_mas_debil(atacantes)
            if blanco is not None:
                recolector.defend(blanco["position"])

        if nano_ai is None:
            return

        # Prioridad 2: la aguja.
        if aguja is None:
            if distancia(nano_ai.position, punto) == 1 and map_info.azn_bank >= COSTO_AGUJA:
                nano_ai.build("NanoNeedle", punto)
            else:
                nano_ai.move_to(punto)
            return

        # Prioridad 3: más recolectores, hasta cinco.
        if len(recolectores) < 5 and map_info.azn_bank >= COSTO_RECOLECTOR:
            lugar = casilla_libre_junto_a(nano_ai, map_info)
            if lugar is not None:
                nano_ai.build("NanoCollector", lugar)
                return

        # Prioridad 4: vigilar.
        nano_ai.move_to(VIGIA)
        nano_ai.say(f"vi {len(self.vistos)} atacantes")
