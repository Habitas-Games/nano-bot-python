"""Example 3 of 8: the NanoExplorer, the fastest bot. Read after example_strategy_v2.py.

THE BOT
  A NanoExplorer costs 15 AZN. Thick tissue slows every other bot down
  (2, 3 or 4 turns per cell, depending on the tissue), but the explorer
  crosses any tissue at top speed. It also sees very far (scan 30). It
  can't collect, carry, build or attack: its only job is to get
  somewhere fast and look around.

WHAT IT DOES
  The usual economy for points (collector + needle, like example_strategy_v2),
  plus one explorer that races to the Habitas Point farthest from where it
  was built, and waits there. Watch the replay: compare how fast the
  explorer crosses the thick purple tissue with how slowly the NanoAI and
  the collector cross the same ground.

WHAT YOU'LL LEARN HERE
  - Deciding something ONCE and remembering it on `self`, so a bot doesn't
    change its mind every turn.
  - bot.has_path: True while a bot is still walking to where you sent it.
  - Finding the biggest of something (the farthest point), the mirror
    image of finding the smallest.
"""

from __future__ import annotations

import math

from nanobot.api.azn_node_info import AZNNodeInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.habitas_point_info import HabitasPointInfo
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy

BUILD_EXPLORER_COST = 15
BUILD_COLLECTOR_COST = 20
BUILD_NEEDLE_COST = 40


class ExampleExplorer(NanoStrategy):
    def __init__(self) -> None:
        """Runs once at the start: set up what we want to remember."""
        # Where the explorer is going. We pick it ONCE, the first turn
        # the explorer exists, and never change it. Why? If we asked
        # "which point is farthest from me?" every turn, then once it
        # arrived, the answer would be a point back where it started,
        # and it would run back and forth forever instead of stopping.
        # (We found exactly this bug by watching a replay.)
        self._explorer_target: tuple[int, int] | None = None

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        """Where to start; the engine moves it into our zone if needed."""
        return (0, 0)

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Every turn: NanoAI, then the explorer, then the collector."""
        nano_ai = self._find_bot(my_bots, "NanoAI")
        explorer = self._find_bot(my_bots, "NanoExplorer")
        collector = self._find_bot(my_bots, "NanoCollector")
        needle = self._find_bot(my_bots, "NanoNeedle")

        if nano_ai is None:
            return

        # --- NanoAI build order: explorer first (it's the cheapest, and
        # the sooner it leaves, the farther it gets), then the usual
        # collector and needle. ---

        target_hp = self._nearest_unoccupied_hp(map_info, nano_ai.position)

        if explorer is None and map_info.azn_bank >= BUILD_EXPLORER_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoExplorer", adj)
        elif collector is None and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoCollector", adj)
        elif needle is None and target_hp is not None:
            stand_pos = self._approach_pos(target_hp.position, nano_ai.position, map_info)
            # A backslash \ at the end of a line means "this line continues
            # on the next one". It's only there to keep lines short.
            if self._manhattan(nano_ai.position, target_hp.position) == 1 \
                    and map_info.azn_bank >= BUILD_NEEDLE_COST:
                nano_ai.build("NanoNeedle", target_hp.position)
            elif nano_ai.position != stand_pos:
                nano_ai.move_to(stand_pos)
            else:
                nano_ai.stop()
        else:
            nano_ai.stop()

        # --- NanoExplorer: race to the farthest Habitas Point (picked
        # once, from where the explorer was built) and wait there. ---

        if explorer is not None:
            # First turn we have an explorer: choose its target and remember it.
            if self._explorer_target is None:
                farthest_hp = self._farthest_hp(map_info, explorer.position)
                if farthest_hp is not None:
                    self._explorer_target = farthest_hp.position
            # Only give a new move order if it isn't there yet AND isn't
            # already on its way (has_path). Re-sending the same order
            # every turn would work too, but this shows has_path.
            if self._explorer_target is not None and explorer.position != self._explorer_target \
                    and not explorer.has_path:
                explorer.move_to(self._explorer_target)

        # --- NanoCollector: the same fetch-and-deliver loop as example_strategy_v2. ---

        if collector is None:
            return

        nearest_azn = self._nearest_azn(map_info, collector.position)

        # Head to the needle once carrying 10 AZN (or if no node has any left).
        if needle is not None and collector.azn > 0 and (nearest_azn is None or collector.azn >= 10):
            if collector.position == needle.position:
                collector.transfer_to(needle.position)
            else:
                collector.move_to(needle.position)
        elif nearest_azn is not None:
            if collector.position == nearest_azn.position:
                collector.collect_from(nearest_azn.position)
            else:
                collector.move_to(nearest_azn.position)

    # --- helpers (the ones shared with example_strategy.py are explained there) ---

    @staticmethod
    def _find_bot(bots: list[BotProxy], type_name: str) -> BotProxy | None:
        """The first live bot of this type, or None."""
        for bot in bots:
            if bot.type == type_name and bot.is_alive:
                return bot
        return None

    @staticmethod
    def _nearest_unoccupied_hp(map_info: MapInfo, from_pos: tuple[int, int]) -> HabitasPointInfo | None:
        """The closest free Habitas Point to `from_pos`, or None.

        Measure from where the bot really is, not from (0, 0): which
        corner you start in depends on which side of the map you play.
        """
        best, best_dist = None, math.inf
        for hp in map_info.habitas_points:
            if hp.owner_id != -1:
                continue
            d = abs(hp.position[0] - from_pos[0]) + abs(hp.position[1] - from_pos[1])
            if d < best_dist:
                best_dist, best = d, hp
        return best

    @staticmethod
    def _farthest_hp(map_info: MapInfo, from_pos: tuple[int, int]) -> HabitasPointInfo | None:
        """The Habitas Point farthest from `from_pos` (taken or not).

        Same loop as "find the nearest", flipped: start below any real
        distance (-1) and keep whatever is BIGGER than the best so far.
        """
        best, best_dist = None, -1.0
        for hp in map_info.habitas_points:
            d = abs(hp.position[0] - from_pos[0]) + abs(hp.position[1] - from_pos[1])
            if d > best_dist:
                best_dist, best = d, hp
        return best

    @staticmethod
    def _nearest_azn(map_info: MapInfo, from_pos: tuple[int, int]) -> AZNNodeInfo | None:
        """The closest AZN node that isn't empty, or None."""
        best, best_dist = None, math.inf
        for node in map_info.azn_nodes:
            if node.quantity == 0:
                continue
            d = abs(node.position[0] - from_pos[0]) + abs(node.position[1] - from_pos[1])
            if d < best_dist:
                best_dist, best = d, node
        return best

    @classmethod
    def _approach_pos(cls, target: tuple[int, int], from_pos: tuple[int, int],
                       map_info: MapInfo) -> tuple[int, int]:
        """The walkable cell beside `target` that's closest to `from_pos`."""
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
    def _adjacent_free(pos: tuple[int, int], map_info: MapInfo) -> tuple[int, int]:
        """A non-bone cell next to `pos` to build on, or (-1, -1) if none."""
        for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            c = (pos[0] + dx, pos[1] + dy)
            if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
                continue
            cell = map_info.get_cell(c[0], c[1])
            if cell is not None and not cell.is_bone:
                return c
        return (-1, -1)

    @staticmethod
    def _manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
        """Steps between two cells with no diagonal moves."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
