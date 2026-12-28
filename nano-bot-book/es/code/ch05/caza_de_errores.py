"""Capítulo 5 · Listas · Ejemplo 3 de 3 (caza de errores)

Playground: 02_waypoints
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch05/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch05/caza_de_errores.py

Qué pasa: el bot visita todas las paradas y gana sus estrellas... y luego
falla. Mira el final de la partida. ¿Qué está mal?
"""
from nanobot.api.nano_strategy import NanoStrategy

RUTA = [(4, 2), (17, 2), (10, 8)]


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.parada = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        destino = RUTA[self.parada]

        if nano_ai.position == destino:
            self.parada += 1
            destino = RUTA[self.parada]

        self.line(nano_ai.position, destino)
        nano_ai.move_to(destino)
