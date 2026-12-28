# Chapter 14 · The other team
<!-- nav -->
[← 13 · Into the fog](13-into-the-fog.md) · [Contents](../README.md) · [15 · Your first full strategy →](15-your-first-full-strategy.md)
<!-- /nav -->

*In this chapter there's someone else in the body, and they want your
needle gone. You'll read what the enemy is doing, decide what matters
most each turn, and put your bots where they can do some good.*

**Playground:** Academy map 10, *Hold the line*.

---

## Raiders

Until now the other team was asleep. Not any more. A rival protocol has
found your needle, and it sends **raiders** after it: collectors that
walk up to your needle and shoot it from 4 cells away. Two come at turn
20, two more at turn 120, and three at turn 220.

You start with 140 AZN: a needle (40) and five collectors (20 each). The
mission: keep the needle alive until turn 400. The bonus stars: destroy
4 raiders, and lose no bots.

---

## Reading the enemy

You met `map_info.visible_enemies` in Chapter 13. It's a list of
dictionaries, one for each enemy bot your team can see right now. Each
enemy has an `"id"`, a `"type"`, a `"position"` and `"hp"`.

The raiders are enemy **collectors**, so a list comprehension picks them
out:

```python
        raiders = [e for e in map_info.visible_enemies if e["type"] == "NanoCollector"]
```

Then, who to shoot? Here's a function in the shape you know well by now,
"best so far", but this time "best" means **fewest hp**:

```python
def weakest_enemy(enemies):
    """The enemy with the least hp left, or None if there are none."""
    best = None
    for enemy in enemies:
        if best is None or enemy["hp"] < best["hp"]:
            best = enemy
    return best
```

If every collector shoots the weakest raider, they all shoot the
**same** one. Five shots a turn at one target: it goes down fast. That's
called *focus fire*.

---

## First things first

A turn is busy now. The collectors must shoot, the NanoAI must plant the
needle, build collectors, and keep watch. Which comes first?

```python
        # Priority 1: shoot. Every collector, every turn there's a raider in view.
        for collector in collectors:
            target = weakest_enemy(raiders)
            if target is not None:
                collector.defend(target["position"])

        if nano_ai is None:
            return

        # Priority 2: the needle.
        if needle is None:
            ...walk next to the point and plant it...
            return

        # Priority 3: more collectors, up to five.
        if len(collectors) < 5 and map_info.azn_bank >= COLLECTOR_COST:
            ...build one next to the NanoAI...
                return

        # Priority 4: keep watch.
        nano_ai.move_to(LOOKOUT)
```

Read it top to bottom. That's the order things matter in. **Shooting is
at the very top**, before any `return`, so it happens every turn, even
while the NanoAI is busy building. Then each NanoAI job ends with
`return`, so the NanoAI only does the first one that applies.

This list of "what matters most" is called a set of *priorities*. Writing
them in order, one block each, is the simplest way to make a bot that
does several jobs without getting confused.

> **Big idea.** When a bot could do several things, write them in order
> of importance. The first one that applies wins; `return` stops the rest.
> Things that must **always** happen go first, before any `return`.

---

## Where to stand

Here's the same strategy, with one number changed:

```bash
./run.sh --book nano-bot-book/code/ch14/on_the_needle.py   # Linux, macOS
run --book nano-bot-book/code/ch14/on_the_needle.py        # Windows
```

```python
LOOKOUT = (9, 3)                         # right on the needle
```

The NanoAI keeps watch standing right on the needle. That sounds safe.
Watch the raiders: they come for the needle, and they shoot it from 4
cells away. But the NanoAI sees only 5 cells around it, so a raider is
spotted when it's almost close enough to shoot. And the NanoAI is
standing right where the shots land. It's lost on turn 143, and the
needle on turn 191. No stars.

Now the real one:

```bash
./run.sh --book nano-bot-book/code/ch14/hold_the_line.py   # Linux, macOS
run --book nano-bot-book/code/ch14/hold_the_line.py        # Windows
```

```python
LOOKOUT = (13, 3)                        # in front of the needle, towards the rival
```

Four cells in front of the needle, towards the side the raiders come
from. Now the NanoAI sees them long before they can shoot, and the five
collectors have time to bring each one down. Four raiders destroyed by
turn 138, the needle never even scratched, no bots lost. ⭐⭐⭐

![The lookout in front of the needle](../images/ch14-hold-the-line.png)

> **Try it.** Shoot the closest raider instead of the weakest: in the
> loop, use `closest_enemy(collector.position, raiders)` (it's already
> in the file). Predict first: better or worse? Then try `LOOKOUT = (11, 3)`.

> **Try it.** Give every collector a **different** raider. You'll need a
> counter, like the nodes in Chapter 10:
> `target = raiders[number % len(raiders)] if raiders else None`.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch14/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch14/bug_hunt.py        # Windows
```

Five collectors, a lookout… and not one shot is fired. No crash. Here's
a detective trick from Chapter 9: make the NanoAI **say** how many
raiders the code found. Add `nano_ai.say(f"raiders: {len(raiders)}")`
at the end, run it, and watch the bubble when a raider is right there.

---

## Challenge ⭐

How many raiders came? Keep a list of the raider ids you've seen,
`self.seen = []` in `__init__`. Each turn, for every raider, `append` its
`"id"` if it's `not in` the list yet. Make the NanoAI say
`seen 3 raiders`. Keep the three stars.

(Answer in Appendix D.)

---

## What you learned

- `map_info.visible_enemies` lists the enemies in view; pick out the
  ones you care about by their `"type"`.
- **Focus fire**: everyone shoots the same target, so it goes down fast.
- **Priorities**: write a bot's jobs in order of importance; the first
  one that applies wins.
- Things that must always happen go before any `return`.
- Where a bot stands can matter more than what it does.

## Words to know

- **raider**: an enemy bot sent to destroy something of yours.
- **focus fire**: all your bots shooting the same target.
- **priority**: how important a job is compared with the others.

---

**Bug hunt answer:** the raider list asks for `e["type"] == "Collector"`.
There's no bot type called `Collector`: enemy collectors are
`"NanoCollector"`, like yours. So the list is always empty, and nobody
shoots. The `say` shows `raiders: 0` even with a raider in plain view.

**Next:** [your first full strategy. →](15-your-first-full-strategy.md)

---

<!-- nav -->
[← 13 · Into the fog](13-into-the-fog.md) · [Contents](../README.md) · [15 · Your first full strategy →](15-your-first-full-strategy.md)
<!-- /nav -->
