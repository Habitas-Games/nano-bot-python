"""Chapter 1 · Your first order · Example 2 of 3

Playground: 01_hello_bot
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/ch01/talking_bot.py
Windows: run --book nano-bot-book/code/ch01/talking_bot.py

What happens: the bot walks to the goal, talks, and rings the goal cell.
That earns all three stars.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to((16, 3))        # an order: walk
        nano_ai.say("on my way!")       # an order: show a speech bubble
        self.mark((16, 3), "goal")      # a note for YOU: ring the cell
