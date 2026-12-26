# v0.0.41 — The Academy

nano-bot was already a good game for people who write Python. This version
makes it a good place to *learn* Python: the first hour now happens inside
the game, one idea at a time, with the game checking your work.

## The Academy

- **Academy · learn to code** on the main menu (or **A**). Eleven missions
  on a path; each teaches one idea on a small map:
  1. Hello, bot — calling a method
  2. Waypoints — lists, indexes and memory
  3. Plant a needle — if / else and arithmetic
  4. The nearest one — for loops and functions
  5. Carry the dose — state: remembering what a bot is doing
  6. Production line — working with many objects
  7. Spread out — choosing from what's left
  8. Immune patrol — reading the world, waiting your turn
  9. Fog of war — exploring and remembering
  10. Hold the line — reacting to enemies (against raiders)
  11. Final exam — a full match against the example strategy
- Each briefing has a short story, **the idea** in plain words, a code
  example and the goals. **Start mission** creates your file in `academy/`
  from the mission's starter and opens it in your editor.
- The match screen shows a **goals card** that ticks off as the replay plays,
  glowing **target cells**, and keeps Live on: save your file and the mission
  runs again. A run stops a few turns after every goal is decided.
- Required goals pass the mission; **bonus goals** earn stars (up to 3).
  When a run doesn't pass, **hints** appear one at a time (H, or the Hint
  button). **Next mission** (Enter) when it does.
- Missions unlock in order; a locked one can still be started on purpose.
  Stars, runs and hints are remembered in your prefs. **Start over** puts
  the starting code back (asks first).

## Errors in plain words

- Crash cards and the traceback view now add a **hint** for common mistakes:
  `moveto` → "Did you mean bot.move_to((x, y))?", `my_bot` → "Did you mean
  my_bots?", `move_to(5, 7)` → "Positions go in as one pair", `if x = 3` →
  "use ==", a missing colon, an unclosed bracket, indentation, None, an empty
  list for min(), a file without a strategy class, and more. The hint is saved
  in the replay with the error.

## New strategy

- **+ New strategy** on the New match card writes `strategies/my_strategy.py`
  (or `_2`, `_3`…) from a commented starter that already plants needles,
  makes it Cyan, opens it in your editor and turns Live on.

## Also

- Main menu: Play, Academy, then Watch last · Tournament, Map editor · Guide,
  Quit.
- Escape in a mission returns to the Academy.
- The Learn to Program page, the participant guide, the README and the landing
  page point beginners to the Academy.

## Under the hood

- `nanobot/academy/`: `missions.py` (the eleven missions), `goals.py` (goal
  types and the `Tracker`), `maps.py` (text maps → map JSON), `progress.py`,
  `opponents/idle.py` and `opponents/raider.py`.
- `tools/build_academy_maps.py` writes `maps/academy/*.json`; a test checks
  they match the text maps.
- `SimulationCore(..., max_turns=, stop_when=)`; `nanobot/core/hints.py`
  (`friendly_hint`); errors carry `hint`.
- `nanobot/ui/academy/academy_screen.py` and `mission_ui.py`; the match
  screen's mission mode (`PlaybackViewer(mission=…)`).
- `tests/test_academy.py` (36 tests) with a reference solution per mission in
  `tests/academy_solutions/` that must earn every star; 468 tests in total.
