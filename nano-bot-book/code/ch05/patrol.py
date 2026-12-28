"""Chapter 5 · Lists · Example 2 of 3

Playground: 02_waypoints
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch05/patrol.py
Windows: run --book nano-bot-book/code/ch05/patrol.py

What happens: the bot goes round and round the route forever, like a
guard on patrol. The remainder sign % brings the index back to 0.
"""
from nanobot.api.nano_strategy import NanoStrategy

ROUTE = [(4, 2), (17, 2), (10, 8)]


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.stop = 0
        self.laps = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = ROUTE[self.stop]

        if nano_ai.position == target:
            self.stop = (self.stop + 1) % len(ROUTE)    # 0, 1, 2, 0, 1, 2, ...
            if self.stop == 0:
                self.laps += 1
            target = ROUTE[self.stop]

        nano_ai.say(f"lap {self.laps + 1}")
        self.line(nano_ai.position, target)
        nano_ai.move_to(target)
