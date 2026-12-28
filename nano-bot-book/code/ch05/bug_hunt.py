"""Chapter 5 · Lists · Example 3 of 3 (bug hunt)

Playground: 02_waypoints
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch05/bug_hunt.py
Windows: run --book nano-bot-book/code/ch05/bug_hunt.py

What happens: the bot visits every stop and earns its stars... and then
crashes. Watch the end of the match. What's wrong?
"""
from nanobot.api.nano_strategy import NanoStrategy

ROUTE = [(4, 2), (17, 2), (10, 8)]


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.stop = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = ROUTE[self.stop]

        if nano_ai.position == target:
            self.stop += 1
            target = ROUTE[self.stop]

        self.line(nano_ai.position, target)
        nano_ai.move_to(target)
