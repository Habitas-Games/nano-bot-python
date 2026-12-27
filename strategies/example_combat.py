"""Example 6 of 8: fighting. Read after example_ip_creator.py.

HOW FIGHTING WORKS
  - Only a NanoCollector can attack: bot.defend(enemy_position) shoots
    1 to 5 damage at an enemy up to 12 cells away.
  - But a collector can barely see past its own cell. You only know about
    an enemy (it's in map_info.visible_enemies) while one of YOUR bots can
    see it. That's the "fog of war".
  - So a fighter needs a spotter. Here a NanoExplorer (sees 30 cells) scouts
    toward the enemy's side, and the fighter shoots at what it spots. Like
    an artillery team with a lookout up front.
  - Bone and walls block shots. A shot that hits one is wasted.
  - Bots don't follow a target by themselves: call defend() again every
    turn, with the enemy's position THIS turn.
  - A bot does one thing per turn. A collector that shoots doesn't collect
    that turn. So this strategy keeps one collector on the economy and builds
    a SECOND one just to fight.

WHAT IT DOES
  Collector, needle, explorer scout, then a fighter collector that chases
  and shoots the nearest enemy it can see. It's the aggressive corner of
  the game's rock-paper-scissors (see example_full_roster.py).

WHAT YOU'LL LEARN HERE
  - Enemies are dictionaries: enemy["position"], enemy["type"], enemy["hp"].
  - Giving two bots of the same type different jobs (collectors[0] and
    collectors[1]).
  - Straight-line distance with math.hypot, for weapon range.
"""

from __future__ import annotations

import math

from nanobot.api.azn_node_info import AZNNodeInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.habitas_point_info import HabitasPointInfo
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.types import EnemyInfo

BUILD_COLLECTOR_COST = 20
BUILD_NEEDLE_COST = 40
BUILD_EXPLORER_COST = 15
ATTACK_RANGE = 12   # how far (in cells) a collector can shoot


class ExampleCombat(NanoStrategy):
    def __init__(self) -> None:
        """Runs once at the start."""
        # Where we started. The enemy usually starts in the opposite
        # (mirrored) corner, so this tells the scout where to look.
        self._spawn_pos: tuple[int, int] | None = None

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        """Where to start; the engine moves it into our zone if needed."""
        return (0, 0)

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Every turn: NanoAI, scout, economy collector, then the fighter."""
        nano_ai = self._find_bot(my_bots, "NanoAI")
        collectors = [b for b in my_bots if b.type == "NanoCollector" and b.is_alive]
        needle = self._find_bot(my_bots, "NanoNeedle")
        scout = self._find_bot(my_bots, "NanoExplorer")

        if nano_ai is None:
            return
        if self._spawn_pos is None:
            self._spawn_pos = nano_ai.position

        target_hp = self._nearest_unoccupied_hp(map_info, nano_ai.position)

        # --- NanoAI build order: a collector for the economy, the needle,
        # the scout, then a second collector whose only job is fighting.
        # len(collectors) is how many collectors we have. ---

        if len(collectors) == 0 and map_info.azn_bank >= BUILD_COLLECTOR_COST:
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
        elif scout is None and map_info.azn_bank >= BUILD_EXPLORER_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoExplorer", adj)
        elif len(collectors) == 1 and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            adj = self._adjacent_free(nano_ai.position, map_info)
            if adj != (-1, -1):
                nano_ai.build("NanoCollector", adj)
        else:
            nano_ai.stop()

        # --- Scout: walk back and forth between the enemy's likely corner
        # and the middle of the map, so the fighter can see targets.
        # Without it, the fighter is shooting blind.
        if scout is not None:
            w, h = map_info.size   # "unpacking": w gets the width, h the height
            # The mirror of our start: same distance from the far edges.
            mirror = (w - 1 - self._spawn_pos[0], h - 1 - self._spawn_pos[1])
            center = (w // 2, h // 2)   # // divides and drops the fraction
            if not scout.has_path:   # only pick a new target once it has arrived
                target = mirror if scout.position != mirror else center
                if scout.position == center:
                    target = mirror
                scout.move_to(target)

        if not collectors:
            return

        # Same bot type, two jobs: the first collector earns, the second fights.
        economy_collector = collectors[0]
        fighter = collectors[1] if len(collectors) > 1 else None

        # --- Economy collector: the usual fetch-and-deliver loop. ---

        nearest_azn = self._nearest_azn(map_info, economy_collector.position)
        if needle is not None and economy_collector.azn > 0 \
                and (nearest_azn is None or economy_collector.azn >= 10):
            if economy_collector.position == needle.position:
                economy_collector.transfer_to(needle.position)
            else:
                economy_collector.move_to(needle.position)
        elif nearest_azn is not None:
            if economy_collector.position == nearest_azn.position:
                economy_collector.collect_from(nearest_azn.position)
            else:
                economy_collector.move_to(nearest_azn.position)

        # --- Fighter: go after the nearest enemy we can see. Shoot if it's
        # in range; otherwise walk closer. ---

        if fighter is None:
            return

        nearest_enemy = self._nearest_enemy(map_info, fighter.position)
        if nearest_enemy is None:
            # Nothing in sight: stay close to the scout, so the fighter is
            # nearby when the scout spots something.
            if scout is not None and self._manhattan(fighter.position, scout.position) > 4:
                fighter.move_to(scout.position)
            else:
                fighter.stop()
            return

        enemy_pos = nearest_enemy["position"]   # enemies are dicts: use ["key"]
        # Weapon range is a straight line (as the crow flies), not steps.
        dist = math.hypot(fighter.position[0] - enemy_pos[0], fighter.position[1] - enemy_pos[1])
        if dist <= ATTACK_RANGE:
            fighter.defend(enemy_pos)   # shoot (again next turn if it's still there)
        else:
            fighter.move_to(enemy_pos)

    @staticmethod
    def _nearest_enemy(map_info: MapInfo, from_pos: tuple[int, int]) -> EnemyInfo | None:
        """The closest enemy any of our bots can see, or None.

        math.hypot(dx, dy) is the straight-line distance (Pythagoras).
        """
        best, best_dist = None, math.inf
        for enemy in map_info.visible_enemies:
            ex, ey = enemy["position"]   # unpack the (x, y) pair
            d = math.hypot(ex - from_pos[0], ey - from_pos[1])
            if d < best_dist:
                best_dist, best = d, enemy
        return best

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
