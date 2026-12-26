"""Drawing for missions on the match screen: target beacons, the goals card
and the mission result card. Kept apart from playback_viewer.py, which only
decides when to call these."""

from __future__ import annotations

import math

import pygame

from nanobot.ui import theme as T
from nanobot.ui.playback.lab import wrap


def star(surface, center, r: float, filled: bool, color=T.GOLD) -> None:
    cx, cy = center
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    if filled:
        T.blit_glow(surface, center, int(r * 2.2), color, 0.5)
        pygame.draw.polygon(surface, color, pts)
    else:
        pygame.draw.polygon(surface, T.mix(T.PANEL, color, 0.12), pts)
        pygame.draw.polygon(surface, T.mix(T.PANEL, color, 0.5), pts, 2)


def stars(surface, left_center, n: int, total: int, r: float = 8, gap: float = 4) -> pygame.Rect:
    x, y = left_center
    for i in range(total):
        star(surface, (x + r + i * (2 * r + gap), y), r, i < n)
    return pygame.Rect(x, y - r, total * (2 * r + gap) - gap, 2 * r)


def check(surface, pos, done: bool, bonus: bool, color=T.GOOD) -> None:
    """A goal marker: a box for required goals, a star for bonus ones."""
    x, y = pos
    if bonus:
        star(surface, (x + 7, y + 7), 7, done)
        return
    r = pygame.Rect(x, y, 14, 14)
    if done:
        pygame.draw.rect(surface, color, r, border_radius=4)
        pygame.draw.lines(surface, T.BG, False, [(x + 3, y + 7), (x + 6, y + 10), (x + 11, y + 4)], 2)
    else:
        pygame.draw.rect(surface, T.LINE, r, 2, border_radius=4)


def draw_targets(surface, origin, cs: float, targets: dict, labels: dict, t: float,
                 visited: set | None = None) -> None:
    """Glowing beacons on a mission's target cells."""
    ox, oy = origin
    for key, (x, y) in sorted(targets.items()):
        cx, cy = ox + (x + 0.5) * cs, oy + (y + 0.5) * cs
        done = visited is not None and (x, y) in visited
        col = T.GOOD if done else T.ACCENT
        pulse = 0.5 + 0.5 * math.sin(t * 3 + x)
        T.blit_glow(surface, (cx, cy), int(cs * (1.1 + 0.3 * pulse)), col, 0.55 if not done else 0.3)
        pygame.draw.circle(surface, col, (cx, cy), max(3, cs * 0.42), 2)
        pygame.draw.circle(surface, T.mix(col, (255, 255, 255), 0.4), (cx, cy), max(2, cs * 0.14))
        label = labels.get(key, key)
        if label and cs >= 10:
            T.text(surface, label, (cx, cy - cs * 0.62), size=11, color=col, bold=True, anchor="midbottom")


def goal_rows(mission, tracker, at_turn: int | None, finished: bool) -> list[tuple[str, bool, bool]]:
    rows = []
    n = len(mission.required)
    for i, g in enumerate(mission.required + mission.bonus):
        done = tracker is not None and tracker.is_met(i, at_turn, finished)
        rows.append((g.text, done, i >= n))
    return rows


def draw_mission_card(surface, rect: pygame.Rect, mission, rows, turn: int, file_label: str) -> None:
    T.panel(surface, rect, color=T.mix(T.PANEL, T.ACCENT, 0.05), border=T.mix(T.PANEL, T.ACCENT, 0.45),
            radius=12, alpha=235)
    T.text(surface, f"MISSION {mission.number} · {mission.concept.upper()}", (rect.x + 14, rect.y + 10),
           size=10, color=T.ACCENT, bold=True)
    T.text(surface, mission.title, (rect.x + 14, rect.y + 26), size=17, color=T.TEXT, bold=True)
    T.text(surface, f"turn {turn} / {mission.max_turns}", (rect.right - 14, rect.y + 30), size=11,
           color=T.TEXT_DIM, anchor="topright")
    y = rect.y + 56
    for text, done, bonus in rows:
        check(surface, (rect.x + 14, y + 1), done, bonus)
        T.text(surface, T.ellipsize(text, 12, rect.width - 54), (rect.x + 38, y), size=12,
               color=T.TEXT if done or not bonus else T.TEXT_DIM)
        y += 22
    T.text(surface, T.ellipsize(f"Edit {file_label} and save: it reruns by itself", 11, rect.width - 28),
           (rect.x + 14, y + 4), size=11, color=T.TEXT_FAINT)


def mission_card_height(rows) -> int:
    return 56 + 22 * len(rows) + 26


def draw_mission_result(surface, rc: pygame.Rect, mission, tracker, rows, hints: list[str],
                        shown: int, has_next: bool) -> None:
    n = tracker.stars() if tracker else 0
    passed = n > 0
    col = T.GOLD if passed else T.ACCENT
    T.blit_glow(surface, (rc.centerx, rc.y + 50), 240, col, 0.45)
    T.panel(surface, rc, color=T.PANEL, border=T.mix(T.PANEL, col, 0.7), radius=18)
    T.text(surface, f"MISSION {mission.number} · {mission.title.upper()}", (rc.centerx, rc.y + 22), size=11,
           color=T.TEXT_DIM, bold=True, anchor="center")
    title = ("Perfect!" if n == 1 + len(mission.bonus) else "Mission complete") if passed else "Not yet"
    T.text(surface, title, (rc.centerx, rc.y + 54), size=32, color=col if passed else T.TEXT, bold=True,
           anchor="center")
    total = 1 + len(mission.bonus)
    w = total * 40 - 8
    stars(surface, (rc.centerx - w // 2, rc.y + 98), n, total, r=16, gap=8)
    y = rc.y + 130
    for text, done, bonus in rows:
        check(surface, (rc.x + 32, y + 1), done, bonus)
        T.text(surface, T.ellipsize(text, 13, rc.width - 90), (rc.x + 56, y), size=13,
               color=T.TEXT if done else T.TEXT_DIM)
        y += 24
    y += 6
    if not passed or shown:
        if shown == 0:
            msg = "Watch where it goes wrong, change your code and save — it plays again by itself."
            for ln in wrap(msg, 12, rc.width - 64):
                T.text(surface, ln, (rc.x + 32, y), size=12, color=T.TEXT_DIM)
                y += 18
        for i, h in enumerate(hints[:shown]):
            T.text(surface, f"Hint {i + 1}", (rc.x + 32, y), size=12, color=T.GOLD, bold=True)
            for ln in wrap(h, 12, rc.width - 64 - 56):
                T.text(surface, ln, (rc.x + 88, y), size=12, color=T.TEXT)
                y += 18
            y += 4


def mission_result_height(rows, hints: list[str], shown: int, width: int, passed: bool) -> int:
    h = 130 + 24 * len(rows) + 6
    if not passed or shown:
        if shown == 0:
            h += 18 * len(wrap("Watch where it goes wrong, change your code and save — it plays again by itself.",
                               12, width - 64))
        for hint in hints[:shown]:
            h += 18 * len(wrap(hint, 12, width - 64 - 56)) + 4
    return h + 24 + 44 + 24
