"""Chapter 1 · Your first order · Example 3 of 3 (bug hunt)

Playground: 01_hello_bot
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch01/bug_hunt.py
Windows: run --book nano-bot-book/code/ch01/bug_hunt.py

What happens: nothing good! This file has ONE small mistake.
Run it, read the crash report, and fix it. (Answer in the chapter.)
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(16, 3)
