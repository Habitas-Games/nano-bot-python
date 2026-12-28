"""Answer · Chapter 6 challenge

Playground: 03_plant_a_needle
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch06_challenge.py
Windows: run --book nano-bot-book/code/answers/ch06_challenge.py

Build only when next to the point AND able to afford it AND the point is
free, and say which turn the bot got there.
"""
from nanobot.api.nano_strategy import NanoStrategy

NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.arrived_on = 0              # the extra: 0 means "not next to it yet"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        site = map_info.habitas_points[0]
        point = site.position

        x, y = nano_ai.position
        distance = abs(x - point[0]) + abs(y - point[1])

        next_to_it = distance == 1
        can_afford = map_info.azn_bank >= NEEDLE_COST
        still_free = site.owner_id == -1

        if next_to_it and self.arrived_on == 0:
            self.arrived_on = map_info.turn

        if next_to_it and can_afford and still_free:
            nano_ai.build("NanoNeedle", point)
        elif distance > 1:
            nano_ai.move_to(point)

        if self.arrived_on > 0:
            nano_ai.say(f"got here on turn {self.arrived_on}")
