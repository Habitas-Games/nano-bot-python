"""Respuesta · Reto del capítulo 6

Playground: 03_plant_a_needle
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch06_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch06_reto.py

Construye solo cuando esté al lado del punto Y le alcance Y el punto
esté libre, y di en qué turno llegó el bot.
"""
from nanobot.api.nano_strategy import NanoStrategy

COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.llego_en = 0                # el extra: 0 significa "todavía no está al lado"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        sitio = map_info.habitas_points[0]
        punto = sitio.position

        x, y = nano_ai.position
        distancia = abs(x - punto[0]) + abs(y - punto[1])

        al_lado = distancia == 1
        alcanza = map_info.azn_bank >= COSTO_AGUJA
        sigue_libre = sitio.owner_id == -1

        if al_lado and self.llego_en == 0:
            self.llego_en = map_info.turn

        if al_lado and alcanza and sigue_libre:
            nano_ai.build("NanoNeedle", punto)
        elif distancia > 1:
            nano_ai.move_to(punto)

        if self.llego_en > 0:
            nano_ai.say(f"llegué en el turno {self.llego_en}")
