"""Example 2 of 8: the starter, plus defense. Read after example_strategy.py.

WHAT IT DOES
  1. Build a NanoCollector straight away (you start with 150 AZN; it costs 20).
  2. Walk the NanoAI next to the nearest Habitas Point.
  3. Build a NanoNeedle ON the point, from the cell beside it.
  4. The collector fetches AZN and delivers it to the needle.
  5. Once the needle exists, defend it. A needle nobody guards is easy
     points for an aggressive opponent, so this strategy borrows ready-made
     defense moves (from nanobot/api/reactive_defense.py):
       - a NanoExplorer parks on the needle as a lookout, to see raiders
         coming from far away;
       - when a raider shows up, the NanoAI drops a NanoWall in its line
         of fire;
       - the collector shoots back.
     With these, it usually beats the aggressive example_combat.

WHAT YOU'LL LEARN HERE
  - An if / elif / else "build order": the first condition that's true
    decides what the NanoAI does this turn.
  - Borrowing methods from another class (a "mixin") instead of writing
    them yourself.
  - Why the collector delivers small loads often.
"""

from __future__ import annotations

import math

from nanobot.api.azn_node_info import AZNNodeInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.habitas_point_info import HabitasPointInfo
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.reactive_defense import ReactiveDefenseMixin

BUILD_COLLECTOR_COST = 20
BUILD_NEEDLE_COST = 40


# Two classes in the brackets: our strategy gets everything NanoStrategy
# has AND the defense methods from ReactiveDefenseMixin (run_defense_ai,
# park_watchtower, shoot_back). A "mixin" is a class made to be mixed in
# like this, to share ready-made code.
class ExampleStrategyV2(ReactiveDefenseMixin, NanoStrategy):
    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        """Where to start; the engine moves it into our zone if needed."""
        return (0, 0)

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Runs every turn: first the NanoAI's orders, then the collector's."""
        nano_ai = self._find_bot(my_bots, "NanoAI")
        collector = self._find_bot(my_bots, "NanoCollector")
        needle = self._find_bot(my_bots, "NanoNeedle")

        if nano_ai is None:   # our builder is gone: nothing more to plan
            return

        target_hp = self._nearest_unoccupied_hp(map_info, nano_ai.position)

        # --- NanoAI: the build order. Python checks each condition from
        # the top and runs only the FIRST one that's true. Once the
        # needle is up, the AI is handed to the defense code. ---

        # 1) No collector yet, and we can afford one: build it.
        if collector is None and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):   # (-1, -1) is how _adjacent_free says "no room"
                nano_ai.build("NanoCollector", adj)
            elif target_hp is not None and nano_ai.position != target_hp.position:
                # Boxed in: every cell around the AI is bone, so there's
                # nowhere to build. Walk toward the point instead and try
                # again from somewhere with more room. (Some maps start
                # you in a corner like this. Without this line the AI
                # would stand still all match.)
                nano_ai.move_to(target_hp.position)

        # 2) No needle yet: walk next to the point, then build on it.
        elif needle is None and target_hp is not None:
            stand_pos = self._approach_pos(target_hp.position, nano_ai.position, map_info)
            dist_to_hp = self._manhattan(nano_ai.position, target_hp.position)

            if dist_to_hp == 1 and map_info.azn_bank >= BUILD_NEEDLE_COST:
                nano_ai.build("NanoNeedle", target_hp.position)
            elif nano_ai.position != stand_pos:
                nano_ai.move_to(stand_pos)
            else:
                nano_ai.stop()   # in place, waiting for enough AZN

        # 3) Everything's built: defend. run_defense_ai builds the
        # lookout explorer, drops walls when a raider shows up, and
        # otherwise keeps the AI standing guard on the needle. It always
        # gives the AI an order, so there's nothing else to do here.
        else:
            self.run_defense_ai(map_info, nano_ai, needle, my_bots)

        # Keep the lookout explorer standing on the needle, where it can see.
        if needle is not None:
            self.park_watchtower(map_info, my_bots, needle)

        # --- NanoCollector ---

        if collector is None:
            return

        # A raider within range? Shoot it, and skip the rest this turn.
        # shoot_back returns True when it fired (one order per bot per turn).
        if self.shoot_back(map_info, collector):
            return

        nearest_azn = self._nearest_azn(map_info, collector.position)

        # Deliver at 5 AZN, not when full. A needle burns 1 AZN every 10
        # turns, and scores 20+ a turn while it has any (5 when empty).
        # Small, frequent deliveries keep it from ever running dry. In our
        # tests this one change won far more matches.
        if needle is not None and collector.azn > 0 and (nearest_azn is None or collector.azn >= 5):
            if collector.position == needle.position:   # standing on the needle
                collector.transfer_to(needle.position)
            else:
                collector.move_to(needle.position)
        elif nearest_azn is not None:
            if collector.position == nearest_azn.position:   # standing on the node
                collector.collect_from(nearest_azn.position)
            else:
                collector.move_to(nearest_azn.position)

    # --- helpers: the same ones as example_strategy.py, explained there ---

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

        Measure from where the bot really is. You don't always start at
        (0, 0): your start depends on which side of the map you play.
        """
        best = None
        best_dist = math.inf
        for hp in map_info.habitas_points:
            if hp.owner_id != -1:   # taken
                continue
            d = abs(hp.position[0] - from_pos[0]) + abs(hp.position[1] - from_pos[1])
            if d < best_dist:
                best_dist = d
                best = hp
        return best

    @staticmethod
    def _nearest_azn(map_info: MapInfo, from_pos: tuple[int, int]) -> AZNNodeInfo | None:
        """The closest AZN node that isn't empty, or None."""
        best = None
        best_dist = math.inf
        for node in map_info.azn_nodes:
            if node.quantity == 0:
                continue
            d = abs(node.position[0] - from_pos[0]) + abs(node.position[1] - from_pos[1])
            if d < best_dist:
                best_dist = d
                best = node
        return best

    @classmethod
    def _approach_pos(cls, target: tuple[int, int], from_pos: tuple[int, int],
                       map_info: MapInfo) -> tuple[int, int]:
        """The walkable cell beside `target` that's closest to `from_pos`."""
        best = from_pos
        best_dist = math.inf
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:   # right, left, down, up
            c = (target[0] + dx, target[1] + dy)
            if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
                continue   # off the map
            cell = map_info.get_cell(c[0], c[1])
            if cell is None or cell.is_bone:
                continue   # can't stand on bone
            d = cls._manhattan(c, from_pos)
            if d < best_dist:
                best_dist = d
                best = c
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
