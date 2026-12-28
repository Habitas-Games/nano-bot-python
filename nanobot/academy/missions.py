"""The Academy: eleven missions that teach Python by playing nano-bot.

Each mission teaches one idea, on a small map, with goals the game checks
for you. The player's code lives in academy/NN_slug.py (created from the
mission's starter the first time, never committed). Required goals pass
the mission (1 star); each bonus goal adds a star.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from nanobot.academy import goals as G
from nanobot.academy.maps import build_map

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
MAPS_DIR = os.path.join(ROOT, "maps", "academy")
WORK_DIR = os.path.join(ROOT, "academy")
OPPONENTS_DIR = os.path.join(os.path.dirname(__file__), "opponents")
IDLE = os.path.join(OPPONENTS_DIR, "idle.py")

HEADER = '''from nanobot.api.nano_strategy import NanoStrategy

'''

FIND_HELPER = '''

def find(my_bots, bot_type):
    """The first living bot of this type, or None."""
    for bot in my_bots:
        if bot.type == bot_type and bot.is_alive:
            return bot
    return None


def distance(a, b):
    """Steps between two cells (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
'''

BUILD_HELPER = '''

def free_cell_next_to(bot, map_info):
    """A cell next to the bot where something can be built, or None."""
    x, y = bot.position
    taken = {p.position for p in map_info.habitas_points}
    for cell in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
        info = map_info.get_cell(*cell)
        if info is not None and not info.is_bone and cell not in taken:
            return cell
    return None
'''


@dataclass
class Mission:
    id: str
    title: str
    concept: str              # what it teaches, a few words
    story: str                # one or two sentences of why
    lesson: str               # the idea, in plain words
    example: str              # a short code example for the lesson
    starter: str              # the file the player starts from
    art: str                  # the map, drawn as text
    required: list
    bonus: list
    hints: list
    max_turns: int = 300
    starting_azn: int = 150
    azn: int = 40
    hazards: list = field(default_factory=list)
    opponent: str = IDLE
    opponent_name: str = "sleeping rival"
    seed: int = 7
    target_labels: dict = field(default_factory=dict)
    book_file: str = ""       # set by book_mission(): play this file instead, save no progress

    @property
    def number(self) -> int:
        """The mission's number (0 for a book-only playground)."""
        first = self.id.split("_")[0]
        return int(first) if first.isdigit() else 0

    @property
    def heading(self) -> str:
        return f"MISSION {self.number}" if self.number else "BOOK PLAYGROUND"

    @property
    def map_path(self) -> str:
        return os.path.join(MAPS_DIR, f"{self.id}.json")

    @property
    def work_path(self) -> str:
        if self.book_file:
            return self.book_file
        return os.path.join(WORK_DIR, f"{self.id}.py")

    def map_json(self) -> tuple[dict, dict]:
        return build_map(f"Academy {self.number}: {self.title}", self.art,
                         starting_azn=self.starting_azn, azn=self.azn, hazards=self.hazards)

    @property
    def targets(self) -> dict:
        return self.map_json()[1]

    def ensure_work_file(self) -> bool:
        """Create the player's file from the starter. True if it was created."""
        if self.book_file or os.path.exists(self.work_path):
            return False
        os.makedirs(WORK_DIR, exist_ok=True)
        with open(self.work_path, "w", encoding="utf-8") as f:
            f.write(self.starter)
        return True

    def reset_work_file(self) -> None:
        os.makedirs(WORK_DIR, exist_ok=True)
        with open(self.work_path, "w", encoding="utf-8") as f:
            f.write(self.starter)

    def tracker(self) -> G.Tracker:
        return G.Tracker(self.required, self.bonus, self.max_turns)


def _doc(n: int, title: str, body: str) -> str:
    return f'"""Academy mission {n} · {title}\n\n{body.strip()}\n\nPress Run (Ctrl+Enter) to play the mission with your code.\n"""\n\n'


# ---------------------------------------------------------------- 1

M1 = Mission(
    id="01_hello_bot",
    title="Hello, bot",
    concept="Calling a method",
    story="Your first nanobot is in the body and waiting for orders. Walk it to the glowing cell.",
    lesson=("A bot is an object: a thing with its own data and its own commands. You give a "
            "command by writing the bot's name, a dot, and the command — that's called "
            "calling a method. Positions are written as (x, y): x counts from the left, "
            "y from the top."),
    example='nano_ai.move_to((16, 3))   # walk to x=16, y=3\nnano_ai.say("on my way")',
    starter=_doc(1, "Hello, bot", """
Your NanoAI is the bot on the left. Walk it to the glowing cell at (16, 3).

Bonus stars: make it say something with nano_ai.say("..."), and draw a mark
on the target with self.mark((16, 3), "goal").
""") + HEADER + '''
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]   # my_bots is a list of your bots; [0] is the first one

        # Your code goes here. Remove the # at the start of the next line:
        # nano_ai.move_to((16, 3))
''',
    art="""
####################
#..................#
#..................#
#.A.............1..#
#..................#
#..................#
####################
""",
    required=[G.Reach((16, 3), "Walk your NanoAI to the glowing cell")],
    bonus=[G.Said('Make it talk: nano_ai.say("…")'),
           G.Marked((16, 3), 'Mark the target: self.mark((16, 3), "goal")')],
    hints=[
        "Delete the # in front of nano_ai.move_to((16, 3)) — lines starting with # are notes Python ignores.",
        "Each command goes on its own line, indented like the line above it (8 spaces here).",
        'For the bonus: nano_ai.say("hello") on one line, self.mark((16, 3), "goal") on another.',
    ],
    max_turns=120,
    target_labels={"1": "goal"},
)

# ---------------------------------------------------------------- 2

M2 = Mission(
    id="02_waypoints",
    title="Waypoints",
    concept="Lists, indexes and memory",
    story="Sample three spots in this chamber before the medicine arrives.",
    lesson=("A list holds several values in order: WAYPOINTS[0] is the first, WAYPOINTS[1] the "
            "second. Your code runs again every turn, so to remember something between turns "
            "store it on self — self.next_stop keeps its value from one turn to the next. "
            "if runs a line only when something is true; == asks \"are these equal?\"."),
    example=("if nano_ai.position == target:\n    self.next_stop = self.next_stop + 1\n"
             "self.line(nano_ai.position, target)   # draw where it's going"),
    starter=_doc(2, "Waypoints", """
Visit all three numbered cells. Right now the bot goes to the first one and stops:
when it gets there, move on to the next waypoint in the list.

Bonus stars: draw a line from the bot to where it's going with self.line(a, b),
and finish by turn 65.
""") + HEADER + '''WAYPOINTS = [(4, 2), (17, 2), (10, 8)]


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.next_stop = 0   # which waypoint we're heading to: 0, 1 or 2

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = WAYPOINTS[self.next_stop]

        # Your code: if the bot is standing on the target, add 1 to self.next_stop.
        # Careful: there is no WAYPOINTS[3], so don't go past 2.

        nano_ai.move_to(target)
''',
    art="""
######################
#....................#
#...1............2...#
#....................#
#.......######.......#
#.A.....######.......#
#.......######.......#
#....................#
#.........3..........#
#....................#
######################
""",
    required=[G.VisitAll([(4, 2), (17, 2), (10, 8)], "Visit all three waypoints")],
    bonus=[G.Lined("Draw the route: self.line(nano_ai.position, target)"),
           G.By(G.VisitAll([(4, 2), (17, 2), (10, 8)], ""), 65, "Visit all three by turn 65")],
    hints=[
        "Inside what_to_do_next, before move_to: if nano_ai.position == target:",
        "Under the if, indented 4 more spaces: self.next_stop = self.next_stop + 1",
        "After changing self.next_stop, pick the new target: target = WAYPOINTS[self.next_stop]. "
        "Only move on while self.next_stop < 2.",
        "Turn 65 is tight: when you reach a waypoint, pick the next target straight away "
        "(target = WAYPOINTS[self.next_stop]) so the bot doesn't lose a turn standing still.",
    ],
    max_turns=200,
    target_labels={"1": "1", "2": "2", "3": "3"},
)

# ---------------------------------------------------------------- 3

M3 = Mission(
    id="03_plant_a_needle",
    title="Plant a needle",
    concept="if / else and arithmetic",
    story="This is the receptor site. A NanoNeedle planted on it starts delivering the medicine.",
    lesson=("A NanoAI builds on a cell exactly one step away — not under itself. So each turn "
            "your code asks a question: am I next to the point yet? If yes, build. If not, keep "
            "walking. distance = abs(x - px) + abs(y - py) counts the steps; abs() drops the "
            "minus sign."),
    example=('if distance == 1:\n    nano_ai.build("NanoNeedle", point)\nelse:\n'
             '    nano_ai.move_to(point)'),
    starter=_doc(3, "Plant a needle", """
Walk to the Habitas Point and build a NanoNeedle on it. You have exactly enough
AZN (40) for one needle.

Bonus stars: no failed builds (only build from one step away), and plant it by turn 30.
""") + HEADER + '''
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        point = map_info.habitas_points[0].position   # (x, y) of the Habitas Point

        x, y = nano_ai.position
        px, py = point
        distance = abs(x - px) + abs(y - py)   # steps between the bot and the point

        # Your code:
        #   if the distance is 1, build a "NanoNeedle" on the point
        #   otherwise, move towards the point
''',
    art="""
####################
#..................#
#..................#
#..................#
#.A............H...#
#..................#
#..................#
#..................#
####################
""",
    required=[G.OwnPoint((15, 4), "Plant a NanoNeedle on the Habitas Point")],
    bonus=[G.NoFailedBuilds(), G.By(G.OwnPoint((15, 4)), 30, "Plant it by turn 30")],
    hints=[
        "Start with: if distance == 1:  and on the next line, indented: nano_ai.build(\"NanoNeedle\", point)",
        "Then: else:  and indented under it: nano_ai.move_to(point)",
        "If the bot walks onto the point, the distance is 0 and building there fails. "
        "Checking distance == 1 every turn builds just before that happens.",
    ],
    max_turns=150,
    starting_azn=40,
)

# ---------------------------------------------------------------- 4

M4 = Mission(
    id="04_the_nearest_one",
    title="The nearest one",
    concept="for loops and functions",
    story="Four receptor sites, AZN for one needle. Every turn spent walking is medicine not delivered.",
    lesson=("A for loop runs the same lines once for each item in a list. To find the nearest "
            "point, keep the best one so far and replace it whenever the loop finds a closer one. "
            "A function (def) gives a piece of code a name so you can use it again: distance(a, b)."),
    example=("best = None\nfor point in map_info.habitas_points:\n"
             "    if best is None or distance(here, point.position) < distance(here, best.position):\n"
             "        best = point"),
    starter=_doc(4, "The nearest one", """
You have AZN for one needle. Find the Habitas Point closest to your NanoAI and
plant the needle there. The first point in the list is not the closest one.

Bonus stars: no failed builds, and plant it by turn 15.
""") + HEADER + '''
def distance(a, b):
    """Steps between two cells (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        here = nano_ai.position

        best = map_info.habitas_points[0]   # change this: loop over all the points
        # for point in map_info.habitas_points:
        #     ...

        self.mark(best.position, "chosen")
        if distance(here, best.position) == 1:
            nano_ai.build("NanoNeedle", best.position)
        else:
            nano_ai.move_to(best.position)
''',
    art="""
##########################
#........................#
#..H.....................#
#...................H....#
#........................#
#........A...............#
#........................#
#...........H............#
#........................#
#.....................H..#
#........................#
##########################
""",
    required=[G.OwnPoint((12, 7), "Plant your only needle on the nearest point")],
    bonus=[G.NoFailedBuilds(), G.By(G.OwnPoint((12, 7)), 15, "Plant it by turn 15")],
    hints=[
        "Start with best = None, then for point in map_info.habitas_points:",
        "Inside the loop: if best is None or distance(here, point.position) < distance(here, best.position):  then best = point",
        "The loop has to finish before you use best, so the build/move lines stay outside it (less indented).",
    ],
    max_turns=150,
    starting_azn=40,
)

# ---------------------------------------------------------------- 5

M5 = Mission(
    id="05_carry_the_dose",
    title="Carry the dose",
    concept="State: remembering what a bot is doing",
    story="An empty needle barely works. Fill it with AZN and it delivers four times as much.",
    lesson=("A NanoCollector carries up to 20 AZN. It collects standing on an AZN node and "
            "unloads standing on the needle, 5 a turn. If it heads home the moment it has "
            "anything, it makes many short trips. Better: remember its job in a variable "
            "(\"collecting\" or \"delivering\") and only switch when it's full or empty."),
    example=('if self.job == "collecting" and collector.azn == 20:\n    self.job = "delivering"\n'
             'if self.job == "delivering" and collector.azn == 0:\n    self.job = "collecting"'),
    starter=_doc(5, "Carry the dose", """
The needle and the collector are built for you. Your job: the collector.
Go to the AZN node and collect, then carry it to the needle and transfer it.
Both only work while standing on the cell.

Bonus stars: deliver 60 AZN by turn 160, and get the needle to 80 AZN
(it burns 1 AZN every 10 turns, so keep the deliveries coming).
""") + HEADER + FIND_HELPER + BUILD_HELPER + '''

class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.job = "collecting"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        collector = find(my_bots, "NanoCollector")
        point = map_info.habitas_points[0].position
        node = map_info.azn_nodes[0].position

        # Done for you: plant the needle, then build a collector.
        if needle is None:
            if distance(nano_ai.position, point) == 1:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
            return
        if collector is None:
            spot = free_cell_next_to(nano_ai, map_info)
            if spot is not None:
                nano_ai.build("NanoCollector", spot)
            return

        # Your code: the collector's job.
        #   collecting: stand on the node, then collector.collect_from(node)
        #   delivering: stand on the needle, then collector.transfer_to(point)
        collector.say(self.job)
''',
    art="""
######################
#....................#
#....................#
#..A....H............#
#....................#
#..............*.....#
#....................#
#....................#
######################
""",
    required=[G.Delivered(20, "Deliver 20 AZN into the needle")],
    bonus=[G.By(G.Delivered(60), 160, "Deliver 60 AZN by turn 160"),
           G.PointAzn(80, "Get the needle to 80 AZN")],
    hints=[
        "When it's collecting: if collector.position != node: collector.move_to(node)  else: collector.collect_from(node)",
        "Delivering is the same shape with point and transfer_to.",
        "Switch jobs only when full (collector.azn == 20) or empty (collector.azn == 0) — that's what self.job remembers.",
    ],
    max_turns=300,
    starting_azn=60,
    azn=200,
)

# ---------------------------------------------------------------- 6

M6 = Mission(
    id="06_production_line",
    title="Production line",
    concept="Working with many objects",
    story="One collector can't keep up. Three can — if they don't all crowd the same node.",
    lesson=("A list comprehension builds a list in one line: "
            "[b for b in my_bots if b.type == \"NanoCollector\"] is every collector. Give each "
            "collector its own job and its own node by keeping them in a dictionary keyed by the "
            "bot's id: self.jobs[collector.id]."),
    example=('collectors = [b for b in my_bots if b.type == "NanoCollector"]\n'
             'for i, c in enumerate(collectors):\n    node = nodes[i % len(nodes)]'),
    starter=_doc(6, "Production line", """
Build three collectors and keep the needle fed from all three AZN nodes.
You start with 100 AZN: one needle and three collectors.

Bonus stars: deliver the 100 AZN by turn 110, and no failed builds.
""") + HEADER + FIND_HELPER + BUILD_HELPER + '''

class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.jobs = {}   # collector id -> "collecting" or "delivering"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        point = map_info.habitas_points[0].position
        nodes = [n.position for n in map_info.azn_nodes]
        collectors = [b for b in my_bots if b.type == "NanoCollector"]

        if needle is None:
            if distance(nano_ai.position, point) == 1:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
            return

        # Your code, part 1: build collectors until you have three.

        # Your code, part 2: run every collector, each on its own node.
        for i, collector in enumerate(collectors):
            node = nodes[i % len(nodes)]
            self.run_collector(collector, node, point)

    def run_collector(self, collector, node, point):
        job = self.jobs.get(collector.id, "collecting")
        # Your code: the same job as mission 5, for this one collector.
        self.jobs[collector.id] = job
''',
    art="""
##########################
#........................#
#..*..................*..#
#........................#
#........................#
#..A........H............#
#........................#
#........................#
#...........*............#
#........................#
##########################
""",
    required=[G.HaveBots("NanoCollector", 3, "Have three collectors working"),
              G.Delivered(100, "Deliver 100 AZN into the needle")],
    bonus=[G.By(G.Delivered(100), 110, "Deliver 100 AZN by turn 110"), G.NoFailedBuilds()],
    hints=[
        "Part 1: if len(collectors) < 3 and map_info.azn_bank >= 20: find a free cell next to the AI and build a \"NanoCollector\" there.",
        "Part 2 is mission 5 again, but read and write the job with job = self.jobs.get(...) and self.jobs[collector.id] = job.",
        "No failed builds: the AI may be standing next to the needle. free_cell_next_to() already skips the point.",
    ],
    max_turns=400,
    starting_azn=100,
    azn=200,
)

# ---------------------------------------------------------------- 7

M7 = Mission(
    id="07_spread_out",
    title="Spread out",
    concept="Choosing from what's left",
    story="Five sites, enough AZN for all of them. Take them in a sensible order.",
    lesson=("map_info.habitas_points tells you who owns each point: owner_id is -1 when it's "
            "free. Filter the free ones with a list comprehension, then pick the nearest — "
            "min() with key= does that in one line. Check map_info.azn_bank before building so "
            "you never ask for something you can't afford."),
    example=("free = [p for p in map_info.habitas_points if p.owner_id == -1]\n"
             "if free:\n    target = min(free, key=lambda p: distance(here, p.position))"),
    starter=_doc(7, "Spread out", """
Plant needles on Habitas Points: at least four, all five for a bonus star.
You have 200 AZN — exactly five needles.

Bonus stars: hold all five, and no failed builds.
""") + HEADER + FIND_HELPER + '''

class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        here = nano_ai.position

        # Your code: pick the nearest free point (owner_id == -1),
        # walk next to it and build a NanoNeedle, then do the next one.
''',
    art="""
##############################
#............................#
#..H.....................H...#
#............................#
#.........######.............#
#.........#....#.............#
#..A......#....#......H......#
#.........#....#.............#
#.........##..##.............#
#............................#
#....H.................H.....#
#............................#
##############################
""",
    required=[G.OwnPoints(4, "Hold four Habitas Points")],
    bonus=[G.OwnPoints(5, "Hold all five"), G.NoFailedBuilds()],
    hints=[
        "free = [p for p in map_info.habitas_points if p.owner_id == -1]  — then stop if the list is empty.",
        "target = min(free, key=lambda p: distance(here, p.position)) picks the closest free one.",
        "Then the mission 3 pattern: build when the distance is 1, otherwise move_to the target. "
        "Each turn picks again, so the next point is chosen as soon as one is taken.",
    ],
    max_turns=400,
    starting_azn=200,
)

# ---------------------------------------------------------------- 8

M8 = Mission(
    id="08_immune_patrol",
    title="Immune patrol",
    concept="Reading the world, waiting your turn",
    story="An immune cell patrols the passage between the AZN and your needle. It attacks anything close.",
    lesson=("map_info.hazards lists the immune cells your bots can see, each with a position "
            "and hp. Before crossing, check how close the nearest one is and wait (bot.stop()) "
            "if it's too near. Or fight back: a collector can attack a cell within 12 steps "
            "with collector.defend(position)."),
    example=("for hazard in map_info.hazards:\n    if distance(collector.position, hazard[\"position\"]) < 4:\n"
             "        danger = True"),
    starter=_doc(8, "Immune patrol", """
Same job as mission 5 — but an immune cell patrols the corridor. Get 40 AZN into
the needle. Each hazard in map_info.hazards is a dictionary:
hazard["position"], hazard["hp"].

Bonus stars: lose no bots, and deliver 100 AZN.
""") + HEADER + FIND_HELPER + BUILD_HELPER + '''

class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.job = "collecting"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        collector = find(my_bots, "NanoCollector")
        point = map_info.habitas_points[0].position
        node = map_info.azn_nodes[0].position

        if needle is None:
            if distance(nano_ai.position, point) == 1:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
            return
        if collector is None:
            spot = free_cell_next_to(nano_ai, map_info)
            if spot is not None and map_info.azn_bank >= 20:
                nano_ai.build("NanoCollector", spot)
            return

        for hazard in map_info.hazards:
            self.mark(hazard["position"], "danger", "red")

        # Your code: run the collector like in mission 5, but stay safe.
''',
    art="""
##########################
#....#..........#........#
#....#..........#........#
#.A..#..........#........#
#....######..#######.....#
#..H.....................#
#....######..#######.....#
#....#..........#........#
#....#..........#.....*..#
#....#..........#........#
##########################
""",
    required=[G.Delivered(40, "Deliver 40 AZN into the needle")],
    bonus=[G.NoLosses(), G.Delivered(100)],
    hints=[
        "Work out danger first: is any hazard within 4 steps of the collector?",
        "If it's dangerous and the collector is carrying AZN, you could wait with collector.stop() — or attack: collector.defend(hazard[\"position\"]).",
        "The immune cell has 60 hp; a collector does 1–5 damage a turn from up to 12 steps away. Attacking from range is safe.",
    ],
    max_turns=650,
    starting_azn=60,
    azn=200,
    hazards=[{"path": [[11, 2], [11, 8]], "hp": 60, "damage": 8, "range": 1.5, "move_every": 2}],
)

# ---------------------------------------------------------------- 9

M9 = Mission(
    id="09_fog_of_war",
    title="Fog of war",
    concept="Exploring and remembering",
    story="A rival protocol is hiding somewhere in this tissue. Your NanoAI only sees 5 cells around it.",
    lesson=("map_info.visible_enemies lists only the enemies one of your bots can see right now. "
            "To find something you can't see, you search: walk a route that passes near every "
            "part of the map. A for loop can build that route for you. When the enemy shows up, "
            "remember where it was in self, so you still know after it's out of sight."),
    example=("route = []\nfor y in range(3, 25, 9):\n    route.append((3, y))\n    route.append((56, y))\n\n"
             "for enemy in map_info.visible_enemies:\n    if enemy[\"type\"] == \"NanoAI\":\n"
             "        self.found = enemy[\"position\"]"),
    starter=_doc(9, "Fog of war", """
Find the rival's NanoAI and mark it with self.mark(position, "found").
Your NanoAI only sees 5 cells around it, so walk a route that covers the map.
Each enemy in map_info.visible_enemies is a dictionary: enemy["type"], enemy["position"].

Bonus stars: find it by turn 450, and no errors in your code.
""") + HEADER + FIND_HELPER + '''
ROUTE = [(10, 3), (50, 3)]   # add more stops — or build the list with a for loop


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.found = None
        self.stop_index = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")

        # Your code: look through map_info.visible_enemies for the NanoAI,
        # remember its position in self.found, and mark it every turn.

        # The route, like mission 2: move on when you reach a stop.
        if nano_ai.position == ROUTE[self.stop_index] and self.stop_index < len(ROUTE) - 1:
            self.stop_index = self.stop_index + 1
        nano_ai.move_to(ROUTE[self.stop_index])
''',
    art="""
############################################################
#..........................................................#
#.A........:::::::::.......................................#
#..........:::::::::.......%%%%%%%%........................#
#..........:::::::::.......%%%%%%%%..........######........#
#..........................%%%%%%%%..........#....#........#
#...............######.....%%%%%%%%..........#....#........#
#...............#....#.......................#....#........#
#...............#....#.......................######........#
#...............######.....................................#
#..........................................................#
#.......%%%%%%%%%%..........::::::::::.....................#
#.......%%%%%%%%%%..........::::::::::.......%%%%%%%%%.....#
#.......%%%%%%%%%%..........::::::::::.......%%%%%%%%%.....#
#..........................................................#
#.......................######.............................#
#.......::::::::........#....#.......................::::..#
#.......::::::::........#....#.......................::::..#
#.......::::::::........######.......................::::..#
#..........................................................#
#.........................................%%%%%............#
#..................................................E.......#
#.........................................%%%%%............#
#..........................................................#
############################################################
""",
    required=[G.MarkedEnemy()],
    bonus=[G.By(G.MarkedEnemy(""), 450, "Find it by turn 450"), G.NoErrors()],
    hints=[
        "for enemy in map_info.visible_enemies:  if enemy[\"type\"] == \"NanoAI\":  self.found = enemy[\"position\"]",
        "After the loop: if self.found is not None: self.mark(self.found, \"found\")",
        "The map is 60 × 25 and you see 5 cells around you, so rows of the route should be about 9 apart.",
        "Build the route with a loop: for y in range(3, 25, 9): add (3, y) and (56, y) — and swap the order on every other row.",
    ],
    max_turns=700,
    starting_azn=0,
)

# ---------------------------------------------------------------- 10

M10 = Mission(
    id="10_hold_the_line",
    title="Hold the line",
    concept="Reacting to enemies",
    story="A rival protocol has found your needle and is sending collectors to destroy it.",
    lesson=("Collectors can fight: collector.defend(position) attacks that cell, up to 12 steps "
            "away, for 1–5 damage. Each turn, look at map_info.visible_enemies, pick a target — "
            "the closest, or the weakest (lowest \"hp\") — and attack it. A collector standing "
            "on the needle sees what's coming."),
    example=("enemies = map_info.visible_enemies\nif enemies:\n"
             "    target = min(enemies, key=lambda e: e[\"hp\"])\n    collector.defend(target[\"position\"])"),
    starter=_doc(10, "Hold the line", """
Keep your needle alive until turn 400. The rival sends raiders at it.
You start with 140 AZN: a needle and up to five collectors.

Bonus stars: destroy 4 raiders, and lose no bots.
""") + HEADER + FIND_HELPER + BUILD_HELPER + '''

class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needle = find(my_bots, "NanoNeedle")
        point = map_info.habitas_points[0].position
        collectors = [b for b in my_bots if b.type == "NanoCollector"]

        if needle is None and nano_ai is not None:
            if distance(nano_ai.position, point) == 1:
                nano_ai.build("NanoNeedle", point)
            else:
                nano_ai.move_to(point)
            return

        # Your code: build collectors (20 AZN each) and use them to defend.
        for collector in collectors:
            pass
''',
    art="""
##############################
#............................#
#............................#
#..A.....H...................#
#............................#
#............................#
#.....................E......#
#............................#
##############################
""",
    required=[G.Survive("NanoNeedle", 400, "Keep your needle alive until turn 400")],
    bonus=[G.Destroy(4, "Destroy 4 raiders"), G.NoLosses()],
    hints=[
        "Build collectors next to your AI while map_info.azn_bank >= 20 and you have fewer than five.",
        "For each collector: if map_info.visible_enemies: pick one and collector.defend(its position).",
        "Focus fire: if every collector attacks the same raider (the weakest), raiders die before they reach the needle.",
        "Collectors only see 2 cells around themselves — the AI and the needle's area are what reveal raiders. Keep the AI near the needle.",
    ],
    max_turns=400,
    starting_azn=140,
    opponent=os.path.join(OPPONENTS_DIR, "raider.py"),
    opponent_name="raiders",
)

# ---------------------------------------------------------------- 11

M11 = Mission(
    id="11_final_exam",
    title="Final exam",
    concept="Putting it all together",
    story="A real match on a real map, against the starter strategy that ships with the game.",
    lesson=("Everything at once: plant needles, feed them with collectors, take more points as "
            "AZN comes in. Start simple and add one idea at a time — save, watch, improve. The "
            "test bench (B) tries your strategy against every other one when you're done."),
    example="# needles first, then collectors, then more needles —\n# missions 3 to 7 are all in here",
    starter=_doc(11, "Final exam", """
Beat the example strategy on the Marrow Junction map: a full 1500-turn match.
Use what you built in missions 3 to 7. The skeleton below plants one needle;
the rest is up to you.

Bonus stars: win by 25% or more, and no errors.
""") + HEADER + FIND_HELPER + BUILD_HELPER + '''

class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.jobs = {}

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        if nano_ai is None:
            return
        here = nano_ai.position
        free = [p for p in map_info.habitas_points if p.owner_id == -1]
        if free:
            target = min(free, key=lambda p: distance(here, p.position)).position
            if distance(here, target) == 1:
                if map_info.azn_bank >= 40:
                    nano_ai.build("NanoNeedle", target)
            else:
                nano_ai.move_to(target)

        # Your code: collectors to feed the needles (missions 5 and 6),
        # and more needles when you can afford them (mission 7).
''',
    art="",
    required=[G.Win("Win the match")],
    bonus=[G.Outscore(1.25, "Win by 25% or more"), G.NoErrors()],
    hints=[
        "Feeding one needle beats owning many empty ones: an empty needle scores 5 a turn, one with 40 AZN scores 100.",
        "Needles burn 1 AZN every 10 turns, so deliver small loads often (5 AZN) instead of waiting for a full 20.",
        "Build two or three collectors early and run them like mission 6 — each on a node near your needle.",
        "Then spend spare AZN on new needles at free points (mission 7), and send collectors to feed those too.",
        "Watch for errors: one crash costs every turn after it. The crash card shows the line.",
    ],
    max_turns=1500,
    opponent=os.path.join(ROOT, "strategies", "example_strategy.py"),
    opponent_name="example strategy",
    seed=11,
)

MISSIONS: list[Mission] = [M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11]
# Book-only playgrounds: real maps for the book's later chapters. Not in the
# Academy list; a book example opens one with "Playground: book_…".
BOOK_PLAYGROUNDS: list[Mission] = [
    Mission(
        id="book_starved_marrow",
        title="Starved Marrow",
        concept="Planning over time",
        story="A real match on the hungriest map: little AZN to start, and nodes that grow back slowly.",
        lesson=("Every 10 turns a fed needle uses up 1 AZN, and every map_info.regrow_every turns "
                "each AZN node grows back 1. Here that's every 25 turns. Plan for the AZN the map "
                "can give you over time, not just what's there at the start."),
        example="income = len(map_info.azn_nodes) / map_info.regrow_every   # AZN a turn, for everyone",
        starter="",
        art="",
        required=[G.Win("Win the match")],
        bonus=[G.Outscore(1.25, "Win by 25% or more"), G.NoErrors()],
        hints=["Read map_info.regrow_every and map_info.dose_every: they tell you how fast the body works."],
        max_turns=1500,
        opponent=os.path.join(ROOT, "strategies", "example_strategy.py"),
        opponent_name="example strategy",
        seed=11,
    ),
]

REAL_MAPS = {"11_final_exam": os.path.join(ROOT, "maps", "marrow_junction.json"),
             "book_starved_marrow": os.path.join(ROOT, "maps", "starved_marrow.json")}


def playground_of(path: str) -> str | None:
    """The mission id a book example names on its "Playground:" line, or None."""
    import re
    try:
        with open(path, encoding="utf-8") as f:
            head = f.read(4000)
    except OSError:
        return None
    found = re.search(r"^Playground:\s*(\S+)", head, re.M)
    return found.group(1) if found else None


def book_mission(path: str) -> Mission:
    """The mission a book example plays on, set to run that file.

    Raises ValueError if the file names no playground or an unknown one."""
    import dataclasses
    mission_id = playground_of(path)
    by_id = {m.id: m for m in MISSIONS + BOOK_PLAYGROUNDS}
    if mission_id not in by_id:
        raise ValueError(f"{path}: no \"Playground: <mission id>\" line naming one of "
                         + ", ".join(by_id))
    return dataclasses.replace(by_id[mission_id], book_file=os.path.abspath(path))


def map_path(m: Mission) -> str:
    return REAL_MAPS.get(m.id, m.map_path)


def by_id(mission_id: str) -> Mission | None:
    return next((m for m in MISSIONS if m.id == mission_id), None)
