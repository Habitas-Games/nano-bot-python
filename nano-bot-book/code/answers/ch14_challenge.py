"""Chapter 14 · The other team · Challenge answer

Playground: 10_hold_the_line
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch14_challenge.py
Windows: run --book nano-bot-book/code/answers/ch14_challenge.py

What happens: hold_the_line.py, plus a count. The code keeps a list of
every raider id it has seen, and the NanoAI says how many came.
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


NEEDLE_COST = 40
COLLECTOR_COST = 20
LOOKOUT = (13, 3)                        # in front of the needle, towards the rival


def closest_enemy(here, enemies):           # not used yet: it's for a Try it
    """The enemy nearest to here, or None if there are none."""
    best = None
    for enemy in enemies:
        if best is None or distance(here, enemy["position"]) < distance(here, best["position"]):
            best = enemy
    return best


def weakest_enemy(enemies):
    """The enemy with the least hp left, or None if there are none."""
    best = None
    for enemy in enemies:
        if best is None or enemy["hp"] < best["hp"]:
            best = enemy
    return best


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.seen = []                   # ids of every raider we've seen

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        point = map_info.habitas_points[0].position
        collectors = [bot for bot in my_bots if bot.type == "NanoCollector"]
        raiders = [e for e in map_info.visible_enemies if e["type"] == "NanoCollector"]

        for raider in raiders:
            if raider["id"] not in self.seen:
                self.seen.append(raider["id"])

        # Priority 1: shoot. Every collector, every turn there's a raider in view.
        for collector in collectors:
            target = weakest_enemy(raiders)
            if target is not None:
                collector.defend(target["position"])

        if nano_ai is None:
            return

        # Priority 2: the needle.
        if needle is None:
            if distance(nano_ai.position, point) == 1 and map_info.azn_bank >= NEEDLE_COST:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
            return

        # Priority 3: more collectors, up to five.
        if len(collectors) < 5 and map_info.azn_bank >= COLLECTOR_COST:
            spot = free_cell_next_to(nano_ai, map_info)
            if spot is not None:
                nano_ai.build("NanoCollector", spot)
                return

        # Priority 4: keep watch.
        nano_ai.move_to(LOOKOUT)
        nano_ai.say(f"seen {len(self.seen)} raiders")
