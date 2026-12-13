# v0.0.38 — Map editor redesign

The map editor now matches the match screen's look and works like a
modern editor.

## Layout

- **Top bar:** ‹ Menu, the map's name with an *unsaved* badge, Undo /
  Redo, New / Open / Save and a primary **▶ Test play**.
- **Tool rail** on the left with one-key shortcuts: B tissue, S stream,
  H Habitas, A AZN, Z zone, W white cell, V select, X eraser, Space hand.
- **Inspector** on the right: the active tool's options (tissue swatches,
  stream directions, Cyan / Amber zone owner, patrol speed with Finish /
  Undo point, amount for new AZN nodes, and for a selection its AZN amount,
  zone owner or Delete), the map's Starting AZN and Hold-all bonus, and a
  live **Ready to play?** checklist.
- **Status bar:** what's under the cursor (cell, tissue, stream, element,
  zone), zoom, Fit and Grid.

## Canvas

- Markers use the match screen's own art (glowing Habitas diamonds, AZN
  orbs, white-cell amoebas); zones are outlined in Cyan / Amber with their
  name; patrol loops are dashed; AZN amounts show when zoomed in.
- The map opens fitted and centred; scroll zooms toward the cursor;
  Space-drag or middle-drag pans; F fits; G toggles the grid.
- Big maps stay smooth while painting: the tissue is re-baked only as often
  as its cost allows, with painted cells shown as flat patches in between
  (about 4–7 ms a frame up to 200 × 200).

## Dialogs

- **Open** shows every map as a card with a thumbnail and its size, points
  and nodes. **New** offers size presets or a typed size. **Save** lists
  what still blocks play before writing. **Discard?** guards unsaved work.
- **▶ Test play** (Ctrl+Enter) saves if needed, then opens the New match
  card with the map already chosen.

## Fixes

- Esc no longer leaves the editor mid-patrol or while typing an AZN
  amount; it cancels that instead.

## Verification

```
$ pytest tests/  ->  408 passed  (23 new in tests/test_map_editor.py)
$ SDL_VIDEODRIVER=dummy python tests/check_editor.py  ->  ALL OK
```
