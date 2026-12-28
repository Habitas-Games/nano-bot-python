"""Capítulo 7 · Ciclos · Ejemplo 3 de 3 (caza de errores)

Playground: 04_the_nearest_one
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch07/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch07/caza_de_errores.py

Qué pasa: no falla, pero el bot va al punto equivocado. Solo está mal la
sangría de unas líneas, y usan el nombre equivocado. ¿Qué líneas deberían
ir después del ciclo, y qué punto deberían usar?
"""
from nanobot.api.nano_strategy import NanoStrategy

COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        mejor = None
        pasos_del_mejor = 0
        for sitio in map_info.habitas_points:
            px, py = sitio.position
            pasos = abs(x - px) + abs(y - py)
            if mejor is None or pasos < pasos_del_mejor:
                mejor = sitio
                pasos_del_mejor = pasos

            self.mark(sitio.position, "el más cercano")
            if pasos == 1 and map_info.azn_bank >= COSTO_AGUJA:
                nano_ai.build("NanoNeedle", sitio.position)
            elif pasos > 1:
                nano_ai.move_to(sitio.position)
