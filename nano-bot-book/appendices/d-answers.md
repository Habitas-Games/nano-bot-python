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
