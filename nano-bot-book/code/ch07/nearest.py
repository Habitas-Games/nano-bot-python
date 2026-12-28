"""Chapter 7 · Loops · Example 2 of 3

Playground: 04_the_nearest_one
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch07/nearest.py
Windows: run --book nano-bot-book/code/ch07/nearest.py

What happens: a loop looks at every point and keeps the closest one so
far. Then the bot plants its only needle there.
"""
from nanobot.api.nano_strategy import NanoStrategy

NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        best = None                  # nothing chosen yet
        best_steps = 0
        for site in map_info.habitas_points:
            px, py = site.position
            steps = abs(x - px) + abs(y - py)
            if best is None or steps < best_steps:    # first one, or closer?
                best = site
                best_steps = steps
        # The loop is finished here: best is the nearest point.

        self.mark(best.position, "nearest")
        if best_steps == 1 and map_info.azn_bank >= NEEDLE_COST:
            nano_ai.build("NanoNeedle", best.position)
        elif best_steps > 1:
            nano_ai.move_to(best.position)
