# Chapter 18 · The living body
<!-- nav -->
[← 17 · Is it better? Prove it.](17-prove-it.md) · [Contents](../README.md) · [19 · Where next? →](19-where-next.md)
<!-- /nav -->

*In this chapter you think about time. The body isn't a still picture:
medicine gets used up, AZN grows back, and the world changes while your
bots are walking. You'll read the body's clock, do some sums about the
future, and make a plan that fits the map.*

**Playground:** *Starved Marrow*, the hungriest real map, against the
example strategy. (It's a book playground: you won't find it in the
Academy list.)

---

## The body's clock

Two things happen on their own, all match long:

- **Needles use up medicine.** Every 10 turns, a needle that has AZN in
  it uses 1 unit. A needle you stop feeding slowly runs dry.
- **AZN grows back.** Every so many turns, each AZN node grows back 1
  unit, up to the amount it started with. Never more.

Your code can read the clock:

| You write | You get |
|---|---|
| `map_info.dose_every` | a needle uses 1 AZN every this many turns |
| `map_info.regrow_every` | each node grows back 1 AZN every this many turns |
| `node.max_quantity` | the most a node can ever hold |

On most maps both numbers are 10. On **Starved Marrow**, nodes grow back
only every **25** turns. You start with 80 AZN instead of 150, there are
only four nodes, and two of them hold just 15.

---

## Sums about the future

How much AZN will there ever be? Let's work it out, the way a planner
would.

**Marrow Junction** (Chapter 15): 10 nodes, each growing 1 every 10
turns. That's 10 units every 10 turns: **1 AZN a turn** for the whole
map. Over 1500 turns, about **1,500 AZN**, plus the 380 there at the start.

**Starved Marrow**: 4 nodes, each growing 1 every 25 turns. That's 4
units every 25 turns: about **0.16 AZN a turn**. Over a whole match,
about **240 AZN**, plus 110 at the start. For **both** teams.

And one fed needle uses 1 every 10 turns: **150 AZN** over a match, just
to stay where it is.

So on Starved Marrow, the whole body makes barely enough to keep two
needles fed. Every unit counts, and every unit **you** collect is one
the rival can't.

> **Big idea.** Some questions are about the future: "how much will
> there be?", "how long will it take?". You can often answer them with a
> sum before you write any strategy code.

---

## Reading the clock

```bash
./run.sh --book nano-bot-book/code/ch18/the_clock.py   # Linux, macOS
run --book nano-bot-book/code/ch18/the_clock.py        # Windows
```

This is Chapter 15's strategy, unchanged, plus two clues from Chapter
16. On turn 1 it prints the clock (look under **print()** on turn 1):

```
needles use 1 AZN every 10 turns
nodes grow back 1 AZN every 25 turns
```

and it counts the turns a collector spends actually standing on a node,
collecting:

```python
            if job == "collecting" and collector.position == node:
                self.collecting_turns = self.collecting_turns + 1
```

It still wins: 35,605 to 26,239. ⭐⭐⭐ But read the NanoAI's bubble at the
end: **collecting turns: 18**. In 1500 turns, two collectors spent 18
turns collecting. The rest of the time, they were walking.

---

## The world changes while you walk

Why so much walking? Here's the line that chooses a node:

```python
            node = nearest(needle, nodes)
```

*"The node nearest my needle."* That never changes: the needle doesn't
move. But the nodes do change. The rival's collector keeps the node
between the two needles nearly empty, and a node that's emptied drops
out of the list until it grows back to 5. That takes a long time here:
25 turns for each unit. So "the nearest good node" keeps changing while
the collector is on its way, and it ends up crossing the map, again and
again, after a node that is no longer worth it.

Now change **one word**:

```bash
./run.sh --book nano-bot-book/code/ch18/from_where_i_am.py   # Linux, macOS
run --book nano-bot-book/code/ch18/from_where_i_am.py        # Windows
```

```python
            node = nearest(collector.position, nodes)       # from where I am, now
```

*"The node nearest where I'm standing now."* When a node stops being
worth it, the collector goes to the good node nearest **to it**, not
back across the map. Collecting turns: **48**. The score: **140,625** to
24,203. Nearly six times the rival's, from one word. ⭐⭐⭐

(It's better on Marrow Junction too: 419,142 instead of 381,795.)

> **Heads up.** A choice that was right when a bot set off can be wrong
> by the time it arrives. On a slow map, a wrong trip is very expensive.
> Choose from where the bot is **now**.

---

## A plan that fits the map

One more sum. Two of the nodes here only ever hold **15**. A collector
waiting until it carries 20 would stand on one of those nodes, empty it,
and then wait for 5 more units to grow back: 5 × 25 = **125 turns**,
doing nothing.

So the plan: on turn 1, look at the smallest node, and never ask for
more than it can give.

```bash
./run.sh --book nano-bot-book/code/ch18/fits_the_map.py   # Linux, macOS
run --book nano-bot-book/code/ch18/fits_the_map.py        # Windows
```

```python
        if map_info.turn == 1:
            ...
            smallest = min([node.max_quantity for node in map_info.azn_nodes])
            if smallest < self.full:
                self.full = smallest
            print(f"the smallest node holds {smallest}, so collectors carry {self.full}")
```

`min(…)` gives the smallest number in a list. (There's a `max(…)` too.)
On Starved Marrow, collectors now carry 15. Score: **144,695**. A little
better. And on Marrow Junction, where the smallest node holds 30, nothing
changes: `self.full` stays 20.

That's a strategy that *adapts*: the same code makes a different plan on
a different map, because it reads the map first.

> **Try it.** Instead of the smallest node, use the **average**:
> `sum(...) // len(...)` of all the `max_quantity` values. Predict
> first: better or worse on Starved Marrow? (Do the sum: what's the
> average of 40, 40, 15 and 15?)

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch18/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch18/bug_hunt.py        # Windows
```

The crash report shows up on turn 1, and then the match plays on as if
nothing happened. Two stars: you lose *no errors*. Why does it only
crash once? And what does the hint suggest?

---

## Challenge ⭐

How full do your needles stay? Every 100 turns, `print` the AZN in each
of your needles (Chapter 16's report), in `from_where_i_am.py`. Then
answer with a sum: if a needle holds 40 AZN and nobody feeds it, how
many turns until it's empty? Check your answer against the report.

(Answer in Appendix D.)

---

## What you learned

- The body has a clock: needles use 1 AZN every `map_info.dose_every`
  turns; nodes grow back 1 every `map_info.regrow_every` turns.
- Sums about the future: how much AZN a map makes, how long a wait is.
- The world changes while bots walk: choose from where a bot is **now**.
- `min(a_list)` and `max(a_list)` give the smallest and biggest.
- A strategy can **adapt**: read the map on turn 1 and make its plan.

## Words to know

- **dose**: the medicine a needle uses up over time.
- **regrowth**: AZN coming back into a node, slowly.
- **adapt**: change your plan to fit the situation.

---

**Bug hunt answer:** `map_info.regrowth_every` should be
`map_info.regrow_every`; the hint says so. It only crashes on turn 1
because that's the only turn the print runs (`if map_info.turn == 1:`).
After a crash, the next turn starts fresh.

**Next:** [where next? →](19-where-next.md)

---

<!-- nav -->
[← 17 · Is it better? Prove it.](17-prove-it.md) · [Contents](../README.md) · [19 · Where next? →](19-where-next.md)
<!-- /nav -->
