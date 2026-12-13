# v0.0.39 — Tournament redesign: The Trials

The tournament screen now matches the rest of the game and is something
you can watch, not just a table that fills in.

## Setting up

- Competitors are **cards** with a crest (initials on a colour that stays
  the same for each strategy), removable with ×. **+ Add competitors**
  opens the multi-select browser; **Add all examples** and **Clear** too.
- **Arenas** are toggle cards with map thumbnails; **Other map…** adds one
  from anywhere.
- **Play both sides** (on by default) plays every pairing twice with the
  sides swapped, same map and same seed, so the starting zone can't decide
  the table.
- A summary shows how many matches the field makes and roughly how long it
  will take (learned from your last run). **▶ Start the Trials** or Enter.
- The field, arenas and both-sides choice are remembered between sessions.

## While it runs

- **Now playing:** the two crests, the map and a progress bar; the top bar
  shows the match number and time left.
- Three tabs (Tab switches): **Standings** (rows slide as ranks change,
  wins bar, P/W/D/L/points, last-five form), **Head-to-head** (every
  pairing's W–D–L) and **Matches**.
- **Latest results** feed on the right. **Click any result to watch its
  replay**; the match screen's Menu button comes back to the tournament.
- ‹ Menu leaves without stopping the run; **Stop** ends it early.

## The finish

- A **podium** for the top three with the champion in the middle, and
  confetti. **Run again** reruns the same field; **Edit field** goes back
  to setup. The table is still saved to `replays/tournament_results.json`
  (or the screen says it couldn't be).

## Under the hood

- `TournamentRunner.start(..., both_sides=False, replays_dir=None)` and an
  `on_match_started` callback; each result records its `seed` and
  `duration`. A failed match now also reaches `on_match_finished` (as an
  error result the leaderboard ignores), so the screen can show it.
- `run_tournament.py --both-sides`.
- The screen's shared state is guarded by a lock (the runner reports from
  a background thread).

## Tests

- New `tests/test_tournament_screen.py` (10 tests): both-sides schedule,
  field editing and persistence, start guards, a full run to the podium,
  watching a result, a broken map shown as an error, Stop, and the app's
  watch-and-return flow. 418 tests pass.

## Example strategies

- `example_adaptive.py` is no longer shared in the repo (it was too strong
  for a public example). The first-run matchup is now full roster vs
  combat, and the tests use full roster.
