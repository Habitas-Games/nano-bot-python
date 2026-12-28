"""Capítulo 3 · Otra vez, y otra vez, y otra vez · Ejemplo 2 de 3

Playground: 01_hello_bot
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch03/contador.py
Windows: run --book nano-bot-book/es/code/ch03/contador.py

Qué pasa: el bot cuenta cuántas veces le han preguntado qué hacer.
La cuenta vive en self, así que sigue ahí en el turno siguiente.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()          # deja que NanoStrategy se prepare primero
        self.veces = 0              # corre UNA vez, antes del primer turno

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        self.veces = self.veces + 1                 # recuerda una más
        nano_ai.say(f"me preguntaron {self.veces} veces")
        nano_ai.move_to((16, 3))
        self.mark((16, 3), "meta")
