"""Capítulo 11 · Elegir entre lo que queda · Ejemplo 3 de 4

Playground: 07_spread_out
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch11/decidete.py
Windows: run --book nano-bot-book/es/code/ch11/decidete.py

Qué pasa: otra vez el más lejano primero, pero ahora el NanoAI RECUERDA
el punto que eligió, en self.destino. Solo vuelve a elegir cuando ese
punto ya no está libre.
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


def mas_lejano(aqui, sitios):
    """El sitio más lejano a aqui."""
    mejor = None
    for sitio in sitios:
        if mejor is None or distancia(aqui, sitio.position) > distancia(aqui, mejor.position):
            mejor = sitio
    return mejor

COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.destino = None                      # el punto hacia donde vamos

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        # Solo los puntos que todavía no son de nadie. owner_id es -1 si está libre.
        libres = [sitio for sitio in map_info.habitas_points if sitio.owner_id == -1]

        if len(libres) == 0:                     # ya no queda nada que tomar
            nano_ai.stop()
            nano_ai.say("¡todos míos!")
            return
        if map_info.azn_bank < COSTO_AGUJA:      # no alcanza para otra
            nano_ai.stop()
            nano_ai.say("sin AZN")
            return

        lugares_libres = [sitio.position for sitio in libres]
        if self.destino not in lugares_libres:   # no hay nada elegido, o ya lo ocuparon
            self.destino = mas_lejano(nano_ai.position, libres).position

        self.mark(self.destino, "siguiente")
        plantar_aguja(nano_ai, self.destino)
        nano_ai.say(f"quedan {len(libres)}")
