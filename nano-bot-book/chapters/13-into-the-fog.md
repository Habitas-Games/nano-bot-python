# Chapter 13 · Into the fog
<!-- nav -->
[← 12 · Watch out!](12-watch-out.md) · [Contents](../README.md) · [14 · The other team →](14-the-other-team.md)
<!-- /nav -->

*In this chapter you search for something you can't see. You'll build a
route with a loop instead of typing it, sweep a big map like mowing a
lawn, and remember what you found.*

**Playground:** Academy map 9, *Fog of war*.

---

## Somewhere out there

A rival protocol is hiding in this tissue. Its NanoAI is asleep somewhere
on a big map: 60 cells wide, 25 tall. Yours starts in the top left
corner, and it can only see **5 cells** around itself. Everything else is
*fog*.

The mission: find the rival's NanoAI and mark it with `self.mark`. The
bonus stars: find it by turn 450, and no errors.

---

## How far can you see?

```bash
./run.sh --book nano-bot-book/code/ch13/one_row.py   # Linux, macOS
run --book nano-bot-book/code/ch13/one_row.py        # Windows
```

The NanoAI walks straight across the top of the map and says how many
enemies it can see. All the way across: `I can see 0 enemies`. No stars.
This one is for looking.

`map_info.visible_enemies` is like `map_info.hazards` from Chapter 12: a
list of dictionaries, one for each enemy bot that one of **your** bots
can see right now. Not every enemy: only the ones in view.

```python
        for enemy in map_info.visible_enemies:
            self.mark(enemy["position"], enemy["type"])
```

So to find something, you have to **go and look**: walk a route that
passes near every part of the map.

---

## Mowing the lawn

How do you cover a whole lawn with a mower? Across, step down, back,
step down, across… Searching a map works the same way. It's called a
*zig-zag* (or a *lawnmower*) search.

![The zig-zag search](../images/ch13-zig-zag.png)

How far apart can the rows be? The NanoAI sees 5 cells up and 5 cells
down, so it sees a band about 10 cells tall. Rows 9 apart leave a little
overlap, so nothing slips through the gaps. On a map 25 tall, that's
rows 3, 12 and 21.

You could type the route by hand:

```python
ROUTE = [(3, 3), (56, 3), (56, 12), (3, 12), (3, 21), (56, 21)]
```

But what if the map were 100 tall? Better to make the computer build it.

---

## Counting in steps: `range`

`range` makes a run of numbers for a `for` loop:

```python
for y in range(3, 22, 9):     # start at 3, stop before 22, go up by 9
    print(y)                  # 3, then 12, then 21
```

The three numbers are **start**, **stop** and **step**. The stop number
itself is never included, which is why it says 22 to get 21. (Everyone
trips over this. That's why the function below uses `bottom + 1`.)

Now the function that builds a zig-zag:

```python
def zig_zag(left, right, top, bottom, gap):
    """A mowing route: across, down, back, down, across...
    Rows are `gap` cells apart."""
    route = []
    going_right = True
    for y in range(top, bottom + 1, gap):
        if going_right:
            route.append((left, y))
            route.append((right, y))
        else:
            route.append((right, y))
            route.append((left, y))
        going_right = not going_right            # turn around for the next row
    return route
```

It starts with an empty list and `append`s two stops for each row: left
then right, or right then left. `going_right = not going_right` flips
`True` to `False` and back, so every other row goes the other way.

`zig_zag(3, 56, 3, 21, 9)` builds exactly the route you'd have typed.
`zig_zag(3, 96, 3, 99, 9)` would build one for a much bigger map, and
you wouldn't change a single line.

> **Big idea.** When a list follows a pattern, don't type it: write a
> loop that builds it. Then a bigger map is a different number, not more
> typing.

---

## Search, and remember

```bash
./run.sh --book nano-bot-book/code/ch13/search.py   # Linux, macOS
run --book nano-bot-book/code/ch13/search.py        # Windows
```

The route is built once, in `__init__`, and walked like the waypoints
in Chapter 5. The new part is what happens when the rival comes into
view:

```python
        # Look: is the rival NanoAI in view right now?
        for enemy in map_info.visible_enemies:
            if enemy["type"] == "NanoAI":
                self.found = enemy["position"]   # remember it

        # Remembered, so this works even when it's out of sight again.
        if self.found is not None:
            self.mark(self.found, "found")
            nano_ai.stop()
            nano_ai.say(f"found it at {self.found}!")
            return
```

`self.found` starts as `None`, "not found yet". The moment the rival is
seen, its position goes into `self.found`, and from then on the mark is
drawn **every turn**, whether the rival is in view or not. (Marks only
last one turn, so you have to draw them again each turn.)

Watch the NanoAI mow: right along row 3, down, left along row 12, down,
right along row 21… and there it is. Found on turn 354. ⭐⭐⭐

> **Try it.** Build the route with rows 6 apart:
> `zig_zag(3, 56, 3, 21, 6)`. Predict: sooner or later?

---

## Too far apart

Fewer rows means less walking. So why not rows 12 apart?

```bash
./run.sh --book nano-bot-book/code/ch13/wide_rows.py   # Linux, macOS
run --book nano-bot-book/code/ch13/wide_rows.py        # Windows
```

`range(3, 22, 12)` gives just 3 and 15. The NanoAI sweeps both rows,
finishes the route… and never sees the rival, who is asleep on row 21,
6 cells below the last row. One cell too far. No stars.

> **Try it.** Try a gap of 10. Write down the rows first (start at 3,
> add 10, stop before 22). Will it find the rival?

---

## Bug hunt 🐞

```bash
./run.sh --book nano-bot-book/code/ch13/bug_hunt.py   # Linux, macOS
run --book nano-bot-book/code/ch13/bug_hunt.py        # Windows
```

The NanoAI mows the map perfectly… and crashes on turn 354, the moment
it sees the rival. `KeyError`. The crash report says which key wasn't
there. Compare it, letter by letter, with the keys an enemy has.

---

## Challenge ⭐

Draw the plan. Starting from `search.py`, mark **every** stop on the
route with its number (`stop 1`, `stop 2`…), every turn, so you can see
the whole zig-zag before the NanoAI walks it. You'll need a counter and a
`for` loop over `self.route`. Keep the three stars.

(Answer in Appendix D.)

---

## What you learned

- **Fog of war**: you only know about enemies your bots can see now.
- `map_info.visible_enemies` lists them; each is a dictionary with
  `"id"`, `"type"`, `"position"` and `"hp"`.
- To find something, **search**: a zig-zag covers a map row by row.
- `range(start, stop, step)` counts in steps, and stops **before** `stop`.
- Build lists that follow a pattern with a loop and `append`.
- `x = not x` flips `True` and `False`.
- Remember what you saw in `self`, so you still know after it's gone
  out of sight.

## Words to know

- **fog of war**: the parts of the map you can't see right now.
- **zig-zag search**: sweeping a map in rows, turning at each end.
- **range**: a run of numbers from start, by steps, to just before stop.

---

**Bug hunt answer:** `enemy["Type"]` should be `enemy["type"]`. Keys are
exact, capital letters too, so `"Type"` and `"type"` are different keys.
The crash waits until turn 354 because, before then, `visible_enemies`
is empty and the loop never runs.

**That's Part 3!** Your swarm has a team, divides the work, defends
itself and explores. In Part 4 you meet the real opponent. →

---

<!-- nav -->
[← 12 · Watch out!](12-watch-out.md) · [Contents](../README.md) · [14 · The other team →](14-the-other-team.md)
<!-- /nav -->
