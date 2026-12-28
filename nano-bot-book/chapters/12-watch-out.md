# Chapter 12 · Watch out!
<!-- nav -->
[← 11 · Choosing from what's left](11-choosing-whats-left.md) · [Contents](../README.md) · [13 · Into the fog →](13-into-the-fog.md)
<!-- /nav -->

*In this chapter something on the map fights back. You'll read what
your bots can see, measure how close danger is, and decide what to do
about it: walk on, or shoot first.*

**Playground:** Academy map 8, *Immune patrol*.

---

## Something in the passage

The body defends itself. An **immune cell** (the game calls them
*hazards*) patrols up and down through the passage between your needle
and the AZN. Anything that comes close gets hit.

The job is Chapter 9's again: one needle, one collector, carry AZN. The
mission wants 40 AZN delivered. The bonus stars want 100, and **no bots
lost**.

![The lookout and the immune cell](../images/ch12-lookout.png)

---

## Walking in blind

First, Chapter 9's collector, sent through without looking:

```bash
./run.sh --book nano-bot-book/code/ch12/reckless.py   # Linux, macOS
run --book nano-bot-book/code/ch12/reckless.py        # Windows
```

Watch the collector's health bar every time it crosses the passage. It
gets hit, a few hp at a time. It delivers 40 AZN by turn 197 (⭐), but
on turn 305 it's gone, and nothing is ever delivered again.

---

## Reading the world

`map_info.hazards` is a list of the immune cells your bots can see right
now. Each one is a **dictionary**, like in Chapter 10, but this time the
game made it for you:

```python
{"position": (11, 5), "hp": 60}
```

You read it with square brackets and the key, in quotes:

```python
        for hazard in map_info.hazards:
            self.mark(hazard["position"], "danger", "red")
```

> **Heads up.** It's `hazard["position"]`, not `hazard.position`. Bots
> and points use a dot; dictionaries use `["key"]`. (The bug hunt is
> exactly this.)

Now, which one is closest? You've written this kind of function before
(it's `nearest` from Chapter 8, for dictionaries):

```python
def nearest_hazard(here, hazards):
    """The closest immune cell you can see, or None if you can't see any."""
    best = None
    for hazard in hazards:
        if best is None or distance(here, hazard["position"]) < distance(here, best["position"]):
            best = hazard
    return best
```

---

## Who can see what?

Here's the surprise. A collector can only see **2 cells** around itself.
The immune cell hits anything within about 1½ cells. So by the time the
collector sees the cell, it's already being hit.

The NanoAI sees much farther: **5 cells**. And there's a rule that
changes everything: **what one of your bots sees, all your bots know.**
`map_info.hazards` has every immune cell that **any** of your bots can
see.

So the NanoAI becomes a *lookout*. Its building work is done, so it
stands near the crossing, close enough to see the cell coming but too far
to be hit.

---

## Shoot first

A collector can't only carry. It can also shoot:
`collector.defend(position)` hits whatever is at that position, from up
to **12 steps** away, for 1 to 5 damage. The shot needs a clear line:
bone in the way stops it. The immune cell has 60 hp.

```bash
./run.sh --book nano-bot-book/code/ch12/fight_back.py   # Linux, macOS
run --book nano-bot-book/code/ch12/fight_back.py        # Windows
```

```python
        nano_ai.move_to(LOOKOUT)         # its work is done: keep watch

        # Step 3: danger first. Shoot any immune cell that's close enough.
        for hazard in map_info.hazards:
            self.mark(hazard["position"], "danger", "red")
        closest = nearest_hazard(collector.position, map_info.hazards)
        if closest is not None and distance(collector.position, closest["position"]) <= SHOOT_RANGE:
            collector.defend(closest["position"])
            collector.say(f"cell hp {closest['hp']}")
            return
```

Read the `if` in two halves. `closest is not None`: can anyone see an
immune cell? And then: is it within 12 steps? Only if both are true does
the collector shoot, and `return` skips its job for this turn. Otherwise
it carries on as in Chapter 9.

One surprise when you watch: the collector doesn't stand still to shoot.
A move it has already started carries on, so it walks **and** shoots at
the same time. The lookout is what keeps it safe: the collector starts
shooting as soon as the NanoAI spots the cell, before it's close enough
to hit back.

Watch the bubble count the cell's hp down. The cell is gone by turn 77,
and the collector still has 45 of its 50 hp. Then it delivers in peace:
100 AZN, no bots lost. ⭐⭐⭐

> **Big idea.** Check for danger **first**, before the normal job. If
> there's danger, deal with it and `return`. Only the code below runs on
> a quiet turn.

> **Try it.** Replace `nano_ai.move_to(LOOKOUT)` with `nano_ai.stop()`, so
> the NanoAI stays where it built the collector and there's no lookout.
> Predict: three stars? How much hp does the collector have left at the
> end?

> **Try it.** Instead of shooting, wait: replace
> `collector.defend(closest["position"])` with `collector.stop()`. It
> sounds safe. Is it? And does the collector get anything done?

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch12/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch12/bug_hunt.py        # Windows
```

Everything goes well until the immune cell first comes into view. Then:
crash. The crash report's hint tells you what kind of thing `hazard` is.

---

## Challenge ⭐

Count the fight. Store `self.shots` (start it at 0 in `__init__`), add 1
every turn the collector shoots, and when no immune cell is in reach,
make the NanoAI say *"all clear after 49 shots"* (or however many it
took). Keep the three stars.

(Answer in Appendix D.)

---

## What you learned

- `map_info.hazards` lists the immune cells your bots can see; each one is
  a dictionary: `hazard["position"]`, `hazard["hp"]`.
- Dictionaries use `["key"]`, bots and points use a dot.
- What any of your bots sees, all of them know. A bot that sees far makes
  a good lookout.
- A collector can shoot with `defend(position)`, up to 12 steps away.
- Check for danger first; deal with it and `return`.
- Waiting can be safe and useless: if danger never goes away, a bot that
  waits for it never works.

## Words to know

- **hazard**: an immune cell: it moves on its own and hits bots near it.
- **lookout**: a bot whose job is to see, so the others know.
- **range**: how far something reaches: a sight, an attack.

---

**Bug hunt answer:** `hazard.position` should be `hazard["position"]`. A
hazard is a dictionary, and dictionaries don't have dots. The crash
waits until the cell is seen because, before that, `map_info.hazards`
is empty and the loop never runs.

**Next:** [into the fog. →](13-into-the-fog.md)

---

<!-- nav -->
[← 11 · Choosing from what's left](11-choosing-whats-left.md) · [Contents](../README.md) · [13 · Into the fog →](13-into-the-fog.md)
<!-- /nav -->
