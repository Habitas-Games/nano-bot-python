"""The Academy's coding side panels (v0.0.44).

* The Toolbox: everything a mission's code can use, in plain words, with
  the live value for the bot you selected. Click an entry to type it into
  the editor, so nobody has to know the library by heart.
* "What your code did": for the turn on screen, each of your bots and the
  order your code gave it, why an order didn't work, what you print()ed,
  and when the code crashed, the line, a hint and the values of your
  variables at that moment.
"""

from __future__ import annotations

import re

import pygame

from nanobot.ui import theme as T

BUILD_REASONS = {
    "only_nano_ai_can_build": "only the NanoAI can build",
    "unknown_type": "there is no bot type with that name (check the spelling, e.g. \"NanoNeedle\")",
    "invalid_position": "the cell must be next to the NanoAI (1 step, no diagonals) and not bone",
    "habitas_occupied": "that Habitas Point already has a needle",
    "insufficient_azn": "not enough AZN in map_info.azn_bank",
}


# ------------------------------------------------------------------ toolbox

def toolbox_groups(starter_source: str) -> list[tuple[str, list[tuple[str, str, str | None]]]]:
    """[(group title, [(code to insert, what it is, value key or None)])].
    Helpers defined in the mission's starter (find, distance…) get their
    own group, described by their docstring."""
    groups = [
        ("Your bots", [
            ("my_bots", "a list of your living bots", "n_bots"),
            ("for bot in my_bots:\n    ", "do something with every bot", None),
            ("my_bots[0]", "the first bot in the list (your NanoAI at the start)", None),
        ]),
        ("A bot (click one in the arena)", [
            ("bot.type", "what it is, e.g. \"NanoAI\" — compare with ==", "type"),
            ("bot.position", "where it stands, an (x, y) tuple", "position"),
            ("bot.azn", "AZN it carries (collector up to 20, needle 100)", "azn"),
            ("bot.hp", "health left", "hp"),
            ("bot.is_alive", "False once destroyed", "alive"),
        ]),
        ("Orders — one per bot per turn", [
            ("bot.move_to((x, y))", "walk towards a cell; call it every turn until there", None),
            ("bot.build(\"NanoNeedle\", cell)", "NanoAI only, on a cell next to it; costs AZN", None),
            ("bot.collect_from(node.position)", "collector, standing ON the node: take 5 AZN", None),
            ("bot.transfer_to(needle.position)", "standing ON the needle: hand it 5 AZN", None),
            ("bot.defend(enemy[\"position\"])", "collector: shoot an enemy in range", None),
            ("bot.stop()", "stand still this turn", None),
        ]),
        ("The world — map_info", [
            ("map_info.turn", "the turn number", "turn"),
            ("map_info.azn_bank", "AZN you can spend on building", None),
            ("map_info.habitas_points", "list of points; .position, .owner_id (-1 = free)", "n_points"),
            ("map_info.azn_nodes", "list of AZN nodes; .position, .quantity", "n_nodes"),
            ("map_info.visible_enemies", "enemies you can see; e[\"type\"], e[\"position\"]", None),
            ("map_info.get_cell(x, y)", "a cell (two numbers); .is_bone", None),
        ]),
        ("Remember and look", [
            ("self.counter = 0", "in __init__: a value kept between turns", None),
            ("print(bot.position)", "shows up under your code, on its turn", None),
            ("bot.say(\"hello\")", "a speech bubble over the bot", None),
            ("self.mark(cell, \"label\")", "ring a cell on the arena", None),
            ("self.line(bot.position, target)", "draw a line between two cells", None),
        ]),
    ]
    helpers = []
    for m in re.finditer(r'^def (\w+)\(([^)]*)\):\n\s+"""([^"\n]+)', starter_source or "", re.M):
        name, args, doc = m.groups()
        helpers.append((f"{name}({args})", doc.strip(), None))
    if helpers:
        groups.insert(1, ("Helpers in your file", helpers))
    return groups


def toolbox_values(frame: dict | None, bot_id) -> dict:
    """Live values for the toolbox from the replay frame on screen."""
    out = {}
    if frame is None:
        return out
    out["turn"] = str(frame["turn"])
    mine = [b for b in frame["bots"] if b["owner"] == 0 and b["alive"]]
    out["n_bots"] = f"{len(mine)} bot" + ("" if len(mine) == 1 else "s")
    out["n_points"] = f"{len(frame['habitas_points'])} items"
    out["n_nodes"] = f"{len(frame['azn_nodes'])} items"
    bot = next((b for b in frame["bots"] if b["id"] == bot_id), None)
    if bot is None and mine:
        bot = mine[0]
    if bot is not None:
        out["type"] = f'"{bot["type"]}"'
        out["position"] = str(tuple(bot["pos"]))
        out["azn"] = str(bot.get("azn", 0))
        out["hp"] = str(bot.get("hp", ""))
        out["alive"] = str(bool(bot["alive"]))
    return out


def toolbox_height(groups) -> int:
    return sum(26 + 40 * len(entries) for _, entries in groups) + 8


def draw_toolbox(surface, rect, groups, values: dict, scroll: int, mouse) -> list:
    """Returns [(rect, code)] for clicks."""
    pygame.draw.rect(surface, T.PANEL, rect)
    pygame.draw.line(surface, T.LINE, rect.topleft, rect.bottomleft)
    hits = []
    clip = surface.get_clip()
    surface.set_clip(rect)
    x = rect.x + 14
    w = rect.width - 28
    y = rect.y + 12 - scroll
    T.text(surface, "TOOLBOX", (x, y), size=11, color=T.TEXT_DIM, bold=True)
    T.text(surface, "click to type it", (x + w, y), size=10, color=T.TEXT_FAINT, anchor="topright")
    y += 24
    for title, entries in groups:
        T.text(surface, title, (x, y + 4), size=11, color=T.ACCENT, bold=True)
        y += 26
        for code, desc, key in entries:
            r = pygame.Rect(x - 6, y - 2, w + 12, 38)
            if r.collidepoint(mouse) and rect.collidepoint(mouse):
                pygame.draw.rect(surface, T.PANEL_HI, r, border_radius=6)
            first = code.split("\n")[0]
            T.text(surface, first, (x, y + 1), size=12, color=(110, 230, 210), mono=True)
            if key and key in values:
                T.text(surface, values[key], (x + w, y + 1), size=11, color=T.GOLD, anchor="topright", mono=True)
            T.text(surface, T.ellipsize(desc, 10, w), (x, y + 19), size=10, color=T.TEXT_DIM)
            hits.append((r, code))
            y += 40
    surface.set_clip(clip)
    return hits


# ------------------------------------------------------------------ trace

def explain_turn(frame: dict, prev: dict | None, player: int, error: dict | None, crashed: bool) -> list:
    """Rows of (kind, text) for the turn on screen. kind: head, bot, order,
    why, good, print, crash, hint, var, dim."""
    rows: list[tuple[str, str]] = []
    trace = (frame.get("trace") or {}).get(str(player))
    if crashed:
        line = error.get("line") if error else None
        msg = (error or {}).get("message", "your code raised an error")
        rows.append(("crash", f"Crashed{' on line ' + str(line) if line else ''}: {msg}"))
        if error and error.get("hint"):
            rows.append(("hint", error["hint"]))
        if error and error.get("vars"):
            when = error.get("turn")
            rows.append(("dim", f"Your variables at that moment (turn {when}):" if when != frame["turn"]
                         else "Your variables at that moment:"))
            for name, val in error["vars"]:
                rows.append(("var", f"{name} = {val}"))
        rows.append(("dim", "Bots keep doing what they did before when a turn is lost."))
    if trace is None:
        if not crashed:
            rows.append(("dim", "No record of this turn (an older replay)."))
        return rows

    out = trace.get("out", [])
    if out:
        rows.append(("head", "print()"))
        rows.extend(("print", ln) for ln in out)

    prev_pos = {}
    if prev is not None:
        prev_pos = {b["id"]: tuple(b["pos"]) for b in prev["bots"]}
    events = frame.get("events", [])
    orders = trace.get("orders", {})
    for b in frame["bots"]:
        if b["owner"] != player:
            continue
        was_alive = prev is None or any(pb["id"] == b["id"] and pb["alive"] for pb in prev["bots"])
        if not b["alive"] and not was_alive:
            continue
        order = orders.get(str(b["id"]), None)
        pos = prev_pos.get(b["id"], tuple(b["pos"]))
        rows.append(("bot", f"{b['type']} #{b['id']} at {pos}"))
        if order is None and trace.get("lost"):
            rows.append(("why", "no new order — the turn was lost"))
        elif not order:
            rows.append(("dim", "no order this turn"))
        else:
            rows.append(("order", f"→ {order}"))
            m = re.match(r"(collect_from|transfer_to)\(\((\d+), (\d+)\)\)", order)
            if m and (int(m.group(2)), int(m.group(3))) != pos:
                verb = "collect" if m.group(1) == "collect_from" else "hand over AZN"
                rows.append(("why", f"didn't work: it must stand ON ({m.group(2)}, {m.group(3)}) to {verb}. "
                                    f"move_to there first."))
        for e in events:
            if e.get("bot_id", e.get("from")) != b["id"]:
                continue
            t = e.get("type")
            if t == "build_failed":
                rows.append(("why", "build failed: " + BUILD_REASONS.get(e.get("reason"), str(e.get("reason")))))
            elif t == "path_blocked":
                rows.append(("why", "its path is blocked; it stopped"))
            elif t == "azn_collected":
                rows.append(("good", f"collected {e.get('amount', '')} AZN"))
            elif t == "azn_transferred":
                rows.append(("good", f"handed over {e.get('amount', '')} AZN"))
            elif t == "bot_destroyed":
                rows.append(("why", "was destroyed this turn"))
        for e in events:
            if e.get("type") == "bot_built" and e.get("builder") == b["id"]:
                rows.append(("good", f"built a new bot (#{e.get('new_bot')})"))
    return rows


ROW_STYLE = {
    "head": (11, T.TEXT_DIM, True, False), "bot": (12, T.TEXT, True, False),
    "order": (12, (110, 230, 210), False, True), "why": (11, (255, 150, 120), False, False),
    "good": (11, (130, 220, 150), False, False), "print": (12, (235, 230, 200), False, True),
    "crash": (12, (255, 110, 120), True, False), "hint": (12, T.TEXT, False, False),
    "var": (12, T.GOLD, False, True), "dim": (11, T.TEXT_FAINT, False, False),
}


def _wrap(text: str, size: int, bold: bool, mono: bool, width: int) -> list[str]:
    f = T.font(size, bold, mono)
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        trial = (cur + " " + w) if cur else w
        if f.size(trial)[0] <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = "  " + w if mono else w
    if cur:
        lines.append(cur)
    return lines


def draw_trace(surface, rect, turn: int, rows, scroll: int) -> int:
    """Draws the panel; returns the content height (for scrolling)."""
    pygame.draw.rect(surface, (19, 18, 28), rect)
    pygame.draw.line(surface, T.LINE, rect.topleft, rect.topright)
    clip = surface.get_clip()
    surface.set_clip(rect)
    x = rect.x + 14
    w = rect.width - 28
    y = rect.y + 10 - scroll
    T.text(surface, f"TURN {turn} · WHAT YOUR CODE DID", (x, y), size=11, color=T.TEXT_DIM, bold=True)
    y += 22
    start = y
    for kind, text in rows:
        size, col, bold, mono = ROW_STYLE.get(kind, ROW_STYLE["dim"])
        indent = 0 if kind in ("bot", "head", "crash", "hint", "dim") else 14
        if kind == "bot" and y > start:
            y += 4
        for ln in _wrap(text, size, bold, mono, w - indent):
            T.text(surface, ln, (x + indent, y), size=size, color=col, bold=bold, mono=mono)
            y += size + 6
    surface.set_clip(clip)
    total = y + scroll - rect.y + 8
    if total - scroll > rect.height:
        fade = pygame.Surface((rect.width, 26), pygame.SRCALPHA)
        fade.fill((19, 18, 28, 230))
        surface.blit(fade, (rect.x, rect.bottom - 26))
        T.text(surface, "▼ scroll for more", (rect.right - 14, rect.bottom - 8), size=10, color=T.TEXT_DIM,
               anchor="bottomright")
    return total
