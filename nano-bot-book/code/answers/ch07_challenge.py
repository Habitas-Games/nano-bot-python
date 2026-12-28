"""Answer · Chapter 7 challenge

Playground: 04_the_nearest_one
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch07_challenge.py
Windows: run --book nano-bot-book/code/answers/ch07_challenge.py

Plant on the nearest point, and draw a line to every other point.
"""
from nanobot.api.nano_strategy import NanoStrategy

NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        best = None
        best_steps = 0
        for site in map_info.habitas_points:            # loop 1: find the nearest
            steps = abs(x - site.position[0]) + abs(y - site.position[1])
            if best is None or steps < best_steps:
                best = site
                best_steps = steps

        for site in map_info.habitas_points:            # loop 2: lines to the others
            if site is not best:
                self.line(nano_ai.position, site.position)

        self.mark(best.position, f"nearest: {best_steps}")   # the extra
        if best_steps == 1 and map_info.azn_bank >= NEEDLE_COST:
            nano_ai.build("NanoNeedle", best.position)
        elif best_steps > 1:
            nano_ai.move_to(best.position)
