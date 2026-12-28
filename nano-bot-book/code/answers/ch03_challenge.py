"""Answer · Chapter 3 challenge

Playground: 01_hello_bot
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch03_challenge.py
Windows: run --book nano-bot-book/code/answers/ch03_challenge.py

Count the turns yourself, say how many are left, and draw a line from
where the bot was last turn to where it is now.
"""
from nanobot.api.nano_strategy import NanoStrategy

GOAL = (16, 3)
MISSION_TURNS = 120


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.turns = 0
        self.last_position = (2, 3)      # where the bot starts

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        self.turns += 1
        nano_ai.say(f"left: {MISSION_TURNS - self.turns}")
        nano_ai.move_to(GOAL)
        self.mark(GOAL, "goal")

        # The extra: draw last turn's step, then remember where we are now.
        self.line(self.last_position, nano_ai.position)
        self.last_position = nano_ai.position
