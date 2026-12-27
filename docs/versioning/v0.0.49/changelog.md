# v0.0.49 — Program the Swarm, Part 2, with pictures

- **Chapters 5–9 written** (Part 2, *Thinking ahead*): lists and the
  off-by-one bug; building a needle (the bank, Manhattan distance, `and` /
  `or` / `not`); `for` loops and "best so far"; functions; state and state
  machines with a collector. Each with examples, *Try it* changes, a bug hunt
  (including two that don't crash: bugs you find by reading what your code
  did) and a challenge with a tested answer.
- **Pictures from the real game** in `nano-bot-book/images/`: the book
  screen with numbered parts, a map with every cell's coordinates, the crash
  report, the same code at turns 1/5/10, a bot's route with turn numbers
  around bone, the cells you can build from, distances to every point, the
  collector's two jobs, the eight bots, a match and a tournament.
  `nano-bot-book/tools/make_images.py` draws them from the game, so they
  can be remade whenever the game changes.
- **Appendix B** (quick reference), **Appendix F** (VS Code for learners:
  setup, autocomplete, snippets, breakpoints) and **Appendix G** (the menu,
  real matches, seeds, the test bench, running a tournament in the game,
  from the terminal and for a class, the map editor). Appendix D now has
  answers for chapters 1–9, with measurements for the chapter 9 challenge.
- **VS Code:** F5 → *Open this book example on its playground* runs
  `main.py --book` on the open file.
- Chapter 0 shows the real screen instead of a drawing; chapter 1 shows the
  bots, the coordinate grid and the crash report; chapter 3 explains how bots
  move (one cell at a time, around bone, never diagonally).
- 37 example files in the book, all checked by `tests/test_book.py`.
