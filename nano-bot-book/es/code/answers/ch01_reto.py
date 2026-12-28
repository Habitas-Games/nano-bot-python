"""Respuesta · Reto del capítulo 1

Playground: 01_hello_bot
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch01_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch01_reto.py

Camina a la meta, saluda y marca la meta y el punto de partida.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to((16, 3))
        nano_ai.say("hola, cuerpo")
        self.mark((16, 3), "aquí va la medicina")
        self.mark((2, 3), "empecé aquí")
