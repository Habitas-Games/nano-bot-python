"""Respuesta · Reto del capítulo 3

Playground: 01_hello_bot
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch03_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch03_reto.py

Cuenta los turnos tú mismo, di cuántos faltan y dibuja una línea desde
donde estaba el bot el turno pasado hasta donde está ahora.
"""
from nanobot.api.nano_strategy import NanoStrategy

META = (16, 3)
TURNOS_DE_LA_MISION = 120


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.turnos = 0
        self.posicion_anterior = (2, 3)  # donde empieza el bot

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        self.turnos += 1
        nano_ai.say(f"faltan: {TURNOS_DE_LA_MISION - self.turnos}")
        nano_ai.move_to(META)
        self.mark(META, "meta")

        # El extra: dibuja el paso del turno pasado y recuerda dónde estamos ahora.
        self.line(self.posicion_anterior, nano_ai.position)
        self.posicion_anterior = nano_ai.position
