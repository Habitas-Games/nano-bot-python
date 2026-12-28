"""Chapter 9 · What am I doing? · Example 2 of 3

Playground: 05_carry_the_dose
Stars: 1
Run it:  ./run.sh --book nano-bot-book/code/ch09/too_eager.py
Windows: run --book nano-bot-book/code/ch09/too_eager.py

What happens: no memory this time. The collector heads for the needle
the moment it has ANY AZN. Count the trips, and compare with carry.py.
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
        self.trips = 0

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

        if collector.azn > 0:                    # carrying anything at all? deliver!
            if collector.position == point:
                collector.transfer_to(point)
            else:
                if collector.position == node:
                    self.trips += 1              # leaving the node: one more trip
                collector.move_to(point)
        else:
            if collector.position == node:
                collector.collect_from(node)
            else:
                collector.move_to(node)

        collector.say(f"trip {self.trips}")
