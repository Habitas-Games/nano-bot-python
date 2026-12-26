"""Reference solution (tests only)."""
from nanobot.api.nano_strategy import NanoStrategy


class S(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        nano_ai.say("hello")
        self.mark((16, 3), "goal")
        nano_ai.move_to((16, 3))
