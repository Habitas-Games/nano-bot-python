# Map design: scripts and how they are checked

Every map that ships with nano-bot has a **script**: a short story about
what the map is for, and a list of **beats**, statements about how the map
plays that a computer can check. `tools/check_maps.py` plays the map many
times and grades every beat PASS or FAIL. A map is only finished when its
beats pass.

This page is for anyone making or changing maps, including your own.

## Why

A map is more than a layout. Each one should make a different plan worth
trying, so the game isn't decided by one strategy everywhere. Before maps
had scripts, an aggressive raider won on almost every map, most of each
map was never walked on, and several bots were never worth building.
Scripts make each map's purpose explicit, and the checker proves it.

## The script in the map file

```json
"script": {
  "title": "The long haul",
  "story": "A long, thin canal. The rich AZN is in the middle; ...",
  "beats": [
    {"text": "Raiders arrive too late: the turtle beats the raider.",
     "check": {"kind": "beats", "probe": "turtle", "over": "raider", "at_least": 0.75}}
  ]
}
```

The title and story are shown on the New match screen.

## Probes: reference players

The checker plays **probes** against each other: simple strategies, each
with one style. Four of them are [`strategies/starter.py`](https://github.com/Habitas-Games/nano-bot-python/blob/master/strategies/starter.py)
with its shopping list and knobs changed (see `tools/map_probes/`), so
they all share the same well-tested code:

| Probe | Style |
|---|---|
| `economy` | Collectors and needles, one Explorer that only keeps watch. |
| `scout` | The same, plus an Explorer that explores the whole map. Plants on any point. |
| `hauler` | The economy plus two Containers and an IP Creator, for long supply lines. |
| `turtle` | A lookout, two Blockers, Walls in a raid, and only points nearer home. |
| `raider` | `strategies/example_combat.py`: rushes, hunts enemy bots. |

Every probe plays every other one, from both sides, on several seeds
(6 by default, so 12 games per pairing).

## Check kinds

| kind | passes when | fields |
|---|---|---|
| `beats` | `probe` wins at least `at_least` of its games against `over` | `probe`, `over`, `at_least` |
| `wins_some` | `probe` wins at least `at_least` of all its games | `probe`, `at_least` |
| `wins_few` | `probe` wins at most `at_most` of all its games | `probe`, `at_most` |
| `not_only_combat` | some probe other than the raider beats it at least `at_least` | `at_least` |
| `holds` | `probe` holds `points` points at once by turn `by_turn`, in at least `share` of its games | `probe`, `points`, `by_turn`, `share` |
| `finds` | `probe` finds `items` hidden things by turn `by_turn`, in at least `share` of its games | `probe`, `items`, `by_turn`, `share` |
| `misses` | `probe` finds `items` hidden things by turn `by_turn` in at most `share` of its games | `probe`, `items`, `by_turn`, `share` |
| `coverage` | the probes together walk on at least `at_least` of the walkable cells | `at_least` |

Set thresholds a little below what you measure, so a small change
elsewhere doesn't flip a beat. Phrase each beat's text as the thing a
player would notice ("raiders arrive too late"), not the number.

## Hidden points and nodes

A point or node with `"hidden": true` isn't in a team's `map_info` until
one of that team's bots comes within **5 cells** of it. After that the
team knows it for good; the other team still has to find it for itself.
Seeing it from further away isn't enough, so a lookout parked at home
finds nothing far off: someone has to go and look. The map editor keeps
the flag when it saves, but can't set it yet: add it to the map file by
hand.

## Making a map

1. Write the title, the story and the beats **first**: what should
   happen, and why.
2. Build the map in the editor, then add `hidden` flags and the script to
   the file.
3. Keep it **fair**: put everything in mirrored pairs, (x, y) for one side
   and (width−1−x, height−1−y) for the other. A single item in the middle
   must be exactly as far from both bases. `tests/test_map_scripts.py`
   checks this.
4. Run `python tools/check_maps.py maps/your_map.json`, read the numbers,
   and watch a few probe matches. If a beat fails, change the map, not
   the beat, unless the beat was wrong about what the map is.
5. Run the whole test suite.
