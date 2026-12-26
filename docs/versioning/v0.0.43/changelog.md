# v0.0.43 — Last side standing

Follow-up to v0.0.42. Re-measuring the demo strategies under the living-body
rules showed two problems, and both are fixed here.

## Elimination wins

- If one side loses every bot, the match ends and **the side still standing
  wins**, whatever the points. With points summed over the match, an
  aggressor that wiped the other side out around turn 200 could lose on the
  total the other side had built up by then. Destroying the enemy now counts
  as winning the fight. Points decide every match where both sides survive.
- Tutorial Stage 2 (no defense) beats `example_combat` 2 times in 24 again,
  and Stage 3 (defended) beats it 20 times in 24, which is the tutorial's
  original point.

## The archetype cycle is back

Measured over 48 matches per pair (8 maps × 3 seeds × both sides):

```
aggression  beats  greedy economy  beats  turtle defense  beats  aggression
   45/48               39/48                  39/48
```

- `example_defense` delivers small loads (5 AZN), so its needle keeps
  scoring while it guards it.
- `example_full_roster` puts its second needle only on a point on its own
  half of the map. Walking into the contested middle got its NanoAI shot or
  caught by white cells.
- `example_combat` is unchanged. `example_strategy_v2` beats it 43/48.
- Side balance over all demos: Cyan 283, Amber 293 wins in 576 matches.

## Landing page

- New match, result and tournament screenshots showing the v0.0.42
  scoreboard (totals, +points/turn, the points-per-turn graph, compact
  tournament totals).

## Docs

- README, tutorial, participant guide, strategy API and requirements give
  the new numbers and the elimination rule.
- 478 tests.
