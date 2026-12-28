"""Answer · Chapter 1 challenge

Playground: 01_hello_bot
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch01_challenge.py
Windows: run --book nano-bot-book/code/answers/ch01_challenge.py

Walk to the goal, say hello, and ring both the goal and the start.
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to((16, 3))
        nano_ai.say("hello, body")
        self.mark((16, 3), "medicine here")
        self.mark((2, 3), "I started here")
