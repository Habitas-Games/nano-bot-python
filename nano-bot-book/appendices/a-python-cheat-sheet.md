# Appendix A · Python cheat sheet
<!-- nav -->
[← 19 · Where next?](../chapters/19-where-next.md) · [Contents](../README.md) · [B · nano-bot quick reference →](b-quick-reference.md)
<!-- /nav -->

Every piece of Python this book uses, on a few pages. The number in
brackets is the chapter that explains it.

## Notes and values

```python
# A comment: Python ignores everything after the #             (1)

42          # an int: a whole number                            (2)
3.5         # a float: a number with a point
"hello"     # a str (string): text, in quotes
True, False # a bool: yes or no                                 (4)
None        # "nothing", "not chosen yet"                        (7)
(16, 3)     # a tuple: a few values together, like a position   (1)
```

## Names and maths

```python
steps = 12                  # store a value under a name: a variable   (2)
steps = steps + 1           # change it: the right side is worked out first
total = 3 + 4 * 2           # + - * /   (times before plus, as in maths)
whole = 17 // 5             # 3: divide, and drop what's left over
left_over = 17 % 5          # 2: what's left over                      (2)
far = abs(-7)               # 7: without the minus sign                (6)
x, y = (16, 3)              # unpacking: x is 16, y is 3               (2)
message = f"at {x}, {y}"    # an f-string: {name} is replaced by its value (2)
```

## Questions and decisions

```python
a == b      a != b          # equal? not equal?                        (4)
a < b       a <= b          # less than? less or equal?
a > b       a >= b          # more than? more or equal?
thing is None               # is it nothing?                           (7)
thing is not None
x in a_list                 # is x somewhere in the list?              (11)
x not in a_list

if steps == 1 and bank >= 40:   # both must be True                    (6)
    ...
elif steps > 1 or lost:         # at least one must be True
    ...
else:                           # none of the above
    ...
if not ready:                   # flips True and False
    ...
```

## Lists

```python
stops = [(3, 3), (9, 3), (9, 7)]        # a list, in square brackets   (5)
stops[0]                                # the first item: (3, 3)
stops[-1]                               # the last item
len(stops)                              # how many: 3
stops.append((3, 7))                    # add one to the end           (8)
min(numbers), max(numbers), sum(numbers)  # smallest, biggest, total   (18)

# A list comprehension: a new list from an old one                     (10)
collectors = [bot for bot in my_bots if bot.type == "NanoCollector"]
```

## Dictionaries

```python
jobs = {}                               # empty, in curly brackets     (10)
jobs[7] = "collecting"                  # store a value under a key
jobs[7]                                 # read it (crashes if the key isn't there)
jobs.get(7, "collecting")               # read it, or a default if it isn't
enemy["position"]                       # the game's dictionaries work the same (12)
```

## Loops

```python
for bot in my_bots:                     # once for each item           (7)
    bot.say("hi")

for y in range(3, 22, 9):               # 3, 12, 21: start, stop before, step (13)
    print(y)

for site in sites:
    if site.owner_id != -1:
        continue                        # skip to the next item        (15)
    ...
```

## Functions

```python
def distance(a, b):                     # def, a name, the parameters   (8)
    """Steps between two cells."""      # a docstring: what it does
    return abs(a[0] - b[0]) + abs(a[1] - b[1])   # hand back the answer

steps = distance((1, 2), (4, 6))        # call it: steps is 7
```

`return` ends the function straight away, even inside a loop. A bare
`return` gives back `None`; in `what_to_do_next` it means "that's all
for this turn" (9).

## Classes and objects

```python
class Hauler:                           # a blueprint                  (19)
    def __init__(self, node):           # runs once, when one is made
        self.node = node                # self.: what THIS one remembers
        self.trips = 0

    def act(self, collector):           # a method: self comes first
        collector.move_to(self.node)

brain = Hauler((3, 10))                 # make an object
brain.act(collector)                    # call its method
```

Your strategy is a class too: `class MyStrategy(NanoStrategy):`, with
`__init__` (3) and `what_to_do_next`, and your own methods (15), called
with `self.run_builder(...)`.

## Seeing what your code does

```python
print(f"turn {map_info.turn}: bank {map_info.azn_bank}")   # under print()  (16)
bot.say("collecting")                                       # a bubble       (1)
self.mark((9, 3), "next", "yellow")                         # a ring         (7)
self.line(a, b, "cyan")                                     # a line         (3)
```

## When Python complains

| Error | Usually means | Chapter |
|---|---|---|
| `SyntaxError` | a missing `:`, bracket or quote; `=` where you meant `==` | 1, 4 |
| `IndentationError` | the spaces at the start of the line don't line up | 4 |
| `NameError` | a name that doesn't exist: a typo, or never stored | 2 |
| `UnboundLocalError` | a name used before it gets a value in this method; keep it on `self` | 3 |
| `TypeError` | the wrong kind of value, or a call with the wrong number of values | 1, 8, 15 |
| `AttributeError` | asked for `.something` that thing doesn't have, or a dot on a dictionary | 11, 12 |
| `IndexError` | there's no item at that place in the list | 5 |
| `KeyError` | there's nothing stored under that key in the dictionary | 10, 13 |
| `ZeroDivisionError` | you divided by zero | |

The crash report under your code names the error, shows the line, gives
a hint in plain words, and shows your variables at that moment. Read it
before you change anything.

---

<!-- nav -->
[← 19 · Where next?](../chapters/19-where-next.md) · [Contents](../README.md) · [B · nano-bot quick reference →](b-quick-reference.md)
<!-- /nav -->
