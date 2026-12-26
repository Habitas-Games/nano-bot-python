"""Reference solution (tests only)."""
from nanobot.api.nano_strategy import NanoStrategy

WAYPOINTS = [(4, 2), (10, 8), (17, 2)]


class S(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.next_stop = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = WAYPOINTS[self.next_stop]
        if nano_ai.position == target and self.next_stop < 2:
            self.next_stop += 1
            target = WAYPOINTS[self.next_stop]
        self.line(nano_ai.position, target)
        nano_ai.move_to(target)
