# v0.0.47: The examples explain themselves

The eight example strategies were written for people who already knew
the game and Python. Their comments read like engineering notes ("confirmed
via execution on vascular_network.json…"). Now they're written for
someone learning to program.

- Each file opens with what it does, step by step, what you'll learn from
  it, and which example to read before it. Together they're a course in
  eight steps: starter, defense, explorer, container, second base,
  fighting, fortress, two-needle economy.
- `example_strategy.py`, the one everyone copies, explains the Python as
  it goes: classes, `self`, `None`, list comprehensions, `any()`,
  f-strings, `@staticmethod`, and the "find the smallest" loop.
- Later files explain only what's new to them, such as `enumerate()`,
  `sorted(key=...)`, `min(key=...)`, `%`, dictionaries for enemies,
  `math.hypot` and `all()`, and point back to the starter for the rest.
- Every helper function has a one-line docstring, so hovering it in
  VS Code says what it does.
- Comments only: the strategies play exactly as before (checked: each
  file's code is identical to v0.0.46 once comments are removed).
- README lists the examples in reading order. 484 tests.

- Removed two unused leftover constants (`NEEDLE_SCORE_FLOOR`, `WAR_CHEST`) from `example_defense.py`, so learners don't wonder what they do.
