"""Chapter 5 · Lists · Example 1 of 3

Playground: 02_waypoints
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch05/route.py
Windows: run --book nano-bot-book/code/ch05/route.py

What happens: the bot follows a route stored in a list. It remembers
WHICH stop it's on (a number), not the stop itself.
"""
from nanobot.api.nano_strategy import NanoStrategy

ROUTE = [(4, 2), (17, 2), (10, 8)]      # a list: three positions, in order


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.stop = 0                    # an index: 0 is the first stop

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = ROUTE[self.stop]

        last_stop = len(ROUTE) - 1      # len() counts the items: 3, so the last index is 2
        if nano_ai.position == target and self.stop < last_stop:
            self.stop += 1
            target = ROUTE[self.stop]   # pick the new target straight away

        nano_ai.say(f"stop {self.stop + 1} of {len(ROUTE)}")
        self.line(nano_ai.position, target)
        nano_ai.move_to(target)
