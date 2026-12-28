"""Capítulo 4 · Tomar decisiones · Ejemplo 4 de 4 (caza de errores)

Playground: 01_hello_bot
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch04/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch04/caza_de_errores.py

Qué pasa: el archivo ni siquiera carga. Python se detiene antes del turno 1.
Falta un símbolo. Pista: hay dos tipos de "igual".
"""
from nanobot.api.nano_strategy import NanoStrategy


META = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if nano_ai.position = META:
            nano_ai.say("¡llegué!")
        else:
            nano_ai.move_to(META)
