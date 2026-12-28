"""Chapter 7 · Loops · Example 3 of 3 (bug hunt)

Playground: 04_the_nearest_one
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch07/bug_hunt.py
Windows: run --book nano-bot-book/code/ch07/bug_hunt.py

What happens: no crash, but the bot heads for the wrong point. Only the
indentation of a few lines is wrong, and they use the wrong name. Which
lines should come after the loop, and which point should they use?
"""
from nanobot.api.nano_strategy import NanoStrategy

NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        best = None
        best_steps = 0
        for site in map_info.habitas_points:
            px, py = site.position
            steps = abs(x - px) + abs(y - py)
            if best is None or steps < best_steps:
                best = site
                best_steps = steps

            self.mark(site.position, "nearest")
            if steps == 1 and map_info.azn_bank >= NEEDLE_COST:
                nano_ai.build("NanoNeedle", site.position)
            elif steps > 1:
                nano_ai.move_to(site.position)
