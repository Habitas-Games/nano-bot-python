# Appendix D · Answers

Every answer here is a real file in `code/answers/`. Open it in the game
to watch it earn its stars:

```bash
./run.sh --book nano-bot-book/code/answers/ch01_challenge.py
```

There's usually more than one right answer. If yours earns the stars
and you can explain every line, it's right, even if it looks different
from these.

---

## Chapter 1 · Your first order

**Bug hunt:** `nano_ai.move_to(16, 3)` gives `move_to` two numbers. A
position is one value with its own brackets: `nano_ai.move_to((16, 3))`.

**Challenge** (`code/answers/ch01_challenge.py`):

```python
        nano_ai.move_to((16, 3))
        nano_ai.say("hello, body")
        self.mark((16, 3), "medicine here")
        self.mark((2, 3), "I started here")
```

The order of these four lines doesn't matter here: each one is a
separate order, and all of them are given every turn.

---

## Chapter 2 · Names for things

**Bug hunt:** `GAOL` is spelled wrong. It should be `GOAL`.

**Challenge** (`code/answers/ch02_challenge.py`):

```python
GOAL = (16, 3)
LABEL = "medicine"
GREETING = "hello"

…
        x, y = nano_ai.position

        steps_left = (GOAL[0] - x) + (GOAL[1] - y)   # the extra: across + down

        nano_ai.move_to(GOAL)
        self.mark(GOAL, LABEL)
        nano_ai.say(f"{GREETING} from x={x}, {steps_left} to go")
```

The extra works here because the goal is to the right of and level with
the bot. If the goal were to the **left**, `GOAL[0] - x` would be
negative. Programmers fix that with `abs(...)`, which removes the minus
sign: `abs(-4)` is `4`. You'll use it in Chapter 7.

---

## Chapter 3 · Again, and again, and again

**Bug hunt:** `times_asked = times_asked + 1` uses a name that only exists
inside this turn. The count is in the notebook:
`self.times_asked = self.times_asked + 1`.

**Challenge** (`code/answers/ch03_challenge.py`):

```python
    def __init__(self):
        super().__init__()
        self.turns = 0
        self.last_position = (2, 3)      # where the bot starts

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]

        self.turns += 1
        nano_ai.say(f"left: {MISSION_TURNS - self.turns}")
        nano_ai.move_to(GOAL)
        self.mark(GOAL, "goal")

        # The extra: draw last turn's step, then remember where we are now.
        self.line(self.last_position, nano_ai.position)
        self.last_position = nano_ai.position
```

The order of the last two lines matters: draw with the **old** position
first, **then** remember the new one. Swap them, and the line goes from
the bot to itself.

---

## Chapter 4 · Making decisions

**Bug hunt:** `if nano_ai.position = GOAL:` uses `=` (store). A question
needs `==` (compare): `if nano_ai.position == GOAL:`.

**Challenge** (`code/answers/ch04_challenge.py`):

```python
    def __init__(self):
        super().__init__()
        self.arrived_on = 0              # 0 means "not arrived yet"

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        self.mark(GOAL, "goal")

        if nano_ai.position == GOAL:
            if self.arrived_on == 0:     # only the FIRST time we're here
                self.arrived_on = map_info.turn
            nano_ai.say(f"made it on turn {self.arrived_on}")
        elif map_info.turn < 10:
            nano_ai.say("ready?")
        else:
            nano_ai.say("walking")
            nano_ai.move_to(GOAL)
```

Two things to notice:

- **An `if` inside an `if`.** That's allowed, and very common. The inner
  `if` is indented one more step, so it's only asked when the outer
  answer was yes.
- **The arrival check comes first.** Python stops at the first `True`
  question. If the `turn < 10` question came first, nothing would change
  here, but get into the habit of asking "which case should win?" when
  you order your questions.

---

## Chapter 5 · Lists

**Bug hunt:** on the last stop, `self.stop` goes from 2 to 3 and
`ROUTE[3]` doesn't exist. Only move on while there's a next stop:
`if nano_ai.position == target and self.stop < len(ROUTE) - 1:`.

**Challenge** (`code/answers/ch05_challenge.py`): home is just one more
stop at the end of the list.

```python
ROUTE = [(4, 2), (17, 2), (10, 8), (2, 5)]      # the last stop is home
…
        target = ROUTE[self.stop]
        last_stop = len(ROUTE) - 1

        if nano_ai.position == target and self.stop < last_stop:
            self.stop += 1
            target = ROUTE[self.stop]

        if nano_ai.position == ROUTE[last_stop]:
            nano_ai.say("home!")
        else:
            nano_ai.say(f"stop {self.stop + 1} of {len(ROUTE)}")
```

Because the code uses `len(ROUTE)` and never the number 3, adding a stop
to the list was the only change needed.

---

## Chapter 6 · Building things

**Bug hunt:** a NanoAI can't build on its own cell. Build at
`distance == 1`, and walk only while `distance > 1`.

**Challenge** (`code/answers/ch06_challenge.py`):

```python
        next_to_it = distance == 1
        can_afford = map_info.azn_bank >= NEEDLE_COST
        still_free = site.owner_id == -1

        if next_to_it and self.arrived_on == 0:
            self.arrived_on = map_info.turn

        if next_to_it and can_afford and still_free:
            nano_ai.build("NanoNeedle", point)
        elif distance > 1:
            nano_ai.move_to(point)

        if self.arrived_on > 0:
            nano_ai.say(f"got here on turn {self.arrived_on}")
```

`and` can join as many questions as you like. All of them must be `True`.

---

## Chapter 7 · Loops

**Bug hunt:** the decision was inside the loop and used `site`. Move the
last five lines out of the loop and use `best` / `best_steps`.

**Challenge** (`code/answers/ch07_challenge.py`): two loops, one after
the other. The first finds the winner; the second draws the lines.

```python
        for site in map_info.habitas_points:            # loop 2: lines to the others
            if site is not best:
                self.line(nano_ai.position, site.position)

        self.mark(best.position, f"nearest: {best_steps}")   # the extra
```

`is not` asks "is this a different object from that one?". It's the
right test for "not the same point", because two different points could
never be the same object.

---

## Chapter 8 · Make your own commands

**Bug hunt:** `distance` worked out the answer but never returned it, so
it gave back `None`. Add `return`.

**Challenge** (`code/answers/ch08_challenge.py`):

```python
def steps_to(bot, point):
    """How many steps the bot is from point."""
    return distance(bot.position, point)


def free_points(sites):
    """Only the sites nobody owns yet."""
    result = []
    for site in sites:
        if site.owner_id == -1:
            result.append(site)
    return result
…
        target = nearest(nano_ai.position, free_points(map_info.habitas_points))
        if target is None:
            return                       # nothing free left
```

`result.append(site)` adds one item to the end of a list. Building a new
list by starting empty and appending is a pattern you'll use constantly.
In Chapter 10 you'll see a shorter way to write it.

---

## Chapter 9 · What am I doing?

**Bug hunt:** `"deliverng"` is misspelled, so the delivering branch never
runs. Fix the spelling, or better, use a named constant.

**Challenge:** here's what we measured on the playground (the turn the
third star appeared):

| Idea | Third star | Stars |
|---|---|---|
| `carry.py`: deliver when full (20) | turn 223 | ⭐⭐⭐ |
| Build the collector before planting the needle | turn 227 | ⭐⭐⭐ |
| Deliver at 15 | never | ⭐⭐ |
| Deliver at 10 | never | ⭐ |

Surprised? Building the collector first **sounds** faster. But in our
version it stood idle until the needle was planted (Step 1's `return`
skips everything below it, including the collector's orders), and it was
built at the start, farther from the AZN node. And
delivering early means more walking for the same amount of AZN. Waiting
until it's full wins. The answer file (`code/answers/ch09_challenge.py`)
is `carry.py` plus a delivery counter:

```python
        elif self.job == "delivering" and collector.azn == 0:
            self.job = "collecting"
            self.deliveries += 1
…
        collector.say(f"{self.job} ({self.deliveries} done)")
```

The lesson matters more than the numbers: **ideas that sound good can be
worse.** The only way to know is to measure.
