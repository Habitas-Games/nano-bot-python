# Chapter 7 · Loops
<!-- nav -->
[← 6 · Building things](06-building-things.md) · [Contents](../README.md) · [8 · Make your own commands →](08-your-own-commands.md)
<!-- /nav -->

*In this chapter you'll make Python do the same thing for every item in a
list, and use that to find the best choice out of many.*

**Playground:** Academy map 4, *The nearest one*.

---

## Four sites, one needle

This chamber has **four** Habitas Points, and you have AZN for only
**one** needle. Every turn your NanoAI spends walking is a turn the
medicine isn't being delivered, so you want the **nearest** point.

Which one is nearest? You could work it out by hand and type the answer
in. But on a real map there are many points, other bots, and things
change. Your code needs to work it out by itself, by looking at every
point and measuring.

"Do this for every point" is a job for a *loop*.

---

## `for`: once for each item

```bash
./run.sh --book nano-bot-book/code/ch07/mark_them_all.py   # Linux, macOS
run --book nano-bot-book/code/ch07/mark_them_all.py        # Windows
```

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        for site in map_info.habitas_points:          # once for EACH point
            px, py = site.position
            steps = abs(x - px) + abs(y - py)
            self.mark(site.position, f"{steps} steps")

        nano_ai.say(f"I see {len(map_info.habitas_points)} points")
```

Run it. The bot doesn't move (this one only looks, so no stars), but
every Habitas Point gets a ring with its distance:

![Every point marked with its distance](../images/ch07-mark-them-all.png)

Here's how the loop works:

```python
        for site in map_info.habitas_points:
            ...the indented lines...
```

Read it as: *"For each site in the list of Habitas Points, do the indented
lines."* Python takes the first point, calls it `site`, runs the indented
lines; then takes the second point, calls **that** one `site`, runs the
lines again; and so on until the list runs out. Four points, four times
round.

```
   round 1:  site = point A  →  measure A, mark A
   round 2:  site = point B  →  measure B, mark B
   round 3:  site = point C  →  measure C, mark C
   round 4:  site = point D  →  measure D, mark D
   (list finished: carry on after the loop)
```

The name after `for` is up to you. `site` is a good name here because
each item is a site. Its value changes every time round.

The line `nano_ai.say(...)` isn't indented under the `for`, so it runs
**once**, after the loop has finished.

> **Big idea.** You write the steps **once**. The loop runs them for
> every item, whether the list has 4 items or 4,000.

> **Try it.** Add `nano_ai.say(f"looking at {site.position}")` **inside**
> the loop (indented under the `for`). The bubble only shows one message.
> Which one, and why? (Hint: the last `say` of the turn wins.)

### You've already met a loop

Remember the game loop from Chapter 3? The game runs your code again and
again, turn after turn. A `for` loop is the same idea, but **you** control
it, and it goes over a list, inside a single turn.

---

## Finding the best one

Measuring every point is half the job. Now we need to **remember the
best one** while we look. It's what you'd do yourself with a pile of
cards: look at the first card and hold it; then look at each next card,
and if it's better than the one in your hand, swap.

```bash
./run.sh --book nano-bot-book/code/ch07/nearest.py   # Linux, macOS
run --book nano-bot-book/code/ch07/nearest.py        # Windows
```

```python
NEEDLE_COST = 40


class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        x, y = nano_ai.position

        best = None                  # nothing chosen yet
        best_steps = 0
        for site in map_info.habitas_points:
            px, py = site.position
            steps = abs(x - px) + abs(y - py)
            if best is None or steps < best_steps:    # first one, or closer?
                best = site
                best_steps = steps
        # The loop is finished here: best is the nearest point.

        self.mark(best.position, "nearest")
        if best_steps == 1 and map_info.azn_bank >= NEEDLE_COST:
            nano_ai.build("NanoNeedle", best.position)
        elif best_steps > 1:
            nano_ai.move_to(best.position)
```

Run it. ⭐⭐⭐ The bot goes straight to the closest point and plants
there.

### `None`: nothing yet

```python
        best = None
```

`None` is Python's special value for **"nothing"**, or "not chosen yet".
Before the loop starts we haven't looked at any point, so `best` is
`None`. You check for it with `is None`:

```python
            if best is None or steps < best_steps:
```

*"If I haven't chosen one yet, **or** this one is closer than my best so
far, then this one is my new best."* The first time round, `best is None`
is `True`, so the first point always becomes the best so far. After that,
a point only takes over if it's closer.

Let's follow it with the numbers from the picture above (9, 13, 5 and 17
steps, in the order they're in the list):

| round | site's steps | best before | is it better? | best after |
|---|---|---|---|---|
| 1 | 9 | `None` | yes (nothing yet) | 9 |
| 2 | 13 | 9 | no | 9 |
| 3 | 5 | 9 | yes | **5** |
| 4 | 17 | 5 | no | **5** |

When the loop finishes, `best` is the point 5 steps away. This pattern
(start with nothing, keep the best so far, swap when you find better) is
used everywhere: the fastest lap time, the highest score, the cheapest
price.

> **Try it.** Change `<` to `>`. Now the bot looks for the **farthest**
> point. Watch it go. (You'll lose the stars, of course.)
>
> **Try it.** Count how many points are within 10 steps. Make
> `self.close = 0` at the start of the turn (before the loop), add 1 inside
> the loop when `steps <= 10`, and say it after the loop.

> **Heads up.** Indentation decides what's **inside** the loop. Lines
> indented under `for` run once per item. Lines that line up with `for`
> run once, after the loop. Get it wrong and your code still runs, but
> does something quite different, as you're about to see.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch07/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch07/bug_hunt.py        # Windows
```

```python
        for site in map_info.habitas_points:
            px, py = site.position
            steps = abs(x - px) + abs(y - py)
            if best is None or steps < best_steps:
                best = site
                best_steps = steps

            self.mark(site.position, "nearest")
            if steps == 1 and map_info.azn_bank >= NEEDLE_COST:
                nano_ai.build("NanoNeedle", site.position)
            elif steps > 1:
                nano_ai.move_to(site.position)
```

No crash. But **every** point is marked "nearest", and the bot marches
off to the far corner. Zero stars.

Two things are wrong, and they go together. The last five lines are
indented **inside** the loop, so they run once for every point. Each time
round, the bot gets a new `move_to` order, and only the **last** order of
the turn counts, so it walks to whichever point is last in the list. And
those lines use `site` (the point the loop is looking at right now)
instead of `best` (the winner).

Fix it so the decision happens **once**, after the loop has found the
winner.

---

## Challenge ⭐

On the same map, make the bot plant on the nearest point (as in
`nearest.py`), **and** each turn draw a line from the bot to every point
that **isn't** the nearest, with `self.line(nano_ai.position, site.position)`.
That needs a second loop, after the first one.

**Extra:** label the nearest point with its distance, like
`"nearest: 5"`.

(Answer in Appendix D.)

---

## What you learned

- `for item in my_list:` runs the indented lines once for each item.
- The loop name (`site`) holds a different item each time round.
- Lines after the loop (not indented under it) run once, when it's done.
- **Best so far:** start with `None`, check every item, swap when you find better.
- `None` means "nothing"; test it with `is None`.
- Inside or outside the loop is decided by indentation, and it matters.

## Words to know

- **loop**: code that repeats.
- **for loop**: a loop that goes through a list, one item at a time.
- **None**: Python's value for "nothing" or "not chosen yet".
- **best so far**: a pattern for finding the biggest, smallest or closest thing in a list.

---

**Bug hunt answer:** move the last five lines **out** of the loop (indent
them 4 spaces less, so they line up with `for`), and use `best` and
`best_steps` instead of `site` and `steps`. That's `nearest.py`.

**Next:** [making your own commands. →](08-your-own-commands.md)

---

<!-- nav -->
[← 6 · Building things](06-building-things.md) · [Contents](../README.md) · [8 · Make your own commands →](08-your-own-commands.md)
<!-- /nav -->
