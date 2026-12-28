"""Capítulo 11 · Elegir entre lo que queda · Respuesta del reto

Playground: 07_spread_out
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch11_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch11_reto.py

Qué pasa: repartirse.py, más etiquetas. Cada punto libre queda
marcado con cuántos pasos hay hasta él, para que veas por qué el
NanoAI elige el que elige.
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

        for sitio in libres:
            pasos = distancia(nano_ai.position, sitio.position)
            self.mark(sitio.position, f"{pasos} pasos", "white")

        destino = mas_cercano(nano_ai.position, libres)
        self.mark(destino.position, "siguiente")
        plantar_aguja(nano_ai, destino.position)
        nano_ai.say(f"quedan {len(libres)}")
