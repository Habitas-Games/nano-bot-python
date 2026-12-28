# Program the Swarm

*Learn Python by commanding a swarm of tiny robots inside a living body.*

Somewhere inside a body, a treatment is failing, and two swarms of nanobots
are racing to deliver the medicine that would fix it.
Yours does exactly what your code tells it to: collect medicine, plant
needles, dodge the immune system, and outsmart the other team. Nothing
moves until you write it.

**Program the Swarm** is a free book that turns that game into a Python
course. Every chapter teaches one idea and puts it to work straight away:
one command opens the example on its own small map, you press **Run**,
and the game tells you whether your bot did the job. Then you get a bug
to hunt and a challenge to beat. No slides, no quizzes: if the swarm
does what you meant, you've learned it.

> 🌐 **En español:** los capítulos 0 a 13 ya están traducidos, con sus
> ejemplos, en [`es/`](es/README.md).

## Who it's for

- **Never written code?** Start at [Chapter 0](chapters/00-before-you-start.md).
  The book starts from zero and goes all the way to a full strategy,
  one small step at a time. It's written for readers from about 10 years
  old, and for grown-ups who think they "aren't technical".
- **Already program?** You'll get through Parts 1–3 fast (or skip them:
  [Appendix B](appendices/b-quick-reference.md) has the whole API on a
  few pages). The real puzzle starts at
  [Chapter 14](chapters/14-the-other-team.md): a rival swarm, fog of war,
  AZN that runs out, a 50 ms turn limit, and a test bench
  to prove your ideas instead of hoping. Grab the
  [starter strategy](appendices/h-the-starter-strategy.md), then try to
  beat it on every map, or run a tournament with friends
  ([Appendix G](appendices/g-the-whole-game.md)).
- **Teaching a class or a child?** [Appendix E](appendices/e-teachers-and-parents.md)
  has session plans, the usual sticking points, pair programming and a
  class tournament.

## What's inside

- **20 chapters** in four parts, from a first order to a full strategy.
- **80 example files** that run on their own map with one command. The
  project's tests run every one of them, so they keep working.
- **A bug hunt and a challenge in every chapter**, with answers at the back.
- A Python cheat sheet, a glossary, and a guide to writing your code in
  VS Code with autocomplete.

## Read it

| | |
|---|---|
| **Part 1 · Hello, swarm** | |
| [0 · Before you start](chapters/00-before-you-start.md) | What a program is, installing nano-bot, the screen, how to use this book |
| [1 · Your first order](chapters/01-your-first-order.md) | Objects, methods, positions, comments |
| [2 · Names for things](chapters/02-names-for-things.md) | Variables, types, maths, f-strings |
| [3 · Again, and again, and again](chapters/03-again-and-again.md) | The game loop, how bots move, `self` as memory |
| [4 · Making decisions](chapters/04-making-decisions.md) | `if`, `elif`, `else`, `True` / `False` |
| **Part 2 · Thinking ahead** | |
| [5 · Lists](chapters/05-lists.md) | Lists, indexes, `len`, the off-by-one bug |
| [6 · Building things](chapters/06-building-things.md) | Building a needle, the bank, `and` / `or` / `not`, steps |
| [7 · Loops](chapters/07-loops.md) | `for` loops, `None`, the best so far |
| [8 · Make your own commands](chapters/08-your-own-commands.md) | Functions, parameters, `return` |
| [9 · What am I doing?](chapters/09-what-am-i-doing.md) | State, state machines, the collector |
| **Part 3 · A whole team** | |
| [10 · Many bots at once](chapters/10-many-bots.md) | List comprehensions, ids, dictionaries |
| [11 · Choosing from what's left](chapters/11-choosing-whats-left.md) | Fresh lists every turn, `in`, making up your mind |
| [12 · Watch out!](chapters/12-watch-out.md) | Reading the world, danger first, the lookout |
| [13 · Into the fog](chapters/13-into-the-fog.md) | Searching, `range`, building a route with a loop |
| **Part 4 · The real match** | |
| [14 · The other team](chapters/14-the-other-team.md) | Enemies, focus fire, priorities |
| [15 · Your first full strategy](chapters/15-your-first-full-strategy.md) | Planning, methods, one piece at a time, knobs |
| [16 · Bugs are clues](chapters/16-bugs-are-clues.md) | Debugging like a detective, `print` |
| [17 · Is it better? Prove it.](chapters/17-prove-it.md) | The test bench, changing one thing, measuring |
| [18 · The living body](chapters/18-the-living-body.md) | Time: doses, regrowth, sums about the future, adapting |
| [19 · Where next?](chapters/19-where-next.md) | Classes of your own, reading other people's code |
| **At the back** | |
| [A · Python cheat sheet](appendices/a-python-cheat-sheet.md) | All the Python in the book, on a few pages |
| [B · Quick reference](appendices/b-quick-reference.md) | Every bot, order and fact on a few pages |
| [C · Words to know](appendices/c-words-to-know.md) | Every new word, A to Z |
| [D · Answers](appendices/d-answers.md) | Bug hunts and challenges |
| [E · For teachers and parents](appendices/e-teachers-and-parents.md) | Sessions, sticking points, pairs, a class tournament |
| [F · Writing code in VS Code](appendices/f-vs-code.md) | Autocomplete, snippets, F5, breakpoints |
| [G · The whole game](appendices/g-the-whole-game.md) | Matches, seeds, the test bench, running a tournament |
| [H · The starter strategy](appendices/h-the-starter-strategy.md) | A whole swarm to copy: every bot, every input, the knobs to change |


## Run the examples

Every example is a file in [`code/`](code/). From the nano-bot folder:

```bash
./run.sh --book nano-bot-book/code/ch01/first_order.py   # Linux, macOS
run --book nano-bot-book/code/ch01/first_order.py        # Windows
```

It opens on its Academy map with the goals showing, your code on the
left and the Toolbox on the right. Press **Run** (Ctrl+Enter). Change
the code right there and run it again. Book examples never touch your
own Academy files or progress.

In VS Code, open an example and press **F5** → *Open this book example on
its playground* (see [Appendix F](appendices/f-vs-code.md)).
