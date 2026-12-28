"""Capítulo 3 · Otra vez, y otra vez, y otra vez · Ejemplo 1 de 3

Playground: 01_hello_bot
Stars: 2
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch03/cada_turno.py
Windows: run --book nano-bot-book/es/code/ch03/cada_turno.py

Qué pasa: el bot dice en qué turno va. Mira cómo cambia el número:
el juego le pregunta a tu código qué hacer una vez en cada turno.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.say(f"turno {map_info.turn}")   # map_info.turn es el número de turno
        nano_ai.move_to((16, 3))
