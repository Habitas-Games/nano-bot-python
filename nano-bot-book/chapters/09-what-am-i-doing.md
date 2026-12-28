# Chapter 9 · What am I doing?
<!-- nav -->
[← 8 · Make your own commands](08-your-own-commands.md) · [Contents](../README.md) · [10 · Many bots at once →](10-many-bots.md)
<!-- /nav -->

*In this chapter your swarm grows to three bots, and you'll give a bot a
job it remembers: collecting or delivering. That idea, called **state**,
is behind almost every game character ever programmed.*

**Playground:** Academy map 5, *Carry the dose*.

---

## Feed the needle

A needle on a Habitas Point scores points every turn. But an **empty**
needle barely works: 5 points a turn. Fill it with AZN and it delivers
much more: 20 points, plus 2 for every unit of AZN inside it.

| AZN in the needle | points per turn |
|---|---|
| 0 | 5 |
| 10 | 40 |
| 40 | 100 |
| 100 (full) | 220 |

So you need to **carry** AZN to the needle. That's the job of a
**NanoCollector**:

- it walks to an **AZN node** (a green blob of medicine) and
  `collect_from(node)` while **standing on it**, 5 units a turn, up to 20;
- then walks to the needle and `transfer_to(point)` while **standing on
  it**, 5 units a turn, until it's empty;
- and again, and again.

> **Heads up.** Collecting and transferring only work while the collector
> is **standing on** the cell. There's no collecting from a distance.
> Walk there first.

![The collector's two jobs](../images/ch09-two-jobs.png)

---

## The problem: what should it do right now?

Picture the collector standing halfway between the node and the needle,
carrying 10 AZN. Should it go to the needle to unload, or back to the node
for more?

You **can't tell** just by looking at it right now. If it's on its way to
deliver, it should keep going. If it just unloaded half and is heading
back, it should keep going the other way. The answer depends on what it
was **doing**.

So the collector needs to remember its job. The thing a bot remembers
about what it's in the middle of is called its *state*.

---

## A job, remembered

```bash
./run.sh --book nano-bot-book/code/ch09/carry.py   # Linux, macOS
run --book nano-bot-book/code/ch09/carry.py        # Windows
```

This is the longest example so far, so it's split into steps. First the
toolkit at the top: `find` and `distance` (and `free_cell_next_to`, which
finds a free cell next to a bot for building):

```python
def find(my_bots, bot_type):
    """The first living bot of this type, or None if there isn't one."""
    for bot in my_bots:
        if bot.type == bot_type and bot.is_alive:
            return bot
    return None
```

`find(my_bots, "NanoCollector")` loops through your bots and returns the
first collector, or `None` if you haven't built one yet. Notice the
`return` **inside** the loop: the moment it finds one, the function stops
and hands it back. If the loop ends without finding one, the last line
returns `None`.

Now the strategy. The state lives in `self.job`, and starts as
`"collecting"`:

```python
    def __init__(self):
        super().__init__()
        self.job = "collecting"          # the collector's job: its STATE
```

Steps 1 and 2 plant the needle and build the collector. Each one ends
with a bare `return`, which means *"that's all for this turn"*: the rest
of the method is skipped until those things exist.

```python
        # Step 1: plant the needle.
        if needle is None:
            ...walk next to the point and build...
            return                       # nothing else to do this turn
```

Step 3 is the heart of it, the only place the job ever changes:

```python
        # Step 3: switch jobs only when full or empty.
        if self.job == "collecting" and collector.azn == 20:
            self.job = "delivering"
        elif self.job == "delivering" and collector.azn == 0:
            self.job = "collecting"
```

And step 4 does whatever the current job says:

```python
        # Step 4: do the job.
        if self.job == "collecting":
            if collector.position == node:
                collector.collect_from(node)     # standing ON the node
            else:
                collector.move_to(node)
        else:
            if collector.position == point:
                collector.transfer_to(point)     # standing ON the needle
            else:
                collector.move_to(point)
```

Run it, and watch the bubble over the collector switch between
`collecting` and `delivering`. ⭐⭐⭐

### Drawing it as a machine

Programmers draw state like this:

```
                    full (azn == 20)
         ┌──────────────────────────────────┐
         │                                  ▼
   ┌────────────┐                    ┌────────────┐
   │ collecting │                    │ delivering │
   └────────────┘                    └────────────┘
         ▲                                  │
         └──────────────────────────────────┘
                    empty (azn == 0)
```

Two boxes (the states) and two arrows (what makes it switch). This is
called a *state machine*. Ghosts in maze games, enemies that patrol and
then chase you, traffic lights: they're all state machines. Some have two
states, some have dozens, but the idea is the same.

> **Big idea.** When "what should I do?" depends on what you were doing
> before, remember it in a variable: the **state**. Change the state in
> one place, for clear reasons. Act on the state everywhere else.

---

## Without a memory

What if we skip the state and just say "if you're carrying anything,
deliver it"?

```bash
./run.sh --book nano-bot-book/code/ch09/too_eager.py   # Linux, macOS
run --book nano-bot-book/code/ch09/too_eager.py        # Windows
```

```python
        if collector.azn > 0:                    # carrying anything at all? deliver!
            ...go to the needle and transfer...
        else:
            ...go to the node and collect...
```

Run it and watch. After **one** turn of collecting, the collector has 5
AZN, so it sets off for the needle. It unloads 5, comes back for 5 more,
and so on: a trip for every 5 units instead of every 20. The bubble
counts the trips. ⭐ only one star, because the needle never fills up.

Run `carry.py` again and compare. Same bots, same map, same moves. The
only difference is one remembered word.

> **Try it.** In `carry.py`, change `collector.azn == 20` to
> `collector.azn >= 10`. What happens to the number of trips? To the
> stars?
>
> **Try it.** Add a third state, `"resting"`. When the needle's AZN is
> above 80, the collector rests (`collector.stop()`) instead of
> collecting. You can read it with `map_info.habitas_points[0].azn_stored`.
> Draw your new state machine on paper first: three boxes, and the arrows
> between them.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch09/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch09/bug_hunt.py        # Windows
```

The collector fills up with 20 AZN… and then just stands on the node,
forever. No crash. Zero stars.

Here's a detective trick for state bugs: **make the bot say its state.**
Add this as the last line of `what_to_do_next`:

```python
        collector.say(self.job)
```

Run it again. When the collector fills up, the bubble changes to
`delivering`, so the switch works. But the bot still doesn't move. So the
problem must be in the part that **acts** on the state. Look at the
`elif` very carefully, letter by letter.

Python compares strings exactly. `"delivering"` and a word that's
spelled even slightly differently are as different to Python as `"cat"`
and `"dog"`. No crash, because comparing two different strings is
perfectly fine: the answer is just always `False`.

---

## Challenge ⭐

The mission's bonus stars ask you to deliver 60 AZN by turn 160 **and**
get the needle to 80 AZN. `carry.py` already does it. Can you make it
**faster**?

Ideas to try (change one thing at a time, and run after each):

- Build the collector before walking to the point.
- Start delivering at 15 instead of 20. Better or worse?
- Count the deliveries in `self.deliveries` and make the collector say it.

Write down the turn the third star appears for each idea. That's how real
programmers make code better: measure, change one thing, measure again.
(Chapter 17 is all about this.)

(Some ideas and measurements in Appendix D.)

---

## What you learned

- A **NanoCollector** collects standing **on** an AZN node and transfers
  standing **on** the needle, 5 a turn, carrying up to 20.
- A fed needle scores far more: `20 + 2 × AZN` points a turn.
- **State** is what a bot remembers about what it's doing: `self.job`.
- Change the state in one place, for clear reasons; act on it elsewhere.
- A **state machine** is boxes (states) and arrows (what switches them).
- `return` inside a loop stops the function as soon as it finds the answer.
- A bare `return` ends this turn's code early.
- For state bugs, make the bot **say** its state.

## Words to know

- **NanoCollector**: the bot that carries AZN.
- **AZN node**: a source of AZN on the map.
- **state**: what something remembers about what it's doing.
- **state machine**: a set of states and the rules for switching between them.

---

**Bug hunt answer:** `"deliverng"` is missing an *i*. It should be
`elif self.job == "delivering":`. (A good habit: put state names in
named constants, `DELIVERING = "delivering"`, and use the name. Then a
typo is a NameError that crashes loudly, instead of a silent bug.)

**Next (Part 3):** [a whole team of collectors. →](10-many-bots.md)

---

<!-- nav -->
[← 8 · Make your own commands](08-your-own-commands.md) · [Contents](../README.md) · [10 · Many bots at once →](10-many-bots.md)
<!-- /nav -->
