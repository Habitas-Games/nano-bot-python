# Chapter 4 · Making decisions
<!-- nav -->
[← 3 · Again, and again, and again](03-again-and-again.md) · [Contents](../README.md) · [5 · Lists →](05-lists.md)
<!-- /nav -->

*In this chapter your code will start making choices: doing one thing or
another depending on what's happening in the body.*

**Playgrounds:** Academy map 1, *Hello, bot*, and map 2, *Waypoints*.

---

## Are we there yet?

So far your bot does the same thing every turn, whatever happens. Real
bots need to *react*: "if the patrol is close, wait", "if I'm full,
deliver". Let's start small. A bot that knows when it has arrived.

```bash
./run.sh --book nano-bot-book/code/ch04/arrived.py   # Linux, macOS
run --book nano-bot-book/code/ch04/arrived.py        # Windows
```

```python
GOAL = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        self.mark(GOAL, "goal")

        if nano_ai.position == GOAL:       # == asks "are these the same?"
            nano_ai.say("made it!")
        else:
            nano_ai.say("walking...")
            nano_ai.move_to(GOAL)
```

Run it. The bot says `walking...` all the way, and `made it!` once it
stands on the goal. ⭐⭐⭐

---

## `if` and `else`

```python
        if nano_ai.position == GOAL:
            nano_ai.say("made it!")
        else:
            nano_ai.say("walking...")
            nano_ai.move_to(GOAL)
```

Read it out loud, almost like English: *"If the bot's position is the
goal, say made it. Otherwise, say walking and move to the goal."*

The parts:

- `if`, then a **question**, then a colon `:`.
- The lines **indented** underneath run only when the answer is yes.
- `else:` (optional) and the lines indented under it run only when the
  answer is no.

Every turn, exactly **one** of the two blocks runs, never both, never
neither.

```
                    ┌──────────────────────────┐
                    │ position == GOAL ?       │
                    └────────────┬─────────────┘
                     yes ┌───────┴───────┐ no
                         ▼               ▼
                 say "made it!"   say "walking..."
                                  move_to(GOAL)
```

The indentation is how Python knows which lines belong to `if` and which
to `else`. The lines indented one step further (4 more spaces) are
"inside". When the indentation goes back, you're outside again. That's
why the `self.mark` line, *above* the `if`, runs every turn whatever
happens.

> **Heads up.** Don't forget the colon `:` at the end of the `if` and
> `else` lines. Forgetting it is the second most common bug in the world
> (after spelling a name wrong).

---

## Questions: `True` and `False`

The question after `if` is called a *condition*. Python works out its
answer, and the answer is always one of two special values: `True` or
`False`. This is a new type, called *bool* (after George Boole, who
worked out the maths of true and false in the 1800s).

The ways to ask questions about values:

| You write | Asks | Example that's True |
|---|---|---|
| `a == b` | are they the same? | `3 == 3` |
| `a != b` | are they different? | `3 != 4` |
| `a < b` | is a smaller? | `2 < 5` |
| `a > b` | is a bigger? | `5 > 2` |
| `a <= b` | is a smaller, or the same? | `5 <= 5` |
| `a >= b` | is a bigger, or the same? | `6 >= 5` |

> **Heads up.** One `=` **stores** a value: `goal = (16, 3)`.
> Two `==` **ask** whether two values are the same: `position == goal`.
> Mixing them up is so common that Python checks for it, as you'll see in
> the bug hunt.

---

## Waiting for the right moment

Conditions don't have to be about position. Here's a bot that waits for
a countdown before it sets off:

```bash
./run.sh --book nano-bot-book/code/ch04/wait_for_it.py   # Linux, macOS
run --book nano-bot-book/code/ch04/wait_for_it.py        # Windows
```

```python
GOAL = (16, 3)
START_TURN = 20


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if map_info.turn < START_TURN:
            nano_ai.say(f"{START_TURN - map_info.turn}...")
        else:
            nano_ai.say("go!")
            nano_ai.move_to(GOAL)
```

While the turn number is smaller than 20, the bot counts down out loud:
`19...`, `18...`, and so on. From turn 20 on, it goes. ⭐⭐ (There's no
mark this time, so no third star.)

> **Try it.** Change `<` to `>`. Before you run, predict: what will the
> bot do now? Were you right?
>
> **Try it.** Make it wait until turn 50. Does it still reach the goal
> before the mission's 120 turns run out?
>
> **Try it.** Add a mark on the goal so you get all three stars. Where
> does the line go: inside the `if`, inside the `else`, or before both?

---

## More than two choices: `elif`

Sometimes there are more than two possibilities. For that there's
`elif`, short for **"else, if"**. Python checks each question in order,
top to bottom, and runs the **first** block whose answer is `True`. The
rest are skipped.

Time for a bigger room. Academy map 2 has three stops to visit in order:

```bash
./run.sh --book nano-bot-book/code/ch04/three_stops.py   # Linux, macOS
run --book nano-bot-book/code/ch04/three_stops.py        # Windows
```

```python
FIRST = (4, 2)
SECOND = (17, 2)
THIRD = (10, 8)


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.target = FIRST              # where we're heading right now

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        if nano_ai.position == FIRST:     # arrived at the first stop?
            self.target = SECOND
        elif nano_ai.position == SECOND:  # or at the second?
            self.target = THIRD

        self.line(nano_ai.position, self.target)    # draw where it's going
        nano_ai.move_to(self.target)
```

This puts Chapter 3's memory together with decisions:

- `self.target` remembers where the bot is heading. It starts at `FIRST`.
- When the bot stands on the first stop, the target changes to the second.
- When it stands on the second, the target changes to the third.
- Otherwise (on the way somewhere), nothing changes, and there's no
  `else` at all. That's allowed: `else` is optional.

`self.line(a, b)` draws a line between two cells, so you can see where
your program has decided to go. Run it: the line jumps to the next stop
each time the bot arrives. ⭐⭐⭐ The third star is for finishing by
turn 65, and this route does it.

Why does it need `self.target` at all? Try to imagine it without: the
moment the bot leaves the first stop, `position == FIRST` is `False`
again, and it would forget it ever went there. The memory is what lets
it move **on**.

> **Try it.** Swap the order: visit `SECOND` first, then `FIRST`, then
> `THIRD`. Which lines do you need to change? Do you still finish by turn
> 65?
>
> **Try it.** Make the bot say which stop it's heading for:
> `nano_ai.say(f"going to {self.target}")`.
>
> **Try it.** What if you used `if` instead of `elif` on the second
> question? Run it and see. Does it make a difference here? Can you think
> of a time when it would?

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch04/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch04/bug_hunt.py        # Windows
```

```python
        if nano_ai.position = GOAL:
            nano_ai.say("made it!")
        else:
            nano_ai.move_to(GOAL)
```

This time it doesn't even get to turn 1: the crash report says the file
*could not be loaded* and shows a `SyntaxError`. *Syntax* means the
grammar of the language. Python read your file before running it, found
a sentence that isn't grammatical Python, and stopped.

Look at what the error says at the end:
*"Maybe you meant '==' instead of '='?"* Python even guessed what you
meant. Fix it.

---

## Challenge ⭐

On Academy map 1 (*Hello, bot*), write a bot that:

1. while the turn is below 10, stays still and says `"ready?"`,
2. from turn 10, walks to the goal (16, 3) saying `"walking"`,
3. once it's on the goal, says `"made it on turn N"`, where N is the
   turn it got there. (Hint: remember the turn in `self.arrived_on` the
   first time it arrives. Start it at `0` in `__init__`, and only store
   it if it's still `0`.)

Mark the goal, too. Get all three stars.

(Answer in Appendix D.)

---

## What you learned

- `if condition:` runs the indented lines only when the condition is `True`.
- `else:` runs when it's `False`. `elif condition:` asks another question.
- Python checks top to bottom and runs only the **first** matching block.
- Conditions use `==  !=  <  >  <=  >=`, and give `True` or `False`.
- `=` stores, `==` compares.
- Memory (`self.target`) plus decisions lets a bot move through a plan.
- A **SyntaxError** means Python couldn't read your file at all.

## Words to know

- **condition**: a question whose answer is `True` or `False`.
- **bool**: the type of `True` and `False`.
- **if / elif / else**: run different code depending on conditions.
- **block**: the indented lines that belong together under an `if`, `else`, method…
- **syntax**: the grammar rules of a programming language.
- **SyntaxError**: Python couldn't understand your file's grammar.

---

**Bug hunt answer:** `if nano_ai.position == GOAL:`, with two equals signs.

**Next:** [lists, and a bot that follows a route of any length. →](05-lists.md)

---

<!-- nav -->
[← 3 · Again, and again, and again](03-again-and-again.md) · [Contents](../README.md) · [5 · Lists →](05-lists.md)
<!-- /nav -->
