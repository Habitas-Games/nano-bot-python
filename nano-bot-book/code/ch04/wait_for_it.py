"""Chapter 4 · Making decisions · Example 2 of 4

Playground: 01_hello_bot
Stars: 2
Run it:  ./run.sh --book nano-bot-book/code/ch04/wait_for_it.py
Windows: run --book nano-bot-book/code/ch04/wait_for_it.py

What happens: the bot waits for 20 turns, counting down out loud,
then sets off. < means "is smaller than".
"""
from nanobot.api.nano_strategy import NanoStrategy


GOAL = (16, 3)
START_TURN = 20


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if map_info.turn < START_TURN:
            nano_ai.say(f"{START_TURN - map_info.turn}...")
        else:
            nano_ai.say("go!")
            nano_ai.move_to(GOAL)
