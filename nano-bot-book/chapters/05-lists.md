# Chapter 5 · Lists
<!-- nav -->
[← 4 · Making decisions](04-making-decisions.md) · [Contents](../README.md) · [6 · Building things →](06-building-things.md)
<!-- /nav -->

*In this chapter you'll keep many values in one place, walk a route of any
length, and meet the most famous bug in programming: going one past the
end.*

**Playground:** Academy map 2, *Waypoints*.

---

## Too many names

In Chapter 4 the bot visited three stops, called `FIRST`, `SECOND` and
`THIRD`, with an `if` or `elif` for each one. Now imagine a route with
twenty stops: twenty names, twenty `elif`s. There has to be a better way.

There is. Instead of a name for every stop, you keep **all** the stops in
one value, in order. That value is called a *list*.

```python
ROUTE = [(4, 2), (17, 2), (10, 8)]
```

A list is written with **square brackets** `[ ]`, with commas between the
items. This one holds three positions. A list can hold anything: numbers,
strings, positions, even bots. You've been using one since Chapter 1:
`my_bots` is a list of your bots.

```
            index:     0          1          2
                  ┌──────────┬──────────┬──────────┐
   ROUTE  ──►     │  (4, 2)  │ (17, 2)  │ (10, 8)  │
                  └──────────┴──────────┴──────────┘
```

---

## Getting things out of a list

Each item has an **index**, its place in the line, counting from 0. You
already did this with tuples in Chapter 2:

| You write | You get |
|---|---|
| `ROUTE[0]` | `(4, 2)`, the first item |
| `ROUTE[1]` | `(17, 2)`, the second |
| `ROUTE[2]` | `(10, 8)`, the third |
| `ROUTE[-1]` | `(10, 8)`, the **last** one (negative counts from the end) |
| `len(ROUTE)` | `3`, how many items there are |

`len` is short for *length*. Notice the pattern: the list has `3` items,
and the last index is `2`. **The last index is always one less than the
length.** Keep that in mind. It's coming back in the bug hunt.

So `my_bots[0]`, which you've been writing since Chapter 1, means "the
first item in the list of my bots".

> **Heads up.** Lists use square brackets `[1, 2, 3]`; tuples use round
> ones `(1, 2)`. The big difference: you can change a list after you make
> it (add things, remove things); a tuple stays as it is. Positions are
> tuples because a cell's address never changes.

---

## A route of any length

```bash
./run.sh --book nano-bot-book/code/ch05/route.py   # Linux, macOS
run --book nano-bot-book/code/ch05/route.py        # Windows
```

```python
ROUTE = [(4, 2), (17, 2), (10, 8)]      # a list: three positions, in order


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        self.stop = 0                    # an index: 0 is the first stop

    def what_to_do_next(self, map_info, my_bots):
        nano_ai = my_bots[0]
        target = ROUTE[self.stop]

        last_stop = len(ROUTE) - 1      # len() counts the items: 3, so the last index is 2
        if nano_ai.position == target and self.stop < last_stop:
            self.stop += 1
            target = ROUTE[self.stop]   # pick the new target straight away

        nano_ai.say(f"stop {self.stop + 1} of {len(ROUTE)}")
        self.line(nano_ai.position, target)
        nano_ai.move_to(target)
```

Run it. ⭐⭐⭐

The trick is what the bot remembers. In Chapter 4, `self.target` held a
**position**. Here, `self.stop` holds a **number**: which stop we're on.
`ROUTE[self.stop]` turns that number into a position. Moving on to the
next stop is now always the same line, `self.stop += 1`, however many
stops there are.

Two more things to notice:

- **`and`** joins two questions: the bot moves on only if it's on the
  target **and** it isn't on the last stop yet. Both must be `True`.
  You'll meet `and` properly in the next chapter.
- The bot says `stop 1 of 3`, not `stop 0 of 3`. Computers count from 0,
  people count from 1, so we add 1 when we show the number to a person.

> **Try it.** Add a fourth stop to the end of `ROUTE`, like `(2, 8)`. Run
> it. You didn't change any other line, and it still works. That's the
> power of a list.
>
> **Try it.** Make the route visit the stops backwards. You only need to
> change the list. (Do you still get the "by turn 65" star?)
>
> **Try it.** Change `ROUTE[self.stop]` to `ROUTE[-1]`. What does the
> bot do now?

---

## Round and round: patrolling

What if the bot shouldn't stop at the end, but go back to the start and
do it all again, like a guard on patrol?

```bash
./run.sh --book nano-bot-book/code/ch05/patrol.py   # Linux, macOS
run --book nano-bot-book/code/ch05/patrol.py        # Windows
```

```python
        if nano_ai.position == target:
            self.stop = (self.stop + 1) % len(ROUTE)    # 0, 1, 2, 0, 1, 2, ...
            if self.stop == 0:
                self.laps += 1
            target = ROUTE[self.stop]
```

Remember `%` from Chapter 2? It gives the **remainder** after dividing.
With 3 stops:

| `self.stop + 1` | `% 3` gives | because |
|---|---|---|
| 1 | 1 | 1 ÷ 3 is 0, remainder 1 |
| 2 | 2 | 2 ÷ 3 is 0, remainder 2 |
| 3 | **0** | 3 ÷ 3 is 1, remainder **0** |

So the index goes 0, 1, 2, then wraps back to 0, forever. It can never
reach 3. Programmers use `% len(something)` all the time to go round in
circles.

Each time the index wraps back to 0, the bot has finished a lap, and it
counts them in `self.laps`. Watch the bubble.

> **Try it.** Put a second `if` in so the bot stops patrolling after 2 laps.

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch05/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch05/bug_hunt.py        # Windows
```

```python
        if nano_ai.position == target:
            self.stop += 1
            target = ROUTE[self.stop]
```

This one is sneaky. Run it: the bot visits every stop and you get all
three stars! But keep watching. A few turns later, the line
`target = ROUTE[self.stop]` turns red:

`IndexError: list index out of range`

And the hint: *"The list is shorter than you think… Check `len(my_list)`
before using [i]."*

What happened? When the bot reached the last stop, `self.stop` was `2`,
the last index. The code added one anyway, making it `3`, and asked for
`ROUTE[3]`, an item that doesn't exist. A three-item list has indexes 0,
1 and 2. There is no fourth seat in the row.

This is called an *off-by-one error*, going one past the end. It's
probably the most famous bug in all of programming. Every programmer has
written it, many times. Now you'll recognise it the moment you see
`index out of range`.

Can you fix it? (`route.py` shows one way, and `patrol.py` another.)

---

## Challenge ⭐

Write a route that visits all three numbered stops, then goes back to
where the bot started, `(2, 5)`, and stays there. Make the bot say
`"home!"` when it gets back.

Use a list for the route, a number in `self` to remember the stop, and
`len()` so it never goes past the end. Get all three stars.

(Answer in Appendix D.)

---

## What you learned

- A **list** keeps many values in order: `[a, b, c]`.
- `my_list[0]` is the first item; `my_list[-1]` is the last.
- `len(my_list)` counts the items. The last index is `len(my_list) - 1`.
- Remember **which item you're on** (a number) and the list does the rest.
- `% len(my_list)` makes an index go round in a circle.
- An **IndexError** means you asked for an item past the end: an
  **off-by-one** error.

## Words to know

- **list**: many values in order, in square brackets.
- **item**: one value inside a list.
- **index**: an item's place in a list, counting from 0.
- **len**: how many items a list has.
- **off-by-one error**: a bug where a count is one too many or one too few.
- **IndexError**: Python's error for "there's no item at that index".

---

**Bug hunt answer:** only move on while there's a next stop:
`if nano_ai.position == target and self.stop < len(ROUTE) - 1:`.
Or wrap around with `self.stop = (self.stop + 1) % len(ROUTE)`.

**Next:** [building things, and spending wisely. →](06-building-things.md)

---

<!-- nav -->
[← 4 · Making decisions](04-making-decisions.md) · [Contents](../README.md) · [6 · Building things →](06-building-things.md)
<!-- /nav -->
