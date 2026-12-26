"""Mission goals and the checker that watches a match for them.

A Goal looks at one frame at a time (plus a little memory in Tracker) and
says whether it is met. Three kinds:

  "event"  met the first turn it becomes true, and stays met
           (reach a cell, store 40 AZN, score 500 points…)
  "keep"   met unless it is ever broken (lose no bots, no failed builds);
           judged when the match ends
  "final"  judged on the last frame only (win the match)

The same Tracker runs inside the simulation (to stop a mission early once
everything is settled) and again over the saved replay (to tick goals off
as you watch), so both always agree.
"""

from __future__ import annotations

ME, THEM = "0", "1"


def _score(frame, player: str) -> int:
    """Scores have int keys while the match runs and str keys in a saved replay."""
    sc = frame["scores"]
    return sc.get(player, sc.get(int(player), 0))


def _mine(frame, kind=None):
    return [b for b in frame["bots"] if b["owner"] == 0 and b["alive"]
            and (kind is None or b["type"] == kind)]


class Goal:
    kind = "event"
    deadline: int | None = None   # an event goal can't be met after this turn

    def __init__(self, text: str):
        self.text = text

    def check(self, frame: dict, t: "Tracker") -> bool:   # event / final
        return False

    def broken(self, frame: dict, t: "Tracker") -> bool:  # keep
        return False


class Reach(Goal):
    def __init__(self, cell, text=None, bot="NanoAI"):
        super().__init__(text or f"Walk to {tuple(cell)}")
        self.cell, self.bot = list(cell), bot

    def check(self, f, t):
        return any(b["pos"] == self.cell for b in _mine(f, self.bot))


class VisitAll(Goal):
    def __init__(self, cells, text, ordered=False, bot="NanoAI"):
        super().__init__(text)
        self.cells, self.ordered, self.bot = [list(c) for c in cells], ordered, bot

    def check(self, f, t):
        seen = t.memo.setdefault(("visit", id(self)), [])
        for b in _mine(f, self.bot):
            if b["pos"] in self.cells and b["pos"] not in seen:
                if not self.ordered or b["pos"] == self.cells[len(seen)]:
                    seen.append(b["pos"])
        return len(seen) == len(self.cells)


class OwnPoint(Goal):
    def __init__(self, cell, text=None):
        super().__init__(text or f"Plant a needle on the point at {tuple(cell)}")
        self.cell = list(cell)

    def check(self, f, t):
        return any(h["pos"] == self.cell and h["owner"] == 0 for h in f["habitas_points"])


class OwnPoints(Goal):
    def __init__(self, n, text=None):
        super().__init__(text or f"Hold {n} Habitas Points at once")
        self.n = n

    def check(self, f, t):
        return sum(1 for h in f["habitas_points"] if h["owner"] == 0) >= self.n


class PointAzn(Goal):
    def __init__(self, amount, text=None):
        super().__init__(text or f"Store {amount} AZN in a needle")
        self.amount = amount

    def check(self, f, t):
        return any(h["owner"] == 0 and h["azn"] >= self.amount for h in f["habitas_points"])


class Delivered(Goal):
    """Total AZN your bots have transferred into needles."""
    def __init__(self, amount, text=None):
        super().__init__(text or f"Deliver {amount} AZN into needles")
        self.amount = amount

    def check(self, f, t):
        return t.delivered >= self.amount


class Score(Goal):
    def __init__(self, points, text=None):
        super().__init__(text or f"Reach {points} points")
        self.points = points

    def check(self, f, t):
        return _score(f, ME) >= self.points


class HaveBots(Goal):
    def __init__(self, bot, n, text=None):
        super().__init__(text or f"Have {n} × {bot} at once")
        self.bot, self.n = bot, n

    def check(self, f, t):
        return len(_mine(f, self.bot)) >= self.n


class Destroy(Goal):
    def __init__(self, n, text=None):
        super().__init__(text or f"Destroy {n} enemy bots")
        self.n = n

    def check(self, f, t):
        return t.kills >= self.n


class Said(Goal):
    def __init__(self, text="Make a bot say something with bot.say()"):
        super().__init__(text)

    def check(self, f, t):
        return bool(f.get("debug", {}).get(ME, {}).get("say"))


class Marked(Goal):
    """A self.mark() on (or right next to) a cell; cell=None means any mark."""
    def __init__(self, cell=None, text=None, near=0):
        super().__init__(text or "Leave a mark with self.mark()")
        self.cell, self.near = (list(cell) if cell else None), near

    def check(self, f, t):
        marks = f.get("debug", {}).get(ME, {}).get("marks", [])
        if self.cell is None:
            return bool(marks)
        return any(abs(m[0] - self.cell[0]) <= self.near and abs(m[1] - self.cell[1]) <= self.near
                   for m in marks)


class Lined(Goal):
    def __init__(self, text="Draw a line with self.line()"):
        super().__init__(text)

    def check(self, f, t):
        return bool(f.get("debug", {}).get(ME, {}).get("lines"))


class Survive(Goal):
    """Still have a bot of this type on a given turn."""
    def __init__(self, bot, turn, text=None):
        super().__init__(text or f"Keep your {bot} alive until turn {turn}")
        self.bot, self.turn = bot, turn

    def check(self, f, t):
        return f["turn"] >= self.turn and bool(_mine(f, self.bot))


class MarkedEnemy(Goal):
    """Mark the enemy NanoAI's cell — proof your code found it."""
    def __init__(self, text="Mark the hidden enemy NanoAI with self.mark()"):
        super().__init__(text)

    def check(self, f, t):
        marks = f.get("debug", {}).get(ME, {}).get("marks", [])
        ai = [b["pos"] for b in f["bots"] if b["owner"] == 1 and b["type"] == "NanoAI" and b["alive"]]
        return any(abs(m[0] - p[0]) <= 1 and abs(m[1] - p[1]) <= 1 for m in marks for p in ai)


class By(Goal):
    """Another event goal, but by a given turn."""
    def __init__(self, goal: Goal, turn: int, text=None):
        super().__init__(text or f"{goal.text} by turn {turn}")
        self.goal, self.deadline = goal, turn

    def check(self, f, t):
        return f["turn"] <= self.deadline and self.goal.check(f, t)


class NoLosses(Goal):
    kind = "keep"

    def __init__(self, text="Lose no bots"):
        super().__init__(text)

    def broken(self, f, t):
        return t.losses > 0


class NoFailedBuilds(Goal):
    kind = "keep"

    def __init__(self, text="No failed builds (check before you build)"):
        super().__init__(text)

    def broken(self, f, t):
        return t.failed_builds > 0


class NoErrors(Goal):
    kind = "keep"

    def __init__(self, text="No errors in your code"):
        super().__init__(text)

    def broken(self, f, t):
        return t.errors > 0


class KeepAlive(Goal):
    kind = "keep"

    def __init__(self, bot, text=None):
        super().__init__(text or f"Keep your {bot} alive")
        self.bot = bot

    def broken(self, f, t):
        return t.seen_types.get(self.bot) and not _mine(f, self.bot)


class Win(Goal):
    kind = "final"

    def __init__(self, text="Win the match"):
        super().__init__(text)

    def check(self, f, t):
        return _score(f, ME) > _score(f, THEM)


class Outscore(Goal):
    kind = "final"

    def __init__(self, factor, text=None):
        super().__init__(text or f"Finish with {factor}× the opponent's score")
        self.factor = factor

    def check(self, f, t):
        return _score(f, ME) >= self.factor * max(1, _score(f, THEM))


class Tracker:
    """Feeds frames through a mission's goals."""

    GRACE = 12  # turns the match keeps going after everything is settled

    def __init__(self, required: list[Goal], bonus: list[Goal], max_turns: int):
        self.required, self.bonus = required, bonus
        self.goals = required + bonus
        self.max_turns = max_turns
        self.met: dict[int, int] = {}          # goal index -> turn it was met
        self.broken: dict[int, int] = {}       # keep goals: turn broken
        self.memo: dict = {}
        self.owner: dict[int, int] = {}
        self.delivered = self.kills = self.losses = self.failed_builds = self.errors = 0
        self.seen_types: dict[str, bool] = {}
        self.last_turn = 0
        self.settled_at: int | None = None
        self.final_frame: dict | None = None

    def feed(self, frame: dict) -> None:
        self.last_turn = frame["turn"]
        for b in frame["bots"]:
            self.owner[b["id"]] = b["owner"]
            if b["owner"] == 0 and b["alive"]:
                self.seen_types[b["type"]] = True
        for e in frame.get("events", []):
            typ = e.get("type")
            if typ == "azn_transferred" and self.owner.get(e.get("from")) == 0 \
                    and self._is_needle(frame, e.get("to")):
                self.delivered += e.get("amount", 0)
            elif typ == "bot_destroyed":
                if e.get("owner") == 0:
                    self.losses += 1
                elif e.get("owner") == 1 and e.get("by") == "attack":
                    self.kills += 1
            elif typ == "build_failed" and self.owner.get(e.get("bot_id")) == 0:
                self.failed_builds += 1
            elif typ in ("strategy_error", "strategy_timeout") and e.get("player") == 0:
                self.errors += 1
        for i, g in enumerate(self.goals):
            if g.kind == "event" and i not in self.met and g.check(frame, self):
                self.met[i] = frame["turn"]
            elif g.kind == "keep" and i not in self.broken and g.broken(frame, self):
                self.broken[i] = frame["turn"]
        if self.settled_at is None and self._settled(frame["turn"]):
            self.settled_at = frame["turn"]
        self.final_frame = frame

    @staticmethod
    def _is_needle(frame, bot_id):
        return any(b["id"] == bot_id and b["type"] == "NanoNeedle" for b in frame["bots"])

    def _settled(self, turn: int) -> bool:
        for i, g in enumerate(self.goals):
            if g.kind == "final":
                return False
            if g.kind == "event" and i not in self.met and not (g.deadline and turn > g.deadline):
                return False
        return True

    def should_stop(self) -> bool:
        return self.settled_at is not None and self.last_turn >= self.settled_at + self.GRACE

    # ---- results (call after the last frame) ----

    def is_met(self, i: int, at_turn: int | None = None, finished: bool = True) -> bool:
        """Whether goal i counts as met — at a given turn while watching
        (keep/final goals only count once the match is over)."""
        g = self.goals[i]
        if g.kind == "event":
            return i in self.met and (at_turn is None or self.met[i] <= at_turn)
        if not finished:
            return False
        if g.kind == "keep":
            return i not in self.broken and self.passed()
        return self.final_frame is not None and g.check(self.final_frame, self)

    def passed(self) -> bool:
        for i, g in enumerate(self.required):
            if g.kind == "event" and i not in self.met:
                return False
            if g.kind == "keep" and i in self.broken:
                return False
            if g.kind == "final" and not (self.final_frame and g.check(self.final_frame, self)):
                return False
        return True

    def stars(self) -> int:
        if not self.passed():
            return 0
        n = len(self.required)
        return 1 + sum(1 for j in range(len(self.bonus)) if self.is_met(n + j))


def track(mission, frames) -> Tracker:
    t = Tracker(mission.required, mission.bonus, mission.max_turns)
    for f in frames:
        t.feed(f)
    return t
