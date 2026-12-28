"""Capítulo 10 · Muchos bots a la vez · Ejemplo 1 de 4

Playground: 06_production_line
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch10/contar_el_equipo.py
Windows: run --book nano-bot-book/es/code/ch10/contar_el_equipo.py

Qué pasa: el NanoAI planta una aguja y construye tres recolectores,
y después cuenta a su equipo en voz alta. Los recolectores todavía no
trabajan, así que no hay estrellas: este es para mirar.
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


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        aguja = buscar(my_bots, "NanoNeedle")
        punto = map_info.habitas_points[0].position

        # Una lista nueva, hecha con my_bots: solo los recolectores.
        recolectores = [bot for bot in my_bots if bot.type == "NanoCollector"]

        if aguja is None:
            if distancia(nano_ai.position, punto) == 1:
                nano_ai.build("NanoNeedle", punto)
            else:
                nano_ai.move_to(punto)
        elif len(recolectores) < 3:
            lugar = casilla_libre_junto_a(nano_ai, map_info)
            if lugar is not None and map_info.azn_bank >= COSTO_RECOLECTOR:
                nano_ai.build("NanoCollector", lugar)

        nano_ai.say(f"equipo: {len(my_bots)}, recolectores: {len(recolectores)}")

        # Cada recolector dice su propio id: un número que ningún otro bot tiene.
        for recolector in recolectores:
            recolector.say(f"soy el bot {recolector.id}")
