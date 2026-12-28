"""Chapter 17 · Is it better? Prove it. · Challenge answer

Playground: 11_final_exam
Stars: 3
Run it:  ./run.sh --book nano-bot-book/code/answers/ch17_challenge.py
Windows: run --book nano-bot-book/code/answers/ch17_challenge.py

What happens: Chapter 17's defend.py plus a spotter. After the first
needle and its two collectors, the NanoAI builds a NanoExplorer, which
stands halfway between our first needle and the middle of the map and
watches. Now the collectors can see what to shoot.
"""
from nanobot.api.nano_strategy import NanoStrategy



def find(my_bots, bot_type):
    """The first living bot of this type, or None if there isn't one."""
    for bot in my_bots:
        if bot.type == bot_type and bot.is_alive:
            return bot
    return None


def distance(a, b):
    """Steps between two cells, going across and down (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def free_cell_next_to(bot, map_info):
    """A cell next to the bot where something can be built, or None.
    Skips bone, and skips Habitas Points (those are for needles)."""
    x, y = bot.position
    points = [site.position for site in map_info.habitas_points]
    for cell in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
        info = map_info.get_cell(cell[0], cell[1])
        if info is not None and not info.is_bone and cell not in points:
            return cell
    return None


NEEDLE_COST = 40
COLLECTOR_COST = 20
EXPLORER_COST = 15
COLLECTORS_PER_NEEDLE = 2
MAX_NEEDLES = 2
FULL = 20                                # deliver once it carries this much
SHOOT_RANGE = 12                         # how far a collector can shoot
NODE_MINIMUM = 5                         # skip nodes with less than this in them


# ---------------------------------------------------------- small helpers

def nearest(here, places):
    """The place (a position) closest to here, or None if there are none."""
    best = None
    for place in places:
        if best is None or distance(here, place) < distance(here, best):
            best = place
    return best


def plant_needle(builder, point):
    """Walk next to the point and plant a needle on it."""
    if distance(builder.position, point) == 1:
        builder.build("NanoNeedle", point)
    else:
        builder.move_to(point)


def do_job(collector, job, node, needle):
    """Chapter 9's collector, for one collector and one turn. Gives back its job."""
    if job == "collecting" and collector.azn >= FULL:
        job = "delivering"
    elif job == "delivering" and collector.azn == 0:
        job = "collecting"

    if job == "collecting":
        if collector.position == node:
            collector.collect_from(node)
        else:
            collector.move_to(node)
    else:
        if collector.position == needle:
            collector.transfer_to(needle)
        else:
            collector.move_to(needle)
    return job


def weakest_enemy(enemies):
    """The enemy with the least hp left, or None if there are none."""
    best = None
    for enemy in enemies:
        if best is None or enemy["hp"] < best["hp"]:
            best = enemy
    return best


# ---------------------------------------------------------- the strategy

class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.jobs = {}                   # collector id -> its job
        self.target = None               # the point the NanoAI is heading for
        self.home = None                 # our first needle

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needles = [bot.position for bot in my_bots if bot.type == "NanoNeedle"]
        collectors = [bot for bot in my_bots if bot.type == "NanoCollector"]

        explorer = find(my_bots, "NanoExplorer")
        if self.home is None and len(needles) > 0:
            self.home = needles[0]
        if explorer is not None and self.home is not None:
            self.run_spotter(explorer, map_info)
        if nano_ai is not None:
            self.run_builder(nano_ai, needles, collectors, explorer, map_info)
        self.run_collectors(collectors, needles, map_info)

    # ------------------------------------------------- piece 1: the builder

    def run_spotter(self, explorer, map_info):
        """Stand between our first needle and the middle of the map, and look."""
        width, height = map_info.size
        middle = (width // 2, height // 2)
        spot = ((self.home[0] + middle[0]) // 2, (self.home[1] + middle[1]) // 2)
        explorer.move_to(spot)
        explorer.say("watching")

    def run_builder(self, nano_ai, needles, collectors, explorer, map_info):
        free = [site.position for site in map_info.habitas_points if site.owner_id == -1]
        if self.target not in free:                      # chosen point gone? choose again
            self.target = nearest(nano_ai.position, free)

        wants_needle = len(needles) == 0 or (
            len(collectors) >= COLLECTORS_PER_NEEDLE * len(needles) and len(needles) < MAX_NEEDLES)

        if explorer is None and len(collectors) >= COLLECTORS_PER_NEEDLE and len(needles) >= 1:
            if map_info.azn_bank >= EXPLORER_COST:
                spot = free_cell_next_to(nano_ai, map_info)
                if spot is not None:
                    nano_ai.build("NanoExplorer", spot)
                    nano_ai.say("building a spotter")
                    return

        if wants_needle:
            if self.target is not None and map_info.azn_bank >= NEEDLE_COST:
                plant_needle(nano_ai, self.target)
                nano_ai.say("planting")
            else:
                nano_ai.stop()
            return

        if map_info.azn_bank >= COLLECTOR_COST:
            spot = free_cell_next_to(nano_ai, map_info)
            if spot is not None:
                nano_ai.build("NanoCollector", spot)
                nano_ai.say("building a collector")
                return
        nano_ai.stop()

    # ------------------------------------------------- piece 2: the collectors

    def run_collectors(self, collectors, needles, map_info):
        if len(needles) == 0:
            return
        # Only nodes worth the trip. (Chapter 16 tells the story of this line.)
        nodes = [node.position for node in map_info.azn_nodes if node.quantity >= NODE_MINIMUM]
        number = 0
        for collector in collectors:
            close = [e for e in map_info.visible_enemies
                     if True and distance(collector.position, e["position"]) <= SHOOT_RANGE]
            target = weakest_enemy(close)
            if target is not None:                         # danger first (Chapter 12)
                collector.defend(target["position"])
                collector.say("defending")
                number = number + 1
                continue
            needle = needles[number % len(needles)]        # share them out
            node = nearest(needle, nodes)
            number = number + 1
            if node is None:
                collector.stop()
                continue
            job = self.jobs.get(collector.id, "collecting")
            job = do_job(collector, job, node, needle)
            self.jobs[collector.id] = job
            collector.say(job)
