# v0.0.48 — Program the Swarm (the book, Part 1)

A book that teaches Python from zero with nano-bot, for kids from about 10,
teenagers and adult beginners: `nano-bot-book/`.

- **Chapters 0–4 written** (Part 1, *Hello, swarm*): what a program is and
  installing; your first order (objects, methods, positions, comments); names
  for things (variables, types, maths, f-strings, unpacking); the game loop and
  `self` as memory; making decisions (`if` / `elif` / `else`, conditions).
  Each chapter has *Try it* changes, a bug hunt and a challenge.
- **The whole book is planned** in `nano-bot-book/OUTLINE.md`: 20 chapters in
  four parts plus appendices, each chapter on an Academy map. How chapters are
  written is in `nano-bot-book/STYLE.md`.
- **17 example files** in `nano-bot-book/code/`, including 4 bug hunts and
  tested challenge answers (`code/answers/`, explained in Appendix D).
- **`./run.sh --book FILE`** opens a book example on its Academy playground
  (named by the file's `Playground:` line): goals card, your code in the game's
  editor, Toolbox, Run. Book runs never write your `academy/` files or your
  Academy stars and hints. In book mode the back button says *Menu* and the
  result card doesn't offer a next mission.
- **The book can't go stale:** `tests/test_book.py` runs every example and
  checks it earns exactly the stars its docstring promises (bug hunts: 0), and
  that it says how to run it.
