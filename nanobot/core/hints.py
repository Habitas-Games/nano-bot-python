"""Plain-language hints for strategy errors (v0.0.41 Academy).

Python's messages are exact but written for people who already know
Python. friendly_hint() adds one sentence a beginner can act on, using what
it knows about the nano-bot API: a misspelt method gets "did you mean",
a position passed as two numbers gets "use one pair", and so on.
Returns None when it has nothing better to say than Python did."""

from __future__ import annotations

import difflib
import re

BOT_NAMES = ["move_to", "collect_from", "transfer_to", "defend", "build", "open_ip",
             "stop", "self_destruct", "say", "id", "type", "position", "hp", "max_hp",
             "azn", "is_alive", "is_moving", "has_path"]
MAP_NAMES = ["size", "turn", "habitas_points", "azn_nodes", "visible_enemies", "hazards",
             "azn_bank", "bonus_hold_all", "get_cell", "dose_every", "regrow_every"]
POINT_NAMES = ["position", "owner_id", "azn_stored"]
NODE_NAMES = ["position", "quantity"]
STRATEGY_NAMES = ["mark", "line", "choose_injection_point", "what_to_do_next"]
# Names a strategy commonly means when Python says "not defined".
COMMON_NAMES = ["my_bots", "map_info", "self", "nano_ai", "collector", "needle",
                "print", "range", "len", "abs", "min", "max", "sorted", "math"]
POSITION_METHODS = ("move_to", "collect_from", "transfer_to", "defend", "mark")

BOT_SUMMARY = ("Bots can move_to, collect_from, transfer_to, defend, build, stop and say, "
               "and have position, hp, azn and type.")


def _close(word: str, names: list[str]) -> str | None:
    found = difflib.get_close_matches(word, names, n=1, cutoff=0.6)
    if not found:
        found = [n for n in names if word.lower() in n.lower() or n.lower() in word.lower()][:1]
    return found[0] if found else None


def _call(name: str) -> str:
    if name in ("move_to", "collect_from", "transfer_to", "defend"):
        return f"{name}((x, y))"
    if name == "build":
        return 'build("NanoNeedle", (x, y))'
    if name in ("stop", "self_destruct", "open_ip"):
        return f"{name}()"
    if name == "say":
        return 'say("text")'
    if name == "get_cell":
        return "get_cell(x, y)"
    return name


def _attribute_hint(owner: str, attr: str) -> str | None:
    if owner == "BotProxy":
        m = _close(attr, BOT_NAMES)
        if m:
            return f"Bots don't have `{attr}`. Did you mean `bot.{_call(m)}`?"
        return f"Bots don't have `{attr}`. {BOT_SUMMARY}"
    if owner == "MapInfo":
        m = _close(attr, MAP_NAMES)
        if m:
            return f"map_info has no `{attr}`. Did you mean `map_info.{_call(m)}`?"
        return "map_info has: " + ", ".join(MAP_NAMES) + "."
    if owner == "HabitasPointInfo":
        m = _close(attr, POINT_NAMES)
        return (f"A Habitas Point has no `{attr}`." + (f" Did you mean `.{m}`?" if m else "")
                + " It has position, owner_id and azn_stored.")
    if owner == "AZNNodeInfo":
        m = _close(attr, NODE_NAMES)
        return (f"An AZN node has no `{attr}`." + (f" Did you mean `.{m}`?" if m else "")
                + " It has position and quantity.")
    if owner == "NoneType":
        return (f"You asked for `.{attr}` on something that is None — usually a bot or "
                "point that doesn't exist (yet). Check `if thing is not None:` before using it.")
    if owner == "tuple":
        if attr in ("x", "y"):
            return f"Positions are (x, y) pairs: use `pos[{0 if attr == 'x' else 1}]` instead of `pos.{attr}`."
        return f"That's a tuple (like a position), which has no `.{attr}`."
    if owner == "list":
        return (f"That's a list, which has no `.{attr}`. Pick one item first, e.g. "
                f"`my_list[0].{attr}`, or loop over it with `for item in my_list:`.")
    if owner == "dict":
        return (f"That's a dictionary: read it with ['{attr}'] instead of .{attr}. "
                "Enemies in map_info.visible_enemies and hazards in map_info.hazards are "
                "dictionaries — e.g. enemy['position'], hazard['hp'].")
    if owner in ("int", "str", "float"):
        return f"That's a {owner}, which has no `.{attr}`. Check which variable is on this line."
    # Most likely the strategy itself: self.something.
    m = _close(attr, STRATEGY_NAMES)
    if m and m != attr:
        return f"Did you mean `self.{m}`?"
    return (f"`self.{attr}` is used before it was given a value. Give it a starting value in "
            f"__init__, e.g. `self.{attr} = None`.")


def friendly_hint(exc: BaseException, source_line: str = "") -> str | None:
    msg = str(exc)
    name = type(exc).__name__
    src = source_line or ""

    if isinstance(exc, (IndentationError, TabError)):
        return ("The spaces at the start of this line don't line up with the lines around it. "
                "Use 4 spaces for each level, and don't mix tabs and spaces.")
    if isinstance(exc, SyntaxError):
        text = (exc.msg or "").lower()
        line = (exc.text or "").strip()
        if "expected ':'" in text or (re.match(r"(if|elif|else|for|while|def|class|try|except)\b", line)
                                      and not line.rstrip().endswith(":")):
            return "Lines that start with if, elif, else, for, while, def or class end with a colon `:`."
        if "never closed" in text or "unexpected eof" in text:
            return "A bracket ( [ { is opened but never closed — check this line and the one above."
        if "unterminated string" in text:
            return 'A piece of text in quotes isn\'t closed: every " or \' needs a partner.'
        if "maybe you meant '=='" in text or re.match(r"(if|elif|while)\b[^=]*[^=!<>]=[^=]", line):
            return "To compare two things use `==`. A single `=` stores a value."
        if "unmatched" in text:
            return "There's a closing bracket here without an opening one."
        if "invalid character" in text:
            return "There's a character Python doesn't understand — often a curly quote pasted from a web page."
        return "Python couldn't read this line. Look for a missing bracket, quote or colon here or on the line above."

    if name == "AttributeError":
        m = re.match(r"'(\w+)' object has no attribute '(\w+)'", msg)
        if m:
            return _attribute_hint(m.group(1), m.group(2))
        return None

    if name in ("NameError", "UnboundLocalError"):
        m = re.search(r"name '(\w+)' is not defined", msg)
        if name == "UnboundLocalError" or "referenced before assignment" in msg:
            return ("This variable is used before it gets a value in this function. "
                    "Give it a value first, or store it on self to keep it between turns.")
        if m:
            word = m.group(1)
            if word in ("MapInfo", "BotProxy", "NanoStrategy", "HabitasPointInfo", "AZNNodeInfo"):
                return f"`{word}` needs an import at the top of the file — copy the imports from the example strategy."
            if word == "math":
                return "Add `import math` at the top of the file."
            close = _close(word, COMMON_NAMES)
            if close and close != word:
                return f"Python doesn't know `{word}`. Did you mean `{close}`?"
            return (f"Python doesn't know `{word}` here. Check the spelling, and that it was created "
                    "earlier in this same function — to keep something between turns, store it on self.")
        return None

    if name == "TypeError":
        m = re.search(r"(\w+)\(\) takes (\d+) positional arguments? but (\d+) (?:were|was) given", msg)
        if m and m.group(1) in POSITION_METHODS:
            return f"Positions go in as one pair: `{m.group(1)}((x, y))` — note the double brackets."
        if m and m.group(1) == "build":
            return 'build takes a type name and one position: `nano_ai.build("NanoNeedle", (x, y))`.'
        if "unsupported operand" in msg and "tuple" in msg:
            return "You can't do maths on whole positions. Work on each part: `a[0] - b[0]` and `a[1] - b[1]`."
        if "'NoneType' object is not subscriptable" in msg:
            return "You used [ ] on something that is None. Check it exists first with `if thing is not None:`."
        if "not subscriptable" in msg:
            return "You used [ ] on something that isn't a list, tuple or dictionary. Check which variable that is."
        if "not iterable" in msg:
            return "You tried to loop over (or unpack) something that isn't a list — maybe a single bot or a number."
        if "not callable" in msg:
            return ("You put ( ) after something that isn't a function. Properties like bot.position, "
                    "bot.hp and map_info.turn are read without brackets.")
        if "missing" in msg and "required positional argument" in msg:
            return "A function was called with too few values. Compare the call with the function's def line."
        if "'<' not supported" in msg or "'>' not supported" in msg:
            return "You compared two things that can't be ordered — e.g. a number with None. Check both sides."
        return None

    if name == "IndexError":
        if "my_bots" in src:
            return ("my_bots is shorter than you think: you only have the bots you've built so far. "
                    "Check `len(my_bots)` first, or find bots by type.")
        return ("The list is shorter than you think — maybe empty. Check `if my_list:` or "
                "`len(my_list)` before using [i].")
    if name == "KeyError":
        key = msg.strip()
        if re.fullmatch(r"-?\d+", key):
            return (f"That dictionary has nothing stored under {key} yet. The first time, read it "
                    f"with `.get(key, default)`, or store something under that key before you read it.")
        return (f"That dictionary has no key {key}. Enemies in map_info.visible_enemies and hazards "
                "in map_info.hazards have 'position' and 'hp' (enemies also 'id' and 'type').")
    if name == "ZeroDivisionError":
        return "You divided by zero. Check that the number you divide by isn't 0 first."
    if name == "ValueError" and ("min()" in msg or "max()" in msg):
        return ("min() or max() got an empty list. Check there's something in it first, "
                "or pass `default=None`.")
    if name == "ValueError" and "unpack" in msg:
        return "The number of names on the left doesn't match the number of values on the right."
    if name == "RecursionError":
        return "A function keeps calling itself without stopping."
    return None
