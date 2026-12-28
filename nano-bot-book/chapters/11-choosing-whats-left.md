# Chapter 11 · Choosing from what's left
<!-- nav -->
[← 10 · Many bots at once](10-many-bots.md) · [Contents](../README.md) · [12 · Watch out! →](12-watch-out.md)
<!-- /nav -->

*In this chapter the NanoAI claims five Habitas Points, one after another.
You'll make a list of what's still free, choose from it, and find out
what happens when a bot keeps changing its mind.*

**Playground:** Academy map 7, *Spread out*.

---

## Five sites, enough for all

This map has five Habitas Points, and you have 200 AZN: exactly five
needles. The mission wants at least four, and all five for a bonus star.

In Chapter 7 the NanoAI chose the nearest point. That was easy, because
nothing ever changed. Here the list of choices **shrinks**: every needle
you plant is one point fewer to choose from.

---

## A list of what's free

Every Habitas Point knows who owns it. `site.owner_id` is `-1` when
nobody does. So this line makes a list of the free ones:

```python
        free = [site for site in map_info.habitas_points if site.owner_id == -1]
```

It's the list comprehension from Chapter 10, with a different question at
the end. Because it runs **every turn**, the list is always fresh: plant a
needle and, next turn, that point isn't in it any more.

```bash
./run.sh --book nano-bot-book/code/ch11/spread_out.py   # Linux, macOS
run --book nano-bot-book/code/ch11/spread_out.py        # Windows
```

```python
        if len(free) == 0:                       # nothing left to take
            nano_ai.stop()
            nano_ai.say("all mine!")
            return
        if map_info.azn_bank < NEEDLE_COST:      # can't pay for another one
            nano_ai.stop()
            nano_ai.say("out of AZN")
            return

        target = nearest(nano_ai.position, free)
        self.mark(target.position, "next")
        plant_needle(nano_ai, target.position)
        nano_ai.say(f"{len(free)} left")
```

Two checks come first, each ending the turn with `return`: is there
anything left, and can we pay for it? Only then does it choose. `nearest`
and `plant_needle` are the toolkit functions from Chapter 8, unchanged.

Watch the bubble count down: `5 left`, `4 left`… Four points by turn 64,
all five by turn 78. ⭐⭐⭐

> **Heads up.** Always ask "is the list empty?" **before** you choose from
> it. `nearest` of an empty list gives back `None`, and `None.position`
> crashes. (You'll see exactly that in the bug hunt.)

> **Try it.** Replace `nearest(nano_ai.position, free)` with `free[0]`,
> the first free point in the list. Still three stars? When does
> `all mine!` appear now?

---

## Changing your mind

What if the NanoAI went for the **farthest** free point instead? Far
points first, near ones on the way back: it sounds like a plan.

```bash
./run.sh --book nano-bot-book/code/ch11/change_of_mind.py   # Linux, macOS
run --book nano-bot-book/code/ch11/change_of_mind.py        # Windows
```

The only change is one word: `farthest` instead of `nearest`. Watch the
NanoAI. It takes a step up… then a step down… then up… It does that for
400 turns. Zero stars.

What's going on? Every turn the code chooses **again**. Here are the two
far points, the one up on the right at (25, 2) and the one down on the
right at (23, 10), and how many steps away each one is:

```
   NanoAI at   up-right   down-right   farthest is…    so it steps…
   (3, 5)         25          25       a tie: up-right    up
   (3, 4)         24          26       down-right         down
   (3, 5)         25          25       a tie: up-right    up
   (3, 4)         24          26       down-right         down
   …
```

Each step up makes the up-right point nearer, so the **other** one becomes
the farthest, and the NanoAI turns round. (When two are equally far, the
one that comes first in the list wins.) It never gets anywhere, because it
never sticks to a choice.

Nearest-first doesn't have this problem: walking towards the nearest
point makes it even nearer, so it stays the nearest. But most good plans
are not that lucky.

---

## Make up your mind

The fix is something you already know from Chapter 9: **remember**. Keep
the choice in `self`, and only choose again when you have to.

```bash
./run.sh --book nano-bot-book/code/ch11/make_up_your_mind.py   # Linux, macOS
run --book nano-bot-book/code/ch11/make_up_your_mind.py        # Windows
```

```python
        free_places = [site.position for site in free]
        if self.target not in free_places:       # nothing chosen yet, or it's taken now
            self.target = farthest(nano_ai.position, free).position

        self.mark(self.target, "next")
        plant_needle(nano_ai, self.target)
```

The new word here is `in`. `thing in a_list` is `True` if the thing is
somewhere in the list, and `not in` is the opposite. At the start
`self.target` is `None`, which isn't in the list, so the NanoAI chooses.
After that, it keeps its choice until the needle is planted and the point
is no longer free.

Now it walks straight to the far corner, plants, and goes on to the next.
All five by turn 234. ⭐⭐⭐ Slower than nearest-first (turn 78), but it
works.

> **Big idea.** If your code chooses again every turn, a small change
> can flip the choice back and forth. Remember the choice in `self`, and
> only choose again when the old choice stops making sense.

> **Try it.** In `make_up_your_mind.py`, change `farthest` back to
> `nearest`. Is it as fast as `spread_out.py`? Why?

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch11/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch11/bug_hunt.py        # Windows
```

The NanoAI should plant five needles. It never moves, and the crash
report shows up on turn 1. Read the variables: what is in `free`? Then
read the line that makes `free`, very carefully.

---

## Challenge ⭐

Help yourself see what the code sees. Starting from `spread_out.py`,
mark **every** free point with how many steps away it is, like
`12 steps`. You'll need a `for` loop over `free`, `distance` and
`self.mark`. Keep the three stars.

(Answer in Appendix D.)

---

## What you learned

- Make a fresh list of what's left **every turn**, with a list
  comprehension.
- Check the list isn't empty, and that you can pay, **before** you choose.
- Choosing again every turn can make a bot change its mind forever.
- Remember a choice in `self`, and only choose again when you must.
- `thing in a_list` asks "is it in there?"; `not in` asks the opposite.

## Words to know

- **owner_id**: who owns a Habitas Point; `-1` means nobody.
- **`in`**: asks whether something is in a list.

---

**Bug hunt answer:** the list comprehension says `site.owner_id != -1`,
"points that **are** owned". At the start nobody owns anything, so `free`
is `[]`, `nearest` gives back `None`, and `target.position` crashes.
It should be `== -1`. (And that's why the empty check matters: this
version skipped it.)

**Next:** [watch out! →](12-watch-out.md)

---

<!-- nav -->
[← 10 · Many bots at once](10-many-bots.md) · [Contents](../README.md) · [12 · Watch out! →](12-watch-out.md)
<!-- /nav -->
