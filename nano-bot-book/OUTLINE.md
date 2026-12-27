# Program the Swarm — the plan for the whole book

*A first book of programming, with tiny robots in a giant body.*

**Who it's for:** anyone from about 10 years old who has never programmed:
kids, teenagers, and grown-ups starting from zero. Nothing is assumed except
being able to type and save a file.

**What you'll be able to do at the end:** write a complete Python program
that runs a swarm of nanobots in a real nano-bot match, test it, find its
bugs, and make it better.

**How it works:** every chapter teaches one programming idea, uses it at
once on a small Academy map (a *playground*), and ends with a challenge.
Every example in `code/` opens in the game with one command and earns the
stars the chapter says it will. The book's tests check that
(`tests/test_book.py`), so the code in the book always works.

Status: ✅ written · 🟡 drafted · ⬜ planned

---

## Part 1 — Hello, swarm

| # | Chapter | You learn | Playground | Status |
|---|---|---|---|---|
| 0 | **Before you start** | What a program is; installing nano-bot; how to use this book | — | ✅ |
| 1 | **Your first order** | Objects, methods, calling a method; `(x, y)` positions; comments | 1 · Hello, bot | ✅ |
| 2 | **Names for things** | Variables, numbers, text, f-strings, tuples and unpacking | 1 · Hello, bot | ✅ |
| 3 | **Again, and again, and again** | The game loop; `self` as memory; `__init__` | 1 · Hello, bot | ✅ |
| 4 | **Making decisions** | `if`, `else`, `elif`; `==`, `<`, `>`; `True` / `False` | 1 and 2 | ✅ |

## Part 2 — Thinking ahead

| # | Chapter | You learn | Playground | Status |
|---|---|---|---|---|
| 5 | **Lists** | Lists, indexes, `len`, counting from 0, the "one past the end" bug | 2 · Waypoints | ✅ |
| 6 | **Building things** | Arithmetic with a budget; `and` / `or` / `not`; the AZN bank | 3 · Plant a needle | ✅ |
| 7 | **Loops** | `for` loops; finding the best of many; `None` | 4 · The nearest one | ✅ |
| 8 | **Make your own commands** | Functions, parameters, `return`; reusing your helpers | 4 · The nearest one | ✅ |
| 9 | **What am I doing?** | State: a bot that remembers its job; a tiny state machine | 5 · Carry the dose | ✅ |

## Part 3 — A whole team

| # | Chapter | You learn | Playground | Status |
|---|---|---|---|---|
| 10 | **Many bots at once** | Looping over your bots; filtering; counting by type | 6 · Production line | ⬜ |
| 11 | **Don't all go to the same place** | Sets; choosing from what's left; claiming jobs | 7 · Spread out | ⬜ |
| 12 | **Watch out!** | Reading the world; distances; waiting for a safe moment | 8 · Immune patrol | ⬜ |
| 13 | **Into the fog** | Dictionaries; remembering what you've seen; exploring | 9 · Fog of war | ⬜ |

## Part 4 — The real match

| # | Chapter | You learn | Playground | Status |
|---|---|---|---|---|
| 14 | **The other team** | Reacting to enemies; defend and walls; priorities | 10 · Hold the line | ⬜ |
| 15 | **Your first full strategy** | Putting it together; splitting a big program into pieces | 11 · Final exam | ⬜ |
| 16 | **Bugs are clues** | Debugging like a detective: marks, lines, the crash report, `print()`, Live mode | any | ⬜ |
| 17 | **Is it better? Prove it.** | Testing with the bench; seeds; changing one thing at a time | real maps | ⬜ |
| 18 | **The living body** | Doses and regrowth; planning over time; a strategy that adapts | real maps | ⬜ |
| 19 | **Where next?** | Classes of your own, reading other people's code, what to learn next | — | ⬜ |

## At the back

- **A. Python cheat sheet**: everything the book used, on two pages.
- **B. nano-bot quick reference** ✅: bots, orders, map info, scoring.
- **C. Words to know**: the glossary.
- **D. Answers** ✅ (chapters 1–9): bug hunts and challenges, chapter by chapter.
- **E. For teachers and parents**: lesson plans, timing, what to look for.
- **F. Writing code in VS Code** ✅: setup, autocomplete, snippets, breakpoints.
- **G. The whole game** ✅: the menu, real matches, seeds, the test bench,
  running a tournament (in the game, from the terminal, and for a class),
  making maps.

---

## Every chapter has

- **A story beat.** One or two sentences of the mission, so the code has a reason.
- **The big idea.** The one programming concept, explained with no jargon first.
- **Code you run.** Short examples in `code/chNN/`, each opened with one command.
- **Try it.** Small changes to make right now and predict before you run.
- **Bug hunt.** A file with one mistake. Read the crash report, find it, fix it.
- **Challenge.** A bigger task; the answer is in the back.
- **Pictures from the real game.** Maps with coordinates, routes with turn
  numbers, labelled screens. `tools/make_images.py` draws them all from the
  game itself, so they stay true when the game changes.
- **What you learned** and **Words to know**: a recap to come back to.
