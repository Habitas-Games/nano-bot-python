"""Capítulo 13 · En la niebla · Ejemplo 1 de 4

Playground: 09_fog_of_war
Stars: 0
Ejecútalo:  ./run.sh --book nano-bot-book/es/code/ch13/una_fila.py
Windows: run --book nano-bot-book/es/code/ch13/una_fila.py

Qué pasa: el NanoAI recorre una línea por arriba del mapa y dice lo
que puede ver. El rival se esconde lejos, así que no hay estrellas:
este te muestra lo poco que puede ver un bot.
"""
from nanobot.api.nano_strategy import NanoStrategy



def buscar(my_bots, tipo):
    """El primer bot vivo de este tipo, o None si no hay ninguno."""
    for bot in my_bots:
        if bot.type == tipo and bot.is_alive:
            return bot
    return None


def distancia(a, b):
    """Pasos entre dos casillas, a lo ancho y hacia abajo (sin diagonales)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = buscar(my_bots, "NanoAI")
        nano_ai.move_to((56, 3))

        # visible_enemies solo tiene lo que tus bots ven AHORA MISMO.
        nano_ai.say(f"veo {len(map_info.visible_enemies)} enemigos")
        for enemigo in map_info.visible_enemies:
            self.mark(enemigo["position"], enemigo["type"])
