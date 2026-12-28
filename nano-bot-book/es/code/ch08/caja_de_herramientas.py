"""Capítulo 8 · Crea tus propios comandos · Ejemplo 2 de 3

Playground: 04_the_nearest_one
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch08/caja_de_herramientas.py
Windows: run --book nano-bot-book/es/code/ch08/caja_de_herramientas.py

Qué pasa: una función que da órdenes. plantar_aguja() lleva a un bot hasta
un punto y construye ahí, así que plantar en cualquier lado es una línea.
"""
from nanobot.api.nano_strategy import NanoStrategy


def distancia(a, b):
    """Pasos entre dos casillas, a lo ancho y hacia abajo (sin diagonales)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def mas_cercano(aqui, sitios):
    """El sitio más cercano a aqui."""
    mejor = None
    for sitio in sitios:
        if mejor is None or distancia(aqui, sitio.position) < distancia(aqui, mejor.position):
            mejor = sitio
    return mejor


def plantar_aguja(constructor, punto):
    """Lleva al constructor junto al punto y construye una aguja encima.
    Devuelve True en el turno en que construye, y False mientras camina."""
    if distancia(constructor.position, punto) == 1:
        constructor.build("NanoNeedle", punto)
        return True
    constructor.move_to(punto)
    return False

COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        destino = mas_cercano(nano_ai.position, map_info.habitas_points).position

        if map_info.azn_bank < COSTO_AGUJA:
            nano_ai.say("todo gastado: ¡aguja plantada!")
        elif plantar_aguja(nano_ai, destino):
            nano_ai.say("¡construyendo!")
