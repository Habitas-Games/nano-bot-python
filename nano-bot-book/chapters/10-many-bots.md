# Chapter 10 · Many bots at once
<!-- nav -->
[← 9 · What am I doing?](09-what-am-i-doing.md) · [Contents](../README.md) · [11 · Choosing from what's left →](11-choosing-whats-left.md)
<!-- /nav -->

*In this chapter your swarm grows to five bots. You'll pick bots out of
a list, give each one its own job, and meet the **dictionary**: a way to
remember one thing for each bot.*

**Playground:** Academy map 6, *Production line*.

---

## One collector can't keep up

In Chapter 9 one collector fed one needle. It worked, but it was slow:
most of its time was spent walking. On this map there are **three** AZN
nodes, and you start with 100 AZN. That's enough for a needle (40) and
three collectors (20 each).

Three collectors carry three times as much. But only if they don't all
crowd the same node, and only if each one knows **its own** job.

![Three collectors, three nodes](../images/ch10-three-collectors.png)

---

## Counting the team

First, look at the team.

```bash
./run.sh --book nano-bot-book/code/ch10/count_the_team.py   # Linux, macOS
run --book nano-bot-book/code/ch10/count_the_team.py        # Windows
```

The NanoAI plants the needle, builds three collectors, and then says how
big the team is. The collectors don't work yet: no stars this time. This
one is for looking.

The new line is this one:

```python
        collectors = [bot for bot in my_bots if bot.type == "NanoCollector"]
```

Read it from the middle: *"for every bot in my_bots, if it's a
collector, put it in the new list."* It's a short way to write a loop
you already know:

```python
        collectors = []                          # an empty list
        for bot in my_bots:
            if bot.type == "NanoCollector":
                collectors.append(bot)           # add it to the end
```

Both do exactly the same thing. The one-line version is called a *list
comprehension*. It makes a **new** list and leaves `my_bots` as it was.

Then `len(collectors)` counts them, and the NanoAI builds until there are
three:

```python
        elif len(collectors) < 3:
            ...build a collector next to the NanoAI...
```

Look at the bubbles over the collectors. Each one says `I am bot` and a
number. That number is the bot's *id*: every bot in the match has its
own, and it never changes. Two collectors look the same, stand in the
same kind of place, carry the same AZN. Their id is how **your code**
tells them apart.

> **Try it.** Change the 3 to 5. Predict first: will you get five
> collectors? (Count the AZN.)

---

## One job for everybody?

In Chapter 9 the job lived in `self.job`. Let's try that with three
collectors:

```bash
./run.sh --book nano-bot-book/code/ch10/one_job_for_all.py   # Linux, macOS
run --book nano-bot-book/code/ch10/one_job_for_all.py        # Windows
```

Watch the bubbles. All three always say the **same** word. When the
first collector fills up, `self.job` becomes `"delivering"`… for all of
them. The other two set off half empty. When one of them arrives empty,
everyone switches back.

It still works, just badly: 100 AZN arrives on turn 132, and the bonus
star wanted it by turn 110. ⭐⭐

The problem is that there is one *state* and three bots. Each collector
needs a job of its own.

---

## A dictionary: one job for each bot

A list keeps things **in order**: item 0, item 1, item 2. A *dictionary*
keeps things **by name**: you store a value under a *key*, and later you
ask for it with the same key.

```python
jobs = {}                          # an empty dictionary: curly brackets
jobs[7] = "collecting"             # store "collecting" under the key 7
jobs[9] = "delivering"             # store "delivering" under the key 9
print(jobs[7])                     # collecting
jobs[7] = "delivering"             # store again: replaces the old value
```

A real dictionary works the same way: you look up a **word** (the key)
and find its **meaning** (the value). For us, the key is a collector's
`id`, and the value is that collector's job.

```
        self.jobs
   ┌──────┬──────────────┐
   │ key  │ value        │
   ├──────┼──────────────┤
   │  3   │ "collecting" │
   │  4   │ "delivering" │
   │  5   │ "collecting" │
   └──────┴──────────────┘
```

```bash
./run.sh --book nano-bot-book/code/ch10/production_line.py   # Linux, macOS
run --book nano-bot-book/code/ch10/production_line.py        # Windows
```

The dictionary starts empty, in `__init__`:

```python
        self.jobs = {}                   # collector id -> its job
```

And here's the loop that runs the team:

```python
        number = 0
        for collector in collectors:
            node = nodes[number % len(nodes)]
            job = self.jobs.get(collector.id, "collecting")
            job = do_job(collector, job, node, point)
            self.jobs[collector.id] = job
            collector.say(job)
            number = number + 1
```

Line by line:

1. `node = nodes[number % len(nodes)]`: collector 0 gets node 0,
   collector 1 gets node 1, collector 2 gets node 2. (The `%` from
   Chapter 5 would start again at node 0 if you had a fourth.)
2. `self.jobs.get(collector.id, "collecting")`: look up this collector's
   job. A brand-new collector isn't in the dictionary yet, so `.get`
   gives back the **default**, `"collecting"`.
3. `do_job(...)`: Chapter 9's whole collector, turned into a function. It
   gets one collector and its job, gives it its orders, and **returns**
   the job (maybe a new one).
4. `self.jobs[collector.id] = job`: store the job back under this
   collector's id, ready for next turn.

Run it and watch the bubbles: now they say different things. 100 AZN by
turn 75. ⭐⭐⭐

> **Big idea.** When every bot needs to remember its own thing, keep a
> dictionary on `self`, with the bot's `id` as the key. Read with
> `.get(id, default)`, act, then store it back.

> **Try it.** Delete the line `self.jobs[collector.id] = job`. Predict
> first: what will the bubbles say when a collector is full? Run it.

> **Try it.** Give every collector the **same** node: `node = nodes[0]`.
> Do they still get three stars? Watch where they walk.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch10/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch10/bug_hunt.py        # Windows
```

The needle goes up, the first collector appears… and the code crashes.
The crash report says `KeyError` and shows your variables at that
moment. Look at `self.jobs`. What's in it? What key did the code ask
for?

---

## Challenge ⭐

Make the NanoAI give a roll call every turn: *"2 collecting, 1
delivering"*. You'll need two counters that start at 0 before the loop,
and an `if` inside the loop. Keep the three stars.

(Answer in Appendix D.)

---

## What you learned

- A **list comprehension** makes a new list from an old one:
  `[bot for bot in my_bots if bot.type == "NanoCollector"]`.
- `len(a_list)` counts the items; `a_list.append(item)` adds one.
- Every bot has an **id**, a number no other bot has.
- A **dictionary** stores values under keys: `jobs[key] = value`.
- `jobs.get(key, default)` reads a key safely, even before it's stored.
- When many bots need their own memory, use a dictionary keyed by id.

## Words to know

- **list comprehension**: a one-line loop that builds a new list.
- **id**: a bot's own number, different from every other bot's.
- **dictionary**: a collection of values stored under keys.
- **key**: the name you store a value under (and look it up by).
- **default**: the value you get back when the key isn't there.

---

**Bug hunt answer:** `self.jobs[collector.id]` asks for a key that isn't
stored yet: a new collector has no job in the dictionary, and
`self.jobs` is still `{}`. Square brackets crash when the key is missing.
Use `self.jobs.get(collector.id, "collecting")`, which gives the default
instead.

**Next:** [choosing from what's left. →](11-choosing-whats-left.md)

---

<!-- nav -->
[← 9 · What am I doing?](09-what-am-i-doing.md) · [Contents](../README.md) · [11 · Choosing from what's left →](11-choosing-whats-left.md)
<!-- /nav -->
