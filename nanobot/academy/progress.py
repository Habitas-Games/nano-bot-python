"""Academy progress: stars, attempts and hints seen per mission, stored in
the user's prefs file under "academy" (never in the repo)."""

from __future__ import annotations

from nanobot.core import user_prefs


def load() -> dict:
    data = user_prefs.get("academy", {})
    return data if isinstance(data, dict) else {}


def of(mission_id: str) -> dict:
    p = load().get(mission_id, {})
    return {"stars": int(p.get("stars", 0)), "attempts": int(p.get("attempts", 0)),
            "hints": int(p.get("hints", 0)), "best_turn": p.get("best_turn")}


def _save(mission_id: str, entry: dict) -> None:
    data = load()
    data[mission_id] = entry
    user_prefs.update(academy=data)


def record_attempt(mission_id: str, stars: int, turn: int | None = None) -> dict:
    """Count one run; keep the best stars. Returns the updated entry."""
    e = of(mission_id)
    e["attempts"] += 1
    if stars > e["stars"]:
        e["stars"] = stars
    if stars and turn is not None and (e["best_turn"] is None or turn < e["best_turn"]):
        e["best_turn"] = turn
    _save(mission_id, e)
    return e


def reveal_hint(mission_id: str, available: int) -> int:
    e = of(mission_id)
    e["hints"] = min(available, e["hints"] + 1)
    _save(mission_id, e)
    return e["hints"]


def unlocked(missions: list, index: int) -> bool:
    """The first mission is always open; each later one opens when the one
    before it has at least one star."""
    if index == 0:
        return True
    return of(missions[index - 1].id)["stars"] > 0


def totals(missions: list) -> tuple[int, int, int]:
    """(stars earned, stars possible, missions passed)."""
    earned = passed = possible = 0
    for m in missions:
        s = of(m.id)["stars"]
        earned += s
        passed += 1 if s else 0
        possible += 1 + len(m.bonus)
    return earned, possible, passed
