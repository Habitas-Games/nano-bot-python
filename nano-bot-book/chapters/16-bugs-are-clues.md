# Chapter 16 · Bugs are clues
<!-- nav -->
[← 15 · Your first full strategy](15-your-first-full-strategy.md) · [Contents](../README.md) · [17 · Is it better? Prove it. →](17-prove-it.md)
<!-- /nav -->

*In this chapter there's no new Python. There's a mystery: a strategy
that runs without a single error, and loses. You'll solve it the way
programmers do, like a detective: gather clues, make a guess, test it.*

**Playground:** Academy map 11, *Final exam* (the same match as
Chapter 15).

---

## The hardest bugs don't crash

A crash is a gift. The game stops on the line, shows the red line,
explains the error and shows you your variables. You've fixed dozens by
now.

The hard bugs are the quiet ones. The code runs, the bots are busy,
nothing is red… and the result is wrong. Python can't tell you what's
wrong, because as far as Python knows, nothing is. Only you know what you
**meant**.

---

## The mystery

A friend wrote their own version of Chapter 15's strategy. It looks
almost the same. Run it:

```bash
./run.sh --book nano-bot-book/code/ch16/mystery.py   # Linux, macOS
run --book nano-bot-book/code/ch16/mystery.py        # Windows
```

It plants two needles and builds three collectors. The collectors walk
about, busy. No errors. And at the end: **186,933** to the example
strategy's **230,533**. It loses. Chapter 15's version won with 381,795.

So something is different. But what?

---

## The detective's method

Detectives don't guess wildly, and they don't change things at random
hoping the problem goes away. They work in steps:

1. **What did I expect?** Collectors fill up at a node, carry 20 AZN to
   their needle, and keep the needle well fed.
2. **What actually happened?** We lost, so the needles can't be well fed.
   That's still a guess. We need to **see** it.
3. **Gather clues.** Make the code show you what it knows.
4. **Make a guess** that explains every clue. (Scientists call it a
   *hypothesis*.)
5. **Test the guess** by changing **one** thing, and run again.

---

## Gathering clues

You have more tools than you might think:

| Tool | What it shows | Where you see it |
|---|---|---|
| `bot.say("…")` | a bubble over a bot | the arena |
| `self.mark(cell, "…")` | a ring and a label on a cell | the arena |
| `self.line(a, b)` | a line between two cells | the arena |
| `print(…)` | any text you like | *What your code did*, under **print()** |
| *What your code did* | every order each bot got this turn, and why some didn't work | under your code |
| **Space**, **←**, **→** | pause, and step back or forward one turn at a time | the play bar |

`print` is new. It's Python's oldest debugging tool: it writes text out
for you, and nobody else. Your bots never see it. The game catches it
and shows it for the turn it was printed on.

Here's the mystery with three clues added. **Nothing it does has
changed**: only what it shows.

```bash
./run.sh --book nano-bot-book/code/ch16/clues.py   # Linux, macOS
run --book nano-bot-book/code/ch16/clues.py        # Windows
```

```python
        # Clue 1: how much is in every node?
        for node in map_info.azn_nodes:
            self.mark(node.position, f"{node.quantity}", "green")

        # Clue 2: a report every 100 turns (look for it under "print()").
        if map_info.turn % 100 == 0:
            for site in map_info.habitas_points:
                if site.position in needles:
                    print(f"turn {map_info.turn}: needle at {site.position} holds {site.azn_stored} AZN")
```

and each collector says what it carries:

```python
            collector.say(f"{job} {collector.azn}")      # clue 3: what it carries
```

`map_info.turn % 100 == 0` is `True` on turns 100, 200, 300… (the
remainder after dividing by 100 is 0), so the report doesn't flood you.

---

## Reading the clues

Pause on turn 100 and read under **print()**:

```
turn 100: needle at (8, 8) holds 34 AZN
turn 100: needle at (8, 41) holds 0 AZN
```

Step on to turn 400, then 800:

```
turn 800: needle at (8, 8) holds 24 AZN
turn 800: needle at (8, 41) holds 22 AZN
```

**Clue A:** the needles never get past about 25 AZN. A well-fed needle
should climb towards 100. So the collectors aren't bringing much.

Now watch one collector near your first needle, around turn 300. Step
with **→** and read its bubble and the green numbers on the nodes:

```
   turn 301   collecting 0   walking to the node at (5, 11), which has 1 AZN
   turn 313   collecting 0   it arrives: the node is at 0. It turns round, towards (11, 5)
   turn 321   collecting 0   (5, 11) has grown back to 1. It turns round again
   turn 329   collecting 1   it got 1 AZN. The node is empty: off to (11, 5)…
   turn 331   collecting 1   …and back: (5, 11) has 1 again
```

**Clue B:** the collector is walking back and forth between two nodes,
collecting 1 AZN at a time. In 40 turns it collected 2 AZN.

**Clue C:** look at the other green numbers: **40, 40, 40**. Three full
nodes, right next to it, that nobody visits.

---

## The guess, and the test

Which line of code chooses the node? This one, in `run_collectors`:

```python
        nodes = [node.position for node in map_info.azn_nodes if node.quantity > 0]
```

"Nodes with more than 0 AZN." A node with **1** AZN counts. It's the
nearest to the needle, so it's chosen. A collector empties it in one
turn, so it drops out of the list and the next node is chosen… then it
grows back to 1, and it's chosen again. Does that remind you of
something? It's Chapter 11's NanoAI that kept changing its mind.

**The guess:** collectors waste their time on nearly empty nodes,
because "more than 0" is too little to be worth the trip.

**The test:** change that **one** line so a node needs at least 5 AZN
(one turn of collecting):

```python
        nodes = [node.position for node in map_info.azn_nodes if node.quantity >= 5]
```

That is exactly Chapter 15's line, with its knob `NODE_MINIMUM = 5`. The
score goes from 186,933 to **381,795**: from losing to winning by 66%.
One line. The guess explained every clue, and the test proved it.

> **Big idea.** When the code runs but the result is wrong, don't
> change things at random. Make the code **show** you what it knows,
> find a guess that explains every clue, and test it by changing one
> thing.

> **Heads up.** When the mystery is solved, take the clues out (or turn
> them into comments). A strategy that prints every turn makes the
> panel hard to read.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch16/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch16/bug_hunt.py        # Windows
```

The needle goes up and then… nothing. No collector ever appears. No
crash. Pause on any turn after the needle is planted and read **What
your code did** for the NanoAI. It tells you the order it got, and why
that order didn't work.

---

## Challenge ⭐

Be your own detective. Take **your** strategy from the Academy, or
Chapter 15's, and add one clue you've never used: `self.line` from the
NanoAI to the point it's heading for, and a `print` every 250 turns
with the score-making facts (`map_info.azn_bank`, and how much AZN each
of your needles holds). Run a whole match and write down one thing you
didn't know about your own strategy.

(There's no answer for this one in Appendix D: it's about **your**
code. There are some ideas, though.)

---

## What you learned

- The hardest bugs don't crash: the code does exactly what you wrote,
  not what you meant.
- The detective's method: expect, observe, gather clues, guess, test.
- Clues: `say`, `mark`, `line`, `print`, *What your code did*, and
  stepping one turn at a time.
- `print(…)` shows text under **print()** for that turn; only you see it.
- `turn % 100 == 0` does something every 100 turns.
- Change **one** thing to test a guess.

## Words to know

- **debugging**: finding and fixing the mistakes in a program.
- **`print`**: shows text for you, the programmer.
- **hypothesis**: a guess that explains the clues, and that you can test.

---

**Bug hunt answer:** the NanoAI builds at `(x, y + 2)`, two cells below
it. *What your code did* says: *"build failed: the cell must be next to
the NanoAI (1 step, no diagonals) and not bone."* It should be
`(x, y + 1)`. (Better still, use `free_cell_next_to`, which also checks
for bone.)

**Next:** [is it better? Prove it. →](17-prove-it.md)

---

<!-- nav -->
[← 15 · Your first full strategy](15-your-first-full-strategy.md) · [Contents](../README.md) · [17 · Is it better? Prove it. →](17-prove-it.md)
<!-- /nav -->
