"""Chapter 8 · Make your own commands · Example 1 of 3

Playground: 04_the_nearest_one
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch08/with_functions.py
Windows: run --book nano-bot-book/code/ch08/with_functions.py

What happens: the same plan as Chapter 7, but the sums live in two
functions with good names, so the main code reads almost like English.
"""
from nanobot.api.nano_strategy import NanoStrategy


def distance(a, b):
    """Steps between two cells, going across and down (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def nearest(here, sites):
    """The site closest to here."""
    best = None
    for site in sites:
        if best is None or distance(here, site.position) < distance(here, best.position):
            best = site
    return best

NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = nearest(nano_ai.position, map_info.habitas_points).position

        self.mark(target, "nearest")
        steps = distance(nano_ai.position, target)
        if steps == 1 and map_info.azn_bank >= NEEDLE_COST:
            nano_ai.build("NanoNeedle", target)
        elif steps > 1:
            nano_ai.move_to(target)
