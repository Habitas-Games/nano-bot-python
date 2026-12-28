"""Respuesta · Reto del capítulo 7

Playground: 04_the_nearest_one
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch07_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch07_reto.py

Planta en el punto más cercano y dibuja una línea a cada uno de los demás.
"""
from nanobot.api.nano_strategy import NanoStrategy

COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        mejor = None
        pasos_del_mejor = 0
        for sitio in map_info.habitas_points:           # ciclo 1: busca el más cercano
            pasos = abs(x - sitio.position[0]) + abs(y - sitio.position[1])
            if mejor is None or pasos < pasos_del_mejor:
                mejor = sitio
                pasos_del_mejor = pasos

        for sitio in map_info.habitas_points:           # ciclo 2: líneas a los demás
            if sitio is not mejor:
                self.line(nano_ai.position, sitio.position)

        self.mark(mejor.position, f"el más cercano: {pasos_del_mejor}")   # el extra
        if pasos_del_mejor == 1 and map_info.azn_bank >= COSTO_AGUJA:
            nano_ai.build("NanoNeedle", mejor.position)
        elif pasos_del_mejor > 1:
            nano_ai.move_to(mejor.position)
