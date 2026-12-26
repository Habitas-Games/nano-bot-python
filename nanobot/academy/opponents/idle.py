"""Academy opponent: a rival that sleeps through the whole mission."""
from nanobot.api.nano_strategy import NanoStrategy


class SleepingRival(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        for bot in my_bots:
            bot.stop()
