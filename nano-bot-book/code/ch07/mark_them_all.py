"""Chapter 7 · Loops · Example 1 of 3

Playground: 04_the_nearest_one
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch07/mark_them_all.py
Windows: run --book nano-bot-book/code/ch07/mark_them_all.py

What happens: the bot doesn't move. A loop rings every Habitas Point
and labels it with how far away it is. (No stars: this one only looks.)
"""
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        for site in map_info.habitas_points:          # once for EACH point
            px, py = site.position
            steps = abs(x - px) + abs(y - py)
            self.mark(site.position, f"{steps} steps")

        nano_ai.say(f"I see {len(map_info.habitas_points)} points")
