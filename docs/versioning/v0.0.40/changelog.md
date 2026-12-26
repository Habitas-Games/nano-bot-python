# v0.0.40 — The Lab

Everything before this made nano-bot a good game to *watch*. This version
makes it a good game to *program*: you can see what your strategy was
thinking, find out exactly why it broke, change it and see the result
straight away, and test it against everyone at once.

## Notes from your strategy

- `bot.say("text")` puts a speech bubble over that bot for the turn
  (32 characters).
- `self.mark(cell, "label", "color")` rings a cell with an optional label;
  `self.line(a, b, "color")` draws a line between two cells. Colours:
  team, red, green, blue, yellow, white, pink, cyan, amber. Up to 64 marks
  and 64 lines a turn; labels up to 24 characters.
- Notes are saved in the replay and drawn over the arena. **D** (or the
  **Notes** button) switches between Cyan's notes, Amber's notes and off;
  it starts on whichever side wrote some. The inspector shows what the
  selected bot last said.
- Notes never change the match: the same seed plays out the same with or
  without them.
- `example_strategy.py` now uses them, so you can see the idea in action.

## When a strategy breaks

- If a strategy raises an error or fails to load, a **crash card** appears
  on the arena: which side, the error, the turn and the line in *your* file,
  and how many turns were lost to it. Slow turns (over 50 ms) are counted
  too.
- **Go to that turn** jumps the replay to the first crash.
  **Details** opens the traceback, cut down to the lines in your own file,
  with **Open in editor**.
- Errors and timeouts are saved in the replay (`errors`, `timeouts`).

## Live

- **L** (or the **Live** button) watches the two strategies and the map.
  Save either file and the match plays again on the same seed, then comes
  back to the turn you were looking at, so you see the effect of an edit in
  a couple of seconds. A LIVE pill shows it's on.

## Test bench

- **B**, the **Bench** button, or **Test bench…** on the New match card:
  Cyan's strategy plays every other strategy in `strategies/` on every map
  in `maps/`, from both sides, on the same seed. Games run in parallel on
  all but one CPU core (about 12 s for 144 games here).
- A grid shows every result (win, draw, loss, error) as it comes in, with
  the overall win rate. Hover a square for the score; **click it to watch
  that exact game**. **Bench** in the top bar brings the grid back.
- `python run_bench.py strategies/my_strategy.py` does the same from the
  terminal (`--opponents`, `--maps`, `--seed`).

## Under the hood

- `NanoStrategy.mark/line`, `BotProxy.say`; `simulation_core.load_strategy`
  returns `(instance, error)` and `strategy_error` builds the error record.
- `MatchLog.errors`, `MatchLog.timeouts`, per-frame `debug`.
- `nanobot/tournament/bench.py` (`Bench`, `make_jobs`, `summarize`) and
  `nanobot/ui/playback/lab.py` for the drawing.
- Tests: `tests/test_lab.py` (13 tests; 432 in total).
