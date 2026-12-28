# v0.0.52 — Start here, and maps with a story

## A strategy to start from

- **`strategies/starter.py`**, the recommended starting point. One file
  that uses all eight bot types, explains every input it reads and every
  bot it runs in plain words, and pulls its choices out as knobs at the
  top: the shopping list, `NODE_MINIMUM`, `NEEDLE_TARGET`, `SCOUTING`,
  `SHOOT_BACK`, `USE_WALLS`, `BRAVERY` and more. On turn 1 it prints what
  `map_info` and `my_bots` hold, so you can see your inputs in *What your
  code did*. It beats the shipped examples in 93% of matches over the
  eight maps.
- **Book Appendix H, The starter strategy:** the problem it solves, how
  the file is laid out, what every input is, what every bot does, and
  experiments to try with the knobs. Appendix B gains the hidden-items
  rule.

## Newcomer docs

- **Start here** (`docs/START_HERE.md`, on the site as *Start here*): the
  game in ten minutes. The problem, what you start with, how a turn
  works, every bot in depth with when it's worth building, the maps, and
  where to go next.
- **The landing page** explains the game before the features: a "game in
  one minute" section (how you score, what you start with, what your code
  does), deep bot cards with stats, a short story and "worth it", and the
  eight maps with their challenges. Step 2 now copies the starter.
- The participant guide's map chapter, the Strategy API and the README
  are updated for the new maps and hidden items.

## Hidden points and nodes

- A map can mark Habitas Points and AZN nodes as **hidden**. Your team
  only gets a hidden one in `map_info` once one of your bots has come
  within 5 cells of it, and then keeps knowing it for the rest of the
  match. The other team has to find it for itself. Scouting finally pays:
  before, every point and node was known from turn 1 and the Explorer
  could only spot enemies.
- The match draws a hidden item nobody has found as a dotted ring with a
  question mark; the play-by-play logs who found what. The map editor
  shows hidden items with a dotted ring too (set them in the map file).

## Every map has a script, and it's checked

- Each map now carries a **script**: the challenge it's built around, with
  beats such as "the scout wins here" or "the raider rarely wins". The New
  match screen shows the map's story.
- **`tools/check_maps.py`** plays four reference styles made from the
  starter (economy, scout, hauler, turtle) and a raider against each other
  on every map, both sides, six seeds, and fails if a beat doesn't hold.
  `docs/MAP_DESIGN.md` explains how to write and check a map.
- **The maps were redesigned** until every beat holds:
  - *Bone Maze, the maze hides its riches:* a hidden point and a rich
    hidden node out in each side's outer corridors. The scout beats the
    plain economy 67% of the time and the raider every time.
  - *Circulation, the hidden heart:* the core's point and four rich nodes
    are hidden. Rock, paper, scissors: the scout beats the economy, the
    raider beats the scout, the turtle beats the raider.
  - *Heart Chambers, the side chambers:* a rich node in each free side
    chamber, and the contested centre point is gone (it was a death trap).
    Going out wins; the economy still beats the raider.
  - *Lymph Node, the expansion race:* small nodes everywhere, rich ones
    hidden in the four lobes. The raider wins 2%.
  - *Spinal Canal, the long haul:* the rich AZN sits in the middle lanes.
    The raider arrives too late (it wins 4%).
  - *Immune Storm, Marrow Junction, Starved Marrow:* same layout, now with
    their scripts (the storm rewards a dug-in defence, Marrow Junction is
    where fighting pays, Starved Marrow rewards finding every scrap).
- **Bone Maze is now an exact mirror.** Its four edge walls were one cell
  off the centre line, so Amber's side of the map wasn't quite Cyan's
  turned around. Tests now check every map's terrain cell by cell, that
  every point and node is on open ground, and that a lone middle item is
  the same distance from both bases.
- The starter's scout now looks at the map from its own corner (Amber's
  route used to be Cyan's), and goes within 2 cells of each place, so it
  can't walk past a hidden item.
- The play-by-play announces finds: "Amber found a hidden AZN node at
  (24, 46)".
