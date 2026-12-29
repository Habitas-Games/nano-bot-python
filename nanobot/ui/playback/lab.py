"""The Lab (v0.0.40): drawing for the match screen's programmer tools.

  notes        a strategy's own marks, lines and bot.say() text, drawn over
               the arena for one side at a time
  crash cards  a strategy that raised: the message, the line in its file,
               and buttons to jump to that turn or read the traceback
  bench        one strategy against the whole field, as a win/loss grid

Only drawing lives here; the PlaybackViewer owns the state and the clicks.
"""

from __future__ import annotations

import os

import pygame

from nanobot.ui import theme as T

NOTE_COLORS = {
    "red": (255, 96, 96), "green": (110, 236, 140), "blue": (112, 160, 255),
    "yellow": (255, 222, 90), "white": (240, 238, 244), "pink": (255, 124, 204),
    "cyan": T.player_color(0), "amber": T.player_color(1),
}
OUTCOME_COLORS = {"win": T.GOOD, "loss": T.DANGER, "draw": T.GOLD}


def open_in_editor(path: str) -> str | None:
    """Open a file in the desktop's default editor. Returns an error message,
    or None. Tests replace OPENER so nothing is launched."""
    try:
        OPENER(path)
        return None
    except OSError as e:
        return f"Couldn't open the file: {e}"


def _system_open(path: str) -> None:
    import subprocess
    import sys
    if sys.platform == "win32":
        os.startfile(path)
        return
    program = "open" if sys.platform == "darwin" else "xdg-open"
    subprocess.Popen([program, path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


OPENER = _system_open


def note_color(name: str, player: int):
    return NOTE_COLORS.get(name) or T.player_color(player)


def stem(path: str | None) -> str:
    return os.path.basename(path).rsplit(".", 1)[0].replace("_", " ") if path else "—"


# ----------------------------------------------------------------- notes

def draw_notes(surface, notes: dict, player: int, origin, cs: float, bot_pos) -> None:
    """notes: one player's {"marks", "lines", "say"} for this frame.
    bot_pos(bot_id) -> (x, y) world position (interpolated) or None."""
    ox, oy = origin

    def centre(x, y):
        return (ox + (x + 0.5) * cs, oy + (y + 0.5) * cs)

    for x1, y1, x2, y2, col in notes.get("lines", []):
        c = note_color(col, player)
        a, b = centre(x1, y1), centre(x2, y2)
        pygame.draw.line(surface, T.mix(T.VOID, c, 0.35), a, b, 4)
        pygame.draw.line(surface, c, a, b, 2)
        pygame.draw.circle(surface, c, (int(b[0]), int(b[1])), max(2, int(cs * 0.18)))

    for x, y, label, col in notes.get("marks", []):
        c = note_color(col, player)
        p = centre(x, y)
        r = max(4, int(cs * 0.62))
        pygame.draw.circle(surface, T.mix(T.VOID, c, 0.35), (int(p[0]), int(p[1])), r + 2, 2)
        pygame.draw.circle(surface, c, (int(p[0]), int(p[1])), r, 2)
        pygame.draw.circle(surface, c, (int(p[0]), int(p[1])), max(1, int(cs * 0.12)))
        if label:
            img = T.font(10, True).render(label, True, c)
            bg = pygame.Rect(0, 0, img.get_width() + 8, img.get_height() + 2)
            bg.midleft = (p[0] + r + 3, p[1])
            pygame.draw.rect(surface, T.mix(T.VOID, c, 0.12), bg, border_radius=4)
            surface.blit(img, (bg.x + 4, bg.y + 1))

    col = T.player_color(player)
    for bid, text in notes.get("say", {}).items():
        wp = bot_pos(int(bid))
        if wp is None or not text:
            continue
        p = centre(*wp)
        img = T.font(11, True).render(T.ellipsize(text, 11, 180, True), True, T.TEXT)
        box = pygame.Rect(0, 0, img.get_width() + 12, img.get_height() + 6)
        box.midbottom = (p[0], p[1] - max(10, cs * 0.9))
        pygame.draw.polygon(surface, T.mix(T.BG, col, 0.55),
                            [(p[0] - 4, box.bottom - 1), (p[0] + 4, box.bottom - 1), (p[0], box.bottom + 5)])
        pygame.draw.rect(surface, T.mix(T.BG, col, 0.22), box, border_radius=7)
        pygame.draw.rect(surface, T.mix(T.BG, col, 0.7), box, 1, border_radius=7)
        surface.blit(img, (box.x + 6, box.y + 3))


# ----------------------------------------------------------- crash cards

def crash_card_lines(err: dict | None, timeouts: int, player: int, name: str) -> tuple[str, str, str, object]:
    """(title, message, detail, color) for one player's card."""
    who = T.PLAYER_NAMES[player]
    if err:
        if err.get("turn", 0) == 0:
            title = f"{who} · {name} could not start"
            detail = "Its bots stay idle for the whole match."
        else:
            n = err.get("count", 1)
            title = f"{who} · {name} crashed"
            detail = f"First on turn {err['turn']}" + (f" · {n} turns lost" if n > 1 else " · 1 turn lost")
        if err.get("line"):
            detail = f"line {err['line']} · " + detail
        if timeouts:
            detail += f" · {timeouts} more over the time limit"
        return title, err.get("message", "?"), detail, T.DANGER
    return (f"{who} · {name} ran out of time",
            f"{timeouts} turn{'s' if timeouts != 1 else ''} took longer than 50 ms and were lost.",
            "Each turn has 50 ms; anything slower forfeits that turn.", T.GOLD)


def wrap(text: str, size: int, max_w: int, bold: bool = False) -> list[str]:
    """Split text into lines that fit max_w pixels."""
    f = T.font(size, bold)
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if f.size(trial)[0] <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_crash_card(surface, rect: pygame.Rect, title: str, message: str, detail: str, color,
                    links: list[tuple[str, pygame.Rect]], mouse, hint: str = "") -> None:
    T.panel(surface, rect, color=T.mix(T.PANEL, color, 0.08), border=T.mix(T.PANEL, color, 0.6), radius=10)
    pygame.draw.circle(surface, color, (rect.x + 16, rect.y + 17), 5)
    T.text(surface, T.ellipsize(title, 13, rect.width - 64, True), (rect.x + 28, rect.y + 9), size=13,
           color=T.TEXT, bold=True)
    T.text(surface, T.ellipsize(message, 12, rect.width - 28), (rect.x + 14, rect.y + 31), size=12,
           color=color, mono=True)
    T.text(surface, T.ellipsize(detail, 11, rect.width - 28), (rect.x + 14, rect.y + 50), size=11,
           color=T.TEXT_DIM)
    if hint:
        hint = hint.replace("`", "")
        T.text(surface, "Hint", (rect.x + 14, rect.y + 70), size=11, color=T.GOLD, bold=True)
        T.text(surface, T.ellipsize(hint, 11, rect.width - 60), (rect.x + 48, rect.y + 70), size=11,
               color=T.TEXT)
    for label, r in links:
        hover = r.collidepoint(mouse)
        if label == "×":
            T.text(surface, "×", r.center, size=16, color=T.TEXT if hover else T.TEXT_DIM, anchor="center")
            continue
        pygame.draw.rect(surface, T.PANEL_HI if hover else T.BG, r, border_radius=6)
        pygame.draw.rect(surface, T.mix(T.PANEL, color, 0.5) if hover else T.LINE, r, 1, border_radius=6)
        T.text(surface, label, r.center, size=11, color=T.TEXT, bold=True, anchor="center")


def draw_error_detail(surface, card: pygame.Rect, player: int, name: str, path: str | None, err: dict) -> None:
    color = T.DANGER
    T.blit_glow(surface, card.center, card.width // 2, (70, 14, 24), 0.5)
    T.panel(surface, card, color=T.PANEL, border=T.mix(T.PANEL, color, 0.6), radius=16)
    T.text(surface, f"{T.PLAYER_NAMES[player]} · {name}", (card.x + 24, card.y + 20), size=12,
           color=T.player_color(player), bold=True)
    when = "while loading" if err.get("turn", 0) == 0 else f"on turn {err['turn']}"
    T.text(surface, f"Your strategy crashed {when}", (card.x + 24, card.y + 40), size=22, color=T.TEXT, bold=True)
    if path:
        T.text(surface, T.ellipsize(path, 11, card.width - 48), (card.x + 24, card.y + 74), size=11,
               color=T.TEXT_FAINT, mono=True)
    hint_lines = wrap(err.get("hint", "").replace("`", ""), 13, card.width - 48 - 70) if err.get("hint") else []
    hint_h = 16 + 20 * len(hint_lines) if hint_lines else 0
    box = pygame.Rect(card.x + 24, card.y + 98, card.width - 48, card.height - 98 - 112 - hint_h)
    if hint_lines:
        hb = pygame.Rect(box.x, box.bottom + 10, box.width, hint_h)
        pygame.draw.rect(surface, T.mix(T.PANEL, T.GOLD, 0.08), hb, border_radius=10)
        pygame.draw.rect(surface, T.mix(T.PANEL, T.GOLD, 0.45), hb, 1, border_radius=10)
        T.text(surface, "Hint", (hb.x + 14, hb.y + 8), size=13, color=T.GOLD, bold=True)
        for i, ln in enumerate(hint_lines):
            T.text(surface, ln, (hb.x + 60, hb.y + 8 + 20 * i), size=13, color=T.TEXT)
    pygame.draw.rect(surface, T.VOID, box, border_radius=10)
    pygame.draw.rect(surface, T.LINE, box, 1, border_radius=10)
    y = box.y + 12
    lines = (err.get("traceback") or err.get("message", "")).splitlines()
    for i, ln in enumerate(lines):
        if y > box.bottom - 18:
            T.text(surface, "…", (box.x + 14, y), size=12, color=T.TEXT_FAINT, mono=True)
            break
        last = i == len(lines) - 1
        code = ln.startswith("    ")
        col = color if last else (T.TEXT if code else T.TEXT_DIM)
        T.text(surface, T.ellipsize(ln, 12, box.width - 28), (box.x + 14, y), size=12, color=col, mono=True)
        y += 20 if not code else 24
    n = err.get("count", 1)
    if err.get("turn", 0) and n > 1:
        T.text(surface, f"It happened on {n} turns in total — each one was lost.",
               (card.x + 24, box.bottom + 8 + (hint_h + 10 if hint_lines else 0)),
               size=11, color=T.TEXT_DIM)


# ------------------------------------------------------------------ bench

def draw_bench(surface, card: pygame.Rect, mine: str, opponents: list[str], maps: list[str],
               results: dict, summary: dict, total: int, running: bool, map_names: dict,
               mouse) -> tuple[list[tuple[pygame.Rect, dict]], dict | None]:
    """Returns the clickable result squares and the hovered result."""
    T.blit_glow(surface, (card.centerx, card.y + 40), card.width // 2, (30, 50, 70), 0.5)
    T.panel(surface, card, color=T.PANEL, border=T.LINE, radius=16)
    T.text(surface, "TEST BENCH", (card.x + 24, card.y + 20), size=11, color=T.ACCENT, bold=True)
    T.text(surface, f"{stem(mine)} vs the field", (card.x + 24, card.y + 38), size=24, color=T.TEXT, bold=True)
    T.text(surface, "Every opponent on every map, once as Cyan and once as Amber, on the same seed.",
           (card.x + 24, card.y + 72), size=12, color=T.TEXT_DIM)

    done = sum(1 for r in results.values() if r is not None)
    rate = summary["win_rate"]
    big = f"{round(100 * rate)}%" if summary["played"] else "—"
    T.text(surface, big, (card.right - 60, card.y + 22), size=40, color=T.GOOD if rate >= 0.5 else T.TEXT,
           bold=True, anchor="topright")
    T.text(surface, f"{summary['wins']} won · {summary['draws']} drawn · {summary['losses']} lost",
           (card.right - 60, card.y + 74), size=12, color=T.TEXT_DIM, anchor="topright")

    bar = pygame.Rect(card.x + 24, card.y + 100, card.width - 48, 6)
    pygame.draw.rect(surface, T.BG, bar, border_radius=3)
    if total:
        pygame.draw.rect(surface, T.ACCENT if running else T.mix(T.PANEL, T.ACCENT, 0.5),
                         (bar.x, bar.y, int(bar.width * done / total), bar.h), border_radius=3)

    grid_top = card.y + 150
    name_w = 170
    pct_w = 64
    cols = max(1, len(maps))
    col_w = max(40, min(110, (card.width - 48 - name_w - pct_w) // cols))
    row_h = max(22, min(34, (card.bottom - 70 - grid_top) // max(1, len(opponents))))
    gx = card.x + 24 + name_w
    for j, m in enumerate(maps):
        T.text(surface, T.ellipsize(map_names.get(m, stem(m)), 10, col_w - 6, True),
               (gx + j * col_w + col_w // 2, grid_top - 18), size=10, color=T.TEXT_DIM, bold=True, anchor="center")
    T.text(surface, "WINS", (gx + cols * col_w + pct_w // 2, grid_top - 18), size=10, color=T.TEXT_DIM,
           bold=True, anchor="center")

    cells: list[tuple[pygame.Rect, dict]] = []
    hovered = None
    for i, opp in enumerate(opponents):
        y = grid_top + i * row_h
        if i % 2 == 0:
            pygame.draw.rect(surface, T.mix(T.PANEL, T.BG, 0.5), (card.x + 16, y, card.width - 32, row_h),
                             border_radius=6)
        T.text(surface, T.ellipsize(stem(opp), 12, name_w - 12), (card.x + 24, y + row_h // 2), size=12,
               color=T.TEXT, anchor="midleft")
        w = played = 0
        for j, m in enumerate(maps):
            for side in (0, 1):
                key = (opp, m, side)
                r = results.get(key)
                sq = pygame.Rect(0, 0, min(18, row_h - 8), min(18, row_h - 8))
                sq.center = (gx + j * col_w + col_w // 2 + (-11 if side == 0 else 11), y + row_h // 2)
                if r is None:
                    pygame.draw.rect(surface, T.BG, sq, border_radius=4)
                    pygame.draw.rect(surface, T.LINE, sq, 1, border_radius=4)
                    continue
                outcome = r.get("outcome")
                c = OUTCOME_COLORS.get(outcome, T.TEXT_FAINT)
                hot = sq.inflate(4, 4).collidepoint(mouse)
                pygame.draw.rect(surface, c if hot else T.mix(T.PANEL, c, 0.75), sq, border_radius=4)
                ring = T.player_color(side)
                pygame.draw.rect(surface, ring if hot else T.mix(T.PANEL, ring, 0.35), sq.inflate(4, 4), 1,
                                 border_radius=5)
                if r.get("my_error"):
                    pygame.draw.circle(surface, T.TEXT, sq.center, 2)
                if outcome in OUTCOME_COLORS:
                    played += 1
                    w += outcome == "win"
                cells.append((sq.inflate(4, 4), r))
                if hot:
                    hovered = r
        if played:
            T.text(surface, f"{round(100 * w / played)}%", (gx + cols * col_w + pct_w // 2, y + row_h // 2),
                   size=12, color=T.GOOD if w * 2 >= played else T.TEXT_DIM, bold=True, anchor="center")

    legend_y = card.bottom - 40
    x = card.x + 24
    for label, c in (("won", T.GOOD), ("drew", T.GOLD), ("lost", T.DANGER)):
        pygame.draw.rect(surface, T.mix(T.PANEL, c, 0.75), (x, legend_y + 3, 12, 12), border_radius=3)
        T.text(surface, label, (x + 18, legend_y + 1), size=11, color=T.TEXT_DIM)
        x += 66
    T.text(surface, "left square = you as Cyan, right = as Amber · • = your strategy crashed · click to watch",
           (x + 6, legend_y + 1), size=11, color=T.TEXT_FAINT)
    if summary.get("crashed_in"):
        T.text(surface, f"Your strategy crashed in {summary['crashed_in']} games.", (card.x + 24, card.y + 118),
               size=11, color=T.DANGER)
    return cells, hovered


def bench_tooltip(r: dict, map_names: dict) -> str:
    side = T.PLAYER_NAMES[r["side"]]
    where = map_names.get(r["map"], stem(r["map"]))
    if r.get("outcome") == "error":
        return f"as {side} on {where}: could not be played — {r.get('error', '?')}"
    verb = {"win": "won", "loss": "lost", "draw": "drew"}[r["outcome"]]
    s = f"as {side} vs {stem(r['opponent'])} on {where}: {verb} {r['my_score']:,}–{r['their_score']:,} in {r['turns']} turns"
    if r.get("my_error"):
        s += f" · crashed: {r['my_error']}"
    return s + " · click to watch"
