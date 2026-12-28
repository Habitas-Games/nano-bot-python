"""THE STARTER STRATEGY: read this first, then make it yours.

This file plays a whole match and uses every kind of bot, so you can start
from something that works and change one thing at a time. Every bot has
its own section below: what it is for, when it is worth its cost, and the
orders it understands.

-------------------------------------------------------------------------
THE PROBLEM TO SOLVE
-------------------------------------------------------------------------
You are the medicine. Two teams of nanobots are injected into a body.
Somewhere in the tissue are HABITAS POINTS: the places where medicine
does its work. Plant a NanoNeedle on a point and it scores every turn:

    a needle with no AZN in it ......  5 points a turn
    a needle with AZN in it ......... 20 points a turn, plus 2 for every
                                      AZN stored in it (up to 100 AZN)

AZN is the medicine. It sits in AZN NODES (green) around the map.
Collectors fetch it and hand it to your needles. A needle uses up 1 AZN
every 10 turns, so it must keep being fed. Nodes slowly grow back.

The match lasts 1500 turns. The team with the most points at the end wins.

-------------------------------------------------------------------------
WHAT YOU START WITH
-------------------------------------------------------------------------
* One NanoAI (your commander) at your injection point. It is the only
  bot that can build others. If it dies, you can never build again.
* AZN in the bank (map_info.azn_bank): 150 on most maps. Building costs
  AZN from the bank. To refill the bank, a bot carrying AZN hands it
  over at one of your injection points (where you started, or one an
  IP Creator opened).
* You can see the whole map's tissue, and most points and nodes. Some
  maps hide a few: you only learn about those once one of your bots
  gets close enough to see them. Enemies are only seen when your bots
  are close to them (see "scan" below).

-------------------------------------------------------------------------
HOW A TURN WORKS
-------------------------------------------------------------------------
Every turn the game calls what_to_do_next(map_info, my_bots) once.
You give each bot ONE order (move_to, collect_from, transfer_to, defend,
build, ...). If you give a bot two orders, the last one counts.
Moving into thicker tissue takes more turns per step; a bot that is
still on its way keeps going until it gets there.

-------------------------------------------------------------------------
HOW TO MAKE IT YOURS
-------------------------------------------------------------------------
1. Copy this file to a new name in strategies/, e.g. strategies/mine.py.
2. Change the class name below (StarterStrategy) to your own.
3. Change one thing (the SHOPPING LIST is a good first one), play a
   match, and watch what happens. Then the next thing.
Run it:   ./run.sh   then pick your file in New match.
Test it:  python run_bench.py strategies/mine.py
"""
from __future__ import annotations

from nanobot.api.azn_node_info import AZNNodeInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.habitas_point_info import HabitasPointInfo
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.types import BuildableType, Position

# =========================================================================
# THE SHOPPING LIST: what your NanoAI builds, in order.
# =========================================================================
# The NanoAI works down this list. A line counts as done while you have
# that many of that bot alive, so a bot that gets destroyed is rebuilt.
# Put a line in, take one out, move one up: that is the easiest way to
# give your team a different character.
SHOPPING_LIST: list[BuildableType] = [
    "NanoCollector",     # 1st collector: AZN starts flowing
    "NanoNeedle",        # 1st needle: start scoring
    "NanoExplorer",      # a scout: finds hidden points and nodes
    "NanoCollector",     # 2nd collector
    "NanoNeedle",        # 2nd needle
    "NanoExplorer",      # a lookout: stands watch so collectors can see raiders
    "NanoCollector",     # 3rd collector
    "NanoNeedle",        # 3rd needle
    "NanoContainer",     # a big carrier for the needle furthest from AZN
    "NanoCollector",     # 4th collector
    "NanoNeedle",        # 4th needle
    "NanoBlocker",       # a roadblock on the way to your needles
    "NanoCollector",     # 5th collector
    "NanoNeedle",        # 5th needle
    "NanoIPCreator",     # a second bank, near AZN far from home
    "NanoCollector",     # 6th collector
    "NanoNeedle",        # 6th needle
    "NanoCollector",     # 7th collector
    "NanoNeedle",        # 7th needle
]

# What each bot costs (the same numbers as data/bot_types.json).
COST = {"NanoCollector": 20, "NanoNeedle": 40, "NanoExplorer": 15, "NanoContainer": 25,
        "NanoBlocker": 20, "NanoWall": 25, "NanoIPCreator": 30}

# =========================================================================
# KNOBS: numbers that change how the team plays. Try changing one.
# =========================================================================
FULL = 20               # a collector heads off to deliver once it carries this much
NODE_MINIMUM = 5        # skip a node with less AZN than this (not worth the walk)
NEEDLE_TARGET = 60      # feed needles up to this much before banking the rest
RESERVE = 20            # keep this much in the bank, so a lost collector can be rebuilt
LONG_HAUL = 20          # a needle this many steps from any node gets the Container
SCOUTING = True         # False: explorers only stand watch, nobody explores
SHOOT_BACK = True       # collectors shoot armed enemies in range (instead of working)
USE_WALLS = True        # the NanoAI drops a wall between itself and a shooter
DANGER = 12             # how close (in cells) an enemy shooter counts as danger
BRAVERY = 4             # plant on a point up to this many steps nearer the enemy
                        # than home (0 = only points closer to home, 99 = anywhere)
RALLY = 20              # a raider this close to our needles or NanoAI: collectors
                        # within this distance of it go and fight it together
SHOW_INPUTS = True      # print what map_info and my_bots hold on turn 1


class StarterStrategy(NanoStrategy):
    """One team. The game makes one of these at the start of a match and
    calls what_to_do_next on it every turn, so anything you store on self
    (self.something = ...) is still there next turn."""

    def __init__(self) -> None:
        self.home: Position | None = None          # where the NanoAI started
        self.banks: list[Position] = []            # cells where AZN can be banked
        self.enemy_home: Position | None = None    # our guess: the mirror of home
        self.scout_targets: list[Position] = []    # places the Explorer still has to see
        self.last_position: dict[int, Position] = {}
        self.stuck: dict[int, int] = {}            # turns a bot hasn't moved
        self.ip_target: Position | None = None     # where the IP Creator opens its bank
        self.job: dict[int, str] = {}              # each carrier's job: "collect" or "deliver"
        self.drop_off: dict[int, Position] = {}    # where each carrier is taking its load
        self.last_raid = -1000                     # last turn a raider came near our bots

    # ---------------------------------------------------------------------
    # THE INPUTS: what the game gives you every turn
    # ---------------------------------------------------------------------
    # map_info (one object, rebuilt every turn):
    #   map_info.turn             this turn's number, 1 to 1500
    #   map_info.size             (width, height) of the map in cells
    #   map_info.azn_bank         AZN you can spend on building right now
    #   map_info.habitas_points   list of points you know about. Each has
    #                               .position  (x, y)
    #                               .owner_id  -1 = free, else the team holding it
    #                               .azn_stored  AZN in the needle on it
    #   map_info.azn_nodes        list of nodes you know about. Each has
    #                               .position, .quantity (AZN left in it),
    #                               .max_quantity (it grows back up to this)
    #   map_info.visible_enemies  enemies your bots can see right now. Each is
    #                               a dict: e["id"], e["type"], e["position"], e["hp"]
    #   map_info.hazards          white cells your bots can see (same shape)
    #   map_info.dose_every       a needle uses 1 AZN every this many turns
    #   map_info.regrow_every     a node grows back 1 AZN every this many turns
    #   map_info.bonus_hold_all   extra points a turn for holding every point
    #   map_info.get_cell(x, y)   the tissue at a cell: .density, .is_bone
    #
    # my_bots (a list of your living bots). Each bot has
    #   bot.id          a number that never changes
    #   bot.type        "NanoAI", "NanoCollector", "NanoNeedle", ...
    #   bot.position    (x, y): x counts right, y counts down
    #   bot.azn         AZN it carries
    #   bot.hp, bot.max_hp   health now, and when undamaged
    #   bot.is_moving   True while it is between two cells
    #   bot.has_path    True while it is still on its way somewhere
    # and takes orders:
    #   bot.move_to((x, y))        walk there (the game finds the way)
    #   bot.collect_from((x, y))   take AZN from the node it stands on
    #   bot.transfer_to((x, y))    hand AZN to the bot on that cell, or to
    #                              the bank if it stands on an injection point
    #   bot.defend((x, y))         shoot at an enemy there (collectors only)
    #   bot.build("NanoNeedle", (x, y))   the NanoAI builds on a cell next to it
    #   bot.open_ip()              an IP Creator opens a bank where it stands
    #   bot.say("hi")              a speech bubble, to see what it is thinking

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Called every turn. Gives each bot its order, one kind at a time."""
        ai = first(my_bots, "NanoAI")
        if self.home is None and ai is not None:
            self.remember_the_start(map_info, ai)
            if SHOW_INPUTS:
                show_inputs(map_info, my_bots)
        self.notice_stuck_bots(my_bots)
        if any(in_range(b.position, e["position"], 20) for b in my_bots
               for e in map_info.visible_enemies if e["type"] == "NanoCollector"):
            self.last_raid = map_info.turn

        needles = of_type(my_bots, "NanoNeedle")
        if ai is not None:
            self.run_nano_ai(ai, map_info, my_bots, needles)
        for number, collector in enumerate(of_type(my_bots, "NanoCollector")):
            self.run_collector(collector, number, map_info, my_bots, needles)
        explorers = of_type(my_bots, "NanoExplorer")
        for number, explorer in enumerate(explorers):
            raided = map_info.turn - self.last_raid < 200
            lookout = not SCOUTING or (number == 0 and (len(explorers) > 1 or not self.scout_targets or raided))
            self.run_explorer(explorer, lookout, map_info, needles)
        for container in of_type(my_bots, "NanoContainer"):
            self.run_container(container, map_info, needles)
        for blocker in of_type(my_bots, "NanoBlocker"):
            self.run_blocker(blocker, map_info, needles)
        for ip_creator in of_type(my_bots, "NanoIPCreator"):
            self.run_ip_creator(ip_creator, map_info)
        # NanoNeedle and NanoWall take no orders: they just stand there.

    # ---------------------------------------------------------------------
    # NanoAI: your commander. 20 HP, sees 5 cells. Free (you start with it).
    # ---------------------------------------------------------------------
    # The only bot that can build, and only on a cell right next to it.
    # Lose it and your team can never grow again, so it stays near home
    # unless it is on its way to plant a needle.
    def run_nano_ai(self, ai: BotProxy, map_info: MapInfo, my_bots: list[BotProxy],
                    needles: list[BotProxy]) -> None:
        shooter = closest_enemy(ai.position, map_info, ("NanoCollector",))
        if shooter and in_range(ai.position, shooter, DANGER):
            # NanoWall: 100 HP, 25 AZN, crumbles after 50 turns. It stops
            # enemies walking through and blocks every shot through its
            # cell. Worth it in a raid, a waste in peacetime. One is enough.
            wall = cell_towards(ai.position, shooter, map_info)
            walls = [w.position for w in of_type(my_bots, "NanoWall")]
            if USE_WALLS and wall is not None and wall not in walls \
                    and map_info.azn_bank >= COST["NanoWall"]:
                ai.build("NanoWall", wall)
                ai.say("wall!")
            elif self.home is not None:
                # Run to the safe place furthest from the shooter.
                places = [self.home] + self.banks + [n.position for n in needles]
                safe = max(places, key=lambda p: distance(p, shooter))
                if ai.position != safe:
                    ai.move_to(safe)
                ai.say("retreat!")
            return

        wanted = self.next_purchase(my_bots, map_info)
        if wanted is None:
            self.stay_safe(ai, needles, map_info)
            return
        if wanted == "NanoNeedle":
            self.plant_needle(ai, map_info, needles)
        elif map_info.azn_bank >= COST[wanted]:
            spot = free_cell_next_to(ai.position, map_info)
            if spot is not None:
                ai.build(wanted, spot)
        else:
            ai.say(f"saving for {wanted[4:]}")
            self.stay_safe(ai, needles, map_info)

    def next_purchase(self, my_bots: list[BotProxy], map_info: MapInfo) -> BuildableType | None:
        """The first line of the shopping list we don't have yet."""
        seen: dict[str, int] = {}
        for wanted in SHOPPING_LIST:
            seen[wanted] = seen.get(wanted, 0) + 1
            if len(of_type(my_bots, wanted)) >= seen[wanted]:
                continue                                   # this line is done
            if wanted == "NanoNeedle" and not self.safe_points(map_info):
                continue                                   # nowhere to plant one
            return wanted
        return None

    def safe_points(self, map_info: MapInfo) -> list[Position]:
        """Free points on our side of the map (see BRAVERY)."""
        if self.home is None or self.enemy_home is None:
            return free_points(map_info)
        return [p for p in free_points(map_info)
                if distance(p, self.home) < distance(p, self.enemy_home) + BRAVERY]

    def plant_needle(self, ai: BotProxy, map_info: MapInfo, needles: list[BotProxy]) -> None:
        """Walk next to the closest free point, then build a needle on it."""
        point = closest(ai.position, self.safe_points(map_info))
        if point is None:
            return
        if map_info.azn_bank < COST["NanoNeedle"]:
            ai.say("saving for Needle")              # wait somewhere safe, not out there
            self.stay_safe(ai, needles, map_info)
            return
        if distance(ai.position, point) == 1:
            ai.build("NanoNeedle", point)
            return
        beside = free_cell_next_to(point, map_info, near=ai.position)
        if beside is not None and ai.position != beside:
            ai.move_to(beside)

    def stay_safe(self, ai: BotProxy, needles: list[BotProxy], map_info: MapInfo) -> None:
        """Nothing to do: wait by the needle closest to home, out of the
        way of white cells."""
        if self.home is None:
            return
        spot = closest(self.home, [n.position for n in needles]) or self.home
        white_cell = closest(spot, [h["position"] for h in map_info.hazards])
        if white_cell and distance(spot, white_cell) <= 4:
            spot = self.home
        if distance(ai.position, spot) > 2:
            ai.move_to(spot)

    # ---------------------------------------------------------------------
    # NanoCollector: the worker. 50 HP, carries 20 AZN, 20 to build.
    # ---------------------------------------------------------------------
    # Fetches AZN from nodes and hands it to needles; when the needles are
    # fed, it takes AZN home to the bank so the NanoAI can build more. It is
    # also the only bot with a gun: it can shoot anything within 12 cells
    # (1 to 5 damage a shot). More collectors = more AZN = more points.
    def run_collector(self, collector: BotProxy, number: int, map_info: MapInfo,
                      my_bots: list[BotProxy], needles: list[BotProxy]) -> None:
        if SHOOT_BACK:
            enemy = closest_enemy(collector.position, map_info, ("NanoCollector",))
            if enemy and in_range(collector.position, enemy, 12):     # only armed ones
                collector.defend(enemy)
                return
            raider = self.raider_near_home(map_info, my_bots)
            if raider and in_range(collector.position, raider, RALLY):
                collector.move_to(raider)      # two shooters beat one: go and help
                collector.say("rally!")
                return
            white_cell = closest(collector.position, [h["position"] for h in map_info.hazards])
            if white_cell and in_range(collector.position, white_cell, 5):
                collector.defend(white_cell)          # white cells can be shot too
                return
        if self.next_job(collector, FULL, map_info) == "deliver":
            self.deliver(collector, number, map_info, my_bots, needles)
        else:
            self.collect(collector, map_info)

    def raider_near_home(self, map_info: MapInfo, my_bots: list[BotProxy]) -> Position | None:
        """An enemy collector close to one of our needles or our NanoAI."""
        precious = [b.position for b in my_bots if b.type in ("NanoNeedle", "NanoAI")]
        for e in map_info.visible_enemies:
            if e["type"] == "NanoCollector" and any(in_range(e["position"], p, RALLY) for p in precious):
                return e["position"]
        return None

    def next_job(self, carrier: BotProxy, full: int, map_info: MapInfo) -> str:
        """Collect until full, then deliver until empty: a carrier sticks
        to its job, so it doesn't change its mind halfway there."""
        job = self.job.get(carrier.id, "collect")
        if job == "collect" and (carrier.azn >= full or (carrier.azn > 0 and not rich_nodes(map_info))):
            job = "deliver"
        elif job == "deliver" and carrier.azn == 0:
            job = "collect"
            self.drop_off.pop(carrier.id, None)     # next load: choose again
        self.job[carrier.id] = job
        return job

    def collect(self, carrier: BotProxy, map_info: MapInfo) -> None:
        """Go to the nearest node worth it and collect. Standing on a node
        that still has AZN, keep collecting even if it's running low."""
        here = [n for n in map_info.azn_nodes if n.position == carrier.position and n.quantity > 0]
        node = here[0].position if here else closest(carrier.position, rich_nodes(map_info))
        if node is not None:
            go_and_do(carrier, node, carrier.collect_from)

    def deliver(self, carrier: BotProxy, number: int, map_info: MapInfo,
                my_bots: list[BotProxy], needles: list[BotProxy]) -> None:
        """Feed the hungriest needle, or bank it if the needles are fed
        (or if the NanoAI is waiting for AZN to build). The choice is made
        once per load and kept: changing its mind on the way, a carrier
        would walk back and forth and never arrive."""
        place = self.drop_off.get(carrier.id)
        still_there = place in self.banks or any(n.position == place for n in needles)
        if place is None or not still_there:
            hungry = [n for n in needles if n.azn < NEEDLE_TARGET]
            wants = self.next_purchase(my_bots, map_info)
            waiting = wants is not None and map_info.azn_bank < COST[wants]
            broke = map_info.azn_bank < RESERVE
            if hungry and not ((waiting or broke) and number == 0 and self.banks):
                place = min(hungry, key=lambda n: (n.azn, distance(carrier.position, n.position))).position
            elif self.banks:
                place = closest(carrier.position, self.banks)
            else:
                return
            self.drop_off[carrier.id] = place
        go_and_do(carrier, place, carrier.transfer_to)

    # ---------------------------------------------------------------------
    # NanoExplorer: the scout. 20 HP, sees 30 cells, 15 to build.
    # ---------------------------------------------------------------------
    # Fast: thick tissue doesn't slow it down. Everything it sees, your
    # whole team knows: hidden points and nodes, and enemies on the way.
    # Worth it on any map that hides things, and as a lookout: without
    # one, your team sees barely past its own bots, and a raider shooting
    # from 12 cells away is invisible to the collectors it is shooting.
    def run_explorer(self, explorer: BotProxy, lookout: bool, map_info: MapInfo,
                     needles: list[BotProxy]) -> None:
        # It sees 30 cells; a collector shoots 12. So it can watch a raider
        # from out of range: back off towards home, keeping it in sight.
        shooter = closest_enemy(explorer.position, map_info, ("NanoCollector",))
        if shooter and in_range(explorer.position, shooter, 15) and self.home is not None:
            explorer.move_to(self.home)
            explorer.say("too close!")
            return
        if lookout:
            # Stand watch by the needle closest to the enemy's side.
            if needles and self.enemy_home is not None:
                watch = closest(self.enemy_home, [n.position for n in needles])
                if explorer.position != watch:
                    explorer.move_to(watch)
            return
        # Hidden points and nodes only show up when a bot comes within 5
        # cells, so a place counts as looked at once the scout is close.
        self.scout_targets = [t for t in self.scout_targets if distance(explorer.position, t) > 2]
        if self.stuck.get(explorer.id, 0) > 15 and self.scout_targets:
            self.scout_targets.pop(0)                 # can't get there: skip it
            self.stuck[explorer.id] = 0
        if self.scout_targets:
            target = closest(explorer.position, self.scout_targets)
            self.scout_targets.remove(target)
            self.scout_targets.insert(0, target)
            explorer.move_to(target)
            explorer.say("scouting")
            return
        # Nothing left to see: wander towards the enemy and keep an eye on it.
        if self.enemy_home is not None and self.home is not None:
            middle = ((self.home[0] + self.enemy_home[0]) // 2, (self.home[1] + self.enemy_home[1]) // 2)
            if distance(explorer.position, middle) > 3:
                explorer.move_to(middle)

    # ---------------------------------------------------------------------
    # NanoContainer: the tanker. 60 HP, carries 60 AZN, 25 to build.
    # ---------------------------------------------------------------------
    # Collects and delivers like a collector, three times the load, no
    # gun. One trip feeds a far-away needle for a long time, so it pays
    # when a needle is far from every node (a long supply line).
    def run_container(self, container: BotProxy, map_info: MapInfo, needles: list[BotProxy]) -> None:
        far = [n for n in needles
               if all(distance(n.position, node) > LONG_HAUL for node in rich_nodes(map_info))]
        target = max(far or needles, key=lambda n: 100 - n.azn, default=None)
        node = closest(target.position if target else container.position, rich_nodes(map_info))
        if self.next_job(container, 60, map_info) == "deliver":
            if target is not None:
                go_and_do(container, target.position, container.transfer_to)
        elif node is not None:
            go_and_do(container, node, container.collect_from)

    # ---------------------------------------------------------------------
    # NanoBlocker: the roadblock. 90 HP, 20 to build. No gun.
    # ---------------------------------------------------------------------
    # Enemies crossing its cell lose 6 extra turns, and white cells slow
    # down too. Park it in a narrow passage on the way from the enemy to
    # your needles and raiders arrive late (or not at all).
    def run_blocker(self, blocker: BotProxy, map_info: MapInfo, needles: list[BotProxy]) -> None:
        if not needles or self.enemy_home is None:
            return
        needle = closest(self.enemy_home, [n.position for n in needles])
        spot = step_towards(needle, self.enemy_home, 4)       # 4 cells out, on the way
        cell = map_info.get_cell(*spot)
        if cell is not None and not cell.is_bone and blocker.position != spot:
            blocker.move_to(spot)

    # ---------------------------------------------------------------------
    # NanoIPCreator: the outpost. 20 HP, sees 30 cells, 30 to build.
    # ---------------------------------------------------------------------
    # Walks somewhere and opens a new injection point (a bank) where it
    # stands, for good; the bot itself wears out after 500 turns. Worth
    # it when the AZN is far from home: collectors bank there instead of
    # walking all the way back.
    def run_ip_creator(self, ip_creator: BotProxy, map_info: MapInfo) -> None:
        if self.ip_target is None and self.home is not None and self.enemy_home is not None:
            # The AZN furthest from home that is still on our side of the map.
            ours = [p for p in rich_nodes(map_info)
                    if distance(p, self.home) < distance(p, self.enemy_home)]
            if ours:
                self.ip_target = max(ours, key=lambda p: distance(p, self.home))
        if self.ip_target is None:
            return
        spot = free_cell_next_to(self.ip_target, map_info, near=ip_creator.position) or self.ip_target
        if ip_creator.position == spot:
            ip_creator.open_ip()
            if spot not in self.banks:
                self.banks.append(spot)
        else:
            ip_creator.move_to(spot)

    # ---------------------------------------------------------------------
    # Bookkeeping
    # ---------------------------------------------------------------------
    def remember_the_start(self, map_info: MapInfo, ai: BotProxy) -> None:
        """Turn 1: where home is, where the enemy probably is, and a list
        of places spread over the map for the Explorer to go and look at."""
        self.home = ai.position
        self.banks = [ai.position]
        width, height = map_info.size
        self.enemy_home = (width - 1 - ai.position[0], height - 1 - ai.position[1])
        step = 10                       # places 10 apart: no spot is far from one
        # Count the places from our own corner, so both teams get the
        # same route (Amber's is Cyan's, turned around).
        flip_x = self.home[0] >= width // 2
        flip_y = self.home[1] >= height // 2
        for grid_y in range(step // 2, height, step):
            for grid_x in range(step // 2, width, step):
                x = width - 1 - grid_x if flip_x else grid_x
                y = height - 1 - grid_y if flip_y else grid_y
                cell = map_info.get_cell(x, y)
                if cell is not None and not cell.is_bone:
                    self.scout_targets.append((x, y))

    def notice_stuck_bots(self, my_bots: list[BotProxy]) -> None:
        for bot in my_bots:
            if self.last_position.get(bot.id) == bot.position and not bot.is_moving:
                self.stuck[bot.id] = self.stuck.get(bot.id, 0) + 1
            else:
                self.stuck[bot.id] = 0
            self.last_position[bot.id] = bot.position


# =========================================================================
# HELPERS: small tools the methods above use. No strategy in here.
# =========================================================================
def first(my_bots: list[BotProxy], bot_type: str) -> BotProxy | None:
    """The first living bot of this type, or None."""
    return next((b for b in my_bots if b.type == bot_type), None)


def of_type(my_bots: list[BotProxy], bot_type: str) -> list[BotProxy]:
    """All your living bots of this type."""
    return [b for b in my_bots if b.type == bot_type]


def distance(a: Position, b: Position) -> int:
    """Steps between two cells, going across and down (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def in_range(a: Position, b: Position, cells: float) -> bool:
    """True if b is within this many cells of a in a straight line,
    the way the game measures sight and shooting range."""
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 <= cells * cells


def closest(here: Position, places: list[Position]) -> Position | None:
    """The place closest to here, or None if the list is empty."""
    return min(places, key=lambda p: distance(here, p), default=None)


def free_points(map_info: MapInfo) -> list[Position]:
    """Points you know about with nobody's needle on them."""
    return [p.position for p in map_info.habitas_points if p.owner_id == -1]


def rich_nodes(map_info: MapInfo) -> list[Position]:
    """Nodes with enough AZN left to be worth the walk."""
    return [n.position for n in map_info.azn_nodes if n.quantity >= NODE_MINIMUM]


def closest_enemy(here: Position, map_info: MapInfo, types: tuple[str, ...] = ()) -> Position | None:
    """The nearest enemy your team can see (only these types, if given)."""
    seen = [e["position"] for e in map_info.visible_enemies if not types or e["type"] in types]
    return closest(here, seen)


def go_and_do(bot: BotProxy, place: Position, order) -> None:
    """Walk to the place; once there, give the order (collect or transfer)."""
    if bot.position == place:
        order(place)
    else:
        bot.move_to(place)


def free_cell_next_to(spot: Position, map_info: MapInfo, near: Position | None = None) -> Position | None:
    """A cell beside spot that isn't bone (the one closest to near, if given)."""
    width, height = map_info.size
    cells = []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = spot[0] + dx, spot[1] + dy
        cell = map_info.get_cell(x, y) if 0 <= x < width and 0 <= y < height else None
        if cell is not None and not cell.is_bone:
            cells.append((x, y))
    if near is not None:
        return closest(near, cells)
    return cells[0] if cells else None


def cell_towards(here: Position, there: Position, map_info: MapInfo) -> Position | None:
    """The cell next to here in the direction of there (for a wall)."""
    dx, dy = there[0] - here[0], there[1] - here[1]
    step = (here[0] + (dx > 0) - (dx < 0), here[1]) if abs(dx) >= abs(dy) \
        else (here[0], here[1] + (dy > 0) - (dy < 0))
    cell = map_info.get_cell(*step)
    return step if cell is not None and not cell.is_bone else None


def step_towards(start: Position, goal: Position, steps: int) -> Position:
    """A cell `steps` cells from start, heading straight for goal."""
    dx, dy = goal[0] - start[0], goal[1] - start[1]
    length = max(1, abs(dx) + abs(dy))
    k = min(1.0, steps / length)
    return (round(start[0] + dx * k), round(start[1] + dy * k))


def show_inputs(map_info: MapInfo, my_bots: list[BotProxy]) -> None:
    """Turn 1: print what the game gave us (shown in the match's output)."""
    print(f"map {map_info.size[0]}x{map_info.size[1]}, bank {map_info.azn_bank} AZN, "
          f"{len(map_info.habitas_points)} points and {len(map_info.azn_nodes)} nodes known")
    print(f"my bots: {my_bots}")
    print(f"needles use 1 AZN every {map_info.dose_every} turns; "
          f"nodes grow back 1 every {map_info.regrow_every} turns")
