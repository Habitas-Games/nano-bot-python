"""Capítulo 2 · Nombres para las cosas · Ejemplo 3 de 3 (caza de errores)

Playground: 01_hello_bot
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch02/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch02/caza_de_errores.py

Qué pasa: falla en el primer turno. Python es muy exigente con la
ortografía. ¿Puedes encontrar el nombre que no conoce?
"""
from nanobot.api.nano_strategy import NanoStrategy


META = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(MTEA)
        self.mark(META, "meta")
