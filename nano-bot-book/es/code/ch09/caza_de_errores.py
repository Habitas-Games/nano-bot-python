"""Capítulo 9 · ¿Qué estoy haciendo? · Ejemplo 3 de 3 (caza de errores)

Playground: 05_carry_the_dose
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch09/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch09/caza_de_errores.py

Qué pasa: el recolector se llena... y luego se queda parado sobre el
nodo para siempre. No falla. Haz que diga su trabajo, y mira con atención.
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


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.trabajo = "recolectando"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        aguja = buscar(my_bots, "NanoNeedle")
        recolector = buscar(my_bots, "NanoCollector")
        punto = map_info.habitas_points[0].position
        nodo = map_info.azn_nodes[0].position

        if aguja is None:
            if distancia(nano_ai.position, punto) == 1:
                nano_ai.build("NanoNeedle", punto)
            else:
                nano_ai.move_to(punto)
            return
        if recolector is None:
            x, y = nano_ai.position
            nano_ai.build("NanoCollector", (x, y + 1))
            return

        if self.trabajo == "recolectando" and recolector.azn == 20:
            self.trabajo = "entregando"
        elif self.trabajo == "entregando" and recolector.azn == 0:
            self.trabajo = "recolectando"

        if self.trabajo == "recolectando":
            if recolector.position == nodo:
                recolector.collect_from(nodo)
            else:
                recolector.move_to(nodo)
        elif self.trabajo == "entrgando":
            if recolector.position == punto:
                recolector.transfer_to(punto)
            else:
                recolector.move_to(punto)
