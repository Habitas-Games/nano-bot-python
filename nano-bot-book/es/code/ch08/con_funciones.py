"""Capítulo 8 · Crea tus propios comandos · Ejemplo 1 de 3

Playground: 04_the_nearest_one
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch08/con_funciones.py
Windows: run --book nano-bot-book/es/code/ch08/con_funciones.py

Qué pasa: el mismo plan del capítulo 7, pero las cuentas viven en dos
funciones con buenos nombres, así que el código principal casi se lee en español.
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

COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        destino = mas_cercano(nano_ai.position, map_info.habitas_points).position

        self.mark(destino, "el más cercano")
        pasos = distancia(nano_ai.position, destino)
        if pasos == 1 and map_info.azn_bank >= COSTO_AGUJA:
            nano_ai.build("NanoNeedle", destino)
        elif pasos > 1:
            nano_ai.move_to(destino)
