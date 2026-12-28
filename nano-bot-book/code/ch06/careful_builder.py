"""Chapter 6 · Building things · Example 2 of 3

Playground: 03_plant_a_needle
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch06/careful_builder.py
Windows: run --book nano-bot-book/code/ch06/careful_builder.py

What happens: the same job, with the questions written out using and,
or and not. Once the needle is planted, the bot says so and rests.
"""
from nanobot.api.nano_strategy import NanoStrategy

NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        site = map_info.habitas_points[0]
        point = site.position

        x, y = nano_ai.position
        distance = abs(x - point[0]) + abs(y - point[1])

        planted = site.owner_id != -1                 # -1 means nobody owns it yet
        next_to_it = distance == 1
        can_afford = map_info.azn_bank >= NEEDLE_COST

        if planted:
            nano_ai.say("needle planted!")
            nano_ai.stop()
        elif next_to_it and can_afford:
            nano_ai.build("NanoNeedle", point)
        elif not next_to_it:
            nano_ai.move_to(point)
        else:
            nano_ai.say("not enough AZN")             # next to it, but too poor
