"""Capítulo 6 · Construir cosas · Ejemplo 3 de 3 (caza de errores)

Playground: 03_plant_a_needle
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch06/caza_de_errores.py
Windows: run --book nano-bot-book/es/code/ch06/caza_de_errores.py

Qué pasa: no falla para nada... y tampoco aparece ninguna aguja. Este es
el tipo de error más tramposo. Lee "What your code did" para saber por qué.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        punto = map_info.habitas_points[0].position

        x, y = nano_ai.position
        distancia = abs(x - punto[0]) + abs(y - punto[1])

        if distancia == 0:
            nano_ai.build("NanoNeedle", punto)
        else:
            nano_ai.move_to(punto)
