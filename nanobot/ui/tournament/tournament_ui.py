"""The Trials — the tournament screen.

Three acts on one screen:
  1. Assemble the field: competitor cards (each strategy gets its own
     crest), arena cards with map thumbnails, the "both sides" rule and a
     summary of how many matches that makes and roughly how long it takes.
  2. Live: what's playing now, progress with time left, standings that
     slide into place as ranks change, head-to-head and every match, plus a
     feed of results — click any result to watch its replay.
  3. The podium: the top three, with a little confetti.

The round-robin itself is TournamentRunner on a background thread; its
callbacks only append to lists here, which the screen reads each frame."""

from __future__ import annotations

import glob
import hashlib
import math
import os
import random
import threading
import time

import pygame

from nanobot.core import user_prefs
from nanobot.core.map_loader import derive_map_name, load_from_file
from nanobot.tournament.leaderboard import Leaderboard
from nanobot.tournament.tournament_runner import TournamentRunner
from nanobot.ui import theme as T
from nanobot.ui.widgets import FileBrowserModal

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STRATEGIES_DIR = os.path.join(ROOT, "strategies")
MAPS_DIR = os.path.join(ROOT, "maps")
REPLAYS_DIR = os.path.join(ROOT, "replays")
RESULTS_PATH = os.path.join(REPLAYS_DIR, "tournament_results.json")

TOP_H = 64
FEED_W = 340
DEFAULT_SEC_PER_MATCH = 0.6
PODIUM_COLORS = {1: T.GOLD, 2: (205, 212, 226), 3: (214, 150, 96)}
TABS = ["Standings", "Head-to-head", "Matches"]


def strategy_name(path: str) -> str:
    return os.path.splitext(os.path.basename(path))[0]


def pretty(name: str) -> str:
    return name.replace("_", " ")


def crest_color(name: str) -> tuple[int, int, int]:
    """A stable, vivid colour per strategy name."""
    h = int(hashlib.md5(name.encode()).hexdigest()[:6], 16)
    hue = (h % 360) / 360.0
    c = pygame.Color(0)
    c.hsva = (hue * 360, 62, 100, 100)
    return (c.r, c.g, c.b)


def initials(name: str) -> str:
    parts = [p for p in name.replace("-", "_").split("_") if p]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def draw_crest(surface, center, size: int, name: str, dim: bool = False) -> None:
    """A hexagonal badge in the strategy's colour with its initials."""
    col = crest_color(name)
    if dim:
        col = T.mix(col, T.PANEL, 0.6)
    cx, cy = center
    r = size / 2
    pts = [(cx + math.cos(math.pi / 6 + i * math.pi / 3) * r, cy + math.sin(math.pi / 6 + i * math.pi / 3) * r)
           for i in range(6)]
    pygame.draw.polygon(surface, T.mix(col, (8, 6, 12), 0.7), pts)
    pygame.draw.polygon(surface, col, pts, max(2, size // 14))
    T.text(surface, initials(name), center, size=max(9, int(size * 0.34)), color=col, bold=True, anchor="center")


class TournamentScreen:
    def __init__(self, screen_size: tuple[int, int]):
        self.screen_size = screen_size
        self.on_back = None
        self.on_watch = None  # callback(replay_path) — set by main.py

        self.runner: TournamentRunner | None = None
        self.leaderboard = Leaderboard()
        self.competitors: list[str] = [p for p in user_prefs.get("tournament_field", []) if os.path.isfile(p)]
        saved_maps = user_prefs.get("tournament_maps", None)
        self.selected_maps: list[str] = ([p for p in saved_maps if os.path.isfile(p)]
                                         if saved_maps else list(self._shipped_maps()))
        self.extra_maps: list[str] = [p for p in self.selected_maps if p not in self._shipped_maps()]
        self.both_sides: bool = bool(user_prefs.get("tournament_both_sides", True))

        self.results: list[dict] = []
        self.now_playing: dict | None = None
        self.completed = 0
        self.total = 0
        self.started = False
        self.finished = False
        self.stopped = False
        self.save_failed = False
        self._t_start = 0.0
        self.tab = 0
        self.scroll = 0
        self.feed_scroll = 0
        self.arena_scroll = 0
        self._arena_rect = pygame.Rect(0, 0, 0, 0)
        self.clock = 0.0
        self._row_y: dict[str, float] = {}
        self._confetti: list[list] = []
        self._thumbs: dict[str, tuple] = {}
        self._hits: list[tuple[pygame.Rect, object, str]] = []
        self._mouse = (0, 0)
        self._toast, self._toast_t = "", 0.0
        self.browser = FileBrowserModal()
        self._lock = threading.Lock()

    # --- field ----------------------------------------------------------------

    @staticmethod
    def _shipped_maps() -> list[str]:
        return sorted(os.path.normpath(p) for p in glob.glob(os.path.join(MAPS_DIR, "*.json")))

    def all_maps(self) -> list[str]:
        return self._shipped_maps() + [p for p in self.extra_maps if p not in self._shipped_maps()]

    def _save_field(self) -> None:
        user_prefs.update(tournament_field=list(self.competitors), tournament_maps=list(self.selected_maps),
                          tournament_both_sides=self.both_sides)

    def _editing(self) -> bool:
        return not self.started or self.finished

    def _open_add_browser(self) -> None:
        if not self._editing():
            return
        start = user_prefs.existing_dir("last_strategy_dir", os.path.abspath(STRATEGIES_DIR))
        self.browser.open("Add competitors (.py) — tick one or several, then Add",
                          start, (".py",), self._add_competitors, multi=True)

    def _add_competitors(self, paths: list[str]) -> None:
        added = 0
        for p in paths:
            p = os.path.normpath(os.path.abspath(p))
            if p not in self.competitors:
                self.competitors.append(p)
                added += 1
        if paths:
            user_prefs.update(last_strategy_dir=os.path.dirname(paths[0]))
        self._save_field()
        if added:
            self._flash(f"Added {added} competitor{'s' if added != 1 else ''}")

    def _add_all_shipped(self) -> None:
        self._add_competitors(sorted(glob.glob(os.path.join(STRATEGIES_DIR, "*.py"))))

    def _remove_competitor(self, path: str) -> None:
        if self._editing():
            self.competitors = [c for c in self.competitors if c != path]
            self._save_field()

    def _clear_field(self) -> None:
        if self._editing():
            self.competitors = []
            self._save_field()

    def _toggle_map(self, path: str) -> None:
        if not self._editing():
            return
        if path in self.selected_maps:
            self.selected_maps.remove(path)
        else:
            self.selected_maps.append(path)
        self._save_field()

    def _open_maps_browser(self) -> None:
        if not self._editing():
            return
        start = user_prefs.existing_dir("last_map_dir", os.path.abspath(MAPS_DIR))
        self.browser.open("Add arenas (.json) — tick one or several, then Add",
                          start, (".json",), self._add_maps, multi=True)

    def _add_maps(self, paths: list[str]) -> None:
        for p in paths:
            p = os.path.normpath(os.path.abspath(p))
            if p not in self._shipped_maps() and p not in self.extra_maps:
                self.extra_maps.append(p)
            if p not in self.selected_maps:
                self.selected_maps.append(p)
        if paths:
            user_prefs.update(last_map_dir=os.path.dirname(paths[0]))
        self._save_field()

    def _toggle_both_sides(self) -> None:
        if self._editing():
            self.both_sides = not self.both_sides
            self._save_field()

    def _maps_in_play(self) -> list[str]:
        return [m for m in self.all_maps() if m in self.selected_maps]

    def match_count(self) -> int:
        n = len(self.competitors)
        return n * (n - 1) // 2 * len(self._maps_in_play()) * (2 if self.both_sides else 1)

    def _sec_per_match(self) -> float:
        done = [r["duration"] for r in self.results if "duration" in r]
        if done:
            return sum(done) / len(done)
        return float(user_prefs.get("tournament_sec_per_match", DEFAULT_SEC_PER_MATCH))

    # --- running ----------------------------------------------------------------

    def _start(self) -> None:
        if not self._editing() or len(self.competitors) < 2 or not self._maps_in_play():
            return
        self.started, self.finished, self.stopped, self.save_failed = True, False, False, False
        self.results, self.now_playing = [], None
        self.completed, self.total = 0, self.match_count()
        self.leaderboard = Leaderboard()
        self._row_y, self._confetti = {}, []
        self.tab, self.scroll, self.feed_scroll = 0, 0, 0
        self._t_start = time.perf_counter()
        os.makedirs(REPLAYS_DIR, exist_ok=True)
        self.runner = TournamentRunner()
        self.runner.on_progress_updated = self._on_progress
        self.runner.on_match_started = self._on_match_started
        self.runner.on_match_finished = self._on_match_finished
        self.runner.on_tournament_finished = self._on_finished
        self.runner.start(list(self.competitors), self._maps_in_play(), both_sides=self.both_sides,
                          replays_dir=REPLAYS_DIR)

    def _stop(self) -> None:
        if self.runner and self.started and not self.finished:
            self.stopped = True
            self.runner.abort()

    def _edit_field(self) -> None:
        if self.finished:
            self.started = False
            self.finished = False

    def _on_progress(self, completed: int, total: int) -> None:
        self.completed, self.total = completed, total

    def _on_match_started(self, index: int, entry: dict) -> None:
        self.now_playing = dict(entry, index=index)

    def _on_match_finished(self, result: dict) -> None:
        with self._lock:
            self.leaderboard.add_result(result)
            self.results.append(result)

    def _sorted(self) -> list[dict]:
        with self._lock:
            return [dict(e) for e in self.leaderboard.get_sorted()]

    def _on_finished(self) -> None:
        self.now_playing = None
        with self._lock:
            self.save_failed = not self.leaderboard.save_to_file(RESULTS_PATH)
        done = [r["duration"] for r in self.results if "duration" in r]
        if done:
            user_prefs.update(tournament_sec_per_match=round(sum(done) / len(done), 3))
        self._celebrate()
        self.finished = True

    def _celebrate(self) -> None:
        w, _h = self.screen_size
        rng = random.Random()
        cols = [T.GOLD, T.ACCENT, T.PLAYER_COLORS[1], T.GOOD, (255, 255, 255)]
        self._confetti = [[w / 2 + rng.uniform(-60, 60), TOP_H + 120, rng.uniform(-420, 420), rng.uniform(-620, -220),
                           rng.uniform(2.2, 3.6), rng.choice(cols), rng.uniform(0, math.tau), rng.uniform(4, 8)]
                          for _ in range(160)]

    def _watch(self, result: dict) -> None:
        path = result.get("replay_path")
        if path and self.on_watch:
            self.on_watch(os.path.abspath(path))

    def _flash(self, text: str) -> None:
        self._toast, self._toast_t = text, 3.0

    def _back(self) -> None:
        # Leaving doesn't stop a running tournament: come back to it from
        # the menu. "Stop" is its own button.
        if self.on_back:
            self.on_back()

    def resize(self, screen_size: tuple[int, int]) -> None:
        self.screen_size = screen_size

    # --- events -----------------------------------------------------------------

    def update(self, dt: float) -> None:
        self.clock += dt
        self._toast_t = max(0.0, self._toast_t - dt)
        g = 900
        for c in self._confetti:
            c[2] *= 0.99
            c[3] += g * dt
            c[0] += c[2] * dt
            c[1] += c[3] * dt
            c[4] -= dt
            c[6] += dt * 6
        self._confetti = [c for c in self._confetti if c[4] > 0 and c[1] < self.screen_size[1] + 20]

    def handle_event(self, event: "pygame.event.Event") -> None:
        if self.browser.handle_event(event):
            return
        if event.type == pygame.MOUSEMOTION:
            self._mouse = event.pos
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action, _tip in reversed(self._hits):
                if rect.collidepoint(event.pos):
                    if action:
                        action()
                    return
        elif event.type == pygame.MOUSEWHEEL:
            mx, _my = pygame.mouse.get_pos()
            if self.started and mx > self.screen_size[0] - FEED_W:
                self.feed_scroll = max(0, self.feed_scroll - event.y * 3)
            elif not self.started and self._arena_rect.collidepoint(mx, pygame.mouse.get_pos()[1]):
                self.arena_scroll = max(0, self.arena_scroll - event.y)
            else:
                self.scroll = max(0, self.scroll - event.y * 3)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and self._editing():
                self._start()
            elif event.key == pygame.K_TAB and self.started:
                self.tab = (self.tab + 1) % len(TABS)
                self.scroll = 0

    # --- drawing helpers ----------------------------------------------------------

    def _hit(self, rect, action, tip="") -> bool:
        r = pygame.Rect(rect)
        self._hits.append((r, action, tip))
        return r.collidepoint(self._mouse)

    def _btn(self, s, rect, label, action, *, primary=False, danger=False, enabled=True, tip="", size=13):
        r = pygame.Rect(rect)
        hov = self._hit(r, action if enabled else None, tip) and enabled
        if primary and enabled:
            T.blit_glow(s, r.center, r.w // 2 + 14, T.ACCENT, 0.3 + 0.08 * math.sin(self.clock * 3))
            pygame.draw.rect(s, T.mix(T.ACCENT, (255, 255, 255), 0.15) if hov else T.ACCENT, r, border_radius=9)
            fg = T.BG
        elif danger and enabled:
            pygame.draw.rect(s, T.mix(T.PANEL, T.DANGER, 0.85 if hov else 0.6), r, border_radius=9)
            fg = (255, 255, 255)
        else:
            pygame.draw.rect(s, T.PANEL_HI if hov else T.PANEL, r, border_radius=9)
            pygame.draw.rect(s, T.LINE, r, 1, border_radius=9)
            fg = T.TEXT if enabled else T.TEXT_FAINT
        T.text(s, label, r.center, size=size, color=fg, bold=primary, anchor="center")

    def _section(self, s, x, y, title, right="") -> int:
        T.text(s, title, (x, y), size=11, color=T.TEXT_FAINT, bold=True)
        if right:
            T.text(s, right, (x + 10 + T.font(11, bold=True).size(title)[0], y), size=11, color=T.TEXT_DIM)
        return y + 22

    def _thumb(self, path: str):
        try:
            key = (path, os.path.getmtime(path))
        except OSError:
            return None
        got = self._thumbs.get(path)
        if got is None or got[0] != key:
            m = load_from_file(path)
            if m is None:
                self._thumbs[path] = (key, None, None)
            else:
                from nanobot.ui.playback.arena import bake_terrain
                t = bake_terrain(m, 3, zones=True)
                for hp in m.habitas_points:
                    pygame.draw.circle(t, T.GOLD, (hp[0] * 3 + 1, hp[1] * 3 + 1), 2)
                self._thumbs[path] = (key, t, m)
        _k, t, m = self._thumbs[path]
        return (t, m) if t is not None else None

    # --- draw -----------------------------------------------------------------------

    def draw(self, surface: "pygame.Surface") -> None:
        self._hits = []
        surface.fill(T.BG)
        self._draw_top_bar(surface)
        if not self.started:
            self._draw_setup(surface)
        else:
            self._draw_live(surface)
        for c in self._confetti:
            a = c[6]
            w, h = c[7], c[7] * 0.45
            pts = [(c[0] + math.cos(a) * w - math.sin(a) * h, c[1] + math.sin(a) * w + math.cos(a) * h),
                   (c[0] - math.cos(a) * w - math.sin(a) * h, c[1] - math.sin(a) * w + math.cos(a) * h),
                   (c[0] - math.cos(a) * w + math.sin(a) * h, c[1] - math.sin(a) * w - math.cos(a) * h),
                   (c[0] + math.cos(a) * w + math.sin(a) * h, c[1] + math.sin(a) * w - math.cos(a) * h)]
            pygame.draw.polygon(surface, c[5], pts)
        self._draw_tooltip(surface)
        self.browser.draw(surface, self.screen_size)

    def _draw_top_bar(self, s) -> None:
        w = self.screen_size[0]
        pygame.draw.rect(s, T.PANEL, (0, 0, w, TOP_H))
        pygame.draw.line(s, T.LINE, (0, TOP_H - 1), (w, TOP_H - 1))
        self._btn(s, (14, 16, 84, 32), "‹ Menu", self._back,
                  tip="Back to the menu — a running tournament keeps going")
        T.text(s, "The Trials", (116, 12), size=20, color=T.TEXT, bold=True)
        if not self.started:
            sub = "Assemble the field, pick the arenas, then start."
        elif not self.finished:
            left = max(0, self.total - self.completed) * self._sec_per_match()
            eta = "less than a minute" if left < 60 else f"about {round(left / 60)} min"
            sub = f"Match {min(self.completed + 1, self.total)} of {self.total} · {eta} left"
        else:
            sub = (f"Stopped after {self.completed} of {self.total} matches" if self.stopped
                   else f"Complete · {self.total} matches in {self._elapsed()}")
        T.text(s, sub, (116, 38), size=12, color=T.TEXT_DIM)
        if self._toast_t > 0:
            T.text(s, "✓  " + self._toast, (w // 2, TOP_H // 2), size=13, color=T.GOOD, anchor="center")

        right = w - 16
        if not self.started:
            n = self.match_count()
            ok = len(self.competitors) >= 2 and bool(self._maps_in_play())
            self._btn(s, (right - 196, 14, 196, 36), "▶  Start the Trials", self._start, primary=True, enabled=ok,
                      tip=f"{n} matches (Enter)" if ok else "Needs two competitors and an arena")
        elif not self.finished:
            self._btn(s, (right - 96, 14, 96, 36), "Stop", self._stop, danger=True,
                      tip="End the tournament after the current match")
        else:
            self._btn(s, (right - 140, 14, 140, 36), "▶  Run again", self._start, primary=True, tip="Same field (Enter)")
            self._btn(s, (right - 140 - 10 - 116, 14, 116, 36), "Edit field", self._edit_field)

    def _elapsed(self) -> str:
        sec = sum(r.get("duration", 0) for r in self.results)
        return f"{sec:.0f} s" if sec < 90 else f"{sec / 60:.1f} min"

    # --- act 1: setup -------------------------------------------------------------

    def _draw_setup(self, s) -> None:
        w, h = self.screen_size
        right_w = 380
        left = pygame.Rect(24, TOP_H + 20, w - right_w - 72, h - TOP_H - 40)
        right = pygame.Rect(left.right + 24, TOP_H + 20, right_w, h - TOP_H - 40)

        # The field.
        y = self._section(s, left.x, left.y, "THE FIELD", f"{len(self.competitors)} competitors")
        bx = left.right
        for label, action, tip, bw in (("Clear", self._clear_field, "Remove every competitor", 70),
                                       ("Add all examples", self._add_all_shipped, "Every strategy in strategies/", 150)):
            self._btn(s, (bx - bw, left.y - 6, bw, 28), label, action, tip=tip, size=12,
                      enabled=bool(self.competitors) or label != "Clear")
            bx -= bw + 8
        cw, ch, gap = 236, 72, 12
        cols = max(1, (left.w + gap) // (cw + gap))
        cards = self.competitors + [None]
        rows = (len(cards) + cols - 1) // cols
        visible_rows = max(1, (left.bottom - y) // (ch + gap))
        self.scroll = max(0, min(self.scroll, max(0, rows - visible_rows)))
        prev = s.get_clip()
        s.set_clip(pygame.Rect(left.x - 4, y - 4, left.w + 8, left.bottom - y + 8))
        for i, path in enumerate(cards):
            row, col = divmod(i, cols)
            if row < self.scroll:
                continue
            r = pygame.Rect(left.x + col * (cw + gap), y + (row - self.scroll) * (ch + gap), cw, ch)
            if r.top > left.bottom:
                break
            if path is None:
                hov = self._hit(r, self._open_add_browser, "Pick .py strategy files from anywhere")
                pygame.draw.rect(s, T.PANEL_HI if hov else T.BG, r, border_radius=12)
                _dashed_rect(s, T.ACCENT if hov else T.LINE, r, 12)
                T.text(s, "+  Add competitors", r.center, size=14, color=T.ACCENT if hov else T.TEXT_DIM,
                       bold=True, anchor="center")
                continue
            name = strategy_name(path)
            hov = r.collidepoint(self._mouse)
            col_c = crest_color(name)
            T.panel(s, r, color=T.mix(T.PANEL, col_c, 0.08) if hov else T.PANEL,
                    border=T.mix(T.LINE, col_c, 0.5) if hov else T.LINE, radius=12)
            draw_crest(s, (r.x + 34, r.centery), 40, name)
            T.text(s, T.ellipsize(pretty(name), 15, cw - 96, bold=True), (r.x + 64, r.y + 17), size=15,
                   color=T.TEXT, bold=True)
            folder = os.path.dirname(path)
            where = "strategies/" if os.path.normpath(folder) == os.path.normpath(STRATEGIES_DIR) else folder
            T.text(s, T.ellipsize(where, 11, cw - 96), (r.x + 64, r.y + 41), size=11, color=T.TEXT_FAINT)
            xr = pygame.Rect(r.right - 30, r.y + 8, 22, 22)
            xh = self._hit(xr, lambda p=path: self._remove_competitor(p), "Remove")
            if hov or xh:
                pygame.draw.rect(s, T.mix(T.PANEL, T.DANGER, 0.7) if xh else T.PANEL_HI, xr, border_radius=6)
                T.text(s, "×", xr.center, size=14, color=T.TEXT, anchor="center")
        s.set_clip(prev)
        if rows > visible_rows:
            T.text(s, "scroll for more", (left.right, left.bottom + 4), size=11, color=T.TEXT_FAINT, anchor="topright")

        # Arenas.
        y = self._section(s, right.x, right.y, "ARENAS", f"{len(self._maps_in_play())} of {len(self.all_maps())}")
        self._btn(s, (right.right - 108, right.y - 6, 108, 28), "Other map…", self._open_maps_browser, size=12,
                  tip="Add a map from anywhere")
        maps = self.all_maps()
        area = pygame.Rect(right.x, y, right.w, right.bottom - 214 - y)
        self._arena_rect = area
        # Rows shrink to fit; past the smallest size the list scrolls.
        step = max(46, min(74, area.h // max(1, len(maps))))
        row_h = step - 8
        visible = max(1, area.h // step)
        self.arena_scroll = max(0, min(self.arena_scroll, len(maps) - visible))
        prev = s.get_clip()
        s.set_clip(area)
        for i, path in enumerate(maps[self.arena_scroll:self.arena_scroll + visible]):
            r = pygame.Rect(right.x, y + i * step, right.w, row_h)
            on = path in self.selected_maps
            hov = self._hit(r, lambda p=path: self._toggle_map(p), "Click to include or leave out")
            T.panel(s, r, color=T.PANEL_HI if hov else T.PANEL, border=T.ACCENT if on else T.LINE, radius=10)
            got = self._thumb(path)
            th = row_h - 16
            tr = pygame.Rect(r.x + 8, r.y + 8, th, th)
            pygame.draw.rect(s, T.VOID, tr, border_radius=6)
            if got:
                t, m = got
                k = min(tr.w / t.get_width(), tr.h / t.get_height())
                img = pygame.transform.smoothscale(t, (max(1, int(t.get_width() * k)), max(1, int(t.get_height() * k))))
                if not on:
                    img.set_alpha(90)
                s.blit(img, img.get_rect(center=tr.center))
                tx = tr.right + 12
                cells = len(m.hazards)
                T.text(s, derive_map_name(path), (tx, r.centery - 2), size=14, color=T.TEXT if on else T.TEXT_DIM,
                       bold=on, anchor="bottomleft")
                T.text(s, f"{m.width} × {m.height} · {len(m.habitas_points)} points · "
                          f"{cells} white cell{'s' if cells != 1 else ''}",
                       (tx, r.centery + 3), size=11, color=T.TEXT_FAINT, anchor="topleft")
            box = pygame.Rect(r.right - 30, r.centery - 9, 18, 18)
            pygame.draw.rect(s, T.ACCENT if on else T.BG, box, border_radius=5)
            pygame.draw.rect(s, T.ACCENT if on else T.LINE, box, 1, border_radius=5)
            if on:
                pygame.draw.lines(s, T.BG, False, [(box.x + 4, box.centery), (box.x + 8, box.bottom - 5),
                                                   (box.right - 4, box.y + 5)], 2)
        s.set_clip(prev)
        if len(maps) > visible:
            T.text(s, f"scroll for more · {self.arena_scroll + 1}–{self.arena_scroll + visible} of {len(maps)}",
                   (area.right, area.bottom + 2), size=11, color=T.TEXT_FAINT, anchor="topright")

        # Rules + summary, pinned to the bottom of the column.
        y = right.bottom - 196
        y = self._section(s, right.x, y, "RULES")
        r = pygame.Rect(right.x, y, right.w, 58)
        hov = self._hit(r, self._toggle_both_sides, "Each pairing plays twice, once as Cyan and once as Amber")
        T.panel(s, r, color=T.PANEL_HI if hov else T.PANEL, border=T.LINE, radius=10)
        T.text(s, "Play both sides", (r.x + 14, r.y + 12), size=14, color=T.TEXT, bold=True)
        T.text(s, "Swap Cyan and Amber — fairer, twice as long", (r.x + 14, r.y + 34), size=11, color=T.TEXT_DIM)
        sw = pygame.Rect(r.right - 58, r.centery - 12, 44, 24)
        pygame.draw.rect(s, T.ACCENT if self.both_sides else T.LINE, sw, border_radius=12)
        pygame.draw.circle(s, T.BG if self.both_sides else T.TEXT_DIM,
                           (sw.right - 12 if self.both_sides else sw.x + 12, sw.centery), 9)
        y += 74
        box = pygame.Rect(right.x, y, right.w, right.bottom - y)
        T.panel(s, box, color=T.mix(T.BG, T.ACCENT, 0.06), border=T.mix(T.LINE, T.ACCENT, 0.4), radius=12)
        n, m = len(self.competitors), len(self._maps_in_play())
        if n < 2:
            T.text(s, "Add at least two competitors.", (box.x + 16, box.y + 16), size=14, color=T.TEXT, bold=True)
            T.text(s, "Try “Add all examples” for a quick field.", (box.x + 16, box.y + 40), size=12, color=T.TEXT_DIM)
        elif not m:
            T.text(s, "Pick at least one arena.", (box.x + 16, box.y + 16), size=14, color=T.TEXT, bold=True)
        else:
            k = self.match_count()
            secs = k * self._sec_per_match()
            dur = "under a minute" if secs < 60 else f"about {round(secs / 60)} min"
            T.text(s, f"{k} matches", (box.x + 16, box.y + 12), size=22, color=T.ACCENT, bold=True)
            T.text(s, f"{n} competitors · {m} arena{'s' if m != 1 else ''}"
                      f"{' · both sides' if self.both_sides else ''} · {dur}",
                   (box.x + 16, box.y + 44), size=12, color=T.TEXT_DIM)

    # --- act 2 & 3: live and results -------------------------------------------------

    def _standings(self) -> list[dict]:
        """Leaderboard entries plus form (last five results, newest last)
        and head-to-head records, all derived from the result list."""
        entries = self._sorted()
        form: dict[str, list[str]] = {}
        for r in list(self.results):
            if "error" in r:
                continue
            a, b = r["player_a"], r["player_b"]
            ra, rb = _outcome(r)
            form.setdefault(a, []).append(ra)
            form.setdefault(b, []).append(rb)
        for e in entries:
            e["form"] = form.get(e["path"], [])[-5:]
        return entries

    def _draw_live(self, s) -> None:
        w, h = self.screen_size
        main = pygame.Rect(24, TOP_H + 18, w - FEED_W - 48, h - TOP_H - 36)
        feed = pygame.Rect(main.right + 24, TOP_H + 18, FEED_W - 24, h - TOP_H - 36)
        if self.finished:
            y = self._draw_podium(s, main)
        else:
            y = self._draw_now_playing(s, main)
        y += 16
        # Tabs.
        x = main.x
        for i, name in enumerate(TABS):
            tw = T.font(13, bold=True).size(name)[0] + 28
            r = pygame.Rect(x, y, tw, 32)
            act = i == self.tab
            hov = self._hit(r, lambda i=i: self._set_tab(i), "Tab cycles views")
            if act:
                pygame.draw.rect(s, T.PANEL_HI, r, border_radius=8)
                pygame.draw.line(s, T.ACCENT, (r.x + 10, r.bottom - 2), (r.right - 10, r.bottom - 2), 2)
            T.text(s, name, r.center, size=13, color=T.TEXT if act else (T.TEXT_DIM if hov else T.TEXT_FAINT),
                   bold=act, anchor="center")
            x += tw + 6
        y += 42
        body = pygame.Rect(main.x, y, main.w, main.bottom - y)
        prev = s.get_clip()
        s.set_clip(body)
        [self._draw_standings, self._draw_h2h, self._draw_matches][self.tab](s, body)
        s.set_clip(prev)
        self._draw_feed(s, feed)

    def _set_tab(self, i: int) -> None:
        self.tab, self.scroll = i, 0

    def _draw_now_playing(self, s, area) -> int:
        r = pygame.Rect(area.x, area.y, area.w, 116)
        T.panel(s, r, color=T.PANEL, border=T.LINE, radius=14)
        T.text(s, "NOW PLAYING" if not self.stopped else "STOPPING…", (r.x + 18, r.y + 14), size=11,
               color=T.ACCENT, bold=True)
        np = self.now_playing
        if np:
            a, b = strategy_name(np["player_a"]), strategy_name(np["player_b"])
            cy = r.y + 56
            mid = r.centerx
            draw_crest(s, (mid - 210, cy), 44, a)
            T.text(s, T.ellipsize(pretty(a), 16, 150, bold=True), (mid - 178, cy), size=16, color=T.PLAYER_COLORS[0],
                   bold=True, anchor="midleft")
            draw_crest(s, (mid + 210, cy), 44, b)
            T.text(s, T.ellipsize(pretty(b), 16, 150, bold=True), (mid + 178, cy), size=16, color=T.PLAYER_COLORS[1],
                   bold=True, anchor="midright")
            # Two swarms circling each other in the middle.
            for k, col in enumerate(T.PLAYER_COLORS[:2]):
                ang = self.clock * 3 + k * math.pi
                p = (mid + math.cos(ang) * 16, cy + math.sin(ang) * 9)
                T.blit_glow(s, p, 16, col, 0.8)
                pygame.draw.circle(s, col, p, 5)
            T.text(s, derive_map_name(np["map"]), (mid, cy + 30), size=11, color=T.TEXT_DIM, anchor="center")
        # Progress.
        bar = pygame.Rect(r.x + 18, r.bottom - 18, r.w - 36, 6)
        pygame.draw.rect(s, T.LINE, bar, border_radius=3)
        if self.total:
            fill = bar.copy()
            fill.w = int(bar.w * self.completed / self.total)
            pygame.draw.rect(s, T.ACCENT, fill, border_radius=3)
            T.blit_glow(s, (fill.right, bar.centery), 14, T.ACCENT, 0.7)
        T.text(s, f"{self.completed} / {self.total}", (r.right - 18, r.y + 14), size=12, color=T.TEXT_DIM, anchor="topright")
        return r.bottom

    def _draw_podium(self, s, area) -> int:
        r = pygame.Rect(area.x, area.y, area.w, 262)
        T.panel(s, r, color=T.PANEL, border=T.LINE, radius=14)
        st = self._standings()
        if not st:
            T.text(s, "No completed matches.", r.center, size=14, color=T.TEXT_DIM, anchor="center")
            return r.bottom
        champ = st[0]
        T.blit_glow(s, (r.centerx, r.y + 92), 120, T.GOLD, 0.25 + 0.05 * math.sin(self.clock * 2))
        T.text(s, "CHAMPION", (r.centerx, r.y + 18), size=11, color=T.GOLD, bold=True, anchor="midtop")
        slots = [(0, 0, 108), (1, -1, 80), (2, 1, 58)]  # (rank index, column offset, block height)
        bw = min(170, (r.w - 80) // 3)
        base = r.bottom - 14
        for idx, off, bh in slots:
            if idx >= len(st):
                continue
            e = st[idx]
            cx = r.centerx + off * (bw + 16)
            col = PODIUM_COLORS[idx + 1]
            block = pygame.Rect(cx - bw // 2, base - bh, bw, bh)
            pygame.draw.rect(s, T.mix(T.PANEL_HI, col, 0.18), block, border_top_left_radius=10, border_top_right_radius=10)
            pygame.draw.line(s, col, block.topleft, block.topright, 3)
            T.text(s, str(idx + 1), (block.centerx, block.y + 8), size=22, color=col, bold=True, anchor="midtop")
            T.text(s, f"{e['wins']}–{e['draws']}–{e['losses']} · {short_points(e['points'])} pts", (block.centerx, block.bottom - 8),
                   size=11, color=T.TEXT_DIM, anchor="midbottom")
            size = 58 if idx == 0 else 44
            bob = math.sin(self.clock * 2 + idx) * 2
            draw_crest(s, (cx, block.y - size // 2 - 26 + bob), size, e["name"])
            T.text(s, T.ellipsize(pretty(e["name"]), 15 if idx == 0 else 13, bw + 20, bold=True),
                   (cx, block.y - 14), size=15 if idx == 0 else 13, color=col if idx == 0 else T.TEXT, bold=True,
                   anchor="center")
        if self.save_failed:
            T.text(s, "Couldn't save the results file (see console)", (r.x + 18, r.y + 16), size=11, color=T.DANGER)
        else:
            T.text(s, "Saved to replays/tournament_results.json", (r.x + 18, r.y + 16), size=11, color=T.TEXT_FAINT)
        return r.bottom

    def _draw_standings(self, s, body) -> None:
        st = self._standings()
        x0 = body.x
        cols = {"rank": x0 + 8, "crest": x0 + 52, "name": x0 + 76, "p": body.right - 360, "w": body.right - 318,
                "d": body.right - 284, "l": body.right - 250, "pts": body.right - 196, "form": body.right - 128}
        y = body.y
        for key, label in (("p", "P"), ("w", "W"), ("d", "D"), ("l", "L"), ("pts", "PTS"), ("form", "FORM")):
            T.text(s, label, (cols[key], y), size=11, color=T.TEXT_FAINT, bold=True,
                   anchor="topleft" if key == "form" else "topright")
        T.text(s, "#", (cols["rank"], y), size=11, color=T.TEXT_FAINT, bold=True)
        T.text(s, "STRATEGY", (cols["name"], y), size=11, color=T.TEXT_FAINT, bold=True)
        y += 22
        row_h = 40
        max_w = max([e["wins"] for e in st] + [1])
        for i, e in enumerate(st):
            target = y + (i - self.scroll) * row_h
            cur = self._row_y.get(e["path"], target)
            cur += (target - cur) * 0.18  # rows slide into their new rank
            self._row_y[e["path"]] = cur
            ry = int(cur)
            if ry > body.bottom or ry + row_h < body.y:
                continue
            row = pygame.Rect(body.x, ry, body.w, row_h - 4)
            top3 = i < 3 and (self.finished or self.completed > 0)
            T.panel(s, row, color=T.PANEL if i % 2 == 0 else T.mix(T.BG, T.PANEL, 0.6),
                    border=T.mix(T.LINE, PODIUM_COLORS[i + 1], 0.5) if top3 else None, radius=8)
            # A soft bar behind the row showing wins relative to the leader.
            barw = int((row.w - 80) * e["wins"] / max_w)
            if barw > 0:
                bar = pygame.Surface((barw, row.h), pygame.SRCALPHA)
                bar.fill(T.with_alpha(crest_color(e["name"]), 22))
                s.blit(bar, (row.x + 40, row.y))
            col = PODIUM_COLORS.get(i + 1, T.TEXT_DIM) if top3 else T.TEXT_DIM
            cy = row.centery
            T.text(s, str(i + 1), (cols["rank"] + 8, cy), size=15, color=col, bold=True, anchor="center")
            draw_crest(s, (cols["crest"], cy), 26, e["name"], dim=e["dq"])
            name = pretty(e["name"]) + ("  · DQ" if e["dq"] else "")
            T.text(s, T.ellipsize(name, 14, cols["p"] - cols["name"] - 30, bold=True), (cols["name"], cy), size=14,
                   color=T.TEXT, bold=True, anchor="midleft")
            for key, v in (("p", e["matches"]), ("w", e["wins"]), ("d", e["draws"]), ("l", e["losses"])):
                T.text(s, str(v), (cols[key], cy), size=13, color=T.TEXT if key == "w" else T.TEXT_DIM,
                       anchor="midright")
            T.text(s, short_points(e["points"]), (cols["pts"], cy), size=13, color=T.GOLD, bold=True, anchor="midright")
            for k, f in enumerate(e["form"]):
                fc = {"W": T.GOOD, "L": T.DANGER, "D": T.TEXT_DIM}[f]
                c = (cols["form"] + 7 + k * 18, cy)
                pygame.draw.circle(s, T.mix(T.PANEL, fc, 0.35), c, 7)
                T.text(s, f, c, size=9, color=fc, bold=True, anchor="center")
        if not st:
            T.text(s, "Standings appear after the first match.", (body.x + 8, y + 10), size=13, color=T.TEXT_FAINT)

    def _draw_h2h(self, s, body) -> None:
        names = [e["path"] for e in self._sorted()] or list(self.competitors)
        n = len(names)
        rec: dict[tuple[str, str], list[int]] = {}
        for r in list(self.results):
            if "error" in r:
                continue
            a, b = r["player_a"], r["player_b"]
            ra, rb = _outcome(r)
            rec.setdefault((a, b), [0, 0, 0])["WDL".index(ra)] += 1
            rec.setdefault((b, a), [0, 0, 0])["WDL".index(rb)] += 1
        label_w = 170
        cell = max(34, min(64, (body.w - label_w) // max(1, n)))
        y0 = body.y + 34
        T.text(s, "Row vs column: wins–draws–losses", (body.x, body.y), size=11, color=T.TEXT_FAINT)
        for j, b in enumerate(names):
            draw_crest(s, (body.x + label_w + j * cell + cell // 2, y0 - 2), 22, strategy_name(b))
        for i, a in enumerate(names):
            y = y0 + 18 + i * cell
            if y > body.bottom:
                break
            draw_crest(s, (body.x + 12, y + cell // 2), 20, strategy_name(a))
            T.text(s, T.ellipsize(pretty(strategy_name(a)), 12, label_w - 34), (body.x + 28, y + cell // 2), size=12,
                   color=T.TEXT, anchor="midleft")
            for j, b in enumerate(names):
                r = pygame.Rect(body.x + label_w + j * cell + 2, y + 2, cell - 4, cell - 4)
                if a == b:
                    pygame.draw.rect(s, T.mix(T.BG, T.PANEL, 0.5), r, border_radius=6)
                    continue
                wdl = rec.get((a, b))
                if not wdl:
                    pygame.draw.rect(s, T.PANEL, r, border_radius=6)
                    continue
                games = sum(wdl)
                score = (wdl[0] + 0.5 * wdl[1]) / games
                col = T.mix(T.DANGER, T.GOOD, score) if score != 0.5 else T.TEXT_DIM
                pygame.draw.rect(s, T.mix(T.PANEL, col, 0.35), r, border_radius=6)
                T.text(s, f"{wdl[0]}–{wdl[1]}–{wdl[2]}", r.center, size=10 if cell < 48 else 12, color=T.TEXT,
                       bold=True, anchor="center")

    def _draw_matches(self, s, body) -> None:
        res = list(self.results)[::-1]
        y = body.y - self.scroll * 36
        for r in res:
            row = pygame.Rect(body.x, y, body.w, 32)
            if row.bottom > body.y and row.top < body.bottom:
                self._result_row(s, row, r, wide=True)
            y += 36
        if not res:
            T.text(s, "No matches finished yet.", (body.x + 8, body.y + 8), size=13, color=T.TEXT_FAINT)

    def _draw_feed(self, s, area) -> None:
        T.panel(s, area, color=T.PANEL, border=T.LINE, radius=14)
        T.text(s, "LATEST RESULTS", (area.x + 16, area.y + 14), size=11, color=T.TEXT_FAINT, bold=True)
        T.text(s, "click to watch", (area.right - 16, area.y + 14), size=11, color=T.TEXT_FAINT, anchor="topright")
        res = list(self.results)[::-1]
        self.feed_scroll = max(0, min(self.feed_scroll, max(0, len(res) - 1)))
        y = area.y + 40
        prev = s.get_clip()
        s.set_clip(area.inflate(-4, -4))
        for r in res[self.feed_scroll:]:
            row = pygame.Rect(area.x + 10, y, area.w - 20, 50)
            if row.top > area.bottom:
                break
            self._result_row(s, row, r, wide=False)
            y += 56
        s.set_clip(prev)
        if not res:
            T.text(s, "Results land here as matches finish.", (area.x + 16, area.y + 44), size=12, color=T.TEXT_FAINT)

    def _result_row(self, s, row, r, wide: bool) -> None:
        a, b = strategy_name(r["player_a"]), strategy_name(r["player_b"])
        hov = self._hit(row, (lambda r=r: self._watch(r)) if "replay_path" in r else None,
                        "Watch this match" if "replay_path" in r else "")
        T.panel(s, row, color=T.PANEL_HI if hov else T.mix(T.BG, T.PANEL, 0.6), border=T.ACCENT if hov else None,
                radius=8)
        if "error" in r:
            T.text(s, f"{pretty(a)} vs {pretty(b)} — failed ({r['error']})", (row.x + 10, row.centery), size=12,
                   color=T.DANGER, anchor="midleft")
            return
        sc = r.get("final_scores", {})
        sa, sb = int(sc.get("0", sc.get(0, 0))), int(sc.get("1", sc.get(1, 0)))
        ra, _rb = _outcome(r)
        ca = T.TEXT if ra == "W" else T.TEXT_DIM
        cb = T.TEXT if ra == "L" else T.TEXT_DIM
        if wide:
            cy = row.centery
            T.text(s, f"#{r.get('match_index', 0) + 1}", (row.x + 10, cy), size=11, color=T.TEXT_FAINT, anchor="midleft")
            draw_crest(s, (row.x + 62, cy), 20, a)
            T.text(s, pretty(a), (row.x + 78, cy), size=13, color=ca, bold=ra == "W", anchor="midleft")
            mid = row.x + row.w * 0.55
            T.text(s, f"{short_points(sa)} – {short_points(sb)}", (mid, cy), size=14, color=T.GOLD, bold=True, anchor="center")
            draw_crest(s, (mid + 54, cy), 20, b)
            T.text(s, pretty(b), (mid + 70, cy), size=13, color=cb, bold=ra == "L", anchor="midleft")
            T.text(s, derive_map_name(r["map"]), (row.right - 12, cy), size=11, color=T.TEXT_FAINT, anchor="midright")
        else:
            draw_crest(s, (row.x + 18, row.y + 15), 18, a)
            T.text(s, T.ellipsize(pretty(a), 12, 150, bold=ra == "W"), (row.x + 32, row.y + 15), size=12, color=ca,
                   bold=ra == "W", anchor="midleft")
            T.text(s, short_points(sa), (row.right - 12, row.y + 15), size=13, color=T.GOLD if ra == "W" else T.TEXT_DIM,
                   bold=True, anchor="midright")
            draw_crest(s, (row.x + 18, row.y + 35), 18, b)
            T.text(s, T.ellipsize(pretty(b), 12, 150, bold=ra == "L"), (row.x + 32, row.y + 35), size=12, color=cb,
                   bold=ra == "L", anchor="midleft")
            T.text(s, short_points(sb), (row.right - 12, row.y + 35), size=13, color=T.GOLD if ra == "L" else T.TEXT_DIM,
                   bold=True, anchor="midright")
            T.text(s, derive_map_name(r["map"]), (row.right - 50, row.y + 25), size=10, color=T.TEXT_FAINT,
                   anchor="midright")

    def _draw_tooltip(self, s) -> None:
        if self.browser.is_open:
            return
        for rect, _a, tip in self._hits:
            if tip and rect.collidepoint(self._mouse):
                f = T.font(12)
                tw, th = f.size(tip)
                box = pygame.Rect(0, 0, tw + 16, th + 10)
                box.midtop = (rect.centerx, rect.bottom + 8)
                if box.bottom > self.screen_size[1]:
                    box.midbottom = (rect.centerx, rect.top - 8)
                box.clamp_ip(pygame.Rect(0, 0, *self.screen_size))
                T.panel(s, box, color=(12, 9, 16), border=T.LINE, radius=6)
                T.text(s, tip, (box.x + 8, box.y + 5), size=12, color=T.TEXT)
                return


def short_points(n: int) -> str:
    """Match totals run into the hundreds of thousands (v0.0.42), and a
    tournament's into the millions: 1234 -> 1.2k, 305398 -> 305k, 4.2M."""
    n = int(n)
    if abs(n) >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if abs(n) >= 10_000:
        return f"{n // 1000}k"
    if abs(n) >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)


def _outcome(r: dict) -> tuple[str, str]:
    """('W'|'D'|'L') for player_a and player_b, the same way the
    Leaderboard scores it (a disqualified side loses)."""
    dq_a, dq_b = r.get("dq_a", False), r.get("dq_b", False)
    wid = int(r.get("winner_id", -1))
    if dq_a and not dq_b:
        return "L", "W"
    if dq_b and not dq_a:
        return "W", "L"
    if wid == 0:
        return "W", "L"
    if wid == 1:
        return "L", "W"
    return "D", "D"


def _dashed_rect(s, color, r: pygame.Rect, radius: int) -> None:
    dash = 8
    for x in range(r.x + radius, r.right - radius, dash * 2):
        pygame.draw.line(s, color, (x, r.y), (min(x + dash, r.right - radius), r.y))
        pygame.draw.line(s, color, (x, r.bottom - 1), (min(x + dash, r.right - radius), r.bottom - 1))
    for y in range(r.y + radius, r.bottom - radius, dash * 2):
        pygame.draw.line(s, color, (r.x, y), (r.x, min(y + dash, r.bottom - radius)))
        pygame.draw.line(s, color, (r.right - 1, y), (r.right - 1, min(y + dash, r.bottom - radius)))
