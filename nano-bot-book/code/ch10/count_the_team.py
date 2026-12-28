"""Chapter 10 · Many bots at once · Example 1 of 4

Playground: 06_production_line
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch10/count_the_team.py
Windows: run --book nano-bot-book/code/ch10/count_the_team.py

What happens: the NanoAI plants a needle and builds three collectors,
then counts its team out loud. The collectors don't work yet, so there
are no stars: this one is for looking.
"""
from nanobot.api.nano_strategy import NanoStrategy



def find(my_bots, bot_type):
    """The first living bot of this type, or None if there isn't one."""
    for bot in my_bots:
        if bot.type == bot_type and bot.is_alive:
            return bot
    return None


def distance(a, b):
    """Steps between two cells, going across and down (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def free_cell_next_to(bot, map_info):
    """A cell next to the bot where something can be built, or None.
    Skips bone, and skips Habitas Points (those are for needles)."""
    x, y = bot.position
    points = [site.position for site in map_info.habitas_points]
    for cell in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
        info = map_info.get_cell(cell[0], cell[1])
        if info is not None and not info.is_bone and cell not in points:
            return cell
    return None


COLLECTOR_COST = 20


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        point = map_info.habitas_points[0].position

        # A new list, made from my_bots: only the collectors.
        collectors = [bot for bot in my_bots if bot.type == "NanoCollector"]

        if needle is None:
            if distance(nano_ai.position, point) == 1:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
        elif len(collectors) < 3:
            spot = free_cell_next_to(nano_ai, map_info)
            if spot is not None and map_info.azn_bank >= COLLECTOR_COST:
                nano_ai.build("NanoCollector", spot)

        nano_ai.say(f"team: {len(my_bots)}, collectors: {len(collectors)}")

        # Every collector says its own id: a number no other bot has.
        for collector in collectors:
            collector.say(f"I am bot {collector.id}")
