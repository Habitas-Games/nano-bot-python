"""Chapter 1 · Your first order · Example 1 of 3

Playground: 01_hello_bot
Stars: 1
Run it:  ./run.sh --book nano-bot-book/code/ch01/first_order.py
Windows: run --book nano-bot-book/code/ch01/first_order.py

What happens: your NanoAI walks to the glowing cell at (16, 3).
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]          # your first (and only) bot

        nano_ai.move_to((16, 3))      # walk to x = 16, y = 3
