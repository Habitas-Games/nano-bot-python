"""Chapter 11 · Choosing from what's left · Example 1 of 4

Playground: 07_spread_out
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch11/spread_out.py
Windows: run --book nano-bot-book/code/ch11/spread_out.py

What happens: every turn the NanoAI makes a list of the points nobody
owns yet, and heads for the nearest one. As points are taken, the
list gets shorter. When it's empty, the job is done.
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

        # Only the points nobody owns yet. owner_id is -1 when it's free.
        free = [site for site in map_info.habitas_points if site.owner_id == -1]

        if len(free) == 0:                       # nothing left to take
            nano_ai.stop()
            nano_ai.say("all mine!")
            return
        if map_info.azn_bank < NEEDLE_COST:      # can't pay for another one
            nano_ai.stop()
            nano_ai.say("out of AZN")
            return

        target = nearest(nano_ai.position, free)
        self.mark(target.position, "next")
        plant_needle(nano_ai, target.position)
        nano_ai.say(f"{len(free)} left")
