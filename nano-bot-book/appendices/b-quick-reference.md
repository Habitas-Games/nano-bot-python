# Appendix B · nano-bot quick reference
<!-- nav -->
[← A · Python cheat sheet](a-python-cheat-sheet.md) · [Contents](../README.md) · [C · Words to know →](c-words-to-know.md)
<!-- /nav -->

Everything your code can use, on a few pages. The game's **Toolbox**
shows the same list while you write.

![The eight nanobots, Cyan and Amber](../images/bots-roster.png)

## The bots

| Bot | Cost | Health | What it does |
|---|---|---|---|
| **NanoAI** | free (you start with it) | 20 | The leader. The **only** bot that can build. If it's destroyed, you can never build again. |
| **NanoCollector** | 20 | 50 | Collects AZN from nodes (up to 20), delivers it, and is the only bot that can **shoot** (range 12). |
| **NanoContainer** | 25 | 60 | Carries up to 60 AZN, for long supply chains. Can't shoot. |
| **NanoNeedle** | 40 | 150 | Planted **on** a Habitas Point, it scores points every turn. Can't move. Holds up to 100 AZN. |
| **NanoExplorer** | 15 | 20 | A fast scout that sees 30 cells around it. Can't collect, shoot or build. |
| **NanoIPCreator** | 30 | 20 | Opens a new injection point where it stands. Lasts 500 turns. |
| **NanoBlocker** | 20 | 90 | A roadblock: slows enemies that pass. |
| **NanoWall** | 25 | 100 | Blocks enemy movement **and** shots. Crumbles after 50 turns. |

## Your two methods

```python
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def __init__(self):                              # optional: once, before turn 1
        super().__init__()
        self.memory = 0

    def choose_injection_point(self, map_info):      # optional: once, where you start
        return (0, 0)

    def what_to_do_next(self, map_info, my_bots):    # every turn
        ...
```

## A bot: facts

| You write | You get |
|---|---|
| `bot.type` | `"NanoAI"`, `"NanoCollector"`, … |
| `bot.position` | where it stands, `(x, y)` |
| `bot.azn` | AZN it's carrying |
| `bot.hp`, `bot.max_hp` | health now, and full health |
| `bot.is_alive` | `True` or `False` |
| `bot.id` | its number, different for every bot |

## A bot: orders (one per bot per turn; the last one wins)

| You write | It… |
|---|---|
| `bot.move_to((x, y))` | takes one step towards that cell |
| `bot.stop()` | stands still this turn |
| `bot.say("text")` | shows a speech bubble (32 letters) |
| `nano_ai.build("NanoNeedle", (x, y))` | builds, on a cell **exactly 1 step** away. NanoAI only. |
| `collector.collect_from(node)` | collects 5 AZN, standing **on** the node |
| `collector.transfer_to(point)` | hands over 5 AZN, standing **on** the needle (or in your start zone, into the bank) |
| `collector.defend((x, y))` | shoots at that cell, range 12. Collectors only. |
| `ip_creator.open_ip()` | opens a new injection point here |
| `bot.self_destruct()` | destroys the bot |

## The map: `map_info`

| You write | You get |
|---|---|
| `map_info.turn` | which turn it is |
| `map_info.size` | `(width, height)` |
| `map_info.azn_bank` | AZN your team can spend on building |
| `map_info.habitas_points` | list of points: `.position`, `.owner_id` (`-1` = free), `.azn_stored` |
| `map_info.azn_nodes` | list of AZN nodes: `.position`, `.quantity`, `.max_quantity` |
| `map_info.visible_enemies` | enemies you can see: `enemy["position"]`, `enemy["type"]`, `enemy["hp"]` |
| `map_info.hazards` | immune cells you can see: `hazard["position"]`, `hazard["hp"]` |
| `map_info.get_cell(x, y)` | that cell: `.is_bone`, `.density` (or `None` off the map) |

**Who sees what.** `visible_enemies` and `hazards` only list what one of
your bots can see right now. What one bot sees, all your bots know. The
NanoAI sees 5 cells around it, a NanoExplorer or NanoIPCreator 30, every
other bot 2.

**Hidden points and nodes.** Some maps hide some points and nodes. A
hidden one isn't in `habitas_points` or `azn_nodes` until one of your
bots has been within 5 cells of it; after that your team knows it for
the rest of the match.

## Notes for you (never change the match)

| You write | It draws |
|---|---|
| `self.mark((x, y), "label", "yellow")` | a ring on a cell |
| `self.line(a, b, "green")` | a line between two cells |

Colours: `team`, `red`, `green`, `blue`, `yellow`, `white`, `pink`, `cyan`, `amber`.

## Scoring

- A needle with no AZN: **5** points a turn.
- A needle with AZN: **20 + 2 × AZN** points a turn (100 AZN: 220).
- A needle burns 1 AZN every 10 turns, so keep feeding it.
- AZN nodes grow back slowly, up to where they started.
- Highest total after 1500 turns wins. Lose every bot and you lose.

The complete reference, with every detail, is
[`docs/STRATEGY_API.md`](../../docs/STRATEGY_API.md).

---

<!-- nav -->
[← A · Python cheat sheet](a-python-cheat-sheet.md) · [Contents](../README.md) · [C · Words to know →](c-words-to-know.md)
<!-- /nav -->
