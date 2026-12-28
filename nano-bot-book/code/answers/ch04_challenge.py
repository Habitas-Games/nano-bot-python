"""Answer · Chapter 4 challenge

Playground: 01_hello_bot
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch04_challenge.py
Windows: run --book nano-bot-book/code/answers/ch04_challenge.py

Wait until turn 10, walk, and say which turn the bot arrived on.
"""
from nanobot.api.nano_strategy import NanoStrategy

GOAL = (16, 3)


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.arrived_on = 0              # 0 means "not arrived yet"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        self.mark(GOAL, "goal")

        if nano_ai.position == GOAL:
            if self.arrived_on == 0:     # only the FIRST time we're here
                self.arrived_on = map_info.turn
            nano_ai.say(f"made it on turn {self.arrived_on}")
        elif map_info.turn < 10:
            nano_ai.say("ready?")
        else:
            nano_ai.say("walking")
            nano_ai.move_to(GOAL)
