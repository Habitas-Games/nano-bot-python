"""Example 5 of 8: the NanoIPCreator, a second home base. Read after example_container.py.

FIRST, WHAT'S AN INJECTION ZONE?
  It's your home base: where your bots start. A collector that hands over
  AZN (transfer_to) while standing in one of your injection zones puts it
  in your bank, the AZN you spend on building bots.

THE BOT
  A NanoIPCreator costs 30 AZN. Walk it somewhere and call open_ip(): that
  spot becomes a NEW injection zone for you, for the rest of the match. The
  bot itself falls apart after 500 turns, but the zone it opened stays. It's
  a one-time job.

WHAT IT DOES
  The usual collector + needle economy (with the defense from
  example_strategy_v2.py), then:
    - sends an IPCreator to the second-closest Habitas Point and opens a
      new zone there;
    - builds a second collector that banks its AZN at that new zone,
      instead of walking all the way back home every time.
  Banking doesn't score points by itself (only AZN inside a needle does),
  but more AZN in the bank means more bots you can afford.

WHAT YOU'LL LEARN HERE
  - Using a True/False "flag" on self so something happens only once.
  - Looping over several bots of the same type with enumerate(), which
    gives you each bot's number (0, 1, 2…) along with the bot.
  - sorted() with key=: put things in order by distance, then take the
    second one.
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
BUILD_IP_CREATOR_COST = 30


class ExampleIpCreator(ReactiveDefenseMixin, NanoStrategy):
    def __init__(self) -> None:
        """Runs once at the start: things to remember between turns."""
        # A flag: False until we've built the second collector, then True
        # forever, so we only ever build it once.
        self._second_collector_spawned = False
        # Where our new injection zone is, once the IPCreator opens it.
        self._new_injection_pos: tuple[int, int] | None = None

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        """Where to start; the engine moves it into our zone if needed."""
        return (0, 0)

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Every turn: NanoAI, then the IPCreator, then the collectors."""
        nano_ai = self._find_bot(my_bots, "NanoAI")
        collector = self._find_bot(my_bots, "NanoCollector")
        needle = self._find_bot(my_bots, "NanoNeedle")
        ip_creator = self._find_bot(my_bots, "NanoIPCreator")
        collectors = [b for b in my_bots if b.type == "NanoCollector" and b.is_alive]

        if nano_ai is None:
            return

        target_hp = self._nearest_unoccupied_hp(map_info, nano_ai.position)

        # --- NanoAI build order: collector and needle first (that's what
        # scores), then defense, then the IPCreator, then a second
        # collector. The first true condition wins each turn. ---

        if collector is None and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoCollector", adj)
        elif needle is None and target_hp is not None:
            stand_pos = self._approach_pos(target_hp.position, nano_ai.position, map_info)
            if self._manhattan(nano_ai.position, target_hp.position) == 1 \
                    and map_info.azn_bank >= BUILD_NEEDLE_COST:
                nano_ai.build("NanoNeedle", target_hp.position)
            elif nano_ai.position != stand_pos:
                nano_ai.move_to(stand_pos)
            else:
                nano_ai.stop()
        elif self.needs_defense(map_info, my_bots, needle):
            # Protect the needle before expanding: the lookout explorer has
            # to be in place BEFORE a raider arrives, or it's too late.
            # needs_defense is True until it is, or while a raider is near.
            self.run_defense_ai(map_info, nano_ai, needle, my_bots)
        elif ip_creator is None and map_info.azn_bank >= BUILD_IP_CREATOR_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoIPCreator", adj)
        elif not self._second_collector_spawned and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoCollector", adj)
                self._second_collector_spawned = True   # never again
        elif needle is not None:
            # Everything's built and no raider in sight: stand guard on the
            # needle, ready to drop a wall the moment one shows up.
            self.run_defense_ai(map_info, nano_ai, needle, my_bots)
        else:
            nano_ai.stop()

        if needle is not None:
            self.park_watchtower(map_info, my_bots, needle)

        # --- NanoIPCreator: walk to the second-closest Habitas Point and
        # open a new injection zone there. (The closest one has our needle.) ---

        if ip_creator is not None:
            far_hp = self._second_nearest_hp(map_info, needle.position if needle else nano_ai.position)
            if far_hp is not None:
                if ip_creator.position == far_hp.position:   # arrived
                    ip_creator.open_ip()
                    self._new_injection_pos = far_hp.position
                elif not ip_creator.has_path:
                    ip_creator.move_to(far_hp.position)

        if not collectors:
            return

        # --- Collectors. The first one (number 0) feeds the needle, as
        # usual: that's what scores. The second one (number 1) banks its
        # AZN at the new zone once it exists, so it never walks all the way
        # home just to refill the bank. ---
        # enumerate(collectors) gives pairs: (0, first collector),
        # (1, second collector), …  so `i` tells us which one `c` is.
        for i, c in enumerate(collectors):
            if self.shoot_back(map_info, c):
                continue  # a raider is in range — fire instead of hauling AZN
            nearest_azn = self._nearest_azn(map_info, c.position)
            # Decide where THIS collector delivers.
            if i == 1 and self._new_injection_pos is not None:
                deliver_target = self._new_injection_pos
            elif needle is not None:
                deliver_target = needle.position
            else:
                deliver_target = None

            if deliver_target is not None and c.azn > 0 and (nearest_azn is None or c.azn >= 10):
                if c.position == deliver_target:
                    c.transfer_to(deliver_target)
                else:
                    c.move_to(deliver_target)
            elif nearest_azn is not None:
                if c.position == nearest_azn.position:
                    c.collect_from(nearest_azn.position)
                else:
                    c.move_to(nearest_azn.position)

    @staticmethod
    def _second_nearest_hp(map_info: MapInfo, from_pos: tuple[int, int]) -> HabitasPointInfo | None:
        """The second-closest Habitas Point to `from_pos` (or the only one).

        sorted(..., key=...) returns a new list in order of whatever `key`
        gives for each item, here the distance. The lambda is a tiny
        unnamed function: "given hp, return its distance". by_dist[0] is
        the closest, by_dist[1] the second closest.
        """
        by_dist = sorted(
            map_info.habitas_points,
            key=lambda hp: abs(hp.position[0] - from_pos[0]) + abs(hp.position[1] - from_pos[1]),
        )
        return by_dist[1] if len(by_dist) > 1 else (by_dist[0] if by_dist else None)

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
