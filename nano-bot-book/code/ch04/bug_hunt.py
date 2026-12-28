"""Chapter 4 · Making decisions · Example 4 of 4 (bug hunt)

Playground: 01_hello_bot
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch04/bug_hunt.py
Windows: run --book nano-bot-book/code/ch04/bug_hunt.py

What happens: the file won't even load. Python stops before turn 1.
One symbol is missing. Hint: there are two kinds of "equals".
"""
from nanobot.api.nano_strategy import NanoStrategy


GOAL = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if nano_ai.position = GOAL:
            nano_ai.say("made it!")
        else:
            nano_ai.move_to(GOAL)
