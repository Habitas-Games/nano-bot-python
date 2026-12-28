"""Capítulo 9 · ¿Qué estoy haciendo? · Ejemplo 2 de 3

Playground: 05_carry_the_dose
Stars: 1
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch09/demasiado_impaciente.py
Windows: run --book nano-bot-book/es/code/ch09/demasiado_impaciente.py

Qué pasa: esta vez sin memoria. El recolector sale hacia la aguja en
cuanto tiene CUALQUIER cantidad de AZN. Cuenta los viajes y compara con llevar.py.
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
        self.viajes = 0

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

        if recolector.azn > 0:                   # ¿lleva algo, lo que sea? ¡a entregar!
            if recolector.position == punto:
                recolector.transfer_to(punto)
            else:
                if recolector.position == nodo:
                    self.viajes += 1             # sale del nodo: un viaje más
                recolector.move_to(punto)
        else:
            if recolector.position == nodo:
                recolector.collect_from(nodo)
            else:
                recolector.move_to(nodo)

        recolector.say(f"viaje {self.viajes}")
