# Chapter 17 · Is it better? Prove it.
<!-- nav -->
[← 16 · Bugs are clues](16-bugs-are-clues.md) · [Contents](../README.md) · [18 · The living body →](18-the-living-body.md)
<!-- /nav -->

*In this chapter you stop guessing. You'll test a strategy in 128 matches
at once, change one thing at a time, and find out that some ideas that
look better aren't, and some that look harmless are the worst of all.*

**Playground:** Academy map 11, *Final exam*, and then **every** real
map.

---

## One match can fool you

Chapter 15's strategy won the final exam by 66%. Is it good? It beat one
opponent, on one map, from one side. Maybe that map suits it. Maybe that
opponent is easy.

Scientists have a rule: **one result proves very little.** Before they
believe something, they test it many times, in different conditions. You
can do the same, because the game has a *test bench*.

---

## The bench

The bench plays your strategy against **every** other strategy, on
**every** map, from **both** sides (once as Cyan, once as Amber). From
the nano-bot folder:

```bash
.venv/bin/python run_bench.py nano-bot-book/code/ch15/full_strategy.py --opponents "strategies/example_*.py"
```

(On Windows: `.venv\Scripts\python run_bench.py …`. Or start a normal match from the
main menu with your strategy, and press **B**.)
That's 8 opponents × 8 maps × 2 sides: **128 matches**. It uses every
core of your computer, so it takes minutes, not hours. At the end:

```
opponent              W   D   L   win%
example_combat        2   0  14     12%
example_container    13   0   3     81%
example_defense       9   0   7     56%
example_explorer     13   0   3     81%
example_full_roster  13   0   3     81%
example_ip_creator    7   0   9     44%
example_strategy     13   0   3     81%
example_strategy_v2   9   0   7     56%

Overall: 79W 0D 49L — 62% wins
```

W, D and L are wins, draws and losses. Read it like a school report:

- It beats the example strategy **13 times out of 16**, not every time.
  On some maps it loses even to that.
- Against `example_combat` it's hopeless: **2 wins out of 16**.
- Overall, **62%**. Good, not great. And now you know where to look.

> **Big idea.** Don't ask "did it win?". Ask "how often does it win, and
> against what?" Only many matches can answer that.

---

## Change one thing

Now let's try to make it better. The rule: **change one thing**, run the
bench, compare. If you change two things and the score moves, you can't
tell which one did it.

Chapter 15's strategy has knobs. Here are two experiments, each turning
**one** knob:

```bash
# Linux, macOS
./run.sh --book nano-bot-book/code/ch17/deliver_at_10.py
./run.sh --book nano-bot-book/code/ch17/node_min_20.py

# Windows
run --book nano-bot-book/code/ch17/deliver_at_10.py
run --book nano-bot-book/code/ch17/node_min_20.py
```

```python
FULL = 10              # deliver_at_10.py: deliver at 10 AZN instead of 20
NODE_MINIMUM = 20      # node_min_20.py: only visit nodes with 20 AZN or more
```

Both still win the final exam, three stars each. But look at the scores,
and then at the bench:

| Version | Final exam score | Bench: win% |
|---|---|---|
| Chapter 15 (`FULL = 20`, `NODE_MINIMUM = 5`) | 381,795 | **62%** |
| `deliver_at_10.py` | 320,794 | 61% |
| `node_min_20.py` | 336,873 | **50%** |

Surprised? On the final exam, delivering at 10 looks clearly worse: 16%
fewer points. But across 128 matches it makes almost no difference: one
game in 128. And `node_min_20.py`, which only looked a little worse on
the final exam, is by far the worst on the bench. Waiting for full nodes
leaves collectors standing about on a lot of maps.

**One match told us the wrong story both times.** That's why the bench
exists.

> **Try it.** Turn a knob of your own: `COLLECTORS_PER_NEEDLE = 3`, or
> `MAX_NEEDLES = 3`. Write down your guess **before** you run the bench.
> Then run it. Were you right?

---

## When a good idea doesn't work

The bench said our biggest weakness is `example_combat`. Combat means
shooting, and you learned to shoot in Chapter 12. So, the guess: *if our
collectors shoot back, we'll do better against it.*

```bash
./run.sh --book nano-bot-book/code/ch17/defend.py   # Linux, macOS
run --book nano-bot-book/code/ch17/defend.py        # Windows
```

```python
            close = [e for e in map_info.visible_enemies
                     if distance(collector.position, e["position"]) <= SHOOT_RANGE]
            target = weakest_enemy(close)
            if target is not None:                         # danger first (Chapter 12)
                collector.defend(target["position"])
                collector.say("defending")
                number = number + 1
                continue
```

The final exam score doesn't change at all: 381,795. The example
strategy never comes close, so there's nothing to shoot. The bench:

| Version | vs `example_combat` | Overall |
|---|---|---|
| Chapter 15 | 2 of 16 | 62% |
| `defend.py` | 3 of 16 | 64% |

A little better overall (it even beats the example strategy 15 times
out of 16 now), but against combat, still hopeless. **The guess was
mostly wrong.** That's not a failure: it's information. Something else
is going on.

What is it? Chapter 12 has the clue. A collector sees **2 cells**. It
can only shoot what one of your bots can see. `example_combat` sends an
explorer to spot for its fighter (its file says so, at the top: read
other people's code, it's allowed!). Our collectors are shooting blind.

> **Heads up.** The bench also takes `--seed 2`. Ours gave **exactly**
> the same table: on these maps, chance hardly ever decides a match.
> Different maps and different opponents matter far more than luck.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch17/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch17/bug_hunt.py        # Windows
```

*"I turned `FULL` down to 10, and NOTHING changed: the same score to the
last point!"* No crash, three stars, and exactly 381,795, like Chapter
15. When a change makes **no** difference at all, ask: is the thing I
changed ever used? Search the file for `FULL`.

---

## Challenge ⭐

Beat `example_combat` more often. The clue is above: give your
collectors eyes. A NanoExplorer costs 15 AZN and sees 30 cells. To
afford it, you'll have to give something up (one collector? the second
needle?). Write your plan down, change one thing at a time, and use the
bench to check each step:

```bash
.venv/bin/python run_bench.py my_version.py --opponents "strategies/example_combat.py"
```

(On Windows, `.venv\Scripts\python` in place of `.venv/bin/python`.)

(Appendix D has what we tried, and what the bench said.)

---

## What you learned

- One match proves very little. The **bench** plays 128.
- Read the bench like a report: overall, and opponent by opponent.
- **Change one thing**, then measure. Write your guess down first.
- Ideas that look better can be the same, or worse. Only measuring tells.
- A wrong guess is information, not a failure.
- Reading other people's code is a good way to learn why they win.

## Words to know

- **test bench**: a tool that plays your strategy in many matches and
  counts the results.
- **win rate** (win%): how often you win, out of all the matches.
- **experiment**: changing one thing on purpose to see what it does.

---

**Bug hunt answer:** the knob is set (`FULL = 10`), but `do_job` doesn't
use it: it still says `collector.azn == 20`. So changing `FULL` changes
nothing. It should be `collector.azn >= FULL`. (A knob is only a knob if
the code reads it.)

**Next:** [the living body. →](18-the-living-body.md)

---

<!-- nav -->
[← 16 · Bugs are clues](16-bugs-are-clues.md) · [Contents](../README.md) · [18 · The living body →](18-the-living-body.md)
<!-- /nav -->
