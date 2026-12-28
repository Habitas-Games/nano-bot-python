"""Respuesta · Reto del capítulo 8

Playground: 04_the_nearest_one
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch08_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch08_reto.py

Tres funciones pequeñas, y luego planta en el punto libre más cercano.
"""
from nanobot.api.nano_strategy import NanoStrategy

COSTO_AGUJA = 40


def distancia(a, b):
    """Pasos entre dos casillas, a lo ancho y hacia abajo (sin diagonales)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def pasos_hasta(bot, punto):
    """Cuántos pasos hay entre el bot y el punto."""
    return distancia(bot.position, punto)


def puntos_libres(sitios):
    """Solo los sitios que todavía no son de nadie."""
    resultado = []
    for sitio in sitios:
        if sitio.owner_id == -1:
            resultado.append(sitio)
    return resultado


def mas_cercano(aqui, sitios):
    """El sitio más cercano a aqui, o None si la lista está vacía."""
    mejor = None
    for sitio in sitios:
        if mejor is None or distancia(aqui, sitio.position) < distancia(aqui, mejor.position):
            mejor = sitio
    return mejor


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        if map_info.azn_bank < COSTO_AGUJA:
            nano_ai.say("¡aguja plantada!")
            return

        destino = mas_cercano(nano_ai.position, puntos_libres(map_info.habitas_points))
        if destino is None:
            return                       # ya no queda nada libre

        if pasos_hasta(nano_ai, destino.position) == 1:
            nano_ai.build("NanoNeedle", destino.position)
        else:
            nano_ai.move_to(destino.position)
