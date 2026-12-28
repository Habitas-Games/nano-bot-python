"""Chapter 16 · Bugs are clues · Example 3 of 3 (bug hunt)

Playground: 05_carry_the_dose
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch16/bug_hunt.py
Windows: run --book nano-bot-book/code/ch16/bug_hunt.py

What happens: the needle goes up, and then... nothing. No collector ever
appears. No crash. The "What your code did" panel says why.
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


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.job = "collecting"          # the collector's job: its STATE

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
            x, y = nano_ai.position
            spot = (x, y + 2)                    # the cell just below the NanoAI
            nano_ai.build("NanoCollector", spot)
            return

        nano_ai.stop()                   # its work is done: stand still

        # Step 3: switch jobs only when full or empty.
        if self.job == "collecting" and collector.azn == 20:
            self.job = "delivering"
        elif self.job == "delivering" and collector.azn == 0:
            self.job = "collecting"

        # Step 4: do the job.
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
