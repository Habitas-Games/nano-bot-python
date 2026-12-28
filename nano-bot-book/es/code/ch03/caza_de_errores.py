"""Capítulo 3 · Otra vez, y otra vez, y otra vez · Ejemplo 3 de 3 (caza de errores)

Playground: 01_hello_bot
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch03/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch03/caza_de_errores.py

Qué pasa: falla en el turno 1. El contador se olvida de sí mismo.
Falta una palabra pequeña, dos veces en la misma línea.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.veces = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        veces = veces + 1
        nano_ai.say(f"me preguntaron {self.veces} veces")
        nano_ai.move_to((16, 3))
