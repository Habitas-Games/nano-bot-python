"""Capítulo 13 · En la niebla · Respuesta del reto

Playground: 09_fog_of_war
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch13_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch13_reto.py

Qué pasa: buscar.py, más un mapa del plan. Cada parada de la ruta
queda marcada con su número, para que veas todo el zigzag antes de
que el NanoAI lo recorra.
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


def zigzag(izquierda, derecha, arriba, abajo, espacio):
    """Una ruta de cortar el pasto: ida, baja, vuelta, baja, ida...
    Las filas están a `espacio` casillas una de otra."""
    ruta = []
    hacia_la_derecha = True
    for y in range(arriba, abajo + 1, espacio):
        if hacia_la_derecha:
            ruta.append((izquierda, y))
            ruta.append((derecha, y))
        else:
            ruta.append((derecha, y))
            ruta.append((izquierda, y))
        hacia_la_derecha = not hacia_la_derecha  # date vuelta para la siguiente fila
    return ruta


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.ruta = zigzag(3, 56, 3, 21, 9)      # filas 3, 12 y 21
        self.parada = 0
        self.encontrado = None                   # donde vimos al rival

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")

        # Mira: ¿el NanoAI rival está a la vista ahora mismo?
        for enemigo in map_info.visible_enemies:
            if enemigo["type"] == "NanoAI":
                self.encontrado = enemigo["position"]  # recuérdalo

        # Recordado, así que esto funciona aunque vuelva a perderse de vista.
        if self.encontrado is not None:
            self.mark(self.encontrado, "encontrado")
            nano_ai.stop()
            nano_ai.say(f"¡lo encontré en {self.encontrado}!")
            return

        # Todavía no lo encontramos: sigue barriendo. Numera cada parada de la ruta.
        numero = 1
        for lugar in self.ruta:
            self.mark(lugar, f"parada {numero}")
            numero = numero + 1
        parada_actual = self.ruta[self.parada]
        if nano_ai.position == parada_actual and self.parada < len(self.ruta) - 1:
            self.parada = self.parada + 1
        nano_ai.move_to(self.ruta[self.parada])
        nano_ai.say(f"parada {self.parada + 1} de {len(self.ruta)}")
