"""Capítulo 2 · Nombres para las cosas · Ejemplo 1 de 3

Playground: 01_hello_bot
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch02/nombres.py
Windows: run --book nano-bot-book/es/code/ch02/nombres.py

Qué pasa: la misma caminata del capítulo 1, pero la meta y el mensaje
tienen nombre. Cámbialos en UN solo lugar y todo lo demás cambia también.
"""
from nanobot.api.nano_strategy import NanoStrategy


META = (16, 3)              # un nombre para un lugar
MENSAJE = "¡voy en camino!" # un nombre para un texto


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(META)
        nano_ai.say(MENSAJE)
        self.mark(META, "meta")
