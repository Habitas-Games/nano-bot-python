# nano-bot in VS Code

Write your strategy in VS Code without memorising the library. Type `bot.`
and you get the list of what a bot has, with a line about each. Hover a name
to read its docs. A typo like `"NanoNedle"` gets underlined before you run
anything. Press **F5** to watch your strategy play.

Nothing to install beyond VS Code and the project itself. The kit is the
`.vscode/` folder in the repository.

## Set up (once)

1. Start the game once with `./run.sh` (on Windows: `run`), so the
   `.venv` folder exists. It sets itself up the first time.
2. In VS Code: **File → Open Folder…** and pick the `nano-bot-python`
   folder (the whole folder, not one file).
3. VS Code offers the recommended extensions (Python, Pylance, Python
   Debugger). Accept. If it doesn't ask: Extensions panel, type
   `@recommended`.
4. Open any file in `strategies/`. Bottom right should show the Python from
   `.venv`. If it doesn't, press Ctrl+Shift+P → **Python: Select
   Interpreter** → pick the one in `.venv` (`.venv/bin/python` on Linux
   and macOS, `.venv\Scripts\python.exe` on Windows).

To check it works, hover `NanoStrategy` in an example file. You should see
what it is and how to use it.

## What you get while typing

| You type | You see |
|---|---|
| `bot.` | Everything a bot has: `position`, `azn`, `hp`, `move_to`, `build`… each with a one-line description |
| `map_info.` | `azn_nodes`, `habitas_points`, `visible_enemies`, `azn_bank`, `turn`… |
| `bot.type == "` | The eight bot names to pick from |
| `bot.build("` | The seven bots you can build |
| `enemy["` | The keys an enemy has: `id`, `type`, `position`, `hp` |
| `self.mark(cell, "x", "` | The note colours |
| hover any name | Its docs, with an example |
| Ctrl+click a name | Jumps to where it's defined in the library |

Wrong names are underlined in red before you run: `bot.positon`,
`"NanoNedle"`, `enemy["pos"]`, a colour that doesn't exist.

**The one rule:** keep `what_to_do_next(self, map_info, my_bots)` spelt
exactly like that. VS Code reads the types from the method you are
overriding, so `my_bots` is known to be a list of bots and `bot.` completes.
New strategies from the game (and the `nbstrategy` snippet) already have the
types written out:

```python
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.types import BUILD_COST, Position

class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        ...
```

`nanobot.api.types` also has the names you may want in your own helpers:
`Position`, `BotType`, `BuildableType`, `EnemyInfo`, `HazardInfo`,
`NoteColor`, and `BUILD_COST` (what each bot costs, e.g.
`BUILD_COST["NanoNeedle"]` is 40).

## Snippets

Type the prefix in a `.py` file and press **Tab**. Tab again moves to the
next blank. Where a blank has a list, pick from it.

| Prefix | Writes |
|---|---|
| `nbstrategy` | A whole strategy file: imports, a `distance` helper, the class |
| `nbai` | `nano_ai = …` your NanoAI, and stop if it's gone |
| `nbeach` | Loop over your bots of one type |
| `nbnearest` | The closest AZN node or Habitas Point to a bot |
| `nbenemy` | The closest visible enemy |
| `nbfree` | Habitas Points nobody holds yet |
| `nbcollector` | A collector that gathers AZN and delivers it to your nearest needle |
| `nbbuild` | Build a bot if the bank can pay for it |
| `nbmemo` | Remember something between turns on `self` |
| `nbmark` | A note on the arena (ring a cell, with a label and colour) |

## Run and debug

With your strategy file open:

- **F5** → **Watch my strategy in the game**. Pick a map and an opponent
  and the game opens on that match with Live on. Save in VS Code and the
  match plays again on the same seed. Breakpoints work: put one on a line
  (click left of the line number), and the game stops there with every
  variable visible in the Run panel. The 50 ms turn limit is off while
  debugging, so stopping doesn't forfeit the turn.
- **Debug my strategy (no window, fast)** in the same F5 list runs a whole
  match in the terminal. Use it to stop on turn 900 without watching 900
  turns. A conditional breakpoint helps: right-click the red dot →
  **Edit Breakpoint** → `map_info.turn == 900`.
- **Terminal → Run Task…** has three tasks:
  - *play my strategy in the game*: like F5, without the debugger.
  - *quick match (text only)*: one match against the example strategy;
    prints the score.
  - *bench against every example*: every opponent, every map, both sides.

The same thing works from any terminal:

```bash
.venv/bin/python main.py --play strategies/my_strategy.py \
    --vs strategies/example_combat.py --map maps/bone_maze.json --seed 7
```

On Windows, start it with `run` instead of `.venv/bin/python main.py`
(`run --play strategies/my_strategy.py …`).

`--vs`, `--map` and `--seed` are optional. Without `--seed`, every rerun
uses a new seed.

## Not using VS Code?

Other editors that use Pyright or Pylance (Cursor, Zed, Neovim with
pyright) get the same completions and docs from the same type information.
Point them at the `.venv` interpreter. The full reference is
[STRATEGY_API.md](STRATEGY_API.md). The Academy's in-game editor has a
Toolbox with the same list.
