"""Chapter 2 · Names for things · Example 3 of 3 (bug hunt)

Playground: 01_hello_bot
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch02/bug_hunt.py
Windows: run --book nano-bot-book/code/ch02/bug_hunt.py

What happens: a crash on the very first turn. Python is very picky about
spelling. Can you spot the name it doesn't know?
"""
from nanobot.api.nano_strategy import NanoStrategy


GOAL = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(GAOL)
        self.mark(GOAL, "goal")
