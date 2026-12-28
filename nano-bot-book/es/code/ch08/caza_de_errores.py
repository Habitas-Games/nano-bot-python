"""Capítulo 8 · Crea tus propios comandos · Ejemplo 3 de 3 (caza de errores)

Playground: 04_the_nearest_one
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch08/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch08/caza_de_errores.py

Qué pasa: falla en el turno 1, muy adentro de mas_cercano(). Pero el
error de verdad está en otra función. Falta una palabra.
"""
from nanobot.api.nano_strategy import NanoStrategy


def distancia(a, b):
    """Pasos entre dos casillas, a lo ancho y hacia abajo (sin diagonales)."""
    abs(a[0] - b[0]) + abs(a[1] - b[1])


def mas_cercano(aqui, sitios):
    """El sitio más cercano a aqui."""
    mejor = None
    for sitio in sitios:
        if mejor is None or distancia(aqui, sitio.position) < distancia(aqui, mejor.position):
            mejor = sitio
    return mejor


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        destino = mas_cercano(nano_ai.position, map_info.habitas_points).position

        if distancia(nano_ai.position, destino) == 1:
            nano_ai.build("NanoNeedle", destino)
        else:
            nano_ai.move_to(destino)
