"""Chapter 3 · Again, and again, and again · Example 2 of 3

Playground: 01_hello_bot
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch03/step_counter.py
Windows: run --book nano-bot-book/code/ch03/step_counter.py

What happens: the bot counts how many times it has been asked what to do.
The count lives on self, so it is still there next turn.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()          # let NanoStrategy set itself up first
        self.times_asked = 0        # runs ONCE, before the first turn

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        self.times_asked = self.times_asked + 1     # remember one more
        nano_ai.say(f"asked {self.times_asked} times")
        nano_ai.move_to((16, 3))
        self.mark((16, 3), "goal")
