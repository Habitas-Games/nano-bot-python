"""Capítulo 5 · Listas · Ejemplo 1 de 3

Playground: 02_waypoints
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch05/ruta.py
Windows: run --book nano-bot-book/es/code/ch05/ruta.py

Qué pasa: el bot sigue una ruta guardada en una lista. Recuerda EN QUÉ
parada va (un número), no la parada misma.
"""
from nanobot.api.nano_strategy import NanoStrategy

RUTA = [(4, 2), (17, 2), (10, 8)]       # una lista: tres posiciones, en orden


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.parada = 0                  # un índice: 0 es la primera parada

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        destino = RUTA[self.parada]

        ultima_parada = len(RUTA) - 1   # len() cuenta los elementos: 3, así que el último índice es 2
        if nano_ai.position == destino and self.parada < ultima_parada:
            self.parada += 1
            destino = RUTA[self.parada] # elige el nuevo destino de una vez

        nano_ai.say(f"parada {self.parada + 1} de {len(RUTA)}")
        self.line(nano_ai.position, destino)
        nano_ai.move_to(destino)
