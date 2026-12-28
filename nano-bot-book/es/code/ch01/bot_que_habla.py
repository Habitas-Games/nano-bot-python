"""Capítulo 1 · Tu primera orden · Ejemplo 2 de 3

Playground: 01_hello_bot
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch01/bot_que_habla.py
Windows: run --book nano-bot-book/es/code/ch01/bot_que_habla.py

Qué pasa: el bot camina hasta la meta, habla y marca la casilla de la meta.
Así gana las tres estrellas.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to((16, 3))        # una orden: camina
        nano_ai.say("¡voy en camino!")  # una orden: muestra un globo de texto
        self.mark((16, 3), "meta")      # una nota para TI: marca la casilla
