# v0.0.56 — El libro en español: capítulos 0 a 5

- **Program the Swarm in Spanish, chapters 0–5**, in `nano-bot-book/es/`
  (standard Latin American Spanish). A Spanish README with the whole contents
  table: chapters 0–5 open in Spanish, the rest open in English, marked
  "(en inglés)". Every page has *← anterior · Índice · siguiente →* bars, and
  chapter 5 leads on to the English chapter 6.
- **21 Spanish examples** in `nano-bot-book/es/code/` (16 chapter examples and
  the answers to the five challenges). Comments, what the bots say, and the
  names the reader makes up are Spanish (`META`, `RUTA`, `self.parada`);
  the game's commands stay as they are (`move_to`, `position`). Each file has
  the same lines as its English twin, so line numbers in the text match. They
  run with `./run.sh --book nano-bot-book/es/code/…` (Windows: `run --book …`),
  and the tests check that each earns the stars it promises.
- **Spanish pictures** where a picture shows code or speech: the screen tour,
  the chapter 1 grid, the crash report and "every turn" (`nano-bot-book/images/es/`).
- Words that come from the game (button names, the mission card, crash
  hints) are quoted as they appear, with their meaning in Spanish.
- The Spanish website now points to the Spanish book; the English book's
  README points Spanish readers to it.
- `tools/book_nav.py` builds the bars for both books; `tools/translations.py`
  tracks the Spanish examples in `es/code/TRANSLATIONS.txt`, so the files
  readers run carry no marker line.

## Fixed
- **Chapter 1 said the bug was on line 17; it is on line 18.** The `Windows:`
  line added to every example in v0.0.54 moved the code down one line. The
  text and the crash-report picture (and the screen tour) are updated.
