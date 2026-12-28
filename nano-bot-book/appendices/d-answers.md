# Appendix D · Answers
<!-- nav -->
[← C · Words to know](c-words-to-know.md) · [Contents](../README.md) · [E · For teachers and parents →](e-teachers-and-parents.md)
<!-- /nav -->

Every answer here is a real file in `code/answers/`. Open it in the game
to watch it earn its stars:

```bash
./run.sh --book nano-bot-book/code/answers/ch01_challenge.py   # Linux, macOS
run --book nano-bot-book/code/answers/ch01_challenge.py        # Windows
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

## Chapter 10 · Many bots at once

**Bug hunt:** `self.jobs[collector.id]` reads a key that was never
stored, because a new collector has no job yet. Use
`self.jobs.get(collector.id, "collecting")`.

**Try it, measured:**

| Change | What happens | Stars |
|---|---|---|
| Build 5 collectors instead of 3 | only 3 appear: the bank is empty after the needle and three collectors | (no stars in `count_the_team.py` anyway) |
| Delete `self.jobs[collector.id] = job` | the job is forgotten every turn. A full collector sets off, unloads only 5, and is "collecting" again, so it walks back for more: a long trip for every 5 AZN. 100 AZN on turn 192 | ⭐⭐ |
| Every collector on `nodes[0]` | they all walk to the same node, some from far away. 100 AZN on turn 127 | ⭐⭐ |

**Challenge:** two counters, set to 0 **before** the loop, and one `if`
inside it (`code/answers/ch10_challenge.py`):

```python
        collecting = 0
        delivering = 0
        for collector in collectors:
            ...
            if job == "collecting":
                collecting = collecting + 1
            else:
                delivering = delivering + 1

        nano_ai.say(f"{collecting} collecting, {delivering} delivering")
```

Why before the loop? If you set them to 0 **inside** the loop, they go
back to 0 for every collector, and you can never count past 1.

## Chapter 11 · Choosing from what's left

**Bug hunt:** `site.owner_id != -1` keeps the points that **are** owned.
At the start that's none, so `free` is empty and `target` is `None`.
Use `== -1`.

**Try it, measured:**

| Change | All five points | Stars |
|---|---|---|
| `spread_out.py`: nearest first | turn 78 | ⭐⭐⭐ |
| `free[0]`: the order of the list | turn 134 | ⭐⭐⭐ |
| `change_of_mind.py`: farthest, chosen every turn | never | none |
| `make_up_your_mind.py`: farthest, remembered | turn 234 | ⭐⭐⭐ |
| `make_up_your_mind.py` with `nearest` | turn 78 | ⭐⭐⭐ |

Nearest with memory is exactly as fast as nearest without: nearest-first
never changes its mind anyway, so the memory changes nothing. Memory
matters when the choice could flip.

**Challenge:** one more loop before choosing
(`code/answers/ch11_challenge.py`):

```python
        for site in free:
            steps = distance(nano_ai.position, site.position)
            self.mark(site.position, f"{steps} steps", "white")
```

Watch the numbers as the NanoAI walks: the smallest one is always the
point it's heading for.

## Chapter 12 · Watch out!

**Bug hunt:** `hazard.position` should be `hazard["position"]`. A hazard
is a dictionary.

**Try it, measured:**

| Change | What happens | Stars |
|---|---|---|
| `fight_back.py` as it is | the cell is gone on turn 77; the collector keeps 45 of 50 hp | ⭐⭐⭐ |
| No lookout (`nano_ai.stop()`) | still no bots lost, but the collector ends on **3** hp out of 50. It only sees the cell when it's almost on top of it | ⭐⭐⭐ (just!) |
| Wait instead of shoot (`collector.stop()`) | perfectly safe: full health all game. But the lookout can always see the cell within 12 steps, so the collector waits **forever** and delivers nothing | none |

The second row is luck, not a plan: a few hp the other way and the
collector is lost. The third row is the opposite mistake. "Wait while
there's danger" needs danger that goes away.

**Challenge:** a counter on `self` (`code/answers/ch12_challenge.py`):

```python
            collector.defend(closest["position"])
            self.shots = self.shots + 1
…
        if self.shots > 0:
            nano_ai.say(f"all clear after {self.shots} shots")
```

It took 49 shots, but only 18 of them hit. The other 31 were blocked:
while the cell walks through its room, there's bone between it and the
collector, and a shot can't go through bone. (Watch closely: a blocked
shot is drawn grey instead of in your colour.)

## Chapter 13 · Into the fog

**Bug hunt:** `enemy["Type"]` should be `enemy["type"]`. Keys are exact,
capital letters included.

**Try it, measured:**

| Rows | `range` gives | Found | Stars |
|---|---|---|---|
| 9 apart (`search.py`) | 3, 12, 21 | turn 354 | ⭐⭐⭐ |
| 6 apart | 3, 9, 15, 21 | turn 377 | ⭐⭐⭐ |
| 10 apart | 3, 13 | never | none |
| 12 apart (`wide_rows.py`) | 3, 15 | never | none |

More rows is safer but slower. Too few rows leave a strip at the bottom
that nobody ever sees, and that's exactly where the rival is sleeping.
A good gap is a little less than twice how far you can see, **and** the
last row should be near the bottom edge.

**Challenge:** number the stops with a counter
(`code/answers/ch13_challenge.py`):

```python
        number = 1
        for place in self.route:
            self.mark(place, f"stop {number}")
            number = number + 1
```

## Chapter 14 · The other team

**Bug hunt:** `e["type"] == "Collector"` matches nothing: enemy
collectors are `"NanoCollector"`. The raider list is always empty.

**Try it, measured** (four raiders destroyed by…):

| Change | Result | Stars |
|---|---|---|
| `hold_the_line.py`: weakest first, lookout at (13, 3) | turn 138, needle untouched | ⭐⭐⭐ |
| Closest raider instead of weakest | turn 138 | ⭐⭐⭐ |
| Every collector a different raider | turn 138 | ⭐⭐⭐ |
| Lookout at (11, 3) | turn 142 | ⭐⭐⭐ |
| `on_the_needle.py`: lookout at (9, 3) | NanoAI lost on turn 143, needle on 191 | none |

How you choose the target made **no difference** here: five collectors
bring a raider down in a few turns whichever one they pick. Where the
NanoAI stands made **all** the difference. Not what you expected? That's
what measuring is for (Chapter 17).

**Challenge:** a list of ids, and `not in` (`code/answers/ch14_challenge.py`):

```python
        for raider in raiders:
            if raider["id"] not in self.seen:
                self.seen.append(raider["id"])
…
        nano_ai.say(f"seen {len(self.seen)} raiders")
```

By turn 400 it says `seen 7 raiders`: all three waves, 2 + 2 + 3.

## Chapter 15 · Your first full strategy

**Bug hunt:** the call `self.run_builder(nano_ai, needles, map_info)`
leaves out `collectors`. Make the call match the `def` line.

**Try it, measured** (final exam, against 230,533):

| Change | Your score | Stars |
|---|---|---|
| `full_strategy.py` | 381,795 | ⭐⭐⭐ |
| `FULL = 5` | 295,266 | ⭐⭐⭐ |
| `MAX_NEEDLES = 3` | 381,795 (no change: after two needles and three collectors only 10 AZN is left) | ⭐⭐⭐ |

**Challenge:** two lines in `run_collectors`
(`code/answers/ch15_challenge.py`):

```python
            self.line(collector.position, needle, "cyan")    # who feeds which needle
            self.mark(node, "my node", "green")
```

## Chapter 16 · Bugs are clues

**Bug hunt:** the NanoAI builds at `(x, y + 2)`, two cells away. *What
your code did* says the cell must be next to the NanoAI. Use `y + 1`, or
`free_cell_next_to`.

**Challenge:** there's no single answer, because it's about **your**
strategy. Things people often discover:

- The NanoAI spends hundreds of turns standing still after its last
  build. (Could it do something useful? Be a lookout?)
- A needle sits at 0 AZN for a long time early on, because collectors
  are built before it and walk off to a far node.
- The bank is never spent: there's AZN for another collector that never
  gets built, because of the order of the `if`s.

Whatever you found, you found it by **looking**, not guessing.

## Chapter 17 · Is it better? Prove it.

**Bug hunt:** `FULL = 10` is set, but `do_job` still says
`collector.azn == 20`. A knob only works if the code reads it.

**Challenge:** our try is in `code/answers/ch17_challenge.py`. After the
first needle and two collectors, the NanoAI builds a NanoExplorer (15
AZN) that stands halfway between the first needle and the middle of the
map, watching. The bench, against the eight examples:

| Version | vs `example_combat` | vs `example_strategy` | Overall |
|---|---|---|---|
| Chapter 15 | 2 of 16 | 13 of 16 | 62% |
| `defend.py` | 3 of 16 | 15 of 16 | 64% |
| with a spotter | 4 of 16 | **16 of 16** | **65%** |

Better, step by step, and the spotter wins **every** game against the
example strategy. On the final exam it scores 386,580 against only
71,690: the collectors can now see the rival's bots, and shoot them.
But against `example_combat`, still only 4 wins in 16. A fighter that
chases needs more than a spotter to stop it. That's your next experiment.

## Chapter 18 · The living body

**Bug hunt:** `map_info.regrowth_every` should be
`map_info.regrow_every`. It only crashes on turn 1, the only turn that
line runs.

**Try it, measured** (Starved Marrow, against the example strategy):

| Version | Your score | Rival | Collecting turns | Stars |
|---|---|---|---|---|
| `the_clock.py`: node nearest the needle | 35,605 | 26,239 | 18 | ⭐⭐⭐ |
| `from_where_i_am.py`: node nearest the collector | 140,625 | 24,203 | 48 | ⭐⭐⭐ |
| `fits_the_map.py`: carry 15, the smallest node | 144,695 | 25,755 | 46 | ⭐⭐⭐ |
| The **average** node instead of the smallest | 140,625 | 24,203 | 48 | ⭐⭐⭐ |

The average of 40, 40, 15 and 15 is 27, which is more than 20, so
`self.full` stays at 20 and nothing changes. A sum would have told you
that before running it.

**Challenge:** the report (`code/answers/ch18_challenge.py`) prints, for
example:

```
turn 500: needle at (10, 30) holds 56 AZN
turn 600: needle at (10, 30) holds 46 AZN
turn 700: needle at (10, 30) holds 36 AZN
```

The sum: a needle uses 1 AZN every 10 turns, so 40 AZN lasts 40 × 10 =
**400 turns** with nobody feeding it. The report agrees: when the
collectors are away, the needle loses 10 AZN every 100 turns.

## Chapter 19 · Where next?

**Bug hunt:** inside `act`, `node` should be `self.node`. The Hauler
stored it in `self` in `__init__`, so that's where it lives.

**Challenge:** two new lines in the class, and a longer bubble
(`code/answers/ch19_challenge.py`):

```python
        self.waited = 0               # in __init__
…
                collector.collect_from(self.node)
                self.waited = self.waited + 1
…
        collector.say(f"{self.job}, {self.trips} trips, {self.waited} waits")
```

The strategy didn't change at all. That's the point of a class.

---

<!-- nav -->
[← C · Words to know](c-words-to-know.md) · [Contents](../README.md) · [E · For teachers and parents →](e-teachers-and-parents.md)
<!-- /nav -->
