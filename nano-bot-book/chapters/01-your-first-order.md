# Chapter 1 · Your first order
<!-- nav -->
[← 0 · Before you start](00-before-you-start.md) · [Contents](../README.md) · [2 · Names for things →](02-names-for-things.md)
<!-- /nav -->

*In this chapter you'll give a bot its first command, learn how the game
finds places on the map, and fix your first bug.*

**Playground:** Academy map 1, *Hello, bot*.

---

## A bot is waiting

Your first nanobot has just arrived in the body. It's called the
**NanoAI**: the leader of your swarm, and the only bot that can build
others. Later you'll build the rest of the team. Here's the whole swarm,
in the two team colours, Cyan and Amber:

![The eight nanobots](../images/bots-roster.png)

You start as Cyan, with only the hexagon on the left. Right now it's standing on the left of a small chamber, waiting
for orders.

Somewhere on the right, a cell is glowing. Your job: walk the bot there.

Open the example:

```bash
./run.sh --book nano-bot-book/code/ch01/first_order.py   # Linux, macOS
run --book nano-bot-book/code/ch01/first_order.py        # Windows
```

Here's the code (`code/ch01/first_order.py`), without its top part:

```python
from nanobot.api.nano_strategy import NanoStrategy


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]          # your first (and only) bot

        nano_ai.move_to((16, 3))      # walk to x = 16, y = 3
```

Press **Run**. The bot walks across the chamber and stops on the glowing
cell. ⭐ One star.

That's your first program! Now let's understand it line by line.

---

## The parts you don't have to touch (yet)

The first five lines are the same in every nano-bot program. Think of them
as the envelope your instructions go in:

```python
from nanobot.api.nano_strategy import NanoStrategy

class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
```

In plain words they say: *"Here's a plan for my swarm. When the game asks
what to do next, here's the answer."* You'll learn what `class` and `def`
mean properly later in the book. For now, two things matter:

1. The game reads everything **indented underneath** `what_to_do_next`.
   That's where your orders go.
2. The game hands you `my_bots`, a list of your bots. `my_bots[0]` is the
   first one. At the start of a mission that's your NanoAI.

> **Heads up.** Indentation is the spaces at the start of a line. In
> Python they mean something: they show which lines belong together. Your
> orders must line up exactly under `nano_ai = …`, 8 spaces in.
> The game's editor adds the spaces for you when you press Enter.

---

## Things and their commands

Now the interesting line:

```python
nano_ai.move_to((16, 3))
```

`nano_ai` is a **thing** in your program: one particular bot. In
programming, a thing like this is called an *object*. Objects know facts
about themselves (where they are, how healthy they are) and they know how
to do things (move, talk, build).

To tell an object to do something, you write:

```
the object   a dot   the command   brackets with any details
  nano_ai      .       move_to      ((16, 3))
```

A command that belongs to an object is called a *method*, and using it is
called *calling* the method. So `nano_ai.move_to((16, 3))` is "calling the
`move_to` method on `nano_ai`". Programmers say it like that all the time.

The brackets at the end are where you give the details. `move_to` needs
one detail: **where**.

---

## Where is (16, 3)?

The arena is a grid of square cells, like squared paper. Every cell has an
address made of two numbers:

- **x**: how far **across** from the left edge,
- **y**: how far **down** from the top edge.

Both start counting at **0**, not 1. Programmers almost always count from
0. It feels strange for about a day, then you stop noticing.

![Hello, bot with the coordinates of every cell](../images/ch01-grid.png)

The numbers along the top are **x**, the numbers down the side are **y**.

Your NanoAI is at **(2, 3)**: 2 across, 3 down.
The glowing goal is at **(16, 3)**: 16 across, 3 down.
The pale area around the chamber is **bone**, which nothing can walk
through. (The orange bot at the bottom is the other team. In these early
missions it's asleep.)

An address written as `(16, 3)` is called a *position*. It's always
**x first, then y**, in round brackets with a comma between them.

That explains the double brackets in `move_to((16, 3))`:

- the **outer** brackets belong to `move_to`, holding its details;
- the **inner** brackets are the position `(16, 3)` itself.

`move_to` takes **one** detail, a position, and a position happens to be
written with brackets too.

> **Try it.** Change `(16, 3)` to `(16, 1)`. Before you run: where will the
> bot go? Will you still get the star? (Run it and see. The mission card
> only gives the star for the glowing cell.)
>
> **Try it.** Send the bot to `(2, 1)`, straight up from where it starts.
> Then to `(18, 5)`, the bottom-right corner.
>
> **Try it.** Send it to `(0, 0)`. That's bone! What does the bot do?
> (It stays where it is. Nothing can stand inside bone, so there's no
> way to get there, and the bot doesn't move at all. Computers do exactly
> what you say, even when it can't work.)

---

## Notes for humans: comments

Look at the end of the lines:

```python
nano_ai.move_to((16, 3))      # walk to x = 16, y = 3
```

Everything after a `#` is a *comment*: a note for people. Python skips it
completely. Use comments to explain **why** you wrote something, for
anyone who reads your code later, including future you.

You can also turn a line of code **off** by putting `#` at the start:

```python
        # nano_ai.move_to((16, 3))
```

Now Python ignores it, and the bot just stands there. Delete the `#` and
the line works again. Programmers do this all the time to test things.

---

## More than one order

Open the second example:

```bash
./run.sh --book nano-bot-book/code/ch01/talking_bot.py   # Linux, macOS
run --book nano-bot-book/code/ch01/talking_bot.py        # Windows
```

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to((16, 3))        # an order: walk
        nano_ai.say("on my way!")       # an order: show a speech bubble
        self.mark((16, 3), "goal")      # a note for YOU: ring the cell
```

Two new commands:

- `nano_ai.say("on my way!")` shows a speech bubble over the bot. The words
  go inside **quote marks**. In Python, text in quotes is called a
  *string*, short for "a string of letters".
- `self.mark((16, 3), "goal")` draws a ring with a label on a cell. This
  one starts with `self`, not `nano_ai`, because it isn't an order for a
  bot. It's a note your program draws on the map so **you** can see what
  it's thinking. `mark` takes two details, a position and a label,
  separated by a comma.

Run it. ⭐⭐⭐ All three stars.

> **Try it.** Make the bot say your name. Then try a long message. Bubbles
> show up to 32 letters, so what happens to the rest?
>
> **Try it.** Add a second mark: `self.mark((2, 3), "start")`. Can you
> add a third one, anywhere you like?
>
> **Try it.** Remove one quote mark from `"on my way!"` and press Run.
> Read what the game tells you, then put it back.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch01/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch01/bug_hunt.py        # Windows
```

```python
        nano_ai = my_bots[0]

        nano_ai.move_to(16, 3)
```

Press Run. The bot doesn't move, line 17 of your code turns red, and the
panel under your code shows a **crash report**:

![The crash report under the code](../images/ch01-crash-report.png)
 Don't worry: a crash isn't
a disaster, it's a clue. The report tells you:

- **what** went wrong:
  `TypeError: BotProxy.move_to() takes 2 positional arguments but 3 were given`
- **where**: which line of your file,
- and a **hint** in plain words:
  *"Positions go in as one pair: `move_to((x, y))`, note the double brackets."*

The message in the middle looks scary, so let's translate it.
`move_to` expected **one** detail (Python counts one extra hidden detail,
which is why it says 2), but it got **two** separate numbers, 16 and 3,
instead of one position. Look at the brackets. Can you fix it?

(Answer at the end of the chapter.)

> **Big idea.** Errors are the computer telling you exactly where it got
> confused. Read them slowly, then look at the line they point to.
> Every programmer sees error messages every day, including the ones
> who've done it for 30 years.

---

## Challenge ⭐

Make a copy of `talking_bot.py` and change it so the bot:

1. walks to the goal at (16, 3),
2. says `"hello, body"`,
3. rings the goal with the label `"medicine here"`, **and**
4. rings the bot's starting cell (2, 3) with the label `"I started here"`.

Get all three stars. (Answer in Appendix D.)

---

## What you learned

- Your orders go **inside** `what_to_do_next`, indented 8 spaces.
- `my_bots[0]` is your first bot, the NanoAI.
- An **object** is a thing in your program; a **method** is a command it
  knows. You call it with `object.method(details)`.
- A **position** is `(x, y)`: x across from the left, y down from the top,
  both counting from 0.
- Text in quotes is a **string**. `#` starts a **comment** that Python skips.
- When your code crashes, the line turns red and the **crash report**
  under your code says what went wrong, where, and gives a hint.

## Words to know

- **object**: a thing in a program that has its own facts and commands.
- **method**: a command that belongs to an object.
- **call**: to use a method: `nano_ai.move_to(...)`.
- **position**: a cell's address, `(x, y)`.
- **string**: text inside quote marks, like `"hello"`.
- **comment**: a note after `#` that Python ignores.
- **indentation**: the spaces at the start of a line, showing which lines belong together.
- **bug**: a mistake in a program.

---

**Bug hunt answer:** a position needs its own brackets:
`nano_ai.move_to((16, 3))`.

**Next:** [giving names to things. →](02-names-for-things.md)

---

<!-- nav -->
[← 0 · Before you start](00-before-you-start.md) · [Contents](../README.md) · [2 · Names for things →](02-names-for-things.md)
<!-- /nav -->
