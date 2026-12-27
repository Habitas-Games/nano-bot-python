# v0.0.46 — A VS Code kit: no memorising the library

Writing a strategy meant keeping the docs open in another window to look up
every name. Now VS Code knows the library.

- **Autocomplete with docs.** Type `bot.` or `map_info.` for the list of
  what's there, each with a line about it. Hover any name for its docs and
  an example. Bot names, build targets, enemy keys and note colours come
  up as choices.
- **Typos caught before you run.** `"NanoNedle"`, `bot.positon`,
  `enemy["pos"]` or a colour that doesn't exist are underlined in red.
- **F5 plays your file.** *Watch my strategy in the game* asks for a map
  and an opponent, then opens the match with Live on: save and it plays
  again. Breakpoints stop the match on the line with every variable
  visible. The 50 ms turn limit is off while debugging, so stopping doesn't
  cost the turn. *Debug my strategy (no window, fast)* runs a whole match in
  the terminal.
- **Snippets.** `nbstrategy` writes a whole strategy file; `nbcollector`,
  `nbenemy`, `nbnearest`, `nbbuild`, `nbfree`, `nbmark` and more write the
  common pieces.
- **Tasks**: play in the game, a quick text-only match, and the bench
  against every example.
- `python main.py --play strategies/my_strategy.py [--vs …] [--map …] [--seed N]`
  does the same from any terminal.
- New names for your own code in `nanobot.api.types`: `Position`,
  `BotType`, `BuildableType`, `EnemyInfo`, `HazardInfo`, `NoteColor` and
  `BUILD_COST` (read from the bot registry, so it can't go stale). New
  strategies from the game start with the types written out.
- **Fixed:** an example strategy with no needle and no free Habitas Point
  left could crash in the shared defense code (`needle` was None). Found by
  the new type checking. The Build docs said a Container costs 20; it's 25.
- Leaving the in-game code editor no longer turns off held-key
  repeat for the rest of the app.
- Guide: [docs/VSCODE.md](../../VSCODE.md). 484 tests.
