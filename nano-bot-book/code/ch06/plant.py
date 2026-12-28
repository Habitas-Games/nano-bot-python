"""Chapter 6 · Building things · Example 1 of 3

Playground: 03_plant_a_needle
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch06/plant.py
Windows: run --book nano-bot-book/code/ch06/plant.py

What happens: the NanoAI walks up to the Habitas Point and, from one
step away, builds a NanoNeedle on it. It checks the bank first.
"""
from nanobot.api.nano_strategy import NanoStrategy

NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        point = map_info.habitas_points[0].position    # the game's list of points

        x, y = nano_ai.position
        px, py = point
        distance = abs(x - px) + abs(y - py)          # steps across + steps down

        nano_ai.say(f"{distance} steps, bank {map_info.azn_bank}")

        if distance == 1 and map_info.azn_bank >= NEEDLE_COST:
            nano_ai.build("NanoNeedle", point)        # build ON the point, from next to it
        elif distance > 1:
            nano_ai.move_to(point)
