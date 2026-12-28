"""Capítulo 5 · Listas · Ejemplo 2 de 3

Playground: 02_waypoints
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch05/patrulla.py
Windows: run --book nano-bot-book/es/code/ch05/patrulla.py

Qué pasa: el bot da vueltas y vueltas a la ruta para siempre, como un
guardia que patrulla. El signo de residuo % regresa el índice a 0.
"""
from nanobot.api.nano_strategy import NanoStrategy

RUTA = [(4, 2), (17, 2), (10, 8)]


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.parada = 0
        self.vueltas = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        destino = RUTA[self.parada]

        if nano_ai.position == destino:
            self.parada = (self.parada + 1) % len(RUTA)  # 0, 1, 2, 0, 1, 2, ...
            if self.parada == 0:
                self.vueltas += 1
            destino = RUTA[self.parada]

        nano_ai.say(f"vuelta {self.vueltas + 1}")
        self.line(nano_ai.position, destino)
        nano_ai.move_to(destino)
