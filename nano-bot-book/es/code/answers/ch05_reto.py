"""Respuesta · Reto del capítulo 5

Playground: 02_waypoints
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch05_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch05_reto.py

Visita las tres paradas, luego regresa a casa en (2, 5) y quédate ahí.
"""
from nanobot.api.nano_strategy import NanoStrategy

RUTA = [(4, 2), (17, 2), (10, 8), (2, 5)]       # la última parada es la casa


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.parada = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        destino = RUTA[self.parada]
        ultima_parada = len(RUTA) - 1

        if nano_ai.position == destino and self.parada < ultima_parada:
            self.parada += 1
            destino = RUTA[self.parada]

        if nano_ai.position == RUTA[ultima_parada]:
            nano_ai.say("¡en casa!")
        else:
            nano_ai.say(f"parada {self.parada + 1} de {len(RUTA)}")
        self.line(nano_ai.position, destino)
        nano_ai.move_to(destino)
