"""Answer · Chapter 2 challenge

Playground: 01_hello_bot
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch02_challenge.py
Windows: run --book nano-bot-book/code/answers/ch02_challenge.py

Three named settings, and an f-string that says where the bot is
and how many steps are left in total.
"""
from nanobot.api.nano_strategy import NanoStrategy

GOAL = (16, 3)
LABEL = "medicine"
GREETING = "hello"


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        steps_left = (GOAL[0] - x) + (GOAL[1] - y)   # the extra: across + down

        nano_ai.move_to(GOAL)
        self.mark(GOAL, LABEL)
        nano_ai.say(f"{GREETING} from x={x}, {steps_left} to go")
