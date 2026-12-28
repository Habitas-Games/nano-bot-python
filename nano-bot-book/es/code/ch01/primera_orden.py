"""Capítulo 1 · Tu primera orden · Ejemplo 1 de 3

Playground: 01_hello_bot
Stars: 1
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch01/primera_orden.py
Windows: run --book nano-bot-book/es/code/ch01/primera_orden.py

Qué pasa: tu NanoAI camina hasta la casilla que brilla, en (16, 3).
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]          # tu primer (y único) bot

        nano_ai.move_to((16, 3))      # camina a x = 16, y = 3
