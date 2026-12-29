# nano-bot

A turn-based AI programming competition set inside a simulated human body.

![A match in progress](assets/screens/match.jpg)

Website: https://habitas-games.github.io/nano-bot-python/ · en español: https://habitas-games.github.io/nano-bot-python/es/

This repository is named `nano-bot-python` because it is the
**Python + pygame-ce port** of the [nano-bot](../nano-bot) Godot project, for
the same reasons documented in that project's
`docs/versioning/v0.0.3/analysis.md`: Godot/GDScript introduced friction
(class-name resolution, duplicate-function parse errors going undetected,
engine-specific patterns) that a plain Python implementation avoids.

This is a faithful port, not a redesign — the simulation rules, scoring
formulas, bot stats, and JSON map/replay formats are identical to the
Godot version. See `docs/requirements.md` for the full spec.

## What is nano-bot?

Participants write a single Python strategy file controlling a fleet of
nanobots navigating a grid of living tissue. Bots collect AZN energy
molecules, claim **Habitas Points**, and outscore the opponent over 1500
turns. The simulation runs headless at hundreds of matches per second. A
**pygame map editor** lets you design custom tissue layouts. A **pygame
replay viewer** lets you scrub through any match.

## Quick start

You need Python 3.10 or newer. From the project folder:

```bash
./run.sh            # Linux and macOS
run                 # Windows (Command Prompt; in PowerShell: .\run)
```

The first run creates a virtual environment in `.venv` and installs what
the game needs; after that it starts straight away. Any option goes after
it, for example `./run.sh --book nano-bot-book/code/ch01/first_order.py`
(Windows: `run --book nano-bot-book/code/ch01/first_order.py`).

The command-line tools use the same environment:
`.venv/bin/python run_bench.py …` on Linux and macOS,
`.venv\Scripts\python run_bench.py …` on Windows.

### Install as an app

**Windows 10 or 11**

1. [Download the ZIP](https://github.com/Habitas-Games/nano-bot-python/archive/refs/heads/master.zip), right-click it, choose **Extract All**, and put the folder where it can stay.
2. Double-click **install.bat**. If Windows says it protected your PC, click **More info**, then **Run anyway**.
3. Open **nano-bot** from the Start menu.

**Mac**

In Terminal:

```bash
curl -fsSL https://github.com/Habitas-Games/nano-bot-python/archive/master.tar.gz | tar xz && bash nano-bot-python-master/install.command
```

Then press ⌘ Space, type **nano-bot** and press Return.

**Linux**

```bash
git clone https://github.com/Habitas-Games/nano-bot-python.git
cd nano-bot-python
./install-desktop.sh
```

On Windows and Mac the installer brings its own Python and keeps everything inside
this folder (`.tools` and `.venv`). To update, do the same steps again. To take the icon away,
run `install.bat --remove` or `bash install.command --remove`; then delete the folder.

`./install-desktop.sh --remove` removes it on Linux. There the launcher runs `run.sh`, which
rebuilds the virtualenv by itself if a system Python upgrade ever breaks it.

From the main menu, **Play** (or Enter) opens the **New match** card: click
the map, Cyan or Amber card to choose a map and two strategies (the file
browser goes anywhere on disk, remembers the last folder per type, and
your last matchup comes back next time), then **Start match**. The match
plays out inside a living body: the swarms glide through the tissue,
shots, explosions and energy pickups play where they happen, and points
float up from the beacons that earned them.

- **Top:** both strategies, their scores and a tug-of-war bar.
- **Side panel** (Tab hides it): each swarm's bots by type, a score-race
  graph, a clickable play-by-play feed, and the inspector for any bot
  you click (C makes the camera follow it).
- **Bottom:** play/pause (Space), step (←/→), speed ¼×–16× (↑/↓), and a
  timeline you can click or drag, marked with lead changes ▼, kills and
  new bots.
- **At the end:** a result card with the score and stats — **Rematch**
  (R, new seed), **Watch again**, or **New match** (N).

**Watch last match** reopens the most recent match. **Map editor**
(Ctrl+S save, Ctrl+Z undo, middle-drag pans from any tool, and it warns
before discarding unsaved changes) uses the same tissue look as the game.
**Tournament** ("The Trials") runs a round-robin: add competitors as
cards, pick the arenas, and optionally play every pairing from both sides.
While it runs you see the match being played, live standings with each
strategy's recent form, a head-to-head table and a results feed; click any
result to watch its replay. It ends on a podium for the top three.

## Maps

Eight maps ship in `maps/`, all with 180° rotational symmetry so both sides
get the same map. Each one is built around a **script**, a challenge
written into the map file, and some hide points and nodes that only
appear once one of your bots comes within 5 cells:

| Map | The challenge |
|---|---|
| Bone Maze | The maze hides its riches: hidden points and nodes in the outer corridors |
| Circulation | The hidden heart: the core's point and rich nodes are hidden |
| Heart Chambers | The side chambers: two free chambers with a point and a rich node each |
| Immune Storm | The storm: white cells guard the richest nodes |
| Lymph Node | The expansion race: seven points, rich nodes hidden in the lobes |
| Marrow Junction | Open ground: the map where fighting pays |
| Spinal Canal | The long haul: rich AZN in the middle, far from home |
| Starved Marrow | Hunger: little AZN, slow regrowth, no room for a war |

`tools/check_maps.py` plays four reference styles (economy, scout,
hauler, turtle) and a raider against each other on every map and checks
each map plays the way its script says. See
[Map design](docs/MAP_DESIGN.md).

## Writing a strategy

**What is this, really?** A treatment is failing somewhere past the skin.
The medicine has to be carried molecule by molecule to receptor sites deep
in living tissue by a swarm too small and too fast to pilot — so you write
the mind it carries in, and let go. The immune system can't tell your bots
from an infection, the bloodstream runs one way, and a rival protocol is in
the same body racing you for the same sites. Full briefing:
[`docs/LORE.md`](docs/LORE.md).

**Never programmed before?** Open the **Academy** from the main menu (or press
**A**): eleven missions inside the game, each teaching one Python idea on a small
map — calling a method, lists, if/else, loops, remembering state, many bots,
exploring, fighting back — ending in a real match against the starter strategy.
You write the code in the game, next to the arena: a **Toolbox** lists everything
your code can use (click to type it), **Run** (Ctrl+Enter) plays the mission, and
a panel under your code says what it did each turn — every bot's order, why one
didn't work, what you `print()`ed, and on a crash the line and your variables'
values. The game checks your goals, gives hints when you're stuck, and explains
errors in plain words. Your mission code lives in `academy/` (not part of the repo).
Prefer reading? [`docs/learn_to_program.html`](docs/learn_to_program.html) teaches
the same ideas in eight lessons.

**Want a whole book?** [`nano-bot-book/`](nano-bot-book/README.md), *Program the
Swarm*, teaches Python from zero for kids from about 10, teenagers and adult
beginners, one idea per chapter, with bug hunts and challenges. Every example
opens on its Academy map with `./run.sh --book nano-bot-book/code/ch01/first_order.py`
(Windows: `run --book …`)
and the tests check that it earns the stars the chapter promises. All four parts
(chapters 0–19) are written: from a first order to a full strategy that beats the
example, debugging, the test bench and classes, with pictures drawn from the game, a
Python cheat sheet, a glossary, a VS Code guide, a tournament guide and notes for
teachers and parents.

**Starting your own strategy?** On the New match card, **+ New strategy** creates
`strategies/my_strategy.py` from a commented starter, opens it in your editor,
makes it Cyan and turns Live on.

**Writing it in VS Code?** Open the project folder in VS Code and accept the
recommended extensions. Type `bot.` or `map_info.` to get the list of what's
there with a line about each, hover a name for its docs, and typos like
`"NanoNedle"` get underlined before you run. **F5** opens the game on your
strategy with Live on, and breakpoints stop the match on the line. Snippets
(`nbstrategy`, `nbcollector`, `nbenemy`…) write the common pieces. Setup and
the full list: [`docs/VSCODE.md`](docs/VSCODE.md). From a terminal:
`python main.py --play strategies/my_strategy.py [--vs …] [--map …] [--seed N]`.

**Know Python already?** Follow [`docs/TUTORIAL.md`](docs/TUTORIAL.md) — four runnable
stages from "plants one needle" to a strategy that beats an aggressor,
with the measured score at every step (Stage 1 → 2 is an 8× jump;
Stage 3 goes from 2/24 to 20/24 against `example_combat`).

> **Using an AI assistant (ChatGPT, Claude, Gemini, …) to write your
> strategy?** Give it [`docs/STRATEGY_API.md`](docs/STRATEGY_API.md) —
> a single, self-contained, plain-text spec of the entire API with a
> verified working example. It's written so an LLM can't invent a
> different API (the participant guide is styled HTML meant for human
> reading, which LLMs consume poorly). Paste that file in, not a link.

New here? Read [Start here](docs/START_HERE.md) first (the game in ten
minutes), then copy the **starter strategy**: one file that uses every
bot type, explains every input in plain words, and has the main choices
pulled out as knobs at the top. It beats every example that ships with
the game in most matches.

```bash
cp strategies/starter.py strategies/my_strategy.py        # Linux and macOS
copy strategies\starter.py strategies\my_strategy.py      # Windows
```

The shorter example below shows the bare shape of a strategy:

```python
from nanobot.api.nano_strategy import NanoStrategy

class MyStrategy(NanoStrategy):
    def choose_injection_point(self, map_info):
        return (map_info.size[0] // 2, map_info.size[1] // 2)

    def what_to_do_next(self, map_info, my_bots):
        for bot in my_bots:
            if map_info.habitas_points:
                bot.move_to(map_info.habitas_points[0].position)
```

See `strategies/example_strategy_v2.py` for a fuller example that builds
a NanoCollector and a NanoNeedle, scores points, and defends the needle
against an aggressor (via the shared `ReactiveDefenseMixin` in
`nanobot/api/reactive_defense.py` — a pure economy loop with no defense
is a free kill for a bot-hunting opponent).

`strategies/` has eight examples, each a complete strategy you can run,
and after the first two, one per bot type or idea. They're explained in
plain words for people learning to program: the top of each file says
what it does and what you'll learn, and the comments walk through the
code. Read them in this order (each file names the one to read before it):

1. `example_strategy.py`: the starter: one needle and one collector.
   Explains the Python as it goes.
2. `example_strategy_v2.py`: the same, plus defense.
3. `example_explorer.py`: the NanoExplorer, which crosses any tissue
   at full speed.
4. `example_container.py`: a NanoContainer as a relay
   (collector -> container -> needle).
5. `example_ip_creator.py`: a NanoIPCreator opens a second home base
   to bank AZN closer to where it's collected.
6. `example_combat.py`: fighting: a scout spots, a collector shoots.
7. `example_defense.py`: a fortress: a lookout, walls only when attacked,
   and shooting back.
8. `example_full_roster.py`: the greedy economy: two needles, light
   defense.

The demo strategies form a **rock-paper-scissors** (48 matches per pair):
aggression (`example_combat`) beats the greedy two-needle economy
(`example_full_roster`) 45/48, which out-scores turtle defense
(`example_defense`) 39/48, which walls out aggression 39/48. No single
demo beats the whole field.

### The Lab: see, fix, retry

The match screen is also a workbench for your code:

- **Notes** — `bot.say("text")`, `self.mark(cell, "label", "color")` and
  `self.line(a, b)` are drawn over the arena (press **D**).
- **Crash cards** — an error shows the turn, the line in your file and a
  plain-language hint ("Bots don't have `moveto`. Did you mean `bot.move_to((x, y))`?");
  **Go to that turn** and **Details** (the traceback, with Open in editor).
- **Live** (**L**) — save your strategy or map and the match replays on the
  same seed, back at the turn you were watching.
- **Test bench** (**B**) — your strategy against every other one on every
  map, both sides, in parallel; click any result to watch that game.

Details in [`docs/STRATEGY_API.md`](docs/STRATEGY_API.md#debugging-your-strategy).

## CLI tools

```bash
# Headless: run one match between two strategies, save a replay
python run_headless.py --map maps/bone_maze.json \
    --strategy_a strategies/example_strategy.py \
    --strategy_b strategies/example_strategy_v2.py \
    --seed 42 --out replays/my_match.json

# Test bench: your strategy vs every other one, every map, both sides
python run_bench.py strategies/my_strategy.py
python run_bench.py strategies/my_strategy.py --opponents "strategies/example_*.py" --maps "maps/bone*.json"

# Check every map plays the way its script says (a few minutes)
python tools/check_maps.py
python tools/check_maps.py maps/lymph_node.json

# Round-robin tournament over everything in strategies/ and maps/
python run_tournament.py
python run_tournament.py --both-sides   # also play each pairing with sides swapped
```

## Project layout

```
nano-bot-python/
├── main.py                 # pygame app entry point (--play my.py opens a match on it)
├── run_headless.py         # CLI single-match runner
├── run_tournament.py       # CLI round-robin tournament
├── nanobot/
│   ├── core/                # simulation engine — no pygame dependency
│   ├── api/                 # strategy-facing classes (NanoStrategy, MapInfo, BotProxy, ...)
│   ├── runner/               # headless runner implementation
│   ├── tournament/           # round-robin scheduler + leaderboard
│   └── ui/                   # pygame: main menu, map editor, playback viewer, tournament screen
├── data/bot_types.json      # bot stat budgets
├── maps/                     # JSON map definitions
├── strategies/               # participant strategy files
├── replays/                  # auto-saved match logs (gitignored)
├── .vscode/                  # VS Code kit: settings, F5 configs, tasks, snippets (docs/VSCODE.md)
└── docs/                     # requirements + versioning history
```

## Documentation

Human-facing docs live in two forms, from **one source**:

- **Markdown** (`docs/*.md`) is the source of truth — it renders on
  GitHub, and `STRATEGY_API.md` must stay markdown because its job is
  being pasted into an AI assistant.
- **HTML** (`docs/start_here.html`, `lore.html`, `tutorial.html`, `strategy_api.html`,
  `vscode.html`, `map_design.html`) is
  what the website links to, because a browser shows raw `.md` as
  unstyled text.

The HTML is generated — never hand-edit it:

```bash
python tools/build_docs.py            # regenerate after editing any docs/*.md
python tools/build_docs.py --check    # fails if the HTML is stale
```

`tests/test_docs_build.py` runs that check, so editing markdown and
forgetting to rebuild fails the suite instead of silently shipping a
stale site. (`participant_guide.html` and `learn_to_program.html` are
hand-written HTML, not generated.)

## Supporting the project

nano-bot is built and maintained as a side project — no company, no
funding, no team. If it's been useful to you, there are two kinds of
help, and the free kind genuinely matters more.

**Costs nothing:**

- ⭐ **Star the repository** — it's the main way anyone finds this at all.
- 🗣️ **Tell someone who'd enjoy it** — a student learning to code, a
  teacher looking for a class project, a friend who likes strategy games.
- 🐛 **Report what breaks.** A clear bug report is worth more than a
  donation: [open an issue](https://github.com/Habitas-Games/nano-bot-python/issues).
- 🧠 **Share a strategy or a map you made** — more competitors make the
  tournament better for everyone.
- ✍️ **Improve the docs.** If something confused you it confused the next
  person too, so either say so or fix it.

**Costs money:** [GitHub Sponsors](https://github.com/sponsors/mnavas)
(monthly or one-time) or [PayPal](https://paypal.me/warionv) (one-time).
Contributions go toward the time it takes to keep this going.

Either way — thank you. 🙏

## Testing

```bash
pip install -r requirements-dev.txt
pytest tests/
```

419 tests cover the core simulation engine, the map-editor logic, and the
match screen and main menu (`tests/test_match_screen.py` drives them
headlessly with `SDL_VIDEODRIVER=dummy`: setup, simulating, playback,
effects, scrubbing, selection, the result card and rematch), plus the
map editor and the tournament screen (`tests/test_map_editor.py`,
`tests/test_tournament_screen.py`). The rest of
the pygame input layer (map-editor tools) was verified via scripted
integration checks driving real
pygame events headlessly (`SDL_VIDEODRIVER=dummy`) and real CLI runs
instead; see `tests/check_editor.py` and `docs/versioning/v0.0.1/changelog.md`
/ `docs/versioning/v0.0.2/changelog.md` for what was verified and how.
