"""Chapter 6 · Building things · Example 3 of 3 (bug hunt)

Playground: 03_plant_a_needle
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch06/bug_hunt.py
Windows: run --book nano-bot-book/code/ch06/bug_hunt.py

What happens: no crash at all... and no needle either. This is the
sneakiest kind of bug. Read "What your code did" to find out why.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        point = map_info.habitas_points[0].position

        x, y = nano_ai.position
        distance = abs(x - point[0]) + abs(y - point[1])

        if distance == 0:
            nano_ai.build("NanoNeedle", point)
        else:
            nano_ai.move_to(point)
