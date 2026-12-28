"""Capítulo 4 · Tomar decisiones · Ejemplo 3 de 4

Playground: 02_waypoints
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch04/tres_paradas.py
Windows: run --book nano-bot-book/es/code/ch04/tres_paradas.py

Qué pasa: un cuarto más grande con tres paradas. El bot recuerda a qué
parada va, y pasa a la siguiente cada vez que llega. elif significa
"si no, si".
"""
from nanobot.api.nano_strategy import NanoStrategy


PRIMERA = (4, 2)
SEGUNDA = (17, 2)
TERCERA = (10, 8)


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.destino = PRIMERA           # a dónde vamos en este momento

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if nano_ai.position == PRIMERA:   # ¿llegamos a la primera parada?
            self.destino = SEGUNDA
        elif nano_ai.position == SEGUNDA: # ¿o a la segunda?
            self.destino = TERCERA

        self.line(nano_ai.position, self.destino)   # dibuja a dónde va
        nano_ai.move_to(self.destino)
