"""Chapter 13 · Into the fog · Challenge answer

Playground: 09_fog_of_war
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch13_challenge.py
Windows: run --book nano-bot-book/code/answers/ch13_challenge.py

What happens: search.py, plus a map of the plan. Every stop on the
route is marked with its number, so you can see the whole zig-zag
before the NanoAI walks it.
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


def zig_zag(left, right, top, bottom, gap):
    """A mowing route: across, down, back, down, across...
    Rows are `gap` cells apart."""
    route = []
    going_right = True
    for y in range(top, bottom + 1, gap):
        if going_right:
            route.append((left, y))
            route.append((right, y))
        else:
            route.append((right, y))
            route.append((left, y))
        going_right = not going_right            # turn around for the next row
    return route


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.route = zig_zag(3, 56, 3, 21, 9)    # rows 3, 12 and 21
        self.stop_index = 0
        self.found = None                        # where we saw the rival

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")

        # Look: is the rival NanoAI in view right now?
        for enemy in map_info.visible_enemies:
            if enemy["type"] == "NanoAI":
                self.found = enemy["position"]   # remember it

        # Remembered, so this works even when it's out of sight again.
        if self.found is not None:
            self.mark(self.found, "found")
            nano_ai.stop()
            nano_ai.say(f"found it at {self.found}!")
            return

        # Not found yet: keep mowing. Number every stop on the route.
        number = 1
        for place in self.route:
            self.mark(place, f"stop {number}")
            number = number + 1
        stop = self.route[self.stop_index]
        if nano_ai.position == stop and self.stop_index < len(self.route) - 1:
            self.stop_index = self.stop_index + 1
        nano_ai.move_to(self.route[self.stop_index])
        nano_ai.say(f"stop {self.stop_index + 1} of {len(self.route)}")
