"""Reference solution (tests only): a lawnmower route built with a loop."""
from nanobot.api.nano_strategy import NanoStrategy

ROUTE = []
for i, y in enumerate(range(3, 25, 9)):
    row = [(3, y), (56, y)]
    ROUTE += row if i % 2 == 0 else row[::-1]


class S(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.found = None
        self.i = 0

    def what_to_do_next(self, map_info, my_bots):
        ai = my_bots[0]
        for e in map_info.visible_enemies:
            if e["type"] == "NanoAI":
                self.found = e["position"]
        if self.found is not None:
            self.mark(self.found, "found")
            ai.stop()
            return
        if ai.position == ROUTE[self.i] and self.i < len(ROUTE) - 1:
            self.i += 1
        ai.move_to(ROUTE[self.i])
