"""Example 4 of 8: the NanoContainer, a relay. Read after example_explorer.py.

THE BOT
  A NanoContainer costs 25 AZN and holds up to 60 AZN, three times what a
  collector carries (20). It can't collect from nodes, but it can be handed
  AZN, carry it and hand it over.

THE IDEA: A RELAY, LIKE PASSING A BATON
  Without a container, the collector walks node -> needle -> node on every
  trip. If the AZN is far from the needle, that's a lot of walking.
  Here the container waits roughly halfway. The collector only walks
  node <-> container (a much shorter trip), and every so often the
  container carries its big load the rest of the way to the needle and
  comes back. It's worth the 25 AZN when the AZN is far from the needle.

  transfer_to() works with any bot that can hold AZN, not just needles:
  collector -> container and container -> needle use the same call.

WHAT YOU'LL LEARN HERE
  - Two bots working together, each with its own simple loop.
  - A bot that goes back and forth between two places (a "shuttle").
  - all(...): True only if EVERY item matches.
  - Picking between two things with `a if condition else b`.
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
BUILD_CONTAINER_COST = 25
BUILD_NEEDLE_COST = 40
CONTAINER_HANDOFF_THRESHOLD = 20  # don't walk to the needle for less than this


# The defense mixin is explained in example_strategy_v2.py.
class ExampleContainer(ReactiveDefenseMixin, NanoStrategy):
    def __init__(self) -> None:
        """Runs once at the start."""
        # The container's waiting spot ("depot"). We remember where it was
        # built so it can come back there after each delivery.
        self._container_home: tuple[int, int] | None = None

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        """Where to start; the engine moves it into our zone if needed."""
        return (0, 0)

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Every turn: NanoAI, then the container, then the collector."""
        nano_ai = self._find_bot(my_bots, "NanoAI")
        collector = self._find_bot(my_bots, "NanoCollector")
        container = self._find_bot(my_bots, "NanoContainer")
        needle = self._find_bot(my_bots, "NanoNeedle")

        if nano_ai is None:
            return

        target_hp = self._nearest_unoccupied_hp(map_info, nano_ai.position)

        # --- NanoAI build order: collector, then container, then needle.
        # The container is built next to the AI on its way to the point,
        # so it ends up roughly between the AZN and the needle. ---

        if collector is None and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoCollector", adj)
        elif container is None and map_info.azn_bank >= BUILD_CONTAINER_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoContainer", adj)
        elif needle is None and target_hp is not None:
            stand_pos = self._approach_pos(target_hp.position, nano_ai.position, map_info)
            if self._manhattan(nano_ai.position, target_hp.position) == 1 \
                    and map_info.azn_bank >= BUILD_NEEDLE_COST:
                nano_ai.build("NanoNeedle", target_hp.position)
            elif nano_ai.position != stand_pos:
                nano_ai.move_to(stand_pos)
            else:
                nano_ai.stop()
        else:
            # Needle up: let the defense code guard it (lookout explorer,
            # walls when a raider comes). Without defense, an aggressive
            # opponent would simply destroy our needle.
            self.run_defense_ai(map_info, nano_ai, needle, my_bots)

        if needle is not None:
            self.park_watchtower(map_info, my_bots, needle)

        # --- NanoContainer: the shuttle. It waits at its depot while the
        # collector fills it. With a big enough load (or once every node
        # is empty), it walks to the needle, hands everything over, and
        # goes back to the depot. Then it all starts again. ---

        if container is not None and needle is not None:
            if self._container_home is None:      # first time: remember the depot
                self._container_home = container.position

            if container.position == needle.position:
                # At the needle: unload. Once empty, head back to the depot.
                if container.azn > 0:
                    container.transfer_to(needle.position)
                else:
                    container.move_to(self._container_home)
            elif container.azn >= CONTAINER_HANDOFF_THRESHOLD or self._all_azn_nodes_depleted(map_info):
                # Loaded up (or nothing left to wait for): go to the needle.
                container.move_to(needle.position)
            elif container.position != self._container_home and not container.has_path:
                # Not at the depot and not walking anywhere: go back to the depot.
                container.move_to(self._container_home)

        # --- NanoCollector: node <-> container only (a short trip). If
        # there's no container yet, it delivers to the needle instead. ---

        if collector is None:
            return

        # A raider within range? Shoot first (see example_strategy_v2.py).
        if self.shoot_back(map_info, collector):
            return

        nearest_azn = self._nearest_azn(map_info, collector.position)
        # "a if condition else b" picks one of two values in a single line:
        # deliver to the container if we have one, otherwise to the needle.
        relay_point = container if container is not None else needle

        if relay_point is not None and collector.azn > 0 and (nearest_azn is None or collector.azn >= 10):
            if collector.position == relay_point.position:
                collector.transfer_to(relay_point.position)
            else:
                collector.move_to(relay_point.position)
        elif nearest_azn is not None:
            if collector.position == nearest_azn.position:
                collector.collect_from(nearest_azn.position)
            else:
                collector.move_to(nearest_azn.position)

    # --- helpers (the ones shared with example_strategy.py are explained there) ---

    @staticmethod
    def _all_azn_nodes_depleted(map_info: MapInfo) -> bool:
        """True if every AZN node is empty right now.

        all(...) is True only when the test is true for every item.
        Its partner any(...) is True when at least one item passes.
        """
        return all(node.quantity == 0 for node in map_info.azn_nodes)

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
