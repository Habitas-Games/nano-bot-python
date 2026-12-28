"""Chapter 4 · Making decisions · Example 1 of 4

Playground: 01_hello_bot
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch04/arrived.py
Windows: run --book nano-bot-book/code/ch04/arrived.py

What happens: the bot says "walking..." until it stands on the goal,
then it says "made it!". One if, one else.
"""
from nanobot.api.nano_strategy import NanoStrategy


GOAL = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        self.mark(GOAL, "goal")

        if nano_ai.position == GOAL:       # == asks "are these the same?"
            nano_ai.say("made it!")
        else:
            nano_ai.say("walking...")
            nano_ai.move_to(GOAL)
