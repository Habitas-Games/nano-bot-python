"""Chapter 9 · What am I doing? · Example 3 of 3 (bug hunt)

Playground: 05_carry_the_dose
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch09/bug_hunt.py
Windows: run --book nano-bot-book/code/ch09/bug_hunt.py

What happens: the collector fills up... and then just stands on the
node forever. No crash. Make it say its job, and watch closely.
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


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.job = "collecting"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        collector = find(my_bots, "NanoCollector")
        point = map_info.habitas_points[0].position
        node = map_info.azn_nodes[0].position

        if needle is None:
            if distance(nano_ai.position, point) == 1:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
            return
        if collector is None:
            x, y = nano_ai.position
            nano_ai.build("NanoCollector", (x, y + 1))
            return

        if self.job == "collecting" and collector.azn == 20:
            self.job = "delivering"
        elif self.job == "delivering" and collector.azn == 0:
            self.job = "collecting"

        if self.job == "collecting":
            if collector.position == node:
                collector.collect_from(node)
            else:
                collector.move_to(node)
        elif self.job == "deliverng":
            if collector.position == point:
                collector.transfer_to(point)
            else:
                collector.move_to(point)
