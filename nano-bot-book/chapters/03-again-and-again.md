# Chapter 3 · Again, and again, and again
<!-- nav -->
[← 2 · Names for things](02-names-for-things.md) · [Contents](../README.md) · [4 · Making decisions →](04-making-decisions.md)
<!-- /nav -->

*In this chapter you'll discover that your code doesn't run once, it runs
every single turn, and you'll give your program a memory.*

**Playground:** Academy map 1, *Hello, bot*.

---

## A strange thing about `move_to`

Here's a puzzle. In Chapter 1 the bot walked 14 cells, but your program
only said `move_to` **once**. Or did it?

Open this example and watch the speech bubble closely:

```bash
./run.sh --book nano-bot-book/code/ch03/every_turn.py   # Linux, macOS
run --book nano-bot-book/code/ch03/every_turn.py        # Windows
```

```python
class MyStrategy(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        nano_ai.say(f"turn {map_info.turn}")   # map_info.turn is the turn number
        nano_ai.move_to((16, 3))
```

The bubble counts: `turn 1`, `turn 2`, `turn 3`… all the way up.

![The same code at turn 1, 5 and 10](../images/ch03-every-turn.png)

That's the secret. The game is split into *turns*, like a board game. On
every turn, the game **asks your code again**: "What should your bots do
next?" That's why the method is called `what_to_do_next`. Your code runs,
gives its orders, and finishes. Then the game moves everything one step,
and asks again.

```
   ┌──────────────────────────────────────────────┐
   │  turn 1: game asks → your code runs → orders │
   │  the game moves every bot one step           │
   │  turn 2: game asks → your code runs → orders │
   │  the game moves every bot one step           │
   │  turn 3: …                                   │
   └──────────────────────────────────────────────┘
```

So `move_to((16, 3))` isn't said once. It's said on turn 1, and again on
turn 2, and turn 3, and every turn after. Each time, the bot takes one
more step towards the goal. When it's standing on the goal, `move_to`
has nothing left to do, so the bot stays put.

### How a bot moves

Each turn, `move_to` takes the bot **one step** along a route the game
works out for it, a route that goes around bone. A step is always to a
cell next door: left, right, up or down. Bots never move diagonally.

![The route a bot takes, with turn numbers](../images/ch03-movement.png)

This is Academy map 2, which you'll use in Chapter 4. The yellow trail
shows every cell the bot stood on, and the numbers are turns. Notice:

- the route bends around the block of bone in the middle,
- it only goes across and down, never diagonally,
- the NanoAI here takes about **two turns per cell**. Steps cost time,
  and some bots and some kinds of tissue are slower than others.

### The game loop

Something that repeats like this is called a *loop*, and this one, the
one that runs the whole game, is called the *game loop*. Almost every
video game ever made has one.

> **Big idea.** Your code is a **reaction**, not a script. It doesn't
> plan the whole mission in one go. It looks at the world as it is
> right now and decides what to do this turn.

`map_info` is the other thing the game hands you each turn: facts about
the whole map. `map_info.turn` is which turn it is. You'll use much more
of `map_info` later: where the medicine is, where the enemies are, how
much you have to spend.

> **Try it.** Run it, then drag the timeline at the bottom of the screen
> back and forth. The bubble always shows the turn you're looking at.
>
> **Try it.** Click the bot in the arena while the match plays. The panel
> on the left, *What your code did*, shows the order it got on that turn.

---

## Forgetting everything

Here's the catch. Every time `what_to_do_next` runs, it starts **fresh**.
Any name you create inside it (like `nano_ai`, or `x` and `y` from
Chapter 2) is thrown away when it finishes, and made again next turn.

That's fine for things you can look up again (the bot is still in
`my_bots`, the position is still in `nano_ai.position`). But what if you
want to **remember** something from one turn to the next? Like counting
how many times you've been asked?

You need a place that survives between turns. That place is `self`.

---

## A memory: `self`

```bash
./run.sh --book nano-bot-book/code/ch03/step_counter.py   # Linux, macOS
run --book nano-bot-book/code/ch03/step_counter.py        # Windows
```

```python
class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()          # let NanoStrategy set itself up first
        self.times_asked = 0        # runs ONCE, before the first turn

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        self.times_asked = self.times_asked + 1     # remember one more
        nano_ai.say(f"asked {self.times_asked} times")
        nano_ai.move_to((16, 3))
        self.mark((16, 3), "goal")
```

Run it. The bot counts how many times it has been asked. ⭐⭐⭐

`self` is **your strategy itself**, the plan you're writing. It lives for
the whole mission. Anything you store on it with a dot, like
`self.times_asked`, stays there from turn to turn. Think of `self` as
your program's notebook.

```
   inside what_to_do_next        on self (the notebook)
   ──────────────────────        ──────────────────────
   nano_ai  (made each turn,     self.times_asked = 3
             thrown away after)  (kept for the whole mission)
```

### Setting up the notebook: `__init__`

```python
    def __init__(self):
        super().__init__()
        self.times_asked = 0
```

`__init__` (two underscores on each side; say it "dunder init") is a
special method that runs **once**, when your strategy is created, before
turn 1. It's where you set up your notebook with starting values.
Here, the count starts at `0`.

The line `super().__init__()` lets the game's own setup run first. Always
put it as the first line of your `__init__`. It's a good habit, and you
don't need to change it.

### Counting up

```python
        self.times_asked = self.times_asked + 1
```

This line looks wrong if you're thinking about maths, because nothing
equals itself plus one! But remember, `=` means **store**. Python reads
the right side first:

1. Look up `self.times_asked`. Say it's `2`.
2. Add 1. Now we have `3`.
3. Store `3` back in `self.times_asked`.

Every turn it goes up by one. Programmers write this so often that
there's a shortcut: `self.times_asked += 1` does exactly the same thing.

> **Try it.** Start the counter at `100` instead of `0`. What does the
> bot say on turn 1?
>
> **Try it.** Count **down** instead: start at `50` and use `- 1`. What
> happens after turn 50?
>
> **Try it.** Add a second memory, `self.total = 0`, and each turn add
> the turn number to it: `self.total += map_info.turn`. Make the bot say
> it. How fast does it grow?

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch03/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch03/bug_hunt.py        # Windows
```

```python
    def __init__(self):
        super().__init__()
        self.times_asked = 0

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        times_asked = times_asked + 1
        nano_ai.say(f"asked {self.times_asked} times")
        nano_ai.move_to((16, 3))
```

The crash report says something long about a *local variable* that's used
"where it is not associated with a value". Its hint explains it in plain
words: the variable is used before it gets a value in this function.

Here's what Python sees: `times_asked = times_asked + 1`. To work out the
right side it needs `times_asked`, a name made **inside this turn**, but
nothing has been stored in it yet this turn. The count from `__init__`
lives in the notebook, under a different name. What's the small word
that's missing, twice?

Under the hint, the report lists **your variables at that moment**: the
value each name had when it crashed. You'll see `self.times_asked` is
`0`, right there in the notebook, waiting to be used.

---

## Challenge ⭐

Make a bot that:

1. counts the turns itself in `self.turns` (don't use `map_info.turn`),
2. walks to the goal at (16, 3) and marks it,
3. says `"left: N"`, where N is how many turns are left in a 120-turn
   mission. On turn 1 it says `left: 119`.

**Extra:** also remember the bot's position from the **previous** turn
in `self.last_position`, and draw a line from there to where it is now
with `self.line(self.last_position, nano_ai.position)`. (Hint: in
`__init__`, start it at `(2, 3)`.)

(Answers in Appendix D.)

---

## What you learned

- The game runs in **turns**. Every turn it calls `what_to_do_next` again.
  That's the **game loop**.
- That's why `move_to` works: the order is given every turn, one step at a time.
- Names made inside `what_to_do_next` are forgotten when it finishes.
- `self.something` is your program's **memory**. It lasts the whole mission.
- `__init__` runs **once**, before turn 1. Set up your memory there.
- `x = x + 1` (or `x += 1`) means "add one to what's stored in x".

## Words to know

- **turn**: one step of the game; your code runs once per turn.
- **loop**: something that repeats.
- **game loop**: the loop that runs the whole game, turn after turn.
- **self**: your strategy object; things stored on it are remembered.
- **`__init__`**: the setup method that runs once when your strategy is created.
- **local variable**: a name made inside a method, forgotten when the method ends.

---

**Bug hunt answer:** it should be `self.times_asked = self.times_asked + 1`.
Both sides need `self.`.

**Next:** [teaching your code to make decisions. →](04-making-decisions.md)

---

<!-- nav -->
[← 2 · Names for things](02-names-for-things.md) · [Contents](../README.md) · [4 · Making decisions →](04-making-decisions.md)
<!-- /nav -->
