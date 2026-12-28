"""Chapter 4 · Making decisions · Example 3 of 4

Playground: 02_waypoints
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch04/three_stops.py
Windows: run --book nano-bot-book/code/ch04/three_stops.py

What happens: a bigger room with three stops. The bot remembers which
stop it is heading for, and moves on each time it arrives. elif means
"else, if".
"""
from nanobot.api.nano_strategy import NanoStrategy


FIRST = (4, 2)
SECOND = (17, 2)
THIRD = (10, 8)


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.target = FIRST              # where we're heading right now

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if nano_ai.position == FIRST:     # arrived at the first stop?
            self.target = SECOND
        elif nano_ai.position == SECOND:  # or at the second?
            self.target = THIRD

        self.line(nano_ai.position, self.target)    # draw where it's going
        nano_ai.move_to(self.target)
