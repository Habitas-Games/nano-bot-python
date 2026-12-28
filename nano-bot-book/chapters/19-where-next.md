# Chapter 19 · Where next?
<!-- nav -->
[← 18 · The living body](18-the-living-body.md) · [Contents](../README.md) · [A · Python cheat sheet →](../appendices/a-python-cheat-sheet.md)
<!-- /nav -->

*In this last chapter you'll write a class of your own, learn to read
other people's code without fear, and see where everything you've
learned can take you, in the game and far beyond it.*

**Playground:** Academy map 6, *Production line*, once more.

---

## Look how far you've come

In Chapter 1 you gave one bot one order. Since then you've used
variables, `if`, lists, loops, functions, state, dictionaries, `range`,
methods, priorities; you've debugged like a detective and measured like
a scientist; and you've written a strategy that beats the game's own
example by 66%.

That's not "a bit of coding". That's programming. There's one big idea
left in this book. You've been using it on every page.

---

## Classes: making your own kind of thing

Every program you've written starts with `class MyStrategy(NanoStrategy):`.
A *class* is a blueprint: a description of a kind of thing, what it
remembers and what it can do. An *object* is one real thing built from
that blueprint. The game builds one `MyStrategy` object from your class
and asks it `what_to_do_next` every turn.

The bots are objects too. Every collector is a `BotProxy` object: same
blueprint, so they all have `.position` and `.move_to()`, but each one
remembers its **own** position.

You can write your own classes. Remember Chapter 10, where each
collector's job lived in a dictionary, `self.jobs[collector.id]`? What
if each collector had a little **brain** of its own instead, that
remembers its job, its node and how many trips it has made?

```bash
./run.sh --book nano-bot-book/code/ch19/my_own_class.py   # Linux, macOS
run --book nano-bot-book/code/ch19/my_own_class.py        # Windows
```

```python
class Hauler:
    """The brain of one collector: what it's doing and where it works."""

    def __init__(self, node):
        self.job = "collecting"
        self.node = node
        self.trips = 0

    def act(self, collector, point):
        """Give this collector its order for this turn."""
        ...Chapter 9's two jobs, using self.job and self.node...
```

You know every part of this already:

- `__init__` runs **once**, when an object is made. Here it sets up what a
  Hauler remembers. It takes a `node`: each Hauler gets its own.
- `self` means *"this particular Hauler"*. `self.job` is **this** one's
  job; another Hauler has its own.
- `act` is a method, like `run_builder` in Chapter 15.

And here's how the strategy uses it:

```python
        for collector in collectors:
            if collector.id not in self.haulers:               # a new collector:
                node = nodes[len(self.haulers) % len(nodes)]    # give it the next node
                self.haulers[collector.id] = Hauler(node)       # and a brain of its own
            self.haulers[collector.id].act(collector, point)
```

`Hauler(node)` **makes** a new object: Python runs `__init__` with that
node. The dictionary still maps ids to things, but now the things are
whole brains, not just words. Watch the bubbles: each one has its own
job and its own count of trips. 100 AZN by turn 75, like Chapter 10.
⭐⭐⭐

Why bother, if Chapter 10's version worked? Because everything about one
collector now lives in **one place**. Want each collector to remember
its favourite needle, or how long it has been waiting? Add a line to
`__init__`. The strategy doesn't change at all. Big programs, games,
apps and websites are built out of classes exactly like this one.

> **Big idea.** A class is a blueprint; objects are the things you make
> from it. Each object remembers its own things in `self`. Use a class
> when you have many of something, and each one needs its own memory and
> its own behaviour.

---

## Reading other people's code

Every good programmer reads more code than they write. In the
`strategies/` folder there are eight example strategies, written to be
read in order, from the top of each file:

| File | What it teaches |
|---|---|
| `example_strategy.py` | the starter: needle, collector, more needles |
| `example_strategy_v2.py` | the starter, plus defence |
| `example_explorer.py` | the NanoExplorer, the fastest bot |
| `example_container.py` | the NanoContainer, a relay for AZN |
| `example_ip_creator.py` | the NanoIPCreator, a second home base |
| `example_combat.py` | fighting, with a spotter |
| `example_defense.py` | defending, a fortress |
| `example_full_roster.py` | the greedy economy, two needles |

They use a few things this book didn't: `@staticmethod` and type hints
like `-> BotProxy | None`. Don't let that stop you. Here's how to read
code that's a bit beyond you:

1. **Read the top first.** Good files explain themselves in the first
   comment. These do.
2. **Find `what_to_do_next`.** Everything starts there. Follow the calls
   one at a time.
3. **Skip what you don't know**, and keep going. Most of the time you
   can understand a line from its name and its comment.
4. **Run it and watch.** Then change one thing and watch again. You
   know how to do that.
5. **Steal good ideas.** Not the whole file: one idea at a time, into
   your own strategy, tested with the bench.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch19/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch19/bug_hunt.py        # Windows
```

The first collector appears, and the code crashes inside the `Hauler`
class. Python doesn't know `node`. But the Hauler was given a node in
`__init__`… so where did it put it?

---

## Challenge ⭐

Give the Hauler a new memory. Add `self.waited = 0` to `__init__`, add 1
to it every turn the collector stands on its node collecting, and put it
in the bubble: `collecting, 2 trips, 12 waits`. You'll only change the
`Hauler` class. The strategy stays exactly as it is. Keep the three
stars.

(Answer in Appendix D.)

---

## Where next?

**In the game.**

- Take your strategy from Chapter 15, 17 or 18 and make it **yours**.
  Run the bench. Pick the opponent you lose to most. Read its file. Fix
  one thing at a time.
- Make a **map** with the map editor (Appendix G), and see whose
  strategy copes best.
- Run a **tournament** with friends, a club or a class (Appendix G).
  Nothing teaches like losing to someone else's idea, and then working
  out why.

**Beyond the game.** Everything in this book is real Python, the same
language scientists, game makers and web developers use every day.
Things to try next:

- **Small programs of your own:** a quiz, a number-guessing game, a
  times-table tester. You know `print()`; look up `input()`, which lets
  a program ask the person at the keyboard a question.
- **Drawing and games:** `pygame` (it's what nano-bot is made with) or
  Python's own `turtle`.
- **More Python:** sets, reading and writing files, `while` loops,
  `try` and `except` (catching your own crashes), and classes that
  build on other classes, like `MyStrategy(NanoStrategy)`.
- **Other people's code:** read nano-bot itself, in the `nanobot/`
  folder. Everything the game does is written in Python too.

The most important thing you've learned isn't any one word of Python.
It's this: **a program is a list of ideas, and you can always find out
why it does what it does.** Run it, watch it, ask it, measure it. Then
change one thing.

Good luck out there. The swarm is yours.

---

## What you learned

- A **class** is a blueprint; an **object** is one thing made from it.
- `__init__` sets up a new object; `self` is "this one".
- `Hauler(node)` makes a new object; `hauler.act(...)` calls its method.
- Use a class when many things each need their own memory.
- Read code top first, follow `what_to_do_next`, skip what you don't
  know, run it, steal one idea at a time.

## Words to know

- **class**: a blueprint for a kind of thing.
- **object**: one thing made from a class.
- **attribute**: something an object remembers, like `self.job`.

---

**Bug hunt answer:** `__init__` stores the node in `self.node`, but `act`
uses plain `node`, which doesn't exist inside `act`. It should be
`self.node` (three times). Inside a class, an object's memories always
start with `self.`.

**The end.** (And the beginning.)

---

<!-- nav -->
[← 18 · The living body](18-the-living-body.md) · [Contents](../README.md) · [A · Python cheat sheet →](../appendices/a-python-cheat-sheet.md)
<!-- /nav -->
