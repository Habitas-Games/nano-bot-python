"""Chapter 12 · Watch out! · Challenge answer

Playground: 08_immune_patrol
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch12_challenge.py
Windows: run --book nano-bot-book/code/answers/ch12_challenge.py

What happens: fight_back.py, plus a count. The collector counts the
turns it spends shooting. Whenever no immune cell is in reach, the
NanoAI says "all clear" and how many shots it took so far.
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
LOOKOUT = (8, 5)                         # near the crossing, but out of reach
SHOOT_RANGE = 12                         # a collector hits things up to 12 steps away


def nearest_hazard(here, hazards):
    """The closest immune cell you can see, or None if you can't see any."""
    best = None
    for hazard in hazards:
        if best is None or distance(here, hazard["position"]) < distance(here, best["position"]):
            best = hazard
    return best


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.job = "collecting"          # the collector's job: its STATE
        self.shots = 0                   # turns spent shooting

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        collector = find(my_bots, "NanoCollector")
        point = map_info.habitas_points[0].position
        node = map_info.azn_nodes[0].position

        # Step 1: plant the needle.
        if needle is None:
            if distance(nano_ai.position, point) == 1:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
            return                       # nothing else to do this turn

        # Step 2: build a collector next to the NanoAI.
        if collector is None:
            spot = free_cell_next_to(nano_ai, map_info)
            if spot is not None and map_info.azn_bank >= COLLECTOR_COST:
                nano_ai.build("NanoCollector", spot)
            return

        nano_ai.move_to(LOOKOUT)         # its work is done: keep watch

        # Step 3: danger first. Shoot any immune cell that's close enough.
        for hazard in map_info.hazards:
            self.mark(hazard["position"], "danger", "red")
        closest = nearest_hazard(collector.position, map_info.hazards)
        if closest is not None and distance(collector.position, closest["position"]) <= SHOOT_RANGE:
            collector.defend(closest["position"])
            self.shots = self.shots + 1
            collector.say(f"cell hp {closest['hp']}")
            return

        if self.shots > 0:
            nano_ai.say(f"all clear after {self.shots} shots")

        # Step 4: switch jobs only when full or empty.
        if self.job == "collecting" and collector.azn == 20:
            self.job = "delivering"
        elif self.job == "delivering" and collector.azn == 0:
            self.job = "collecting"

        # Step 5: do the job.
        if self.job == "collecting":
            if collector.position == node:
                collector.collect_from(node)     # standing ON the node
            else:
                collector.move_to(node)
        else:
            if collector.position == point:
                collector.transfer_to(point)     # standing ON the needle
            else:
                collector.move_to(point)

        collector.say(self.job)
