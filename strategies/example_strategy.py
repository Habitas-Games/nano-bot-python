"""Starter strategy. Copy this file and edit what_to_do_next() /
choose_injection_point().

The smallest loop that actually competes:
  1. Walk the NanoAI to the nearest Habitas Point and plant a NanoNeedle
     on it (an empty needle scores 5 pts/turn).
  2. Build ONE NanoCollector next to the AI, and have it carry AZN from
     the nearest node into that first needle — a fed needle scores
     20 + 2 × AZN stored per turn, so this is where the points are.
  3. With AZN to spare, plant needles on more free points (+5 each).

No defense and no scouting — example_strategy_v2.py adds those. Build
your own strategy from here by adding bots and logic, not by deleting
the things this one does.

It also leaves notes for you on the match screen (press D): bot.say()
puts a short label over a bot, self.mark() circles a cell and
self.line() draws a line. The game never reads them — they're for
seeing what your code was thinking on any turn.
"""

from __future__ import annotations

import math

from nanobot.api.azn_node_info import AZNNodeInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.habitas_point_info import HabitasPointInfo
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy

BUILD_NEEDLE_COST = 40
BUILD_COLLECTOR_COST = 20


class ExampleStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.home = None  # position of our first needle: the one we feed

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        return (0, 0)  # the engine moves this into our zone if needed

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        nano_ai = self._find_bot(my_bots, "NanoAI")
        collector = self._find_bot(my_bots, "NanoCollector")
        needles = [b for b in my_bots if b.type == "NanoNeedle" and b.is_alive]
        if self.home is None and needles:
            self.home = needles[0].position
        home_alive = any(n.position == self.home for n in needles)

        if nano_ai is not None:
            self._run_ai(map_info, nano_ai, collector, needles)
        if collector is not None and home_alive:
            self._run_collector(map_info, collector)

    # --- NanoAI: needle first, then a collector, then more needles ---------

    def _run_ai(self, map_info, nano_ai, collector, needles) -> None:
        if needles and collector is None:
            if map_info.azn_bank >= BUILD_COLLECTOR_COST:
                spot = self._adjacent_free(nano_ai.position, map_info)
                if spot is not None:
                    nano_ai.say("building a collector")
                    nano_ai.build("NanoCollector", spot)
                    return
            nano_ai.say("saving AZN")
            nano_ai.stop()
            return

        target_hp = self._nearest_unoccupied_hp(map_info, nano_ai.position)
        if target_hp is None:
            nano_ai.say("no free points")
            nano_ai.stop()
            return
        self.mark(target_hp.position, "next needle", "yellow")

        if self._manhattan(nano_ai.position, target_hp.position) == 1:
            if map_info.azn_bank >= BUILD_NEEDLE_COST:
                nano_ai.build("NanoNeedle", target_hp.position)
            else:
                nano_ai.stop()
            return

        stand_pos = self._approach_pos(target_hp.position, nano_ai.position, map_info)
        if nano_ai.position != stand_pos:
            nano_ai.say("heading to a point")
            self.line(nano_ai.position, stand_pos)
            nano_ai.move_to(stand_pos)
        else:
            nano_ai.stop()

    # --- NanoCollector: node -> home needle, forever ------------------------

    def _run_collector(self, map_info, collector) -> None:
        node = self._nearest_azn(map_info, collector.position)
        # Deliver small loads often: a needle burns 1 AZN every 10 turns, and
        # one with any AZN in it scores 20+ a turn instead of 5 — so keeping
        # it topped up beats filling it now and then.
        if collector.azn >= 5 or (node is None and collector.azn > 0):
            collector.say(f"delivering {collector.azn}")
            if collector.position == self.home:
                collector.transfer_to(self.home)
            else:
                collector.move_to(self.home)
        elif node is not None:
            self.mark(node.position, "", "green")
            if collector.position == node.position:
                collector.say("collecting")
                collector.collect_from(node.position)
            else:
                collector.say("to the AZN")
                collector.move_to(node.position)

    # --- helpers --------------------------------------------------------------

    @staticmethod
    def _find_bot(bots: list[BotProxy], type_name: str) -> BotProxy | None:
        for bot in bots:
            if bot.type == type_name and bot.is_alive:
                return bot
        return None

    @staticmethod
    def _nearest_unoccupied_hp(map_info: MapInfo, from_pos: tuple[int, int]) -> HabitasPointInfo | None:
        best, best_dist = None, math.inf
        for hp in map_info.habitas_points:
            if hp.owner_id != -1:
                continue
            d = abs(hp.position[0] - from_pos[0]) + abs(hp.position[1] - from_pos[1])
            if d < best_dist:
                best_dist, best = d, hp
        return best

    @staticmethod
    def _nearest_azn(map_info: MapInfo, from_pos: tuple[int, int]) -> AZNNodeInfo | None:
        best, best_dist = None, math.inf
        for node in map_info.azn_nodes:
            if node.quantity <= 0:
                continue
            d = abs(node.position[0] - from_pos[0]) + abs(node.position[1] - from_pos[1])
            if d < best_dist:
                best_dist, best = d, node
        return best

    @classmethod
    def _approach_pos(cls, target: tuple[int, int], from_pos: tuple[int, int],
                      map_info: MapInfo) -> tuple[int, int]:
        best, best_dist = from_pos, math.inf
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            c = (target[0] + dx, target[1] + dy)
            if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
                continue
            cell = map_info.get_cell(c[0], c[1])
            if cell is None or cell.is_bone:
                continue
            d = cls._manhattan(c, from_pos)
            if d < best_dist:
                best_dist, best = d, c
        return best

    @staticmethod
    def _adjacent_free(pos: tuple[int, int], map_info: MapInfo) -> tuple[int, int] | None:
        for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            c = (pos[0] + dx, pos[1] + dy)
            if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
                continue
            cell = map_info.get_cell(c[0], c[1])
            if cell is not None and not cell.is_bone:
                return c
        return None

    @staticmethod
    def _manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
