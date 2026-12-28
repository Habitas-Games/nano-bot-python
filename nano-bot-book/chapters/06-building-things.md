# Chapter 6 · Building things
<!-- nav -->
[← 5 · Lists](05-lists.md) · [Contents](../README.md) · [7 · Loops →](07-loops.md)
<!-- /nav -->

*In this chapter your NanoAI builds its first NanoNeedle. You'll count
steps, check your budget, and combine questions with `and`, `or` and
`not`.*

**Playground:** Academy map 3, *Plant a needle*.

---

## The receptor site

Remember the mission: get the medicine to special spots deep in the body.
Those spots are called **Habitas Points**. A **NanoNeedle** planted on one
starts delivering medicine, and that's how you score points.

Your NanoAI is the only bot that can build. Building costs **AZN**, the
same medicine you're delivering, taken from your team's *bank*. A needle
costs **40**. On this map you start with exactly 40: enough for one
needle, and no second chance.

There's one rule about building that catches everyone:

> **Big idea.** A NanoAI builds on a cell **exactly one step away**:
> left, right, up or down. Not on its own cell, not two steps away.

So the plan is: walk towards the point, and on the turn you're **next to
it**, build.

![The cells you can build from, and the steps to the point](../images/ch06-build-next-to.png)

The numbers are how many steps each cell is from the Habitas Point. The
green cells are 1 step away: build from there.

---

## Counting steps

How many steps is the bot from the point? Bots can't move diagonally, so
it's the steps **across** plus the steps **down**:

```
   bot at (11, 4), point at (15, 4):   across 15 - 11 = 4, down 4 - 4 = 0  →  4 steps
   bot at (15, 6), point at (15, 4):   across 15 - 15 = 0, down 4 - 6 = -2 →  2 steps?
```

Wait: "down -2"? If the bot is **below** the point, the subtraction gives
a negative number. Steps can't be negative. You need the size of the
number without its sign. Python has a function for that, `abs()`, short
for *absolute value*:

| You write | You get |
|---|---|
| `abs(4)` | `4` |
| `abs(-2)` | `2` |
| `abs(0)` | `0` |

So the number of steps is:

```python
distance = abs(x - px) + abs(y - py)
```

This way of measuring is called the *Manhattan distance*, after the city
of New York's Manhattan, where the streets are a grid and taxis can't
drive diagonally through buildings. Your bots are in the same situation.

---

## Plant it

```bash
./run.sh --book nano-bot-book/code/ch06/plant.py   # Linux, macOS
run --book nano-bot-book/code/ch06/plant.py        # Windows
```

```python
NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        point = map_info.habitas_points[0].position    # the game's list of points

        x, y = nano_ai.position
        px, py = point
        distance = abs(x - px) + abs(y - py)          # steps across + steps down

        nano_ai.say(f"{distance} steps, bank {map_info.azn_bank}")

        if distance == 1 and map_info.azn_bank >= NEEDLE_COST:
            nano_ai.build("NanoNeedle", point)        # build ON the point, from next to it
        elif distance > 1:
            nano_ai.move_to(point)
```

Run it. The bot counts down the steps, stops next to the point and
builds. ⭐⭐⭐

New things:

- `map_info.habitas_points` is a **list** (Chapter 5!) of every Habitas
  Point on the map. There's only one here, so `[0]` gets it, and
  `.position` is its `(x, y)`.
- `map_info.azn_bank` is how much AZN your team has to spend.
- `nano_ai.build("NanoNeedle", point)` builds. It takes two details:
  **what** to build (a string with the bot's type name) and **where**.
  Build costs are taken from the bank straight away.

Watch the bubble on the turn it builds: the bank goes from 40 to 0.

> **Try it.** Delete the `elif distance > 1:` line and un-indent
> `nano_ai.move_to(point)` so it's an `else:`. Run it. What happens after
> the needle is built? Look at "What your code did".
>
> **Try it.** Change `NEEDLE_COST` to `50`. Now the bot thinks it can't
> afford it. What does it do when it gets there?

---

## Joining questions: `and`, `or`, `not`

The `if` above asks **two** questions at once, joined by `and`.

| You write | It's `True` when… |
|---|---|
| `a and b` | **both** are true |
| `a or b` | **at least one** is true |
| `not a` | `a` is **false** |

Think of a door with two locks: it opens only if lock A **and** lock B
are open. A shop that takes cash **or** card lets you pay with either.
**Not** flips the answer.

Questions can also be stored in variables with good names, which makes
long `if`s much easier to read:

```bash
./run.sh --book nano-bot-book/code/ch06/careful_builder.py   # Linux, macOS
run --book nano-bot-book/code/ch06/careful_builder.py        # Windows
```

```python
        planted = site.owner_id != -1                 # -1 means nobody owns it yet
        next_to_it = distance == 1
        can_afford = map_info.azn_bank >= NEEDLE_COST

        if planted:
            nano_ai.say("needle planted!")
            nano_ai.stop()
        elif next_to_it and can_afford:
            nano_ai.build("NanoNeedle", point)
        elif not next_to_it:
            nano_ai.move_to(point)
        else:
            nano_ai.say("not enough AZN")             # next to it, but too poor
```

Read it out loud: *"If it's planted, say so and stop. Else, if I'm next
to it and I can afford it, build. Else, if I'm not next to it, walk.
Otherwise I'm next to it but too poor."*

`planted`, `next_to_it` and `can_afford` each hold `True` or `False`.
`site.owner_id` says who owns a Habitas Point: `-1` means nobody, so
`!= -1` means "somebody does". And `nano_ai.stop()` is an order to stand
still this turn.

> **Try it.** Change `elif next_to_it and can_afford:` to
> `elif next_to_it or can_afford:`. Predict first: when would that build?
> Run it and read "What your code did". (The bot can afford it from turn
> 1, so it tries to build from across the room, fails, and tries again
> every turn. It never gets to the `elif not next_to_it` line, so it
> never walks!)

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch06/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch06/bug_hunt.py        # Windows
```

```python
        if distance == 0:
            nano_ai.build("NanoNeedle", point)
        else:
            nano_ai.move_to(point)
```

Run it. No red line, no crash report. The bot walks right onto the point,
and nothing gets built. Zero stars.

This is the sneakiest kind of bug: the program runs perfectly, it just
does the wrong thing. Python can't tell you, because as far as Python
knows, nothing is wrong. You have to find it by looking at what happened.

Click through the turns and read **What your code did**. On the turn the
bot stands on the point, it tries to build, and the panel says:

*build failed: the cell must be next to the NanoAI (1 step, no diagonals)
and not bone*

Now read the Big idea at the top of this chapter again.

> **Big idea.** "It runs" and "it works" are different things. When the
> result is wrong but nothing crashes, slow down, step through the turns,
> and compare what you **told** the bot with what you **meant**.

---

## Challenge ⭐

Write a builder that only builds if **all** of these are true: it's next
to the point, the bank has enough AZN, **and** the point isn't owned yet.
Put each question in its own well-named variable, like `careful_builder.py`.

**Extra:** make the bot say how many turns it took to get next to the
point (use `map_info.turn`), and say it every turn after that too.

(Answer in Appendix D.)

---

## What you learned

- A **NanoAI** builds on a cell exactly **one step** away. Walk next to it, then build.
- `nano_ai.build("NanoNeedle", point)` builds; the cost comes from `map_info.azn_bank`.
- **Steps between two cells** = `abs(x - px) + abs(y - py)`, the Manhattan distance.
- `abs()` removes the minus sign.
- `and` needs both, `or` needs either, `not` flips.
- Name your questions: `can_afford = map_info.azn_bank >= 40`.
- A program can run without crashing and still be wrong. Step through and read what it did.

## Words to know

- **Habitas Point**: a spot in the body where a needle delivers medicine.
- **NanoNeedle**: the bot you plant on a Habitas Point to score. It can't move.
- **AZN bank**: your team's AZN, spent when you build.
- **abs / absolute value**: a number without its minus sign.
- **Manhattan distance**: steps across plus steps down.
- **and / or / not**: words that combine or flip `True` and `False`.

---

**Bug hunt answer:** you can't build on the cell you're standing on.
Build when `distance == 1`, and only walk while `distance > 1`.

**Next:** [loops, and finding the best of many. →](07-loops.md)

---

<!-- nav -->
[← 5 · Lists](05-lists.md) · [Contents](../README.md) · [7 · Loops →](07-loops.md)
<!-- /nav -->
