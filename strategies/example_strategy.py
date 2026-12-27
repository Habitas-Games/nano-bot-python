"""Example 1 of 8: the starter strategy. Read this one first.

WHAT IT DOES, IN THREE STEPS
  1. Walk the NanoAI (your builder bot) to the nearest Habitas Point and
     plant a NanoNeedle on it. An empty needle scores 5 points a turn.
  2. Build ONE NanoCollector and have it carry AZN (the medicine) from
     the nearest AZN node into that needle. A needle with AZN in it
     scores 20 + 2 for every AZN inside, every turn. That's where the
     points are.
  3. With AZN to spare, plant needles on more free points (+5 each).

WHAT YOU'LL LEARN HERE
  - The shape of every strategy: one class with what_to_do_next(), which
    the game calls once a turn.
  - Giving orders: bot.move_to(), bot.build(), bot.collect_from(),
    bot.transfer_to(), bot.stop().
  - Remembering something between turns by storing it on `self`.
  - Small helper functions that answer one question each ("which bot is
    my NanoAI?", "which point is closest?").

HOW TO USE IT
  Copy this file, give the class a new name, and change it. Grow your
  strategy by adding bots and ideas, not by deleting what this one does:
  every step here is worth points. No defense and no scouting yet;
  example_strategy_v2.py adds those.

NOTES ON THE MATCH SCREEN
  Press D while watching to see what the code was thinking. bot.say()
  puts a short label over a bot, self.mark() circles a cell and
  self.line() draws a line. The game ignores them; they're just for you.
"""

# `from __future__ import annotations` lets us write types like
# `BotProxy | None` on older Pythons too. You can ignore it.
from __future__ import annotations

# `math` gives us math.inf ("infinity"), handy as a starting value when
# looking for the smallest distance.
import math

# The game's classes. You only read these; the game fills them in.
from nanobot.api.azn_node_info import AZNNodeInfo            # one AZN node
from nanobot.api.bot_proxy import BotProxy                   # one of your bots
from nanobot.api.habitas_point_info import HabitasPointInfo  # one Habitas Point
from nanobot.api.map_info import MapInfo                     # everything about the map this turn
from nanobot.api.nano_strategy import NanoStrategy           # the class every strategy extends

# Prices in AZN. Names in CAPITALS are constants: values that never change.
# Writing BUILD_NEEDLE_COST instead of 40 says what the number means.
BUILD_NEEDLE_COST = 40
BUILD_COLLECTOR_COST = 20


# `class ExampleStrategy(NanoStrategy)` means: a new kind of strategy
# that starts with everything NanoStrategy has, and adds our own code.
# The game finds this class in the file and uses it.
class ExampleStrategy(NanoStrategy):
    def __init__(self):
        """Runs once, when the match starts. Set up your memory here."""
        super().__init__()  # let NanoStrategy set itself up first (a good habit)
        # Anything stored on `self` is remembered from one turn to the next.
        # None means "nothing yet": we'll fill it in once our first needle exists.
        self.home = None  # position of our first needle: the one we feed

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        """Runs once, before turn 1: where would you like to start?"""
        return (0, 0)  # the engine moves this into our zone if needed

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Runs every turn. Look at the map, then give each bot one order.

        map_info: what you can see this turn (points, AZN nodes, your bank…).
        my_bots:  a list of your bots that are alive.
        """
        # Find our bots by type. _find_bot (at the bottom of the file) gives
        # back the bot, or None if we don't have one of that type.
        nano_ai = self._find_bot(my_bots, "NanoAI")
        collector = self._find_bot(my_bots, "NanoCollector")

        # A "list comprehension": build a list of every bot that is a
        # needle and still alive. Read it as "b, for each b in my_bots,
        # if b is a live needle".
        needles = [b for b in my_bots if b.type == "NanoNeedle" and b.is_alive]

        # The first time a needle exists, remember where it is. That's
        # the needle our collector will feed.
        if self.home is None and needles:
            self.home = needles[0].position

        # any(...) is True if at least one item matches: "is our home
        # needle still standing?" If an enemy destroyed it, this is False.
        home_alive = any(n.position == self.home for n in needles)

        # Hand each bot to its own function. Splitting the work like
        # this keeps what_to_do_next short and easy to read.
        if nano_ai is not None:
            self._run_ai(map_info, nano_ai, collector, needles)
        if collector is not None and home_alive:
            self._run_collector(map_info, collector)

    # --- NanoAI: needle first, then a collector, then more needles ---------

    def _run_ai(self, map_info, nano_ai, collector, needles) -> None:
        """Orders for the NanoAI, our builder.

        The names starting with _ are our own helpers. The game never
        calls them; we do.
        """
        # Step 2: we have a needle but no collector yet, so build one.
        if needles and collector is None:
            if map_info.azn_bank >= BUILD_COLLECTOR_COST:   # can we afford it?
                spot = self._adjacent_free(nano_ai.position, map_info)
                if spot is not None:
                    nano_ai.say("building a collector")
                    nano_ai.build("NanoCollector", spot)
                    return  # one order per bot per turn: we're done with the AI
            nano_ai.say("saving AZN")
            nano_ai.stop()
            return

        # Steps 1 and 3: go plant a needle on the closest free point.
        target_hp = self._nearest_unoccupied_hp(map_info, nano_ai.position)
        if target_hp is None:            # every point is already taken
            nano_ai.say("no free points")
            nano_ai.stop()
            return
        self.mark(target_hp.position, "next needle", "yellow")

        # A needle is built ON the point, from a cell right next to it
        # (distance 1). So: next to it? Build. Otherwise, walk there.
        if self._manhattan(nano_ai.position, target_hp.position) == 1:
            if map_info.azn_bank >= BUILD_NEEDLE_COST:
                nano_ai.build("NanoNeedle", target_hp.position)
            else:
                nano_ai.stop()  # not enough AZN yet: wait here
            return

        # Pick the free cell beside the point that's closest to us, and walk there.
        stand_pos = self._approach_pos(target_hp.position, nano_ai.position, map_info)
        if nano_ai.position != stand_pos:
            nano_ai.say("heading to a point")
            self.line(nano_ai.position, stand_pos)
            nano_ai.move_to(stand_pos)  # the game finds the path for us
        else:
            nano_ai.stop()

    # --- NanoCollector: node -> home needle, forever ------------------------

    def _run_collector(self, map_info, collector) -> None:
        """Orders for the collector: fetch AZN, bring it home, repeat."""
        node = self._nearest_azn(map_info, collector.position)
        # Deliver small loads often: a needle burns 1 AZN every 10 turns, and
        # one with any AZN in it scores 20+ a turn instead of 5. So keeping
        # it topped up beats filling it now and then.
        # f"delivering {collector.azn}" is an f-string: the part in {} is
        # replaced by the value, e.g. "delivering 5".
        if collector.azn >= 5 or (node is None and collector.azn > 0):
            collector.say(f"delivering {collector.azn}")
            # To hand AZN over, the collector stands ON the needle's cell.
            if collector.position == self.home:
                collector.transfer_to(self.home)
            else:
                collector.move_to(self.home)
        elif node is not None:
            self.mark(node.position, "", "green")
            # To collect, it stands ON the node's cell.
            if collector.position == node.position:
                collector.say("collecting")
                collector.collect_from(node.position)
            else:
                collector.say("to the AZN")
                collector.move_to(node.position)

    # --- helpers --------------------------------------------------------------
    # Small functions that each answer one question. @staticmethod means
    # the function doesn't need `self`: it only uses what you pass in.

    @staticmethod
    def _find_bot(bots: list[BotProxy], type_name: str) -> BotProxy | None:
        """The first live bot of this type, or None if there isn't one."""
        for bot in bots:
            if bot.type == type_name and bot.is_alive:
                return bot   # found it: stop looking
        return None          # went through the whole list: none

    @staticmethod
    def _nearest_unoccupied_hp(map_info: MapInfo, from_pos: tuple[int, int]) -> HabitasPointInfo | None:
        """The closest Habitas Point nobody owns yet, or None.

        The classic "find the smallest" loop: start with "nothing found,
        infinitely far", and keep whatever beats the best so far.
        """
        best, best_dist = None, math.inf
        for hp in map_info.habitas_points:
            if hp.owner_id != -1:  # -1 means free; anything else is taken
                continue           # skip to the next point
            d = abs(hp.position[0] - from_pos[0]) + abs(hp.position[1] - from_pos[1])
            if d < best_dist:
                best_dist, best = d, hp
        return best

    @staticmethod
    def _nearest_azn(map_info: MapInfo, from_pos: tuple[int, int]) -> AZNNodeInfo | None:
        """The closest AZN node that still has AZN in it, or None."""
        best, best_dist = None, math.inf
        for node in map_info.azn_nodes:
            if node.quantity <= 0:  # empty for now (it grows back slowly)
                continue
            d = abs(node.position[0] - from_pos[0]) + abs(node.position[1] - from_pos[1])
            if d < best_dist:
                best_dist, best = d, node
        return best

    @classmethod
    def _approach_pos(cls, target: tuple[int, int], from_pos: tuple[int, int],
                      map_info: MapInfo) -> tuple[int, int]:
        """The cell next to `target` (up, down, left or right) that is
        closest to `from_pos` and can be walked on.

        @classmethod is like @staticmethod, but gets `cls` (the class)
        so it can call our other helpers, like cls._manhattan.
        """
        best, best_dist = from_pos, math.inf
        # Each (dx, dy) pair is one step: right, left, down, up.
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            c = (target[0] + dx, target[1] + dy)
            # Off the edge of the map? Skip it.
            if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
                continue
            cell = map_info.get_cell(c[0], c[1])
            if cell is None or cell.is_bone:  # nobody can stand on bone
                continue
            d = cls._manhattan(c, from_pos)
            if d < best_dist:
                best_dist, best = d, c
        return best

    @staticmethod
    def _adjacent_free(pos: tuple[int, int], map_info: MapInfo) -> tuple[int, int] | None:
        """A cell right next to `pos` that isn't bone (a place to build),
        or None if every neighbour is blocked."""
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
        """Steps between two cells when you can't move diagonally:
        how far across, plus how far up or down. Named after Manhattan's
        street grid."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
