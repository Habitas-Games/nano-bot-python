# Chapter 2 · Names for things
<!-- nav -->
[← 1 · Your first order](01-your-first-order.md) · [Contents](../README.md) · [3 · Again, and again, and again →](03-again-and-again.md)
<!-- /nav -->

*In this chapter you'll give names to values so you can use them again,
do some maths with Python, and put numbers inside text.*

**Playground:** Academy map 1, *Hello, bot*.

---

## Saying it once

In Chapter 1, the talking bot wrote `(16, 3)` twice: once to walk there
and once to mark it. Imagine the goal moves to `(16, 4)`. You'd have to
find and change **every** `(16, 3)` in your file. Miss one, and the bot
walks to one place while the mark sits on another.

Programmers have a rule for this: **say it once**. Give the value a name,
and use the name everywhere.

```bash
./run.sh --book nano-bot-book/code/ch02/names.py   # Linux, macOS
run --book nano-bot-book/code/ch02/names.py        # Windows
```

```python
GOAL = (16, 3)              # a name for a place
MESSAGE = "on my way!"      # a name for some text


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(GOAL)
        nano_ai.say(MESSAGE)
        self.mark(GOAL, "goal")
```

Run it. ⭐⭐⭐ Same three stars as before. But now, to move the goal, you
change **one** line.

---

## What a name is

```python
GOAL = (16, 3)
```

This line means: *"from now on, `GOAL` means `(16, 3)`."* The `=` sign
here doesn't mean "is equal to" like in maths. It means **"store this
value under this name"**. Read it from right to left: take `(16, 3)` and
put it in a box labelled `GOAL`.

```
   GOAL  ──►  ┌─────────┐
              │ (16, 3) │
              └─────────┘
```

A name with a value stored in it is called a *variable*. You've already
used one: `nano_ai = my_bots[0]` stores your first bot under the name
`nano_ai`, so you don't have to type `my_bots[0]` every time.

Whenever Python sees the name later, it uses the value inside. So
`nano_ai.move_to(GOAL)` is exactly the same as `nano_ai.move_to((16, 3))`.
Notice there's only **one** pair of brackets now: `GOAL` already *is* the
position, brackets and all.

> **Try it.** Change `GOAL` to `(16, 5)` and run. Both the walk and the
> ring move together. Do you still get the main star? Why not?
> (Change it back afterwards.)

### Rules for names

- Letters, numbers and `_` (underscore), with no spaces. `times_asked` is
  fine; `times asked` isn't.
- They can't start with a number. `goal2` is fine; `2goal` isn't.
- Upper and lower case are **different**: `GOAL`, `Goal` and `goal` are
  three separate names.
- Pick names that say what they mean. `GOAL` is better than `g`; `nano_ai`
  is better than `thing`.

Python programmers write names in ALL CAPITALS, like `GOAL`, for values
that never change while the program runs: settings you choose before the
mission starts. Names that do change, like `nano_ai`, are in lower case.
Python doesn't force this, but everyone does it, so your code is easier
for others to read.

---

## Kinds of values

Every value in Python has a *type*: what kind of thing it is. You've met
three already:

| Type | Looks like | What it is |
|---|---|---|
| **int** | `16`, `0`, `-3` | a whole number ("integer") |
| **str** | `"on my way!"` | text, in quote marks ("string") |
| **tuple** | `(16, 3)` | a few values in round brackets, kept together |

There's a fourth you'll meet in Chapter 4, `True` / `False`, and more after
that.

Types matter because they decide what you can do. You can add two numbers.
You can't move to a string: `nano_ai.move_to("over there")` makes no sense
to Python, and it will tell you so.

---

## Doing maths

Python is a very good calculator:

| You write | You get | Name |
|---|---|---|
| `2 + 14` | `16` | add |
| `16 - 2` | `14` | subtract |
| `3 * 4` | `12` | multiply (that's a star, not an x) |
| `12 / 4` | `3.0` | divide (the `.0` means "a number with a decimal point") |
| `17 // 5` | `3` | whole-number divide: how many 5s fit in 17 |
| `17 % 5` | `2` | remainder: what's left over |

So instead of working out the goal yourself, you can let Python do it.

```bash
./run.sh --book nano-bot-book/code/ch02/doing_math.py   # Linux, macOS
run --book nano-bot-book/code/ch02/doing_math.py        # Windows
```

```python
START = (2, 3)                       # where the bot appears
STEPS = 14                           # how far right the goal is

GOAL = (START[0] + STEPS, START[1])  # START[0] is x, START[1] is y -> (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position          # unpack the (x, y) pair into two names

        nano_ai.move_to(GOAL)
        nano_ai.say(f"I'm at {x}, {y}")  # an f-string puts values inside text
        self.mark(GOAL, "goal")
```

Three new things here. Let's take them one at a time.

### 1. Getting one value out of a tuple

`START` is `(2, 3)`. To get just one of the two numbers, put its *index*
(its place in the line) in square brackets after the name:

- `START[0]` is the **first** value, `2` (counting from 0 again!),
- `START[1]` is the **second** value, `3`.

So `(START[0] + STEPS, START[1])` is `(2 + 14, 3)`, which is `(16, 3)`.

### 2. Unpacking

```python
x, y = nano_ai.position
```

`nano_ai.position` is the bot's position right now, a tuple like
`(2, 3)`. Writing two names on the left, separated by a comma, *unpacks*
it: the first value goes into `x`, the second into `y`. It's a quicker
way of writing:

```python
x = nano_ai.position[0]
y = nano_ai.position[1]
```

`position` has no brackets after it, unlike `move_to(...)`. That's because
it's not a command, it's a **fact** the bot knows about itself. Facts
like this are called *attributes*. You'll meet more: `nano_ai.hp`
(health), `nano_ai.type`, and others in the Toolbox.

### 3. Putting values inside text: f-strings

```python
nano_ai.say(f"I'm at {x}, {y}")
```

See the `f` just before the opening quote? It turns the string into an
*f-string*, where anything inside `{curly brackets}` is replaced by its
value. If `x` is `5` and `y` is `3`, the bot says `I'm at 5, 3`.

Run it and watch the bubble: the numbers change as the bot walks, because
it says where it is **right now**.

> **Try it.** Change `STEPS` to `10`. Predict where the goal ring will
> appear. Is it still on the glowing cell?
>
> **Try it.** Make the bot say how far it still has to go:
> `nano_ai.say(f"{GOAL[0] - x} to go")`. Watch it count down.
>
> **Try it.** What does `nano_ai.say(f"{2 + 2}")` show? And
> `nano_ai.say("{2 + 2}")`, with no `f`? Why are they different?

> **Heads up.** `"16"` (in quotes) is text, and `16` (no quotes) is a
> number. `"16" + "2"` gives `"162"`, two pieces of text glued together.
> `16 + 2` gives `18`. Quotes change everything.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch02/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch02/bug_hunt.py        # Windows
```

```python
GOAL = (16, 3)


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.move_to(GAOL)
        self.mark(GOAL, "goal")
```

The crash report says `NameError: name 'GAOL' is not defined`. A *NameError*
means Python met a name it has never seen. Python doesn't guess, so it
won't think "they probably meant GOAL". Find it and fix it.

This is the most common bug in the world. Typing a name slightly wrong
happens to everyone, every day. The fix takes two seconds once you know
to look for it.

---

## Challenge ⭐

Write a program with three named settings at the top:

```python
GOAL = (16, 3)
LABEL = "medicine"
GREETING = "hello"
```

The bot should walk to `GOAL`, mark it with `LABEL`, and say the greeting
followed by its current x, for example `hello from x=7`. Use an f-string.
Get all three stars.

**Extra:** make the bot say how many steps it has to go in total:
the difference in x **plus** the difference in y.

(Answers in Appendix D.)

---

## What you learned

- `name = value` stores a value in a **variable**. Read `=` as "store",
  not "equals".
- Say it once: name a value, then use the name everywhere.
- Values have **types**: `int` (whole numbers), `str` (text), `tuple`
  (values kept together).
- Python does maths: `+ - * / // %`.
- `pair[0]` and `pair[1]` get the first and second values out of a tuple;
  `x, y = pair` unpacks both.
- `f"text {name}"` puts values inside text.
- A **NameError** means a name Python doesn't know. Check the spelling.

## Words to know

- **variable**: a name with a value stored in it.
- **value**: a piece of data: a number, some text, a position…
- **type**: what kind of value something is (`int`, `str`, `tuple`…).
- **int**: a whole number.
- **tuple**: a few values in round brackets, like `(16, 3)`.
- **index**: a value's place in a tuple or list, counting from 0.
- **unpacking**: splitting a tuple into separate names: `x, y = position`.
- **attribute**: a fact an object knows about itself, like `nano_ai.position`.
- **f-string**: a string with an `f` in front, where `{name}` is replaced by its value.

---

**Bug hunt answer:** `GAOL` should be `GOAL`.

**Next:** [your code runs more than once… a lot more. →](03-again-and-again.md)

---

<!-- nav -->
[← 1 · Your first order](01-your-first-order.md) · [Contents](../README.md) · [3 · Again, and again, and again →](03-again-and-again.md)
<!-- /nav -->
