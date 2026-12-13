"""Shared look for every nano-bot screen: palette, fonts and a few drawing
helpers (glows, panels, pills). One place so the menu, the match arena,
the editor and the tournament all read as the same game.

Visual direction: "bioluminescent tissue" — a dark, warm body interior
where the only bright things are the things that matter: your bots
(cyan), the rival's bots (amber), energy (green) and objectives (gold)."""

from __future__ import annotations

import math

import pygame

# --- palette -----------------------------------------------------------------

VOID = (9, 6, 12)            # outside the map / app background
BG = (16, 12, 20)            # screen background
PANEL = (24, 19, 30)         # side panels, bars
PANEL_HI = (34, 27, 42)      # raised cards, hovered rows
LINE = (52, 42, 62)          # hairlines and borders
TEXT = (236, 230, 240)
TEXT_DIM = (160, 148, 172)
TEXT_FAINT = (108, 98, 120)

ACCENT = (64, 214, 255)      # primary action — same cyan as Player 1
GOOD = (110, 240, 150)       # AZN energy
GOLD = (255, 206, 84)        # Habitas Points, winner
DANGER = (255, 92, 92)

# Players: cyan vs amber reads apart for every common colour-vision type and
# against both the warm tissue and the ivory bone.
PLAYER_COLORS = [(64, 214, 255), (255, 158, 48), (150, 255, 110), (230, 110, 255)]
PLAYER_NAMES = ["Cyan", "Amber", "Lime", "Violet"]


def player_color(owner: int) -> tuple[int, int, int]:
    return PLAYER_COLORS[owner % len(PLAYER_COLORS)]


def mix(a, b, t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def with_alpha(c, a: int) -> tuple[int, int, int, int]:
    return (c[0], c[1], c[2], max(0, min(255, int(a))))


# --- fonts -------------------------------------------------------------------

_FONT_CACHE: dict[tuple, "pygame.font.Font"] = {}
_FAMILIES = "inter,ubuntu,cantarell,dejavusans,sans"


def font(size: int, bold: bool = False, mono: bool = False) -> "pygame.font.Font":
    key = (size, bold, mono)
    f = _FONT_CACHE.get(key)
    if f is None:
        families = "dejavusansmono,ubuntumono,monospace" if mono else _FAMILIES
        f = pygame.font.SysFont(families, size, bold=bold)
        _FONT_CACHE[key] = f
    return f


def text(surface, s: str, pos, size: int = 14, color=TEXT, bold: bool = False,
         anchor: str = "topleft", mono: bool = False, alpha: int = 255) -> pygame.Rect:
    """Draw text; `anchor` is any pygame.Rect attribute name (center, midright…)."""
    img = font(size, bold, mono).render(s, True, color)
    if alpha < 255:
        img.set_alpha(alpha)
    r = img.get_rect(**{anchor: pos})
    surface.blit(img, r)
    return r


def ellipsize(s: str, size: int, max_w: int, bold: bool = False) -> str:
    f = font(size, bold)
    if f.size(s)[0] <= max_w:
        return s
    while s and f.size(s + "…")[0] > max_w:
        s = s[:-1]
    return s + "…"


# --- glows -------------------------------------------------------------------

_GLOW_CACHE: dict[tuple, "pygame.Surface"] = {}


def glow(radius: int, color, strength: float = 1.0) -> "pygame.Surface":
    """A soft radial glow, meant to be blitted with BLEND_RGB_ADD so
    overlapping glows brighten instead of covering each other."""
    radius = max(2, int(radius))
    key = (radius, tuple(color), round(strength, 2))
    surf = _GLOW_CACHE.get(key)
    if surf is None:
        surf = pygame.Surface((radius * 2, radius * 2))
        surf.fill((0, 0, 0))
        steps = min(radius, 24)
        for i in range(steps, 0, -1):
            t = i / steps                      # 1 at the edge, → 0 at the centre
            k = (1 - t) ** 2 * strength
            c = tuple(min(255, int(ch * k)) for ch in color)
            pygame.draw.circle(surf, c, (radius, radius), int(radius * t))
        if len(_GLOW_CACHE) > 600:
            _GLOW_CACHE.clear()
        _GLOW_CACHE[key] = surf
    return surf


def blit_glow(surface, center, radius: int, color, strength: float = 1.0) -> None:
    g = glow(radius, color, strength)
    surface.blit(g, (center[0] - g.get_width() // 2, center[1] - g.get_height() // 2),
                 special_flags=pygame.BLEND_RGB_ADD)


# --- panels / pills ----------------------------------------------------------

def panel(surface, rect, color=PANEL, border=LINE, radius: int = 10, alpha: int = 255) -> None:
    rect = pygame.Rect(rect)
    if alpha < 255:
        s = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(s, with_alpha(color, alpha), s.get_rect(), border_radius=radius)
        if border:
            pygame.draw.rect(s, with_alpha(border, min(255, alpha + 20)), s.get_rect(), 1, border_radius=radius)
        surface.blit(s, rect.topleft)
    else:
        pygame.draw.rect(surface, color, rect, border_radius=radius)
        if border:
            pygame.draw.rect(surface, border, rect, 1, border_radius=radius)


def pill(surface, s: str, pos, color, size: int = 11, anchor: str = "topleft",
         filled: bool = False) -> pygame.Rect:
    f = font(size, bold=True)
    w, h = f.size(s)
    r = pygame.Rect(0, 0, w + 14, h + 6)
    setattr(r, anchor, pos)
    if filled:
        pygame.draw.rect(surface, color, r, border_radius=r.height // 2)
        fg = BG
    else:
        pygame.draw.rect(surface, mix(BG, color, 0.18), r, border_radius=r.height // 2)
        pygame.draw.rect(surface, mix(BG, color, 0.55), r, 1, border_radius=r.height // 2)
        fg = color
    surface.blit(f.render(s, True, fg), (r.x + 7, r.y + 3))
    return r


def vignette(size: tuple[int, int], strength: int = 150) -> "pygame.Surface":
    """Dark edges, transparent centre — pulls the eye to the middle of the arena."""
    w, h = size
    small = pygame.Surface((64, 40), pygame.SRCALPHA)
    for y in range(40):
        for x in range(64):
            dx = (x - 31.5) / 32
            dy = (y - 19.5) / 20
            d = min(1.0, math.hypot(dx, dy))
            small.set_at((x, y), (0, 0, 0, int(strength * max(0.0, d - 0.45) / 0.55)))
    return pygame.transform.smoothscale(small, (max(1, w), max(1, h)))
