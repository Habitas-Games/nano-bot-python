"""Reference solution (tests only): shoot the immune cell from range, then work."""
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
        nano_ai.stop()
        for hz in map_info.hazards:
            hx, hy = hz["position"]
            cx, cy = collector.position
            if (hx - cx) ** 2 + (hy - cy) ** 2 <= 144:
                collector.defend(hz["position"])
                return
            if distance(collector.position, hz["position"]) < 4:
                collector.stop()
                return
        self.job = run_collector(collector, self.job, node, point)
