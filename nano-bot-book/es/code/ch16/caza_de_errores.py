"""Capítulo 16 · Los errores son pistas · Ejemplo 3 de 3 (caza de errores)

Playground: 05_carry_the_dose
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch16/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch16/caza_de_errores.py

Qué pasa: se levanta la aguja, y después... nada. Nunca aparece un
recolector. No se rompe nada. El panel «What your code did» dice por qué.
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


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.trabajo = "recolectando"    # el trabajo del recolector: su ESTADO

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        aguja = buscar(my_bots, "NanoNeedle")
        recolector = buscar(my_bots, "NanoCollector")
        punto = map_info.habitas_points[0].position
        nodo = map_info.azn_nodes[0].position

        # Paso 1: planta la aguja.
        if aguja is None:
            if distancia(nano_ai.position, punto) == 1:
                nano_ai.build("NanoNeedle", punto)
            else:
                nano_ai.move_to(punto)
            return                       # no hay nada más que hacer en este turno

        # Paso 2: construye un recolector junto al NanoAI.
        if recolector is None:
            x, y = nano_ai.position
            lugar = (x, y + 2)                   # la casilla justo debajo del NanoAI
            nano_ai.build("NanoCollector", lugar)
            return

        nano_ai.stop()                   # ya terminó su trabajo: que se quede quieto

        # Paso 3: cambia de trabajo solo cuando está lleno o vacío.
        if self.trabajo == "recolectando" and recolector.azn == 20:
            self.trabajo = "entregando"
        elif self.trabajo == "entregando" and recolector.azn == 0:
            self.trabajo = "recolectando"

        # Paso 4: haz el trabajo.
        if self.trabajo == "recolectando":
            if recolector.position == nodo:
                recolector.collect_from(nodo)    # parado SOBRE el nodo
            else:
                recolector.move_to(nodo)
        else:
            if recolector.position == punto:
                recolector.transfer_to(punto)    # parado SOBRE la aguja
            else:
                recolector.move_to(punto)

        recolector.say(self.trabajo)
