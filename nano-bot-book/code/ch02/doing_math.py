"""Chapter 2 · Names for things · Example 2 of 3

Playground: 01_hello_bot
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch02/doing_math.py
Windows: run --book nano-bot-book/code/ch02/doing_math.py

What happens: Python works out where the goal is: 14 steps to the
right of where the bot starts. The bot also says where it is right now.
"""
from nanobot.api.nano_strategy import NanoStrategy


START = (2, 3)                       # where the bot appears
STEPS = 14                           # how far right the goal is

GOAL = (START[0] + STEPS, START[1])  # START[0] is x, START[1] is y -> (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position          # unpack the (x, y) pair into two names

        nano_ai.move_to(GOAL)
        nano_ai.say(f"I'm at {x}, {y}")  # an f-string puts values inside text
        self.mark(GOAL, "goal")
