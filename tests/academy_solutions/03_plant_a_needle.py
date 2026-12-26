"""Reference solution (tests only)."""
from nanobot.api.nano_strategy import NanoStrategy


class S(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        point = map_info.habitas_points[0].position
        if point == map_info.habitas_points[0].position and map_info.habitas_points[0].owner_id == 0:
            nano_ai.stop()
            return
        d = abs(nano_ai.position[0] - point[0]) + abs(nano_ai.position[1] - point[1])
        if d == 1:
            nano_ai.build("NanoNeedle", point)
        else:
            nano_ai.move_to(point)
