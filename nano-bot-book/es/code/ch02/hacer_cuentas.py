"""Capítulo 2 · Nombres para las cosas · Ejemplo 2 de 3

Playground: 01_hello_bot
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch02/hacer_cuentas.py
Windows: run --book nano-bot-book/es/code/ch02/hacer_cuentas.py

Qué pasa: Python calcula dónde está la meta: 14 pasos a la derecha
de donde empieza el bot. El bot además dice dónde está en este momento.
"""
from nanobot.api.nano_strategy import NanoStrategy


INICIO = (2, 3)                      # donde aparece el bot
PASOS = 14                           # qué tan a la derecha está la meta

META = (INICIO[0] + PASOS, INICIO[1])  # INICIO[0] es x, INICIO[1] es y -> (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position          # separa el par (x, y) en dos nombres

        nano_ai.move_to(META)
        nano_ai.say(f"estoy en {x}, {y}")  # un f-string mete valores en un texto
        self.mark(META, "meta")
