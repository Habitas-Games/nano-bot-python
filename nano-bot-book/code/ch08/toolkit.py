"""Chapter 8 · Make your own commands · Example 2 of 3

Playground: 04_the_nearest_one
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch08/toolkit.py
Windows: run --book nano-bot-book/code/ch08/toolkit.py

What happens: a function that gives orders. plant_needle() walks a bot
to a point and builds there, so planting anywhere is one line.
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


def plant_needle(builder, point):
    """Walk the builder next to point and build a needle on it.
    Gives back True on the turn it builds, False while it's still walking."""
    if distance(builder.position, point) == 1:
        builder.build("NanoNeedle", point)
        return True
    builder.move_to(point)
    return False

NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = nearest(nano_ai.position, map_info.habitas_points).position

        if map_info.azn_bank < NEEDLE_COST:
            nano_ai.say("all spent: needle planted!")
        elif plant_needle(nano_ai, target):
            nano_ai.say("building!")
