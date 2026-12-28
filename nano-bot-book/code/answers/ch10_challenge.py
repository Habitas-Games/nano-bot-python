"""Chapter 10 · Many bots at once · Challenge answer

Playground: 06_production_line
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch10_challenge.py
Windows: run --book nano-bot-book/code/answers/ch10_challenge.py

What happens: production_line.py, plus a roll call. Each turn the NanoAI
counts how many collectors are collecting and how many are delivering,
and says both numbers.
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


def do_job(collector, job, node, point):
    """Run one collector for one turn. Gives back its job (maybe a new one)."""
    if job == "collecting" and collector.azn == 20:
        job = "delivering"
    elif job == "delivering" and collector.azn == 0:
        job = "collecting"

    if job == "collecting":
        if collector.position == node:
            collector.collect_from(node)
        else:
            collector.move_to(node)
    else:
        if collector.position == point:
            collector.transfer_to(point)
        else:
            collector.move_to(point)
    return job


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.jobs = {}                   # collector id -> its job

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        point = map_info.habitas_points[0].position
        nodes = [node.position for node in map_info.azn_nodes]
        collectors = [bot for bot in my_bots if bot.type == "NanoCollector"]

        # Step 1: plant the needle.
        if needle is None:
            if distance(nano_ai.position, point) == 1:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
            return

        # Step 2: build collectors until there are three.
        if len(collectors) < 3:
            spot = free_cell_next_to(nano_ai, map_info)
            if spot is not None and map_info.azn_bank >= COLLECTOR_COST:
                nano_ai.build("NanoCollector", spot)
        else:
            nano_ai.stop()

        # Step 3: every collector does its own job, on its own node.
        number = 0
        collecting = 0
        delivering = 0
        for collector in collectors:
            node = nodes[number % len(nodes)]
            job = self.jobs.get(collector.id, "collecting")
            job = do_job(collector, job, node, point)
            self.jobs[collector.id] = job
            collector.say(job)
            number = number + 1
            if job == "collecting":
                collecting = collecting + 1
            else:
                delivering = delivering + 1

        nano_ai.say(f"{collecting} collecting, {delivering} delivering")
