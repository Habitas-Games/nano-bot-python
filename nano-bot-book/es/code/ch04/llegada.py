"""Capítulo 4 · Tomar decisiones · Ejemplo 1 de 4

Playground: 01_hello_bot
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch04/llegada.py
Windows: run --book nano-bot-book/es/code/ch04/llegada.py

Qué pasa: el bot dice "caminando..." hasta que está sobre la meta,
y entonces dice "¡llegué!". Un if, un else.
"""
from nanobot.api.nano_strategy import NanoStrategy


META = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        self.mark(META, "meta")

        if nano_ai.position == META:       # == pregunta "¿son iguales?"
            nano_ai.say("¡llegué!")
        else:
            nano_ai.say("caminando...")
            nano_ai.move_to(META)
