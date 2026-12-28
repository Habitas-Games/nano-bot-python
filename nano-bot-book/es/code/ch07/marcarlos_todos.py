"""Capítulo 7 · Ciclos · Ejemplo 1 de 3

Playground: 04_the_nearest_one
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch07/marcarlos_todos.py
Windows: run --book nano-bot-book/es/code/ch07/marcarlos_todos.py

Qué pasa: el bot no se mueve. Un ciclo marca cada Habitas Point con un
anillo y le pone qué tan lejos está. (Sin estrellas: este solo mira.)
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        for sitio in map_info.habitas_points:         # una vez por CADA punto
            px, py = sitio.position
            pasos = abs(x - px) + abs(y - py)
            self.mark(sitio.position, f"{pasos} pasos")

        nano_ai.say(f"veo {len(map_info.habitas_points)} puntos")
