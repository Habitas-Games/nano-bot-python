"""Reference solution (tests only): needles + fed by collectors."""
from nanobot.api.nano_strategy import NanoStrategy

def find(my_bots, t):
    for b in my_bots:
        if b.type == t and b.is_alive:
            return b
    return None


def distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def free_cell_next_to(bot, map_info, avoid=()):
    x, y = bot.position
    taken = {p.position for p in map_info.habitas_points} | set(avoid)
    for cell in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
        info = map_info.get_cell(*cell)
        if info is not None and not info.is_bone and cell not in taken:
            return cell
    return None


def run_collector(bot, job, node, point):
    if job == "collecting" and (bot.azn >= 20):
        job = "delivering"
    if job == "delivering" and bot.azn == 0:
        job = "collecting"
    if job == "collecting":
        if bot.position != node:
            bot.move_to(node)
        else:
            bot.collect_from(node)
    else:
        if bot.position != point:
            bot.move_to(point)
        else:
            bot.transfer_to(point)
    return job


class S(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.jobs = {}
        self.home = None

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needles = [b for b in my_bots if b.type == "NanoNeedle" and b.is_alive]
        collectors = [b for b in my_bots if b.type == "NanoCollector" and b.is_alive]
        if needles and self.home is None:
            self.home = needles[0].position
        if nano_ai is not None:
            here = nano_ai.position
            want = 1 if len(needles) < 3 else 2
            if needles and len(collectors) < want:
                if map_info.azn_bank >= 20:
                    spot = free_cell_next_to(nano_ai, map_info, [c.position for c in collectors])
                    if spot is not None:
                        nano_ai.build("NanoCollector", spot)
                        return
                nano_ai.stop()
            else:
                free = [p for p in map_info.habitas_points if p.owner_id == -1]
                if free and map_info.azn_bank >= 40:
                    target = min(free, key=lambda p: distance(here, p.position)).position
                    if distance(here, target) == 1:
                        nano_ai.build("NanoNeedle", target)
                    else:
                        nano_ai.move_to(target)
                else:
                    nano_ai.stop()
        if not needles:
            return
        nodes = [n.position for n in map_info.azn_nodes if n.quantity > 0]
        if not nodes:
            return
        for c in collectors:
            target = min(needles, key=lambda n: (n.azn >= 100, distance(n.position, c.position))).position                 if self.jobs.get(c.id) != "delivering" else self.jobs.get(("to", c.id), needles[0].position)
            node = min(nodes, key=lambda n: distance(n, target))
            job = self.jobs.get(c.id, "collecting")
            if job == "collecting" and c.azn >= 20:
                job = "delivering"
                self.jobs[("to", c.id)] = target
            if job == "delivering" and c.azn == 0:
                job = "collecting"
            if job == "delivering" and not any(n.position == self.jobs.get(("to", c.id)) for n in needles):
                self.jobs[("to", c.id)] = needles[0].position
            dest = self.jobs.get(("to", c.id), target)
            self.jobs[c.id] = run_collector(c, job, node, dest)
