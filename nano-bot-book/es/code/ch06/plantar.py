"""Capítulo 6 · Construir cosas · Ejemplo 1 de 3

Playground: 03_plant_a_needle
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch06/plantar.py
Windows: run --book nano-bot-book/es/code/ch06/plantar.py

Qué pasa: el NanoAI camina hasta el Habitas Point y, a un paso de
distancia, construye una NanoNeedle encima. Primero revisa el banco.
"""
from nanobot.api.nano_strategy import NanoStrategy

COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        punto = map_info.habitas_points[0].position    # la lista de puntos del juego

        x, y = nano_ai.position
        px, py = punto
        distancia = abs(x - px) + abs(y - py)         # pasos a lo ancho + pasos hacia abajo

        nano_ai.say(f"{distancia} pasos, banco {map_info.azn_bank}")

        if distancia == 1 and map_info.azn_bank >= COSTO_AGUJA:
            nano_ai.build("NanoNeedle", punto)        # construye SOBRE el punto, desde al lado
        elif distancia > 1:
            nano_ai.move_to(punto)
