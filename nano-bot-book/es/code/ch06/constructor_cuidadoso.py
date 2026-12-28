"""Capítulo 6 · Construir cosas · Ejemplo 2 de 3

Playground: 03_plant_a_needle
Stars: 3
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch06/constructor_cuidadoso.py
Windows: run --book nano-bot-book/es/code/ch06/constructor_cuidadoso.py

Qué pasa: el mismo trabajo, con las preguntas escritas usando and,
or y not. Cuando la aguja ya está plantada, el bot lo dice y descansa.
"""
from nanobot.api.nano_strategy import NanoStrategy

COSTO_AGUJA = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        sitio = map_info.habitas_points[0]
        punto = sitio.position

        x, y = nano_ai.position
        distancia = abs(x - punto[0]) + abs(y - punto[1])

        plantada = sitio.owner_id != -1               # -1 significa que todavía no es de nadie
        al_lado = distancia == 1
        alcanza = map_info.azn_bank >= COSTO_AGUJA

        if plantada:
            nano_ai.say("¡aguja plantada!")
            nano_ai.stop()
        elif al_lado and alcanza:
            nano_ai.build("NanoNeedle", punto)
        elif not al_lado:
            nano_ai.move_to(punto)
        else:
            nano_ai.say("no alcanza el AZN")          # al lado, pero sin dinero
