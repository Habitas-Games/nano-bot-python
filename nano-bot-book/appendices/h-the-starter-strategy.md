# Appendix H · The starter strategy: a whole swarm to make your own
<!-- nav -->
[← G · The whole game](g-the-whole-game.md) · [Contents](../README.md)
<!-- /nav -->

In the chapters you built strategies one idea at a time. On a full-size
map you need all of those ideas at once: an economy, needles, scouts,
defence. Writing that from an empty file is a lot to ask.

So nano-bot ships one ready-made: `strategies/starter.py`. It uses all
eight kinds of bot, it explains every input it reads, and it beats every
example strategy that comes with the game in most matches. It is meant
to be **copied and changed**, not admired.

```bash
cp strategies/starter.py strategies/my_strategy.py
./run.sh --play strategies/my_strategy.py --vs strategies/example_combat.py
```

On Windows:

```bat
copy strategies\starter.py strategies\my_strategy.py
run --play strategies/my_strategy.py --vs strategies/example_combat.py
```

(Or copy the file in VS Code or your file manager: right-click
`starter.py` → *Copy*, *Paste*, and rename the copy `my_strategy.py`.)

---

## The problem it solves

Two swarms are injected into the same body. Each team starts with one
**NanoAI** (free, the only bot that can build) and some AZN in the bank
(150 on most maps, 80 on Starved Marrow). Points come from **NanoNeedles**
planted on **Habitas Points**: an empty needle makes 5 points a turn, a fed
one 20 + 2 for every AZN inside it. After 1500 turns, the higher score
wins. Wipe out every enemy bot and you win at once.

So the whole game is a loop:

1. Build workers (collectors).
2. Workers bring AZN from the nodes.
3. AZN goes into the bank, to build more, or into needles, to score more.
4. Don't lose it all to a raid.

The starter does all four, every turn.

---

## How it is laid out

Open the file. From top to bottom:

| Part | What it is |
|---|---|
| The big comment at the top | The game in a few paragraphs: the problem, what you start with, how a turn works |
| `SHOPPING_LIST` | What the NanoAI builds, in order |
| The knobs | Numbers and switches that change how it plays |
| `what_to_do_next` | One turn: look, then give every bot an order |
| `run_nano_ai`, `run_collector`, `run_explorer`… | One method per kind of bot |
| Helpers at the bottom | `distance`, `closest`, `free_points`, `rich_nodes`… |

> **Big idea.** Each kind of bot has **its own method**. If you want your
> explorers to behave differently, you only need to read `run_explorer`.
> You don't have to understand the whole file to change one part of it.

---

## What it sees: the inputs

On turn 1 the starter prints what `map_info` and `my_bots` hold (that's
`SHOW_INPUTS = True`). Read that printout once. It's the clearest way to
learn what your code gets. Pause the match on turn 1 and look at the
**What your code did** panel: the printout is under `print()`.

| Input | What it is | How the starter uses it |
|---|---|---|
| `map_info.turn` | which turn it is | Waits before the first scouting trip; notices stuck bots |
| `map_info.azn_bank` | AZN you can spend | Builds the next item on the shopping list when it can afford it, and keeps `RESERVE` back |
| `map_info.habitas_points` | the points you know about | Picks free, safe ones for new needles |
| `map_info.azn_nodes` | the AZN nodes you know about | Sends collectors to the closest with at least `NODE_MINIMUM` |
| `map_info.visible_enemies` | enemy bots your swarm can see now | Shoots back, runs away, rallies the collectors |
| `map_info.hazards` | immune cells you can see | Shoots them if they come too close |
| `map_info.get_cell(x, y)` | one cell of the map | Finds a free cell to build on |
| `my_bots` | every bot you own | Split by type: one method for each |

> **Heads up.** Some maps **hide** points and nodes. A hidden one is not
> in `habitas_points` or `azn_nodes` until one of your bots has been
> within 5 cells of it. That's why the starter sends an explorer out to
> look. On a map with hidden things, the lists can get longer during the
> match.

---

## What each bot does

**NanoAI** (your commander, free). Builds the next thing on the shopping
list. To plant a needle it walks next to a free point; if it can't afford
one yet, it waits somewhere safe. If a shooter comes within `DANGER`
cells, it builds one wall between itself and the shooter
(`USE_WALLS`) and walks away from it. Lose the NanoAI and you can never
build again, so it plays it safe.

**NanoCollector** (20 AZN, your workers). Each one has a job: *collect*
or *deliver*. It sticks with its job until it's done, so it doesn't change
its mind every turn. Collecting means walking to the closest node worth
the trip. Delivering means feeding the hungriest needle up to
`NEEDLE_TARGET`, or banking the AZN if every needle is full. Collectors
are also your only soldiers: with `SHOOT_BACK`, any armed enemy within 12
cells gets shot, and if a raider comes within `RALLY` cells of home, they
all go to fight it.

**NanoNeedle** (40 AZN). Never moves. It scores. The starter's only job
for it is to keep it fed.

**NanoExplorer** (15 AZN, sees 30 cells). The first one is a **scout**: it
visits the map in a grid of stops 10 cells apart, which finds hidden
points and nodes. The second is a **lookout**: it stands near your needles
so your collectors can see a raider coming from far away. If an armed
enemy gets close, an explorer backs off home.

**NanoContainer** (25 AZN, carries 60). A big carrier for needles that are
far from any node (more than `LONG_HAUL` steps). One trip does the work
of three collector trips.

**NanoBlocker** (20 AZN). Stands 4 cells from your first needle, on the
side the enemy will come from. Enemies walking through it lose time.

**NanoIPCreator** (30 AZN). Walks to the richest node on your side and
opens a new injection point there. AZN delivered there goes into the bank
without the long walk home.

**NanoWall** (25 AZN). Never on the shopping list: the NanoAI builds one
only when a shooter shows up, as cover.

---

## Make it yours: the knobs

Change one knob, run a few matches, and look. Here are good first
experiments. Before each one, **guess** what will happen.

> **Try it.** Set `SCOUTING = False`. Now nobody explores. Play it on
> **Bone Maze** and on **Marrow Junction**. On which map does it hurt?
> (Look at the map card on the New match screen: one of them hides
> things.)

> **Try it.** Set `BRAVERY = 0`. The NanoAI now only plants on points
> nearer your side than the enemy's. Play it against
> `example_combat.py`. Do you lose fewer needles? Do you score more or
> less?

> **Try it.** Move `"NanoContainer"` to the front of `SHOPPING_LIST`, and
> play **Spinal Canal**, where the rich AZN is far from home.

> **Try it.** Set `SHOOT_BACK = False`. Watch a match against
> `example_combat.py` in the Lab. How long do your collectors last?

> **Try it.** Lower `NEEDLE_TARGET` to 20. More AZN goes into the bank
> instead of the needles. Does building faster beat feeding more?

Once a knob isn't enough, change a method. A good first one is
`run_blocker`: where would *you* put a roadblock?

> **Challenge.** Each map has a challenge, written on its card on the
> New match screen ("The maze hides its riches", "The long haul"…).
> Pick one map and change the starter until it wins there more often
> than before. Use the test bench to measure it
> (`.venv/bin/python run_bench.py strategies/my_strategy.py --maps "maps/bone*.json"`;
> on Windows `.venv\Scripts\python` in place of `.venv/bin/python`;
> see Appendix G).

---

## How the maps are tested with it

The game's own map checker uses the starter too. It makes four copies
with different knobs: an **economy** (no scouting, no walls), a **scout**
(explores early, plants anywhere), a **hauler** (containers and injection
points), and a **turtle** (blockers, walls, plants only at home). It plays
them against each other and against a raider on every map, hundreds of
times, to check that each map really plays the way its card says: for
example, that the scout wins on Bone Maze and the turtle survives the
storm. So the knobs aren't just for fun: each one really changes which
maps you win.

---

## Words to know

- *knob*: a setting at the top of a file, a name with a value, that
  changes how the code behaves without changing the code itself.
- *shopping list*: the order in which the NanoAI builds bots.
- *hidden point / hidden node*: one that only appears in your
  `map_info` once one of your bots has been within 5 cells of it.
- *lookout*: an explorer that stays near home to see raiders coming.

---

<!-- nav -->
[← G · The whole game](g-the-whole-game.md) · [Contents](../README.md)
<!-- /nav -->
