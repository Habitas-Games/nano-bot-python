"""Answer · Chapter 5 challenge

Playground: 02_waypoints
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch05_challenge.py
Windows: run --book nano-bot-book/code/answers/ch05_challenge.py

Visit the three stops, then go home to (2, 5) and stay there.
"""
from nanobot.api.nano_strategy import NanoStrategy

ROUTE = [(4, 2), (17, 2), (10, 8), (2, 5)]      # the last stop is home


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.stop = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = ROUTE[self.stop]
        last_stop = len(ROUTE) - 1

        if nano_ai.position == target and self.stop < last_stop:
            self.stop += 1
            target = ROUTE[self.stop]

        if nano_ai.position == ROUTE[last_stop]:
            nano_ai.say("home!")
        else:
            nano_ai.say(f"stop {self.stop + 1} of {len(ROUTE)}")
        self.line(nano_ai.position, target)
        nano_ai.move_to(target)
