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
        here = nano_ai.position
        free = [p for p in map_info.habitas_points if p.owner_id == -1]
        if not free:
            nano_ai.stop()
            return
        target = min(free, key=lambda p: distance(here, p.position)).position
        if distance(here, target) == 1:
            if map_info.azn_bank >= 40:
                nano_ai.build("NanoNeedle", target)
        else:
            nano_ai.move_to(target)
