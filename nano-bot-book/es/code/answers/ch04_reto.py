"""Respuesta · Reto del capítulo 4

Playground: 01_hello_bot
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch04_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch04_reto.py

Espera hasta el turno 10, camina y di en qué turno llegó el bot.
"""
from nanobot.api.nano_strategy import NanoStrategy

META = (16, 3)


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.llego_en = 0                # 0 significa "todavía no llega"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        self.mark(META, "meta")

        if nano_ai.position == META:
            if self.llego_en == 0:       # solo la PRIMERA vez que estamos aquí
                self.llego_en = map_info.turn
            nano_ai.say(f"llegué en el turno {self.llego_en}")
        elif map_info.turn < 10:
            nano_ai.say("¿listos?")
        else:
            nano_ai.say("caminando")
            nano_ai.move_to(META)
