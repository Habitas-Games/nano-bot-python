# Program the Swarm

*A first book of programming, with tiny robots in a giant body.*

A whole book that teaches **Python from zero** with nano-bot, for kids
from about 10, teenagers, and grown-ups who have never written a line of
code. Every chapter teaches one idea, uses it straight away on a small
Academy map, and ends with a bug hunt and a challenge.

## Read it

| | |
|---|---|
| [0 · Before you start](chapters/00-before-you-start.md) | What a program is, installing nano-bot, how to use this book |
| [1 · Your first order](chapters/01-your-first-order.md) | Objects, methods, positions, comments |
| [2 · Names for things](chapters/02-names-for-things.md) | Variables, types, maths, f-strings |
| [3 · Again, and again, and again](chapters/03-again-and-again.md) | The game loop, `self` as memory |
| [4 · Making decisions](chapters/04-making-decisions.md) | `if`, `elif`, `else`, `True` / `False` |
| [D · Answers](appendices/d-answers.md) | Bug hunts and challenges |

The rest of the book is planned in [OUTLINE.md](OUTLINE.md).

## Run the examples

Every example is a file in [`code/`](code/). From the nano-bot folder:

```bash
./run.sh --book nano-bot-book/code/ch01/first_order.py
```

It opens on its Academy map with the goals showing, your code on the
left and the Toolbox on the right. Press **Run** (Ctrl+Enter). Change
the code right there and run it again. Book examples never touch your
own Academy files or progress.

## For writers

- [STYLE.md](STYLE.md): voice, code rules and the shape of a chapter.
- [OUTLINE.md](OUTLINE.md): the whole book and what's done.
- `tests/test_book.py` runs every file in `code/` on its playground and
  checks it earns the stars its docstring promises (`Stars: N`). Bug hunts
  promise 0. Run `.venv/bin/python -m pytest tests/test_book.py`.
