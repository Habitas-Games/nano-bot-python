"""Respuesta · Reto del capítulo 2

Playground: 01_hello_bot
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/answers/ch02_reto.py
Windows: run --book nano-bot-book/es/code/answers/ch02_reto.py

Tres valores con nombre, y un f-string que dice dónde está el bot
y cuántos pasos le faltan en total.
"""
from nanobot.api.nano_strategy import NanoStrategy

META = (16, 3)
ETIQUETA = "medicina"
SALUDO = "hola"


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        pasos_que_faltan = (META[0] - x) + (META[1] - y)   # el extra: a lo ancho + hacia abajo

        nano_ai.move_to(META)
        self.mark(META, ETIQUETA)
        nano_ai.say(f"{SALUDO} desde x={x}, faltan {pasos_que_faltan}")
