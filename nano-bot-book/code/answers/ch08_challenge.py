"""Answer · Chapter 8 challenge

Playground: 04_the_nearest_one
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch08_challenge.py
Windows: run --book nano-bot-book/code/answers/ch08_challenge.py

Three small functions, then plant on the nearest free point.
"""
from nanobot.api.nano_strategy import NanoStrategy

NEEDLE_COST = 40


def distance(a, b):
    """Steps between two cells, going across and down (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def steps_to(bot, point):
    """How many steps the bot is from point."""
    return distance(bot.position, point)


def free_points(sites):
    """Only the sites nobody owns yet."""
    result = []
    for site in sites:
        if site.owner_id == -1:
            result.append(site)
    return result


def nearest(here, sites):
    """The site closest to here, or None if the list is empty."""
    best = None
    for site in sites:
        if best is None or distance(here, site.position) < distance(here, best.position):
            best = site
    return best


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        if map_info.azn_bank < NEEDLE_COST:
            nano_ai.say("needle planted!")
            return

        target = nearest(nano_ai.position, free_points(map_info.habitas_points))
        if target is None:
            return                       # nothing free left

        if steps_to(nano_ai, target.position) == 1:
            nano_ai.build("NanoNeedle", target.position)
        else:
            nano_ai.move_to(target.position)
