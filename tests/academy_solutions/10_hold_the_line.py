"""Reference solution (tests only)."""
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
        if nano_ai is not None:
            guard = (point[0] + 3, point[1])
            if len(collectors) < 5 and map_info.azn_bank >= 20:
                spot = free_cell_next_to(nano_ai, map_info, [c.position for c in collectors])
                if spot is not None:
                    nano_ai.build("NanoCollector", spot)
            elif nano_ai.position != guard:
                nano_ai.move_to(guard)
            else:
                nano_ai.stop()
        enemies = map_info.visible_enemies
        for c in collectors:
            if enemies:
                target = min(enemies, key=lambda e: e["hp"])
                c.defend(target["position"])
            else:
                c.stop()
