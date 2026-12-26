# v0.0.44 — Code in the game

An experienced programmer tried the Academy and found the editing loop
miserable. A mission opened its file in whatever the desktop picked (GNOME
Text Editor here: no completion, no docs). The match reran the moment the
file was saved, with no clue where to look. Nothing on screen explained the
library, and `print()` went to a terminal nobody could see. This version
keeps the whole loop inside the game.

## Your code, next to the arena

- A mission opens with **your file in an editor on the left**: syntax
  colours, line numbers, auto-indent (and a new level after a colon),
  Tab / Shift+Tab, undo and redo, the system clipboard, Ctrl+/ to comment
  lines, Ctrl+D to duplicate a line, mouse selection and double-click on a
  word.
- **Run** (Ctrl+Enter) runs it when *you* choose. It checks the code
  compiles first: a syntax error marks the line, says what's wrong in plain
  words, and nothing runs. Then it saves the file and plays the mission.
- Leaving the mission saves anything unsaved. It's still a normal `.py`
  file: if another editor saves it, the game loads that version (unless
  you've typed something it would lose).

## The Toolbox

- The right panel lists **everything your code can use**: your bots, a
  bot's fields, the orders, `map_info`, remembering between turns, and
  `print` / `say` / `mark` / `line`. Each has one line of explanation, and
  the helpers defined in your mission file are listed with their
  docstrings.
- Fields show **live values** for the bot you clicked in the arena
  (`bot.position (3, 2)`, `bot.azn 20`).
- **Click an entry to type it** into your code.

## What your code did

- Under the editor, for the turn on screen:
  - what you `print()`ed that turn
  - every bot and the order your code gave it (`→ collect_from((3, 2))`)
    or "no order this turn"
  - why an order didn't work ("it must stand ON (5, 5) to collect", or the
    reason a build failed, in plain words)
  - what worked ("collected 5 AZN")
- When your code crashes, the panel shows the line, a hint and **the
  values of your variables at that moment** (`self.next_stop = 3`). The
  replay pauses on that turn, and the line is highlighted in the editor.
- Missions replay at 2× by default (4× for the long ones), slow enough to
  follow.

## Under the hood

- `SimulationCore(..., trace=True)` records each player's orders and
  `print()` output per turn (`frame["trace"]`). The match screen turns it
  on. Tournaments and the bench don't, so their replays don't grow.
- Strategy errors carry `vars`: the locals and `self.` attributes of the
  failing frame in the participant's own file.
- `BotProxy` and `MapInfo` print readably (`<NanoAI #0 at (4, 2), azn 0,
  hp 20/20>`). The strategy API has docstrings and typed attributes, so
  editors with completion explain it too.
- New `nanobot/ui/academy/code_editor.py` and `code_panel.py`. The
  Academy screen's "Open my code" button is gone.
- 484 tests.
