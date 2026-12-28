"""Chapter 8 · Make your own commands · Example 3 of 3 (bug hunt)

Playground: 04_the_nearest_one
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch08/bug_hunt.py
Windows: run --book nano-bot-book/code/ch08/bug_hunt.py

What happens: a crash on turn 1, deep inside nearest(). But the real
mistake is in a different function. One word is missing.
"""
from nanobot.api.nano_strategy import NanoStrategy


def distance(a, b):
    """Steps between two cells, going across and down (no diagonals)."""
    abs(a[0] - b[0]) + abs(a[1] - b[1])


def nearest(here, sites):
    """The site closest to here."""
    best = None
    for site in sites:
        if best is None or distance(here, site.position) < distance(here, best.position):
            best = site
    return best


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = nearest(nano_ai.position, map_info.habitas_points).position

        if distance(nano_ai.position, target) == 1:
            nano_ai.build("NanoNeedle", target)
        else:
            nano_ai.move_to(target)
