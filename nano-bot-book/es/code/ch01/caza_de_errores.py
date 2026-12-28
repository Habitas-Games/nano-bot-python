"""Capítulo 1 · Tu primera orden · Ejemplo 3 de 3 (caza de errores)

Playground: 01_hello_bot
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch01/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch01/caza_de_errores.py

Qué pasa: ¡nada bueno! Este archivo tiene UN error pequeño.
Ejecútalo, lee el reporte del error y arréglalo. (La respuesta está en el capítulo.)
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(16, 3)
