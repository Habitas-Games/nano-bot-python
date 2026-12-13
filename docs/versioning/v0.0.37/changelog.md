# v0.0.37 Changelog

**Version:** 0.0.37 — The match becomes a show

---

## Why

Watching a match is the reward for writing a strategy, and it looked
like a spreadsheet: beige tiles with grid lines, bots as tiny ringed
icons that jumped from cell to cell, and the result as one line of text
in a side bar. Nothing said "inside a living body" and nothing made you
want to press Rematch.

The simulation, scoring, bot stats and the map/replay JSON formats are
**unchanged** — every strategy, map, replay and tournament result keeps
working. This release changes only how the game looks and plays.

## Match screen (rewritten)

- **Arena** (`nanobot/ui/playback/arena.py`, new): procedurally drawn
  "bioluminescent tissue". Densities blend softly with their own texture,
  bone is rounded ivory with a shadow, bloodstream channels carry drifting
  red blood cells, injection zones glow in their team's colour.
- **Bots** are glowing team-coloured glyphs, one shape per type, that
  **glide** between cells, leave short trails, show cargo and damage.
- **Effects** when a turn is reached: shot tracers, sparks, build rings,
  energy motes, explosions with a small screen shake, "+N" over beacons.
- **Teams** are now Cyan vs Amber (readable against the warm tissue and
  for common colour-vision differences) instead of blue vs red.
- **Scoreboard** at the top with a tug-of-war bar.
- **Side panel** (Tab): live swarm composition, score-race graph,
  clickable play-by-play, bot inspector with HP / AZN bars.
- **Transport**: speed chips, and a timeline you can click or drag with
  lead changes, kills, builds and strategy crashes marked on it.
- **New match card** with map thumbnail, Cyan / Amber cards, Swap, seed
  lock and Start match (Enter). A first run is pre-filled with a shipped
  matchup instead of an empty form.
- **Result card**: winner, score, built / lost / kills / AZN harvested,
  and Rematch (R) · Watch again · New match (N).

## Everywhere else

- **Main menu**: animated background, one primary **Play** button (Enter),
  **Watch last match**.
- **Map editor** draws the same tissue terrain as the game (re-baked only
  when a cell changes), with a faint grid and stream arrows for editing.
- **Shared theme** (`nanobot/ui/theme.py`): palette, fonts, glows; buttons,
  tooltips and file dialogs restyled to match.

- **Install as an app**: `./install-desktop.sh` adds nano-bot (with its
  own icon, `assets/io.github.habitas_games.NanoBot.svg`) to the GNOME app
  grid; `--remove` undoes it. `main.py` sets the window class so the dock
  shows the right icon.

## Fixes found on the way

- A replay file that is valid JSON but has no turns now shows the New
  match card with a message, instead of an empty screen.
- `requirements.txt` now asks for **pygame-ce** (drop-in, still
  `import pygame`): pygame has no build for Python 3.14, so a fresh
  install failed. `run.sh` rebuilds the virtualenv by itself if it stops
  working after a system Python upgrade.

## Docs and website pictures

- The landing page, participant guide, beginner lessons, tutorial and API
  reference now describe the new match screen (New match card, Rematch,
  timeline, play-by-play panel) instead of the old Run Match / Restart /
  Events wording.
- Every picture of the game is now rendered from the game's own drawing
  code: the eight bot glyphs, terrain swatches (including a bloodstream),
  AZN node, Habitas Point and injection zone, a two-team roster
  (`assets/roster.png`, replacing the old pixel-art sprite sheet), and
  three screenshots in `assets/screens/` (match, New match card, result
  card). The landing page shows them in a new showcase under Features and
  gets description / Open Graph tags; the README shows the match.

## Verification

```
$ pytest tests/  ->  385 passed  (18 new in tests/test_match_screen.py)
Frame time on heart_chambers (60x60), 1280x800, 2x–16x: ~4 ms average
(5 ms p95); zoomed in 4x: ~4.4 ms. Comfortably inside 60 fps.
```
