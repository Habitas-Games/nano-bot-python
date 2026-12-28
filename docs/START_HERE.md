# Start here

New to nano-bot? This page explains the whole game in about ten minutes:
what you are trying to do, what you start with, what every bot is good
for, what makes each map different, and where to begin writing code.

## The problem in one minute

Two swarms of nanobots are injected into the same body. Each swarm is
steered by a Python program, and you write one of them. You can't steer it
once the match starts: the code is all it has.

Somewhere in the tissue are **Habitas Points**, the places where medicine
does its work. A team scores by planting a **NanoNeedle** on a point and
keeping it fed with **AZN**, the medicine:

| A needle on a point… | scores, every turn |
|---|---|
| with no AZN in it | 5 points |
| with AZN in it | 20 points, **plus 2 for every AZN stored** (up to 100 AZN) |

So one well-fed needle can make 220 points a turn. A needle uses up 1 AZN
every 10 turns, so it has to keep being fed.

AZN sits in **AZN nodes** (the green blobs) around the map. Collectors fetch
it and carry it to your needles. Nodes slowly grow back.

A match lasts **1500 turns**. Points add up over the whole match, and the
team with the bigger total wins. If one team destroys every bot of the
other, it wins on the spot.

## What you start with

- **One NanoAI**, your commander, standing at your injection point. It is
  the only bot that can build others. If it is destroyed, you can never
  build again.
- **150 AZN in the bank** (only 80 on Starved Marrow). Building a bot costs
  AZN from the bank. To refill the bank, a bot carrying AZN hands it over
  while standing on one of your **injection points**: where you started,
  or one opened later by an IP Creator.
- **A map you can mostly see.** All of the tissue, and most points and
  nodes, are on the map from turn 1. Some maps **hide** a few points and
  nodes: you only learn they exist once one of your bots gets within
  5 cells of them.
- **No idea where the enemy is.** Enemy bots and white cells only show up
  while one of your bots can see them.

## How a turn works

Every turn the game calls your `what_to_do_next(map_info, my_bots)` once.

- `map_info` is what you know: the turn number, your bank, the points and
  nodes you know about, the enemies and white cells you can see.
- `my_bots` is a list of your living bots: their type, position, health
  and the AZN they carry.

You give each bot **one order**: `move_to`, `collect_from`, `transfer_to`,
`defend` (shoot), `build`, `open_ip`, `stop`… Then the game moves
everything, resolves fights, scores the needles and starts the next turn.
Thick tissue takes several turns per step; bone can't be crossed at all.
The full list of orders is in the [Strategy API](STRATEGY_API.md).

## The bots: what each one is for

Every bot costs AZN and every bot can be destroyed. The question is never
"which bot is best?" but **"is this one worth its cost on this map, right
now?"**

**Sight** is how far a bot sees, in cells. What any of your bots sees,
your whole team knows.

### NanoAI: the commander (free, you start with it)

*20 health · sight 5 · can't carry or shoot*

The heart of your team. It builds every other bot, but only on a cell
right next to itself, so it has to walk to wherever you want a needle.
That walk is the most dangerous thing it ever does.

**Use it well:** keep it near home and near your needles. Send it out to
plant a needle, then bring it back. If a raider comes near, run, or put up
a wall.

### NanoCollector: the worker and the soldier (20 AZN)

*50 health · carries 20 AZN · takes or hands over 5 AZN a turn · sight 2 · shoots up to 12 cells, 1–5 damage*

Your income. A collector walks to a node, collects until it is full, walks
to a needle and hands the AZN over. When your needles are well fed, it
takes AZN home to the bank so your NanoAI can build more. More collectors
means more AZN, and more AZN means more points.

It is also **the only bot that can shoot**. It shoots far (12 cells) but
sees almost nothing (2 cells): a collector can be shot by a raider it
can't see. Collectors fight best in pairs, with an Explorer watching for
them.

**Worth it:** always. Every strategy is built on collectors.

### NanoNeedle: the score (40 AZN)

*150 health · holds 100 AZN · never moves*

Planted on a Habitas Point, it scores every turn. An empty needle scores
5; a fed one scores 20 + 2 for every AZN inside. That means **one more AZN
in a needle you already have is worth more than you'd think**: 50 extra
AZN in a needle is 100 extra points every turn.

**Worth it:** on every point you can keep fed and defend. A fed needle
beats two empty ones.

### NanoExplorer: the eyes (15 AZN)

*20 health · sight 30 · thick tissue doesn't slow it · can't carry or shoot*

The cheapest bot and often the most important. It does two different
jobs:

- **Lookout.** Parked near your needles, it lets your whole team see 30
  cells around it, so your collectors can see (and shoot) a raider that
  is shooting at them from 12 cells away. A team without a lookout fights
  blind.
- **Scout.** Out exploring, it finds hidden points and rich hidden nodes.
  Hidden things only show up when a bot comes within 5 cells, so someone
  has to actually go and look. It is fast, and it sees much further than
  anyone can shoot, so it can keep out of range.

**Worth it:** on nearly every map as a lookout, and on any map that
hides things (Bone Maze, Circulation, Lymph Node) as a scout.

### NanoContainer: the tanker (25 AZN)

*60 health · carries 60 AZN · takes or hands over 5 AZN a turn · can't shoot*

A collector with three times the load and no gun. On a short trip that
makes little difference; on a long one it's everything, because one trip
carries what would take a collector three.

**Worth it:** when your needles are far from the AZN, a long supply
line. Spinal Canal is built around this.

### NanoIPCreator: the outpost (30 AZN)

*20 health · sight 30 · wears out after 500 turns*

It walks somewhere and **opens a new injection point** where it stands.
That's a new bank: carriers can hand AZN in there instead of walking all
the way home. The bot wears out after 500 turns, but the bank stays for
the rest of the match.

**Worth it:** when the AZN is far from home and you need it in the bank to
build. It doesn't help a team that feeds its needles directly.

### NanoBlocker: the roadblock (20 AZN)

*90 health · can't shoot*

Enemies that walk through its cell lose 6 extra turns, and white cells
are slowed too. In open ground, raiders just walk around it. In a narrow
passage, nobody can.

**Worth it:** in a narrow passage on the way from the enemy to your
needles, like the valves of Heart Chambers.

### NanoWall: the shield (25 AZN)

*100 health · crumbles after 50 turns*

A wall stops enemies walking through its cell and **blocks every shot
that would pass through it**. Built between a raider and whatever it is
shooting, it buys the time your collectors need to shoot back.

**Worth it:** in a raid, right when it happens. A wall built in peacetime
crumbles before anything hits it.

## The maps: eight bodies, eight puzzles

Every map is a mirror: both teams get the same map, turned around. Each
one has a **script**, the challenge it was designed around, and the
project checks that the maps really play that way (see
[Map design](MAP_DESIGN.md)). You can read each map's story on the New
match screen.

| Map | The challenge | What usually wins |
|---|---|---|
| **Bone Maze** | *The maze hides its riches.* Each side has a hidden point and a rich hidden node out in the outer corridors. | Exploring. Bone walls block shots, so raiders struggle. |
| **Circulation** | *The hidden heart.* The middle point and four rich nodes are hidden. | Rock, paper, scissors: explorers beat builders, a raider beats explorers, a dug-in defence beats the raider. |
| **Heart Chambers** | *The side chambers.* Four chambers joined by narrow valves; two belong to nobody. | Going out and taking a side chamber. Hiding in your own chamber loses. |
| **Immune Storm** | *The storm.* White cells patrol the middle, around the richest nodes. | Holding your ground near home with a lookout and walls. |
| **Lymph Node** | *The expansion race.* Seven points, little AZN in each node, a bonus for holding all of them, rich nodes hidden in the lobes. | Growing fast. Fighting wastes time. |
| **Marrow Junction** | *Open ground.* Nothing hidden, wide open space. | Fighting pays here. Can you defend? |
| **Spinal Canal** | *The long haul.* The rich AZN is in the middle; the bases and most points are at the ends. | Patience and a lookout: raiders arrive too late, and every load is a long walk. |
| **Starved Marrow** | *Hunger.* Little AZN, slow regrowth, 80 to start. | Finding every scrap. There's no AZN to waste on war. |

## Where to start writing code

1. **Read [`strategies/starter.py`](https://github.com/Habitas-Games/nano-bot-python/blob/master/strategies/starter.py).** It plays
   a whole match with every kind of bot, and every bot has its own
   section explaining what it does. It beats every example strategy that
   ships with the game in most matches.
2. **Copy it**, e.g. `cp strategies/starter.py strategies/mine.py` (Windows: `copy strategies\starter.py strategies\mine.py`), and
   rename the class inside.
3. **Change one thing.** The *shopping list* near the top says what your
   NanoAI builds and in what order. The *knobs* below it change how the
   team plays (how bold it is, whether it explores, when it shoots).
4. **Play it** (`./run.sh`, on Windows `run`, then New match) and watch what happens. Then
   **test it** against everything on every map:
   `python run_bench.py strategies/mine.py`.

New to programming? The [book](https://github.com/Habitas-Games/nano-bot-python/blob/master/nano-bot-book/README.md) and the
in-game **Academy** start from zero. Already code? The
[tutorial](TUTORIAL.md) builds a competitive strategy step by step, and
the [Strategy API](STRATEGY_API.md) lists everything on one page.
