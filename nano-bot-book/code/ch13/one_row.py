"""Chapter 13 · Into the fog · Example 1 of 4

Playground: 09_fog_of_war
Stars: 0
Run it:  ./run.sh --book nano-bot-book/code/ch13/one_row.py
Windows: run --book nano-bot-book/code/ch13/one_row.py

What happens: the NanoAI walks one line across the top of the map and
says what it can see. The rival is hiding far away, so no stars:
this one shows you how little a bot can see.
"""
from nanobot.api.nano_strategy import NanoStrategy



def find(my_bots, bot_type):
    """The first living bot of this type, or None if there isn't one."""
    for bot in my_bots:
        if bot.type == bot_type and bot.is_alive:
            return bot
    return None


def distance(a, b):
    """Steps between two cells, going across and down (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        nano_ai.move_to((56, 3))

        # visible_enemies only has what your bots can see RIGHT NOW.
        nano_ai.say(f"I can see {len(map_info.visible_enemies)} enemies")
        for enemy in map_info.visible_enemies:
            self.mark(enemy["position"], enemy["type"])
