"""Capítulo 4 · Tomar decisiones · Ejemplo 2 de 4

Playground: 01_hello_bot
Stars: 2
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch04/espera.py
Windows: run --book nano-bot-book/es/code/ch04/espera.py

Qué pasa: el bot espera 20 turnos contando en voz alta, y luego
sale. < significa "es menor que".
"""
from nanobot.api.nano_strategy import NanoStrategy


META = (16, 3)
TURNO_DE_SALIDA = 20


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if map_info.turn < TURNO_DE_SALIDA:
            nano_ai.say(f"{TURNO_DE_SALIDA - map_info.turn}...")
        else:
            nano_ai.say("¡ya!")
            nano_ai.move_to(META)
