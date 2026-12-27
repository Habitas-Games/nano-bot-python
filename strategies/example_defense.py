"""Example 7 of 8: defending, a fortress. Read after example_combat.py.

THE PROBLEM
  An attacker (like example_combat) shoots from 12 cells away, and most of
  your bots can barely see past their own cell. Your needle starts losing
  health before you even know someone is there.

WHY NOT JUST BUILD WALLS EVERYWHERE?
  A NanoWall costs 25 AZN and falls apart after 50 turns. Keeping walls up
  all match costs more AZN than your collector brings in. So this strategy
  waits, and builds walls only when an attack actually comes:

  1. A lookout. A NanoExplorer (sees 30 cells) parks on the needle and
     spots raiders while they're still far away.
  2. A wall at the right moment. The NanoAI stands on the needle. When the
     lookout spots an armed enemy, the AI builds a NanoWall on the cell
     next to the needle, right in the line of fire. Walls block shots, and
     in each turn builds happen before attacks, so the wall is up before
     the next shot lands.
  3. A NanoBlocker on the side facing the middle of the map slows down
     anyone trying to walk around.
  4. The collector shoots back. The wall buys time; shooting back is what
     drives the raider away.

  It's the "turtle" corner of the game's rock-paper-scissors: it beats
  the attacker, but a greedy two-needle economy out-scores it (see
  example_full_roster.py).

WHAT YOU'LL LEARN HERE
  - Reacting to what you see (a threat) instead of following a fixed plan.
  - A helper that walks a bot over and builds when it's in place (_go_build).
  - A little geometry: which neighbouring cell is between the needle and
    the enemy.
"""

from __future__ import annotations

import math

from nanobot.api.azn_node_info import AZNNodeInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.habitas_point_info import HabitasPointInfo
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.types import BuildableType, EnemyInfo
from nanobot.api.reactive_defense import ReactiveDefenseMixin

BUILD_COLLECTOR_COST = 20
BUILD_NEEDLE_COST = 40
BUILD_BLOCKER_COST = 20
BUILD_WALL_COST = 25


# (NEEDLE_SCORE_FLOOR and WAR_CHEST are left over from an older version
#  of this strategy; nothing uses them any more.)
NEEDLE_SCORE_FLOOR = 10  # secure a 40 pts/turn floor before saving for walls
WAR_CHEST = 60           # bank this much for reactive walls, then go back to scoring
BUILD_EXPLORER_COST = 15
THREAT_RADIUS = 16  # react when an armed enemy gets this close to the needle


class ExampleDefense(ReactiveDefenseMixin, NanoStrategy):
    def __init__(self) -> None:
        """Runs once at the start."""
        self._spawn_pos: tuple[int, int] | None = None   # where we started

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        """Where to start; the engine moves it into our zone if needed."""
        return (0, 0)

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Every turn: NanoAI, then the lookout, then the collector."""
        nano_ai = self._find_bot(my_bots, "NanoAI")
        collector = self._find_bot(my_bots, "NanoCollector")
        needle = self._find_bot(my_bots, "NanoNeedle")
        blocker = self._find_bot(my_bots, "NanoBlocker")
        watchtower = self._find_bot(my_bots, "NanoExplorer")
        walls = [b for b in my_bots if b.type == "NanoWall" and b.is_alive]

        if nano_ai is None:
            return
        if self._spawn_pos is None:
            self._spawn_pos = nano_ai.position

        target_hp = self._nearest_unoccupied_hp(map_info, nano_ai.position)

        # --- NanoAI build order: collector, needle, lookout explorer,
        # blocker. After that it stands guard on the needle and only spends
        # AZN when an attack actually comes. A wall during an attack jumps
        # ahead of everything except the first two steps. ---

        # Is an armed enemy close to our needle? (None if no needle yet.)

        threat = self._nearest_threat(map_info, needle.position) if needle is not None else None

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
        elif needle is not None and threat is not None and map_info.azn_bank >= BUILD_WALL_COST:
            # Under attack: build a wall on the needle's neighbour cell that
            # faces the enemy, unless one of our walls is already there.
            shield_cell = self._intercept_cell(needle.position, threat["position"], map_info)
            if shield_cell is not None and not any(w.position == shield_cell for w in walls):
                self._go_build(nano_ai, map_info, shield_cell, "NanoWall")
            else:
                nano_ai.stop()
        elif needle is not None and watchtower is None and map_info.azn_bank >= BUILD_EXPLORER_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoExplorer", adj)
        elif needle is not None and blocker is None and map_info.azn_bank >= BUILD_BLOCKER_COST:
            shield = self._shield_cells(needle.position, map_info)
            if shield:
                self._go_build(nano_ai, map_info, shield[0], "NanoBlocker")
            else:
                nano_ai.stop()
        elif needle is not None and nano_ai.position != needle.position:
            nano_ai.move_to(needle.position)  # stand guard on the needle, ready to build
        else:
            nano_ai.stop()

        # --- Lookout: park the explorer on the needle. It's the alarm:
        # without it, the first sign of an attack is the needle losing
        # health to an enemy nobody can see. ---
        if watchtower is not None and needle is not None \
                and watchtower.position != needle.position and not watchtower.has_path:
            watchtower.move_to(needle.position)

        # --- NanoCollector: shoot back if attacked, otherwise feed the needle. ---

        if collector is None:
            return

        # Shoot back at a raider in range before anything else. In our
        # tests, walls without shooting back lost to example_combat every
        # time: the wall buys time, shooting back wins the fight.
        if self.shoot_back(map_info, collector):
            return

        # Feed the needle and stay near it, so the collector is always close
        # enough to shoot back. (An older version sent it home to save AZN
        # for walls; it was never there when the raider came, and lost.)
        # The 150 AZN you start with pays for the walls. Small deliveries
        # (5 AZN) keep the needle from running dry: it burns 1 AZN every
        # 10 turns.
        nearest_azn = self._nearest_azn(map_info, collector.position)
        if needle is not None and collector.azn > 0 and (nearest_azn is None or collector.azn >= 5):
            if collector.position == needle.position:
                collector.transfer_to(needle.position)
            else:
                collector.move_to(needle.position)
        elif nearest_azn is not None:
            if collector.position == nearest_azn.position:
                collector.collect_from(nearest_azn.position)
            else:
                collector.move_to(nearest_azn.position)

    def _go_build(self, nano_ai: BotProxy, map_info: MapInfo,
                   cell: tuple[int, int], bot_type: BuildableType) -> None:
        """Build `bot_type` on `cell`: if the AI is next to it, build now;
        otherwise walk to the best cell beside it (and build next time)."""
        if self._manhattan(nano_ai.position, cell) == 1:
            nano_ai.build(bot_type, cell)
            return
        stand = self._approach_pos(cell, nano_ai.position, map_info)
        if nano_ai.position != stand:
            nano_ai.move_to(stand)
        else:
            nano_ai.stop()

    @staticmethod
    def _nearest_threat(map_info: MapInfo, needle_pos: tuple[int, int]) -> EnemyInfo | None:
        """The closest armed enemy within THREAT_RADIUS of the needle, or None.

        Only collectors can shoot, so other enemy bots don't count.
        """
        best, best_d = None, THREAT_RADIUS
        for e in map_info.visible_enemies:
            if e["type"] != "NanoCollector":
                continue  # only collectors can shoot
            d = math.hypot(e["position"][0] - needle_pos[0], e["position"][1] - needle_pos[1])
            if d <= best_d:
                best_d, best = d, e
        return best

    @staticmethod
    def _intercept_cell(needle_pos: tuple[int, int], enemy_pos: tuple[int, int],
                         map_info: MapInfo) -> tuple[int, int] | None:
        """The needle's neighbour cell in the enemy's direction: every shot
        at the needle has to cross it, so a wall there blocks them all.

        sx is +1, -1 or 0: "is the enemy to the right, left, or level?"
        (True counts as 1 and False as 0, so True - False = 1.) sy does
        the same up and down. Adding them to the needle's position gives
        the neighbour on the enemy's side, diagonals included.
        """
        sx = (enemy_pos[0] > needle_pos[0]) - (enemy_pos[0] < needle_pos[0])
        sy = (enemy_pos[1] > needle_pos[1]) - (enemy_pos[1] < needle_pos[1])
        c = (needle_pos[0] + sx, needle_pos[1] + sy)
        if c == needle_pos:
            return None
        if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
            return None
        cell = map_info.get_cell(c[0], c[1])
        if cell is None or cell.is_bone:
            return None
        return c

    @staticmethod
    def _shield_cells(needle_pos: tuple[int, int], map_info: MapInfo) -> list[tuple[int, int]]:
        """Up to three cells beside the needle on the side facing the middle
        of the map (where attackers come from): the two straight
        neighbours on that side, and the diagonal between them. Cells off
        the map or on bone are left out."""
        cx, cy = map_info.size[0] / 2, map_info.size[1] / 2
        sx = 1 if cx >= needle_pos[0] else -1
        sy = 1 if cy >= needle_pos[1] else -1
        candidates = [
            (needle_pos[0] + sx, needle_pos[1]),
            (needle_pos[0], needle_pos[1] + sy),
            (needle_pos[0] + sx, needle_pos[1] + sy),
        ]
        cells = []
        for c in candidates:
            if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
                continue
            cell = map_info.get_cell(c[0], c[1])
            if cell is not None and not cell.is_bone:
                cells.append(c)
        return cells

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
