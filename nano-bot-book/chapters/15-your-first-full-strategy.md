# Chapter 15 · Your first full strategy
<!-- nav -->
[← 14 · The other team](14-the-other-team.md) · [Contents](../README.md) · [16 · Bugs are clues →](16-bugs-are-clues.md)
<!-- /nav -->

*In this chapter you play a whole match: 1500 turns, a real map, a real
opponent. You'll plan a big program, split it into pieces, and build it
one piece at a time. And you'll win.*

**Playground:** Academy map 11, *Final exam*: the real map
**Marrow Junction**, against the game's example strategy.

---

## The final exam

Everything from the last fourteen chapters, at once. The map is big (50
by 50). There are five Habitas Points: one near your corner, one near the
rival's, two in the other corners, and one in the middle, where two
immune cells patrol. There are AZN nodes near every corner. You start
with 150 AZN.

The rival is `example_strategy.py`, the starter strategy that ships with
the game. It plants a needle, feeds it with one collector, and spends
what's left on more needles. It's not clever, but it's steady: on this
map it scores about 230,000 points.

The mission: win. The bonus stars: win by 25% or more, and no errors.

---

## Plan first, code second

A program this big doesn't start with code. It starts with a plan, in
plain words. Here's ours:

1. **The NanoAI** plants a needle on the nearest free point.
2. Then it builds **two collectors** for that needle.
3. Then it plants a **second** needle, and builds collectors for that
   one, for as long as the AZN lasts.
4. **Every collector** feeds one of the needles, from the AZN node
   nearest to that needle, using Chapter 9's two jobs.

Notice the plan has two kinds of bot doing two different things: one
builder, and the collectors. That's where the program splits.

> **Big idea.** Before you write a big program, write the plan in plain
> words. Each part of the plan becomes a piece of code.

---

## Pieces: your own methods

You've written functions (Chapter 8) and you've been writing **methods**
all along: `what_to_do_next` is a function that lives inside your class.
You can add your own:

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = find(my_bots, "NanoAI")
        needles = [bot.position for bot in my_bots if bot.type == "NanoNeedle"]
        collectors = [bot for bot in my_bots if bot.type == "NanoCollector"]

        if nano_ai is not None:
            self.run_builder(nano_ai, needles, collectors, map_info)
        self.run_collectors(collectors, needles, map_info)

    def run_builder(self, nano_ai, needles, collectors, map_info):
        ...piece 1...

    def run_collectors(self, collectors, needles, map_info):
        ...piece 2...
```

A method is written like a function, but **inside** the class, and its
first parameter is always `self`. You call it with `self.` in front:
`self.run_builder(...)`. Why a method instead of a plain function?
Because it can use `self`: the builder remembers `self.target`, the
collectors remember `self.jobs`.

Now `what_to_do_next` is short enough to read in one breath: *find my
bots, run the builder, run the collectors.* Each piece can be read, and
fixed, on its own.

---

## One piece at a time

Don't write the whole thing and press Run. Build piece 1, check it, then
add piece 2.

```bash
./run.sh --book nano-bot-book/code/ch15/builder_only.py   # Linux, macOS
run --book nano-bot-book/code/ch15/builder_only.py        # Windows
```

Here piece 2 is switched off with a `#`:

```python
        # self.run_collectors(collectors, needles, map_info)    # piece 2: off for now
```

Watch the builder on its own. Does it plant the first needle? Build two
collectors next to it? Walk to the second point? Plant it? Build one
more? (Then the bank is empty: 150 AZN is two needles and three
collectors.) If any of those goes wrong, you know exactly which piece to
look in.

The collectors just stand there, so the score is tiny: 14,480 against
230,533. No stars, but the builder is checked.

Here's piece 1. It's Chapter 11's "make up your mind", with Chapter 10's
counting:

```python
    def run_builder(self, nano_ai, needles, collectors, map_info):
        free = [site.position for site in map_info.habitas_points if site.owner_id == -1]
        if self.target not in free:                      # chosen point gone? choose again
            self.target = nearest(nano_ai.position, free)

        wants_needle = len(needles) == 0 or (
            len(collectors) >= COLLECTORS_PER_NEEDLE * len(needles) and len(needles) < MAX_NEEDLES)

        if wants_needle:
            ...plant a needle on self.target, if we can afford it...
            return

        ...otherwise, build a collector...
```

`wants_needle` is a `True`/`False` answer stored in a name, so the `if`
below it reads like English. It's `True` when there's no needle yet, or
when every needle already has its collectors and we may still plant
another one.

---

## The whole thing

```bash
./run.sh --book nano-bot-book/code/ch15/full_strategy.py   # Linux, macOS
run --book nano-bot-book/code/ch15/full_strategy.py        # Windows
```

Piece 2 is switched on. It hands the needles out to the collectors the
way Chapter 10 handed out nodes:

```python
    def run_collectors(self, collectors, needles, map_info):
        if len(needles) == 0:
            return
        # Only nodes worth the trip. (Chapter 16 tells the story of this line.)
        nodes = [node.position for node in map_info.azn_nodes if node.quantity >= NODE_MINIMUM]
        number = 0
        for collector in collectors:
            needle = needles[number % len(needles)]        # share them out
            node = nearest(needle, nodes)
            number = number + 1
            if node is None:
                collector.stop()
                continue
            job = self.jobs.get(collector.id, "collecting")
            job = do_job(collector, job, node, needle)
            self.jobs[collector.id] = job
            collector.say(job)
```

One new word: `continue` means *"skip the rest of the loop for this one,
and go on to the next"*. If there's no node worth visiting, this
collector stands still, and the loop moves on to the next collector.

Let the whole match play (it takes a little while), and watch the score
at the top. Your swarm: **381,795**. The example strategy: 230,533. You
won by 66%. ⭐⭐⭐

At the top of the file there are some numbers in capitals:

```python
COLLECTORS_PER_NEEDLE = 2
MAX_NEEDLES = 2
FULL = 20                                # deliver once it carries this much
NODE_MINIMUM = 5                         # skip nodes with less than this in them
```

These are the strategy's **knobs**. Want to try three collectors per
needle? Change one number. Chapter 17 shows how to find out whether a
change is really better.

> **Try it.** Turn the `FULL` knob down to 5, so collectors deliver
> every 5 AZN. Predict first: more trips, fresher AZN… better or worse?

> **Try it.** Set `MAX_NEEDLES = 3`. Does anything change? (Count the
> AZN: what's left after two needles and three collectors?)

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch15/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch15/bug_hunt.py        # Windows
```

The NanoAI doesn't move, and the crash report shows up on turn 1. The
hint says a function was called with too few values. Put the call and
the `def` line side by side and count.

---

## Challenge ⭐

Make the plan visible. In `run_collectors`, draw a line from each
collector to the needle it feeds, with `self.line(collector.position,
needle, "cyan")`, and mark the node it uses with `self.mark`. Then
watch the match with the notes on: you'll see the two teams of
collectors. Keep the three stars.

(Answer in Appendix D.)

---

## What you learned

- A big program starts with a **plan in plain words**.
- Split it into **methods**: functions inside your class, with `self`
  first, called as `self.run_builder(...)`.
- Build and check **one piece at a time**; switch a piece off with `#`.
- A `True`/`False` stored in a name makes an `if` easy to read.
- `continue` skips to the next item of a loop.
- Put the numbers you might change at the top, as named **knobs**.

## Words to know

- **method**: a function that belongs to a class, like `what_to_do_next`.
- **`continue`**: skip the rest of the loop for this item.
- **knob** (or *parameter*): a number at the top of a program that you
  can turn to change how it behaves.

---

**Bug hunt answer:** `what_to_do_next` calls
`self.run_builder(nano_ai, needles, map_info)`, but `run_builder` was
written as `def run_builder(self, nano_ai, needles, collectors, map_info)`.
It's missing `collectors`, so Python doesn't know what to put in
`map_info`. Add `collectors` in the call, in the same place as in the
`def`.

**Next:** [bugs are clues. →](16-bugs-are-clues.md)

---

<!-- nav -->
[← 14 · The other team](14-the-other-team.md) · [Contents](../README.md) · [16 · Bugs are clues →](16-bugs-are-clues.md)
<!-- /nav -->
