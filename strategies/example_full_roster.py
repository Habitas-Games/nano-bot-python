"""Example 8 of 8: the greedy economy, two needles. Read after example_defense.py.

THE IDEA
  Most examples guard one needle. This one claims and feeds TWO. Two
  needles score more than one (each fed needle scores 20 + 2 per AZN), so
  it out-scores a one-needle fortress like example_defense.

  The price: two needles far apart can't both be guarded, and this
  strategy builds no walls and no lookout on purpose. An attacker like
  example_combat picks it apart. That makes the three play styles a game
  of rock-paper-scissors, where none wins every time:

      attack   (example_combat)       beats  greedy economy (this one)
      greedy economy (this one)       beats  fortress (example_defense)
      fortress (example_defense)      beats  attack (example_combat)

  Greedy, but careful: the second needle only goes on a point on OUR half
  of the map. Sending the NanoAI into the middle got it shot. And one
  collector saves up 40 AZN when a needle is missing, so a needle that
  gets destroyed can be rebuilt.

WHAT YOU'LL LEARN HERE
  - Counting with len() to decide what to build ("fewer than 2 needles?").
  - Sharing work out: collector number i feeds needle number i % 2.
  - min(..., key=...) to pick the closest item in one line.
  - Filtering a list with a list comprehension (points on our half).
"""

from __future__ import annotations

import math

from nanobot.api.azn_node_info import AZNNodeInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.habitas_point_info import HabitasPointInfo
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.types import BuildableType

BUILD_COLLECTOR_COST = 20
BUILD_NEEDLE_COST = 40
WANT_NEEDLES = 2      # how many needles to keep standing
WANT_COLLECTORS = 2   # how many collectors to feed them
BUILD_RESERVE = 40   # keep this much banked so a lost needle can be rebuilt


class ExampleFullRoster(NanoStrategy):
    def __init__(self) -> None:
        """Runs once at the start."""
        self._spawn_pos: tuple[int, int] | None = None   # where we started

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        """Where to start; the engine moves it into our zone if needed."""
        return (0, 0)

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Every turn: the NanoAI's build order, then each collector."""
        nano_ai = self._find_bot(my_bots, "NanoAI")
        if nano_ai is None:
            return
        if self._spawn_pos is None:
            self._spawn_pos = nano_ai.position

        collectors = [b for b in my_bots if b.type == "NanoCollector" and b.is_alive]
        needles = [b for b in my_bots if b.type == "NanoNeedle" and b.is_alive]
        unclaimed = [hp for hp in map_info.habitas_points if hp.owner_id == -1]   # free points

        # --- NanoAI build order: collector, needle, collector, needle.
        # Counting with len() also means a destroyed needle gets rebuilt:
        # "fewer than 2 needles" is true again, so the AI goes and claims one. ---
        if len(collectors) < 1 and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            self._build_adjacent(nano_ai, map_info, "NanoCollector")
        elif len(needles) < 1 and unclaimed:
            self._go_claim(nano_ai, map_info, unclaimed)
        elif len(collectors) < WANT_COLLECTORS and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            self._build_adjacent(nano_ai, map_info, "NanoCollector")
        elif len(needles) < WANT_NEEDLES and self._home_side(map_info, unclaimed) \
                and map_info.azn_bank >= BUILD_NEEDLE_COST:
            self._go_claim(nano_ai, map_info, self._home_side(map_info, unclaimed))
        elif needles:
            # Everything's built (or we're saving up to rebuild a needle):
            # wait on the nearest needle.
            # min(..., key=...) gives the item with the smallest key; the
            # lambda says "for needle n, the key is its distance from the AI".
            nearest = min(needles, key=lambda n: self._manhattan(nano_ai.position, n.position))
            if nano_ai.position != nearest.position:
                nano_ai.move_to(nearest.position)
            else:
                nano_ai.stop()
        else:
            nano_ai.stop()

        # --- Collectors: feed the needles. If a needle is missing and we
        # can't afford a new one yet, collector 0 takes its AZN home to the
        # bank instead, so the NanoAI can rebuild. The others keep feeding
        # needles, where AZN scores. ---
        need_reserve = len(needles) < WANT_NEEDLES and map_info.azn_bank < BUILD_RESERVE
        for i, c in enumerate(collectors):
            nearest_azn = self._nearest_azn(map_info, c.position)
            if not needles:
                self._harvest(c, nearest_azn)
                continue
            if need_reserve and i == 0 and c.azn > 0 and self._spawn_pos is not None:
                # Hand the AZN over at our starting spot: it's an injection
                # zone, and AZN handed over in one goes into the bank.
                if c.position == self._spawn_pos:
                    c.transfer_to(self._spawn_pos)
                else:
                    c.move_to(self._spawn_pos)
                continue
            # % is "remainder after dividing": with 2 needles, collector 0
            # feeds needle 0, collector 1 feeds needle 1, collector 2 feeds
            # needle 0 again, and so on.
            target = needles[i % len(needles)]
            if c.azn > 0 and (nearest_azn is None or c.azn >= 5):
                if c.position == target.position:
                    c.transfer_to(target.position)
                else:
                    c.move_to(target.position)
            else:
                self._harvest(c, nearest_azn)

    # --- helpers (the ones shared with example_strategy.py are explained there) ---

    @staticmethod
    def _harvest(collector: BotProxy, node: "AZNNodeInfo | None") -> None:
        """Collect from `node`: stand on it and collect, or walk to it first."""
        if node is None:
            return
        if collector.position == node.position:
            collector.collect_from(node.position)
        else:
            collector.move_to(node.position)

    def _go_claim(self, nano_ai: BotProxy, map_info: MapInfo,
                  unclaimed: list["HabitasPointInfo"]) -> None:
        """Put a needle on the closest free point: walk next to it, then build."""
        target = min(unclaimed, key=lambda h: self._manhattan(nano_ai.position, h.position))
        if self._manhattan(nano_ai.position, target.position) == 1 \
                and map_info.azn_bank >= BUILD_NEEDLE_COST:
            nano_ai.build("NanoNeedle", target.position)
            return
        stand = self._approach_pos(target.position, nano_ai.position, map_info)
        if nano_ai.position != stand:
            nano_ai.move_to(stand)
        else:
            nano_ai.stop()

    def _build_adjacent(self, nano_ai: BotProxy, map_info: MapInfo, bot_type: BuildableType) -> None:
        """Build `bot_type` on a free cell right next to the NanoAI."""
        adj = self._adjacent_free(nano_ai.position, map_info)
        if adj != (-1, -1):
            nano_ai.build(bot_type, adj)

    def _home_side(self, map_info: MapInfo, points: list) -> list:
        """Only the points on our half of the map: closer to our start than
        to the opposite corner (where the enemy usually starts).

        A needle in the middle of the map is one the enemy reaches first,
        so we only expand where we can protect and feed it.
        """
        if self._spawn_pos is None:
            return points
        sx, sy = self._spawn_pos
        far = (map_info.size[0] - 1 - sx, map_info.size[1] - 1 - sy)
        return [p for p in points
                if self._manhattan(p.position, self._spawn_pos) < self._manhattan(p.position, far)]

    @staticmethod
    def _find_bot(bots: list[BotProxy], type_name: str) -> "BotProxy | None":
        """The first live bot of this type, or None."""
        for bot in bots:
            if bot.type == type_name and bot.is_alive:
                return bot
        return None

    @staticmethod
    def _nearest_azn(map_info: MapInfo, from_pos: tuple[int, int]) -> "AZNNodeInfo | None":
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
