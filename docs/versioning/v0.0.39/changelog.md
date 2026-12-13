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

- New `tests/test_tournament_screen.py` (11 tests): both-sides schedule,
  field editing and persistence, start guards, a full run to the podium,
  watching a result, a broken map shown as an error, Stop, and the app's
  watch-and-return flow, and a long arena list that shrinks to fit or scrolls. 419 tests pass.

## Example strategies

- `example_adaptive.py` is no longer shared in the repo (it was too strong
  for a public example). The first-run matchup is now full roster vs
  combat, and the tests use full roster.

## Five new maps

All with 180° rotational symmetry (Cyan and Amber get the same map), each
aimed at one skill:

- **Spinal Canal** (63 × 31): three long lanes with a few crossings, the
  prize in the middle behind thick tissue and a patrol; the top lane flows
  toward Amber, the bottom toward Cyan.
- **Lymph Node** (57 × 57): seven points on open ground, twelve small AZN
  nodes, +60/turn for holding every point.
- **Immune Storm** (51 × 51): five white cells; the rich AZN sits inside
  their loops.
- **Circulation** (61 × 61): a clockwise bloodstream ring around a walled
  core with four gates; +40/turn for holding every point.
- **Starved Marrow** (41 × 41): 80 starting AZN, 110 on the map, three
  points, one fixed landing cell per side.

Every shipped strategy played every other on each map from both sides,
over two seeds (six for Starved Marrow): no errors, no draws, side wins
within a few games of even, and a different set of strategies does well on
each map. The participant guide's map chapter has a picture of all eight.

## A slightly better starter

`example_strategy.py` now builds one collector after its first needle and
feeds it, instead of only planting empty needles. It went from 0 wins in
108 games against the other examples to 26, and still loses to v2.
