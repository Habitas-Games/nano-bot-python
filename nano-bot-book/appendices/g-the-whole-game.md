# Appendix G · The whole game: matches, the bench and tournaments
<!-- nav -->
[← F · Writing code in VS Code](f-vs-code.md) · [Contents](../README.md) · [H · The starter strategy →](h-the-starter-strategy.md)
<!-- /nav -->

The book works on small Academy maps, one mission at a time. The real
game is bigger: two swarms, a full-size body, 1500 turns. This appendix
is a tour of the rest of nano-bot, and ends with running your own
tournament.

---

## The main menu

Start the game with `./run.sh` (Windows: `run`), no `--book`. The menu has:

| Button | What it does |
|---|---|
| **Play** | A match: pick a map and two strategies, and watch |
| **Academy · learn to code** | Eleven missions inside the game, the same playgrounds as this book |
| **Watch last** | Replay the last match you played |
| **Tournament** | Every strategy against every other, with a leaderboard |
| **Map editor** | Draw your own body maps |
| **Guide** | The rules and the bots, inside the game |

---

## A real match

![A match in progress](../images/app-match.jpg)

- **Top:** the two strategies, Cyan on the left and Amber on the right,
  their total points, how many points each makes per turn, and the turn
  number.
- **Middle:** the body. Bone (pale), tissue (dark red; the purple patches
  are dense tissue, which slows bots down), Habitas Points, AZN nodes
  (green), and both swarms. White blobs are **immune cells**: the body
  defending itself. They attack any bot that comes close.
- **Right:** each swarm's bots, a graph of points over time, and the
  **play-by-play**, every important event. Click one to jump to that turn.
  Click any bot in the arena to see its details.
- **Bottom:** play, pause, step, speed, and the timeline.

Keys worth knowing:

| Key | Does |
|---|---|
| Space | play / pause |
| ← → | one turn back / forward |
| D | show Cyan's notes, Amber's notes, or none (your `mark`s and `line`s) |
| L | **Live**: every time you save your file, the match plays again on the same seed |
| B | the test bench (below) |

To start a match with your own file from the terminal:

```bash
# Linux, macOS
./run.sh --play strategies/my_strategy.py
./run.sh --play strategies/my_strategy.py --vs strategies/example_combat.py --map maps/bone_maze.json

# Windows
run --play strategies/my_strategy.py
run --play strategies/my_strategy.py --vs strategies/example_combat.py --map maps/bone_maze.json
```

Your strategy files go in the `strategies/` folder. Eight example
strategies come with the game. Read them! They're commented for
learners, and numbered in reading order.

### Seeds: the same match, again

Some things in a match are decided by chance, like who moves first when
two bots want the same cell. A *seed* is a number that fixes all those
chances. **The same seed, the same strategies and the same map always give
exactly the same match.** That's what makes testing fair: if your score
changes, it's because **your code** changed, not luck.

---

## The test bench: is my strategy any good?

One match proves very little. Maybe you were lucky with the map. The
**bench** plays your strategy against **every** other strategy, on
**every** map, from **both** sides, and shows how often you win:

```bash
.venv/bin/python run_bench.py strategies/my_strategy.py
```

(On Windows: `.venv\Scripts\python run_bench.py strategies/my_strategy.py`.) Or press
**B** in a match.

Change one thing in your code, run the bench again, and compare. If the
win rate goes up, keep the change. If it goes down, undo it. That's how
strategies get strong: not by guessing, by measuring.

---

## Running a tournament

A tournament is the big event: **every** strategy plays **every** other,
and a leaderboard decides the champion.

![A finished tournament](../images/app-tournament.jpg)

### In the game

1. Main menu → **Tournament**.
2. **Add competitors:** pick strategy files, or press **Add all examples**
   for a quick field. You need at least two.
3. **Pick the maps** (arenas) to play on. More maps means a fairer result.
4. Tick **Play both sides** to play every pairing twice, once as Cyan and
   once as Amber, on the same map and seed. That removes any advantage
   from one side of the map.
5. Start it. Matches run fast, without drawing, and results appear as
   they finish.

When it's done you get:

- **Standings:** played, won, drawn, lost, total points, and recent form.
- **Head-to-head:** a grid of who beat whom.
- **Matches:** every match. Click one to watch its replay.

The results are saved in `replays/tournament_results.json`.

### From the terminal

```bash
.venv/bin/python run_tournament.py
.venv/bin/python run_tournament.py --strategies "strategies/*.py" --maps "maps/*.json" --both-sides
```

(On Windows, `.venv\Scripts\python` in place of `.venv/bin/python`.)

- `--strategies` chooses which files compete (default: everything in `strategies/`).
- `--maps` chooses the maps (default: all of them).
- `--both-sides` plays every pairing from both sides.

### Holding a class or club tournament

Nano-bot was made for contests. To run one:

1. Everyone writes a strategy in **one** file, named after themselves
   (`strategies/ana.py`, `strategies/leo.py`…), with exactly one
   `NanoStrategy` class in it.
2. Collect the files into one copy of the game's `strategies/` folder.
3. Run a tournament with **Play both sides** on and several maps.
4. Watch the final together. The replays of the closest matches are the
   best part: everyone can see exactly what each swarm was thinking,
   especially if they used `say`, `mark` and `line`.

Fair-play rules worth agreeing on first: your code gets 50 milliseconds a
turn (slower code loses its turn), and only one strategy per person.

---

## Making your own maps

Main menu → **Map editor**. Paint bone, tissue of different densities and
bloodstreams (fast one-way currents), and place Habitas Points, AZN nodes
and each team's starting zone. Save it in `maps/` and it appears
everywhere maps are listed: in matches, the bench and tournaments.

---

<!-- nav -->
[← F · Writing code in VS Code](f-vs-code.md) · [Contents](../README.md) · [H · The starter strategy →](h-the-starter-strategy.md)
<!-- /nav -->
