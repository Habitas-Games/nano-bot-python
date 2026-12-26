"""The Academy screen: the path of missions on the left, the selected
mission's briefing on the right (story, the idea, an example, the goals),
and one obvious action — Start mission.

Missions open in order (each needs a star on the one before), but a locked
one can still be started on purpose. The player's code lives in academy/;
Start creates it from the mission's starter and opens it in their editor
the first time."""

from __future__ import annotations

import os

import pygame

from nanobot.academy import progress
from nanobot.academy.missions import MISSIONS, ROOT
from nanobot.ui import theme as T
from nanobot.ui.academy import mission_ui as MU
from nanobot.ui.playback import lab
from nanobot.ui.playback.lab import wrap
from nanobot.ui.widgets import Button, draw_hover_tooltips

TOP_H = 64


class AcademyScreen:
    def __init__(self, screen_size: tuple[int, int]):
        self.screen_size = screen_size
        self.on_back = None             # callback()
        self.on_start = None            # callback(mission)
        self.toast = ""
        self._toast_t = 0.0
        self._confirm_reset = False
        self._rows: list[tuple[pygame.Rect, int]] = []
        self._vignette = None
        self.selected = self._first_unfinished()
        self._build()

    @property
    def modal(self):
        return None

    def _first_unfinished(self) -> int:
        for i, m in enumerate(MISSIONS):
            if progress.of(m.id)["stars"] == 0:
                return i
        return len(MISSIONS) - 1

    def resize(self, screen_size):
        self.screen_size = screen_size
        self._vignette = None
        self._build()

    def refresh(self) -> None:
        """Called when coming back from a mission: progress may have changed."""
        self._confirm_reset = False
        self._build()

    # ---------------------------------------------------------------- layout

    def _build(self):
        W, H = self.screen_size
        self.btn_back = Button((12, 14, 84, 36), "‹ Menu", on_click=self._back, tooltip="Back to the main menu (Esc)")
        self.list_rect = pygame.Rect(24, TOP_H + 12, 330, H - TOP_H - 36)
        self.brief_rect = pygame.Rect(self.list_rect.right + 20, TOP_H + 12,
                                      W - self.list_rect.right - 44, H - TOP_H - 36)
        b = self.brief_rect
        by = b.bottom - 24 - 46
        self.btn_start = Button((b.x + 28, by, 210, 46), "▶  Start mission", on_click=self._start,
                                tooltip="Opens the match; edit your file and save to try again (Enter)")
        self.btn_start.primary = True
        self.btn_open = Button((b.x + 28 + 220, by + 3, 150, 40), "Open my code", on_click=self._open_code,
                               tooltip="Open your file for this mission in your editor")
        self.btn_reset = Button((b.x + 28 + 380, by + 3, 130, 40), "Start over", on_click=self._reset,
                                tooltip="Replace your file with the mission's starting code")
        n = len(MISSIONS)
        row_h = min(62, (self.list_rect.height - 8) // n)
        self._row_h = row_h
        self._rows = [(pygame.Rect(self.list_rect.x, self.list_rect.y + 4 + i * row_h, self.list_rect.width, row_h - 4), i)
                      for i in range(n)]
        self._sync_buttons()

    def _sync_buttons(self):
        m = MISSIONS[self.selected]
        p = progress.of(m.id)
        locked = not progress.unlocked(MISSIONS, self.selected)
        exists = os.path.exists(m.work_path)
        self.btn_start.text = ("▶  Start anyway" if locked else
                               "▶  Play again" if p["stars"] else
                               "▶  Continue" if exists else "▶  Start mission")
        self.btn_open.enabled = exists
        self.btn_reset.enabled = exists
        self.btn_reset.text = "Click to confirm" if self._confirm_reset else "Start over"

    def _buttons(self):
        return [self.btn_back, self.btn_start, self.btn_open, self.btn_reset]

    # --------------------------------------------------------------- actions

    def _back(self):
        if self.on_back:
            self.on_back()

    def _select(self, i: int):
        self.selected = max(0, min(len(MISSIONS) - 1, i))
        self._confirm_reset = False
        self._sync_buttons()

    def _start(self):
        if self.on_start:
            self.on_start(MISSIONS[self.selected])

    def _open_code(self):
        m = MISSIONS[self.selected]
        m.ensure_work_file()
        err = lab.open_in_editor(m.work_path)
        self._flash(err or f"Opening {os.path.relpath(m.work_path, ROOT)}…")

    def _reset(self):
        m = MISSIONS[self.selected]
        if not self._confirm_reset:
            self._confirm_reset = True
            self._sync_buttons()
            return
        m.reset_work_file()
        self._confirm_reset = False
        self._sync_buttons()
        self._flash(f"{os.path.relpath(m.work_path, ROOT)} is back to the starting code.")

    def _flash(self, msg: str):
        self.toast = msg
        self._toast_t = 3.0

    # ---------------------------------------------------------------- events

    def update(self, dt: float):
        self._toast_t = max(0.0, self._toast_t - dt)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            k = event.key
            if k in (pygame.K_UP, pygame.K_k):
                return self._select(self.selected - 1)
            if k in (pygame.K_DOWN, pygame.K_j):
                return self._select(self.selected + 1)
            if k in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self._start()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for r, i in self._rows:
                if r.collidepoint(event.pos):
                    return self._select(i)
            if not self.btn_reset.rect.collidepoint(event.pos):
                if self._confirm_reset:
                    self._confirm_reset = False
                    self._sync_buttons()
        for b in self._buttons():
            if b.handle_event(event):
                return

    # --------------------------------------------------------------- drawing

    def draw(self, surface):
        W, H = self.screen_size
        surface.fill(T.BG)
        if self._vignette is None:
            self._vignette = T.vignette((W, H), 150)
        T.blit_glow(surface, (W * 0.7, H * 0.4), int(W * 0.45), (60, 22, 52), 0.5)
        surface.blit(self._vignette, (0, 0))

        T.text(surface, "Academy", (112, 12), size=24, color=T.TEXT, bold=True)
        T.text(surface, "Learn Python by programming nanobots — one idea per mission.", (112, 42), size=12,
               color=T.TEXT_DIM)
        earned, possible, passed = progress.totals(MISSIONS)
        r = T.text(surface, f"{earned} / {possible}", (W - 24, 22), size=18, color=T.GOLD, bold=True,
                   anchor="topright")
        MU.star(surface, (r.x - 16, r.centery), 9, True)
        T.text(surface, f"{passed} of {len(MISSIONS)} missions done", (W - 24, 44), size=11, color=T.TEXT_DIM,
               anchor="topright")

        self._draw_list(surface)
        self._draw_brief(surface)
        for b in self._buttons():
            b.draw(surface)
        if self._toast_t > 0 and self.toast:
            img = T.font(13).render(self.toast, True, T.TEXT)
            box = img.get_rect(midbottom=(W // 2, H - 20)).inflate(28, 16)
            T.panel(surface, box, color=T.PANEL_HI, border=T.LINE, radius=10)
            surface.blit(img, img.get_rect(center=box.center))
        draw_hover_tooltips(surface, self._buttons())

    def _draw_list(self, surface):
        mouse = pygame.mouse.get_pos()
        # The path: a line through every mission's circle.
        if self._rows:
            x = self._rows[0][0].x + 26
            pygame.draw.line(surface, T.LINE, (x, self._rows[0][0].centery), (x, self._rows[-1][0].centery), 2)
        for r, i in self._rows:
            m = MISSIONS[i]
            p = progress.of(m.id)
            locked = not progress.unlocked(MISSIONS, i)
            sel = i == self.selected
            if sel or r.collidepoint(mouse):
                T.panel(surface, r, color=T.PANEL_HI if sel else T.PANEL,
                        border=T.mix(T.PANEL, T.ACCENT, 0.6) if sel else T.LINE, radius=10)
            c = (r.x + 26, r.centery)
            col = T.GOLD if p["stars"] else (T.TEXT_FAINT if locked else T.ACCENT)
            rad = min(15, r.height // 2 - 2)
            pygame.draw.circle(surface, T.BG, c, rad + 3)
            if p["stars"]:
                pygame.draw.circle(surface, col, c, rad)
                T.text(surface, str(m.number), c, size=12, color=T.BG, bold=True, anchor="center")
            else:
                pygame.draw.circle(surface, T.PANEL, c, rad)
                pygame.draw.circle(surface, col, c, rad, 2)
                T.text(surface, str(m.number), c, size=12, color=col, bold=True, anchor="center")
            tc = T.TEXT_FAINT if locked else T.TEXT
            two_lines = r.height >= 40
            ty = r.centery - (17 if two_lines else 8)
            T.text(surface, T.ellipsize(m.title, 14, r.width - 140, True), (r.x + 54, ty), size=14, color=tc,
                   bold=True)
            if two_lines:
                T.text(surface, T.ellipsize(m.concept, 11, r.width - 140), (r.x + 54, ty + 19), size=11,
                       color=T.TEXT_FAINT if locked else T.TEXT_DIM)
            total = 1 + len(m.bonus)
            MU.stars(surface, (r.right - 14 - (total * 18 - 4), r.centery), p["stars"], total, r=7, gap=4)

    def _draw_brief(self, surface):
        b = self.brief_rect
        m = MISSIONS[self.selected]
        p = progress.of(m.id)
        locked = not progress.unlocked(MISSIONS, self.selected)
        T.panel(surface, b, color=T.PANEL, border=T.LINE, radius=16)
        x, w = b.x + 28, b.width - 56
        y = b.y + 24
        T.text(surface, f"MISSION {m.number} · {m.concept.upper()}", (x, y), size=11, color=T.ACCENT, bold=True)
        total = 1 + len(m.bonus)
        MU.stars(surface, (b.right - 28 - (total * 26 - 6), y + 8), p["stars"], total, r=10, gap=6)
        y += 20
        T.text(surface, m.title, (x, y), size=30, color=T.TEXT, bold=True)
        y += 44
        for ln in wrap(m.story, 14, w):
            T.text(surface, ln, (x, y), size=14, color=T.TEXT_DIM)
            y += 20
        if locked:
            y += 6
            T.text(surface, f"Finish mission {m.number - 1} to unlock this one — or start it anyway.", (x, y),
                   size=12, color=T.GOLD)
            y += 18
        y += 14
        T.text(surface, "The idea", (x, y), size=13, color=T.TEXT, bold=True)
        y += 22
        for ln in wrap(m.lesson, 13, w):
            T.text(surface, ln, (x, y), size=13, color=T.TEXT)
            y += 19
        y += 10
        code = m.example.split("\n")
        box = pygame.Rect(x, y, w, 20 + 19 * len(code))
        pygame.draw.rect(surface, T.VOID, box, border_radius=10)
        pygame.draw.rect(surface, T.LINE, box, 1, border_radius=10)
        for i, ln in enumerate(code):
            col = T.TEXT_FAINT if ln.lstrip().startswith("#") else T.GOOD
            T.text(surface, T.ellipsize(ln, 13, w - 28), (x + 14, box.y + 10 + 19 * i), size=13, color=col, mono=True)
        y = box.bottom + 18
        T.text(surface, "Goals", (x, y), size=13, color=T.TEXT, bold=True)
        T.text(surface, "the box passes the mission · each star is a bonus", (x + 54, y + 1), size=11,
               color=T.TEXT_FAINT)
        y += 24
        bottom = self.btn_start.rect.y - 34
        for i, g in enumerate(m.required + m.bonus):
            if y > bottom:
                break
            bonus = i >= len(m.required)
            MU.check(surface, (x, y + 1), False, bonus)
            T.text(surface, T.ellipsize(g.text, 13, w - 30), (x + 24, y), size=13,
                   color=T.TEXT if not bonus else T.TEXT_DIM)
            y += 23
        rel = os.path.relpath(m.work_path, ROOT)
        if p["attempts"]:
            info = f"Your file: {rel} · {p['attempts']} run{'s' if p['attempts'] != 1 else ''}"
        elif os.path.exists(m.work_path):
            info = f"Your file: {rel}"
        else:
            info = f"Start creates {rel} and opens it in your editor."
        T.text(surface, T.ellipsize(info, 11, w), (x, self.btn_start.rect.y - 24), size=11, color=T.TEXT_FAINT)
