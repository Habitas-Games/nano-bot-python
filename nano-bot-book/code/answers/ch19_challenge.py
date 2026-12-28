"""Chapter 19 · Where next? · Challenge answer

Playground: 06_production_line
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch19_challenge.py
Windows: run --book nano-bot-book/code/answers/ch19_challenge.py

What happens: my_own_class.py with one new memory in the Hauler: how
many turns it has spent on its node, collecting.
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


class Hauler:
    """The brain of one collector: what it's doing and where it works."""

    def __init__(self, node):
        self.job = "collecting"
        self.node = node
        self.trips = 0
        self.waited = 0

    def act(self, collector, point):
        """Give this collector its order for this turn."""
        if self.job == "collecting" and collector.azn == 20:
            self.job = "delivering"
        elif self.job == "delivering" and collector.azn == 0:
            self.job = "collecting"
            self.trips = self.trips + 1

        if self.job == "collecting":
            if collector.position == self.node:
                collector.collect_from(self.node)
                self.waited = self.waited + 1
            else:
                collector.move_to(self.node)
        else:
            if collector.position == point:
                collector.transfer_to(point)
            else:
                collector.move_to(point)
        collector.say(f"{self.job}, {self.trips} trips, {self.waited} waits")


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.haulers = {}                # collector id -> its Hauler

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        point = map_info.habitas_points[0].position
        nodes = [node.position for node in map_info.azn_nodes]
        collectors = [bot for bot in my_bots if bot.type == "NanoCollector"]

        if needle is None:
            if distance(nano_ai.position, point) == 1:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
            return

        if len(collectors) < 3:
            spot = free_cell_next_to(nano_ai, map_info)
            if spot is not None and map_info.azn_bank >= COLLECTOR_COST:
                nano_ai.build("NanoCollector", spot)
        else:
            nano_ai.stop()

        for collector in collectors:
            if collector.id not in self.haulers:               # a new collector:
                node = nodes[len(self.haulers) % len(nodes)]    # give it the next node
                self.haulers[collector.id] = Hauler(node)       # and a brain of its own
            self.haulers[collector.id].act(collector, point)
