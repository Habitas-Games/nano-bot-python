# v0.0.42 — The living body

Watching tournament replays showed matches that were over long before turn
1500. Needles filled to the 100 AZN cap, the nodes ran dry, and nothing could
change any more. Nearly half of all matches froze before turn 1000, and on
Marrow Junction the median match froze at turn 494. Winners were decided by a
snapshot of the last turn. This version makes the body keep working until the
end.

## New rules

- **Needles burn their AZN.** A needle holding AZN releases 1 every 10 turns,
  so it has to keep being fed. An unfed needle slowly drops back to 5 points a
  turn.
- **AZN grows back.** Each node regrows 1 every 10 turns, up to its starting
  amount. An emptied node is worth coming back to. Starved Marrow regrows
  every 25 turns, so it stays scarce.
- **Points add up.** Every turn's points are added to a match total, and the
  bigger total wins. Leading for 1000 turns now counts, not just the last
  turn. In the median match the score keeps changing right up to turn 1500.
- Maps can set both rates (`dose_every`, `regrow_every`; 0 turns a rule off).
  Strategies can read them as `map_info.dose_every`, `map_info.regrow_every`
  and `AZNNodeInfo.max_quantity`.

## Fair sides

- If a strategy picks a start cell outside its zone, it now starts on its
  zone's cell **nearest the map centre**, not the top-left corner. The corner
  favoured one side by a wide margin on symmetric maps.
- Who acts first in a turn (two bots wanting the same cell, two bots shooting
  each other) is **drawn each turn from the match seed**, instead of always
  being Cyan.
- Marrow Junction and Lymph Node are now exactly 180° symmetric (a mirrored
  node and centre point, twin white-cell patrols).

## Strategies and the Academy

- `example_strategy` and `example_strategy_v2` deliver small loads (5 AZN)
  instead of waiting for a full collector, which suits a needle that burns
  AZN. v2 now beats `example_combat` 41 times in 48.
- Mission 5's bonus is now "Get the needle to 80 AZN", reachable while the
  needle burns. Mission 5's hints explain the burn.
- The final exam's bonus is "Win by 25% or more" (it was 50%; the opponent
  got stronger).

## Screens

- The scoreboard shows match totals with thousands separators, and each
  side's **+points/turn** next to its colour.
- The panel graph is now **Points per turn**, so a needle running dry or a
  new one planted shows up as a step. Older replays keep the score race.
- Tournament results and standings show compact totals (305k, 4.2M).

## Docs

- The strategy API, participant guide, tutorial, learn-to-code page and
  README explain the new scoring. Every measured number was measured again
  under the new rules: tutorial stages, the archetype matchups and the
  learn-to-code program.
- The old rock-paper-scissors loop between the demos (v0.0.26) doesn't hold
  under these rules: aggression still beats the greedy economy 45/48, but
  the turtle no longer beats aggression. The docs now give the real numbers.

## Under the hood

- `SimulationCore._metabolize()` runs after deaths each turn. `_totals`
  holds the match totals and `_scores` this turn's rate. Replay frames carry
  `scores` (totals) and `rates`.
- `_turn_order()` sorts bots by a first player drawn from the seeded RNG.
  Movement and attacks use it.
- 476 tests, including drain, regrowth, totals, the winner, turn-order
  reproducibility and the map round-trip.
