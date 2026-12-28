"""Capítulo 7 · Ciclos · Ejemplo 2 de 3

Playground: 04_the_nearest_one
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch07/el_mas_cercano.py
Windows: run --book nano-bot-book/es/code/ch07/el_mas_cercano.py

Qué pasa: un ciclo mira cada punto y se queda con el más cercano hasta
ahora. Después el bot planta ahí su única aguja.
"""
from nanobot.api.nano_strategy import NanoStrategy

COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        mejor = None                 # todavía no hay ninguno elegido
        pasos_del_mejor = 0
        for sitio in map_info.habitas_points:
            px, py = sitio.position
            pasos = abs(x - px) + abs(y - py)
            if mejor is None or pasos < pasos_del_mejor:  # ¿el primero, o más cerca?
                mejor = sitio
                pasos_del_mejor = pasos
        # Aquí ya terminó el ciclo: mejor es el punto más cercano.

        self.mark(mejor.position, "el más cercano")
        if pasos_del_mejor == 1 and map_info.azn_bank >= COSTO_AGUJA:
            nano_ai.build("NanoNeedle", mejor.position)
        elif pasos_del_mejor > 1:
            nano_ai.move_to(mejor.position)
