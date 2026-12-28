"""Chapter 3 · Again, and again, and again · Example 3 of 3 (bug hunt)

Playground: 01_hello_bot
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch03/bug_hunt.py
Windows: run --book nano-bot-book/code/ch03/bug_hunt.py

What happens: a crash on turn 1. The counter forgets itself.
One small word is missing, twice on the same line.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.times_asked = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        times_asked = times_asked + 1
        nano_ai.say(f"asked {self.times_asked} times")
        nano_ai.move_to((16, 3))
