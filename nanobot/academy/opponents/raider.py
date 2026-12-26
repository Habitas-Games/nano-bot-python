"""Academy opponent for "Hold the line": builds collectors in waves and
sends them at the player's needle. It knows where the needle is (Habitas
ownership is public) and attacks it from range when it gets close."""
from nanobot.api.nano_strategy import NanoStrategy

WAVES = {20: 2, 120: 2, 220: 3}   # turn -> raiders to build


class Raider(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.to_build = 0

    def what_to_do_next(self, map_info, my_bots):
        self.to_build += WAVES.get(map_info.turn, 0)
        ai = next((b for b in my_bots if b.type == "NanoAI"), None)
        target = next((p.position for p in map_info.habitas_points if p.owner_id == 0), None)
        if ai is not None:
            if self.to_build and map_info.azn_bank >= 20:
                x, y = ai.position
                for cell in [(x - 1, y), (x, y - 1), (x, y + 1), (x + 1, y)]:
                    info = map_info.get_cell(*cell)
                    if info is not None and not info.is_bone and \
                            not any(b.position == cell for b in my_bots):
                        ai.build("NanoCollector", cell)
                        self.to_build -= 1
                        break
            else:
                ai.stop()
        for bot in my_bots:
            if bot.type != "NanoCollector" or target is None:
                continue
            dx, dy = bot.position[0] - target[0], bot.position[1] - target[1]
            if dx * dx + dy * dy <= 16:          # 4 cells: close enough to shoot
                bot.defend(target)
            else:
                bot.move_to(target)
