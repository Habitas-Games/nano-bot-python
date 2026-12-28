# Chapter 8 · Make your own commands
<!-- nav -->
[← 7 · Loops](07-loops.md) · [Contents](../README.md) · [9 · What am I doing? →](09-what-am-i-doing.md)
<!-- /nav -->

*In this chapter you'll write functions: commands you invent yourself,
with names you choose, that you can use again and again.*

**Playground:** Academy map 4, *The nearest one* (again).

---

## The same sum, again and again

Look back over the last few chapters. How many times have you written
this?

```python
steps = abs(x - px) + abs(y - py)
```

Lots. And each time you had to unpack the positions into `x`, `y`, `px`
and `py` first. It works, but it's long, and it's easy to make a typo in
one copy and not the others.

You've been *calling* commands that other people wrote since Chapter 1:
`move_to`, `say`, `len`, `abs`. Now you'll write your own. A command you
write yourself is called a *function*.

---

## A function: `def`

```bash
./run.sh --book nano-bot-book/code/ch08/with_functions.py   # Linux, macOS
run --book nano-bot-book/code/ch08/with_functions.py        # Windows
```

```python
def distance(a, b):
    """Steps between two cells, going across and down (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
```

That's a whole function. Piece by piece:

```
   def distance(a, b):
   ─┬─ ────┬─── ──┬──
    │      │      └── its parameters: the details it needs, given names
    │      └── its name: what you'll call it
    └── "define": I'm making a new command
```

- **`def`** means *define*: "here's a new command".
- **`distance`** is its name. Choose names that say what it does.
- **`(a, b)`** are its *parameters*, the details it needs. Inside the
  function, `a` and `b` are names for whatever positions you hand it.
- The text in triple quotes `"""..."""` is a *docstring*: a comment
  that says what the function does. In VS Code, it pops up when you hover
  over the name.
- **`return`** hands the answer back to whoever called it.

Now, anywhere in your file, you can write:

```python
steps = distance(nano_ai.position, site.position)
```

Python jumps into the function with `a` set to the bot's position and `b`
set to the site's position, works out the sum, and `return` brings the
number back. So `steps` gets the answer.

```
   distance((9, 5), (12, 7))
        │
        ▼   a = (9, 5),  b = (12, 7)
   return abs(9 - 12) + abs(5 - 7)   →   3 + 2   →   5
        │
        ▼
   steps = 5
```

> **Big idea.** A function gives a piece of code a **name**. Once it
> works, you can stop thinking about *how* it works and just use it, like
> you use `abs()` without wondering how Python removes minus signs.

---

## Functions that use functions

The example has a second function, which uses the first:

```python
def nearest(here, sites):
    """The site closest to here."""
    best = None
    for site in sites:
        if best is None or distance(here, site.position) < distance(here, best.position):
            best = site
    return best
```

It's the "best so far" loop from Chapter 7, wrapped up with a name. You
give it a position and a list of sites, and it gives back the closest
site.

With those two functions, the main part of the strategy gets short:

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = nearest(nano_ai.position, map_info.habitas_points).position

        self.mark(target, "nearest")
        steps = distance(nano_ai.position, target)
        if steps == 1 and map_info.azn_bank >= NEEDLE_COST:
            nano_ai.build("NanoNeedle", target)
        elif steps > 1:
            nano_ai.move_to(target)
```

Run it. ⭐⭐⭐ It does exactly what `nearest.py` did in Chapter 7. The
difference is how it **reads**: *"the target is the position of the
nearest Habitas Point."* You can understand the plan without reading the
maths.

The functions sit at the top of the file, **outside** the class, with no
indentation. That means any part of your file can use them.

> **Try it.** Write a function `is_next_to(a, b)` that returns `True` when
> two cells are exactly one step apart. (One line: `return distance(a, b) == 1`.)
> Use it in the `if`.
>
> **Try it.** Write `farthest(here, sites)`. It's `nearest` with one sign
> changed.

---

## A function that gives orders

Functions don't only calculate. They can give orders too.

```bash
./run.sh --book nano-bot-book/code/ch08/toolkit.py   # Linux, macOS
run --book nano-bot-book/code/ch08/toolkit.py        # Windows
```

```python
def plant_needle(builder, point):
    """Walk the builder next to point and build a needle on it.
    Gives back True on the turn it builds, False while it's still walking."""
    if distance(builder.position, point) == 1:
        builder.build("NanoNeedle", point)
        return True
    builder.move_to(point)
    return False
```

`plant_needle` takes a **bot** and a **position**. It doesn't care which
bot or which point: give it any NanoAI and any Habitas Point and it walks
there and plants. That's what makes functions so useful: write it once,
use it for every needle you'll ever plant.

Notice the two `return`s. A function stops the moment it reaches a
`return`. If the bot is next to the point, it builds and returns `True`
straight away, and the lines below never run. Otherwise it walks and
returns `False`.

The main code now reads like a plan:

```python
        if map_info.azn_bank < NEEDLE_COST:
            nano_ai.say("all spent: needle planted!")
        elif plant_needle(nano_ai, target):
            nano_ai.say("building!")
```

> **Try it.** Add a third parameter, `label`, to `plant_needle`, and make
> it `self.mark(...)`… wait, can it? `self` belongs to the strategy, not
> to the function. Try it and read the error. Then make the function take
> the label and say it with `builder.say(label)` instead.

### Your toolkit

From here on, the book's examples start with a few small functions at
the top, like `distance`, `nearest` and `find`. They're your **toolkit**.
Real programmers build up toolkits like this over years and carry them
from project to project.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch08/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch08/bug_hunt.py        # Windows
```

```python
def distance(a, b):
    """Steps between two cells, going across and down (no diagonals)."""
    abs(a[0] - b[0]) + abs(a[1] - b[1])
```

The crash happens on turn 1, and the red line is inside `nearest`, not
`distance`:

`TypeError: '<' not supported between instances of 'NoneType' and 'NoneType'`

The hint: *"You compared two things that can't be ordered, e.g. a number
with None."*

Here's the detective work. `nearest` compares two distances with `<`. The
error says both sides were `None`, nothing at all. So `distance` gave back
nothing. Why? Look at `distance` closely. It works out the sum… and then
what does it do with it?

Without `return`, a function does its work and throws the answer away.
Python then hands back `None`. This is a common trap: the crash shows up
where the missing value is **used**, which isn't always where the
mistake **is**.

---

## Challenge ⭐

Write these functions and use them to plant on the nearest point:

1. `steps_to(bot, point)`: the distance from a bot to a position.
2. `free_points(sites)`: a new list of only the sites with
   `owner_id == -1`. (Start with an empty list, `result = []`, loop over
   the sites, and add the free ones with `result.append(site)`. Then
   `return result`.)
3. Plant on the nearest **free** point.

(Answer in Appendix D.)

---

## What you learned

- `def name(parameters):` makes a new command, a **function**.
- **Parameters** are the details a function needs, named inside it.
- `return` hands an answer back, and stops the function.
- Without `return`, a function gives back `None`.
- A docstring `"""..."""` says what a function does.
- Functions can call other functions, and can give bots orders.
- Good function names make your main code read like a plan.

## Words to know

- **function**: a named piece of code you can call again and again.
- **def**: the word that defines a function.
- **parameter**: a name for a detail a function is given.
- **argument**: the actual value you pass in when you call it.
- **return**: hand a value back from a function.
- **docstring**: the text in triple quotes that describes a function.

---

**Bug hunt answer:** `distance` needs `return`:
`return abs(a[0] - b[0]) + abs(a[1] - b[1])`.

**Next:** [a bot that knows what it's doing. →](09-what-am-i-doing.md)

---

<!-- nav -->
[← 7 · Loops](07-loops.md) · [Contents](../README.md) · [9 · What am I doing? →](09-what-am-i-doing.md)
<!-- /nav -->
