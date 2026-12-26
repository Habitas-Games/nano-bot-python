"""Main menu: the first thing a player sees, so it should feel alive.

A slow drifting background of blood cells and two tiny swarms (cyan and
amber) circling each other, the title, and one obvious action — Play —
with everything else as quieter secondary buttons. Enter starts Play.

Play opens the match screen's "New match" card, pre-filled with the last
matchup (or a lively default on first run); "Watch last match" reopens
replays/last_match.json when there is one."""

from __future__ import annotations

import math
import os
import random
import webbrowser

import pygame

from nanobot.ui import theme as T
from nanobot.ui.widgets import Button, draw_hover_tooltips

_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
GUIDE_PATH = os.path.join(_ROOT, "docs", "participant_guide.html")
LAST_MATCH = os.path.join(_ROOT, "replays", "last_match.json")


class MainMenu:
    def __init__(self, screen_size: tuple[int, int]):
        self.screen_size = screen_size
        self.on_open_editor = None      # callback()
        self.on_open_playback = None    # callback(replay_path: str | None)
        self.on_open_tournament = None  # callback()
        self.on_open_academy = None     # callback()
        self.on_quit = None             # callback()
        self.t = 0.0
        rng = random.Random(3)
        self._cells = [(rng.random(), rng.random(), rng.uniform(0.3, 1.0), rng.uniform(0, math.tau))
                       for _ in range(34)]
        self._swarm = [(rng.uniform(0, math.tau), rng.uniform(0.6, 1.0), rng.uniform(0.7, 1.3)) for _ in range(14)]
        self._vignette = None
        self._build_buttons()

    def resize(self, screen_size):
        self.screen_size = screen_size
        self._vignette = None
        self._build_buttons()

    def _build_buttons(self):
        W, H = self.screen_size
        cx = W // 2
        y = int(H * 0.47)
        self.btn_play = Button((cx - 130, y, 260, 56), "▶   Play", on_click=self._play,
                               tooltip="Pick a map and two strategies, then watch them fight (Enter)")
        self.btn_play.primary = True
        y += 56 + 14
        self.btn_academy = Button((cx - 130, y, 260, 44), "Academy · learn to code", on_click=self._open_academy,
                                  tooltip="Eleven missions that teach Python, one idea at a time (A)")
        y += 44 + 14
        half = (260 - 10) // 2
        self.btn_watch = Button((cx - 130, y, half, 40), "Watch last", on_click=self._watch_last,
                                tooltip="Replay the last match you played")
        self.btn_tournament = Button((cx - 130 + half + 10, y, half, 40), "Tournament", on_click=self._open_tournament)
        y += 40 + 10
        self.btn_editor = Button((cx - 130, y, half, 40), "Map editor", on_click=self._open_editor)
        self.btn_guide = Button((cx - 130 + half + 10, y, half, 40), "Guide", on_click=self._open_guide,
                                tooltip="Opens the participant guide in your browser")
        y += 40 + 10
        self.btn_quit = Button((cx - 130, y, 260, 36), "Quit", on_click=self._quit)
        self.buttons = [self.btn_play, self.btn_academy, self.btn_watch, self.btn_tournament,
                        self.btn_editor, self.btn_guide, self.btn_quit]

    def update(self, dt: float):
        self.t += dt
        self.btn_watch.enabled = os.path.exists(LAST_MATCH)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._play()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_a:
            self._open_academy()
            return
        for btn in self.buttons:
            btn.handle_event(event)

    # --- drawing

    def draw(self, surface):
        W, H = self.screen_size
        t = self.t
        surface.fill(T.BG)

        # Drifting blood cells, at three depths.
        for fx, fy, depth, ph in self._cells:
            x = (fx * (W + 200) + t * 14 * depth) % (W + 200) - 100
            y = fy * H + math.sin(t * 0.3 + ph) * 18 * depth
            r = int(14 + 34 * depth)
            T.blit_glow(surface, (x, y), r * 2, (110, 26, 48), 0.35 * depth)
            col = T.mix(T.BG, (150, 34, 58), 0.25 + 0.4 * depth)
            pygame.draw.ellipse(surface, col, (x - r, y - r * 0.62, r * 2, r * 1.24))
            pygame.draw.ellipse(surface, T.mix(col, T.BG, 0.45), (x - r * 0.45, y - r * 0.26, r * 0.9, r * 0.52))

        # Two swarms circling each other around the title.
        cx, cy = W // 2, int(H * 0.30)
        for side in (0, 1):
            col = T.player_color(side)
            for a0, rad, spd in self._swarm:
                a = a0 + t * spd * (1 if side == 0 else -1)
                ox = math.cos(t * 0.35 + side * math.pi) * W * 0.18
                oy = math.sin(t * 0.35 + side * math.pi) * 40
                px = cx + ox + math.cos(a) * 60 * rad
                py = cy + oy + math.sin(a) * 30 * rad
                T.blit_glow(surface, (px, py), 12, col, 0.9)
                pygame.draw.circle(surface, T.mix(col, (255, 255, 255), 0.4), (px, py), 2)

        if self._vignette is None:
            self._vignette = T.vignette((W, H), 190)
        surface.blit(self._vignette, (0, 0))

        T.blit_glow(surface, (cx, cy), 260, (90, 30, 70), 0.6)
        T.text(surface, "nano-bot", (cx + 3, cy + 4), size=96, color=(0, 0, 0), bold=True, anchor="center", alpha=140)
        T.text(surface, "nano-bot", (cx, cy), size=96, color=T.TEXT, bold=True, anchor="center")
        T.text(surface, "Program a swarm. Send it into the body. Outscore the rival.",
               (cx, cy + 66), size=16, color=T.TEXT_DIM, anchor="center")

        for btn in self.buttons:
            btn.draw(surface)
        T.text(surface, "Enter to play · A for the Academy · Esc comes back here from any screen", (cx, H - 26), size=11,
               color=T.TEXT_FAINT, anchor="center")
        draw_hover_tooltips(surface, self.buttons)

    # --- actions

    def _play(self):
        if self.on_open_playback:
            self.on_open_playback(None)

    def _watch_last(self):
        if self.on_open_playback and os.path.exists(LAST_MATCH):
            self.on_open_playback(LAST_MATCH)

    def _open_editor(self):
        if self.on_open_editor:
            self.on_open_editor()

    def _open_tournament(self):
        if self.on_open_tournament:
            self.on_open_tournament()

    def _open_academy(self):
        if self.on_open_academy:
            self.on_open_academy()

    def _open_guide(self):
        try:
            webbrowser.open("file://" + GUIDE_PATH)
        except Exception as e:
            print(f"Could not open guide: {e}")

    def _quit(self):
        if self.on_quit:
            self.on_quit()
