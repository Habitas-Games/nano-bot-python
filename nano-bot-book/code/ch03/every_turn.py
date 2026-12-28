"""Chapter 3 · Again, and again, and again · Example 1 of 3

Playground: 01_hello_bot
Stars: 2
Run it:  ./run.sh --book nano-bot-book/code/ch03/every_turn.py
Windows: run --book nano-bot-book/code/ch03/every_turn.py

What happens: the bot says which turn it is. Watch the number change:
the game asks your code what to do once every turn.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.say(f"turn {map_info.turn}")   # map_info.turn is the turn number
        nano_ai.move_to((16, 3))
