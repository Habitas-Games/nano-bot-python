"""Chapter 2 · Names for things · Example 1 of 3

Playground: 01_hello_bot
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch02/names.py
Windows: run --book nano-bot-book/code/ch02/names.py

What happens: the same walk as Chapter 1, but the goal and the message
have names. Change them in ONE place and everything follows.
"""
from nanobot.api.nano_strategy import NanoStrategy


GOAL = (16, 3)              # a name for a place
MESSAGE = "on my way!"      # a name for some text


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(GOAL)
        nano_ai.say(MESSAGE)
        self.mark(GOAL, "goal")
