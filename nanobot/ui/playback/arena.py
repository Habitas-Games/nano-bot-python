"""The match arena: everything drawn inside the map area of the match
screen. Purely presentation: it reads MapData and replay frames, and
never changes what happened in the match.

  * terrain   — baked once per zoom level: soft-blended tissue densities,
                cell membranes, rounded ivory bone, bloodstream channels,
                the players' injection zones.
  * live      — drawn every frame: flowing blood cells, energy nodes,
                Habitas beacons, white cells, bots gliding between cells
                with trails, and short-lived effects (shots, explosions,
                builds, energy pickups, "+points" pop-ups).

World coordinates are in cells (floats); `cs` is pixels per cell and
`origin` is the screen position of cell (0, 0)."""

from __future__ import annotations

import math
import random

import pygame

from nanobot.core.map_data import Density, MapData, StreamDir
from nanobot.ui import theme as T

# --- terrain palette ---------------------------------------------------------

TISSUE = {
    Density.LOW: (76, 30, 46),
    Density.MEDIUM: (60, 27, 70),
    Density.HIGH: (40, 19, 54),
    Density.BONE: (30, 18, 26),
}
MEMBRANE = {
    Density.LOW: (104, 46, 64),
    Density.MEDIUM: (88, 46, 102),
    Density.HIGH: (66, 36, 86),
}
STREAM = (128, 20, 38)
STREAM_EDGE = (168, 42, 62)
BONE = (214, 200, 174)
BONE_SHADE = (176, 160, 134)
BONE_PORE = (150, 132, 108)
BONE_SHADOW = (14, 8, 14)

DIRS = {
    StreamDir.NORTH: (0, -1), StreamDir.SOUTH: (0, 1),
    StreamDir.EAST: (1, 0), StreamDir.WEST: (-1, 0),
}

MAX_BAKE_CS = 40          # above this the baked terrain is upscaled
MAX_PARTICLES = 900


def _aacircle(surface, color, center, r, width=0):
    if hasattr(pygame.draw, "aacircle"):
        pygame.draw.aacircle(surface, color, center, r, width)
    else:
        pygame.draw.circle(surface, color, center, r, width)


# --- terrain -----------------------------------------------------------------

def bake_terrain(m: MapData, cs: int, zones: bool = True) -> pygame.Surface:
    """Render the static map at `cs` pixels per cell (`zones=False` leaves
    out the injection zones, for the editor, which draws its own)."""
    W, H = m.width, m.height
    rng = random.Random(f"{m.map_name}:{W}x{H}")

    # 1. Base colour, one pixel per cell, smooth-scaled up: neighbouring
    #    densities blend into each other like real tissue instead of
    #    meeting at hard square edges.
    small = pygame.Surface((W, H))
    for y in range(H):
        for x in range(W):
            c = m.get_cell(x, y)
            col = STREAM if c["stream_dir"] != StreamDir.NONE else TISSUE[c["density"]]
            small.set_at((x, y), col)
    big = pygame.transform.smoothscale(small, (W * 2, H * 2))
    surf = pygame.transform.smoothscale(big, (W * cs, H * cs))

    # 2. Texture: loose cells in soft tissue, packed cells in medium,
    #    fibres in dense tissue.
    for y in range(H):
        for x in range(W):
            c = m.get_cell(x, y)
            d = c["density"]
            if d == Density.BONE or c["stream_dir"] != StreamDir.NONE:
                continue
            ox, oy = x * cs, y * cs
            col = MEMBRANE[d]
            if d == Density.LOW:
                for _ in range(2):
                    r = max(2, int(cs * rng.uniform(0.28, 0.46)))
                    cx, cy = ox + rng.uniform(0, cs), oy + rng.uniform(0, cs)
                    pygame.draw.circle(surf, col, (cx, cy), r, 1)
                    if rng.random() < 0.5:
                        pygame.draw.circle(surf, col, (cx + rng.uniform(-1, 1), cy), max(1, cs // 10))
            elif d == Density.MEDIUM:
                for _ in range(3):
                    r = max(2, int(cs * rng.uniform(0.18, 0.28)))
                    cx, cy = ox + rng.uniform(0, cs), oy + rng.uniform(0, cs)
                    pygame.draw.circle(surf, col, (cx, cy), r, 1)
                    pygame.draw.circle(surf, col, (cx, cy), max(1, cs // 12))
            else:
                for _ in range(2):
                    a = rng.uniform(0.5, 1.1)
                    sx, sy = ox + rng.uniform(0, cs), oy + rng.uniform(0, cs)
                    pygame.draw.line(surf, col, (sx, sy),
                                     (sx + math.cos(a) * cs * 0.8, sy + math.sin(a) * cs * 0.8), max(1, cs // 12))

    # 3. Bloodstream: faint chevrons so the direction reads even paused.
    for y in range(H):
        for x in range(W):
            c = m.get_cell(x, y)
            sd = c["stream_dir"]
            if sd == StreamDir.NONE or (x + y) % 2:
                continue
            dx, dy = DIRS[sd]
            cx, cy = x * cs + cs / 2, y * cs + cs / 2
            k = cs * 0.22
            tip = (cx + dx * k, cy + dy * k)
            px, py = -dy * k, dx * k
            back = (cx - dx * k * 0.4, cy - dy * k * 0.4)
            pygame.draw.lines(surf, STREAM_EDGE, False,
                              [(back[0] + px, back[1] + py), tip, (back[0] - px, back[1] - py)], max(1, cs // 10))

    # 4. Bone: rounded ivory masses with a drop shadow and pores.
    bone = [[m.get_cell(x, y)["density"] == Density.BONE for x in range(W)] for y in range(H)]

    def bone_shapes(color, dy: float, shrink: float) -> None:
        r = cs * (0.6 - shrink)
        for y in range(H):
            for x in range(W):
                if not bone[y][x]:
                    continue
                cx, cy = x * cs + cs / 2, y * cs + cs / 2 + dy
                pygame.draw.circle(surf, color, (cx, cy), r)
                if x + 1 < W and bone[y][x + 1]:
                    pygame.draw.rect(surf, color, (cx, cy - r, cs, 2 * r))
                if y + 1 < H and bone[y + 1][x]:
                    pygame.draw.rect(surf, color, (cx - r, cy, 2 * r, cs))
                if x + 1 < W and y + 1 < H and bone[y][x + 1] and bone[y + 1][x] and bone[y + 1][x + 1]:
                    pygame.draw.rect(surf, color, (cx, cy, cs, cs))

    bone_shapes(BONE_SHADOW, cs * 0.16, -0.04)
    bone_shapes(BONE_SHADE, 0, 0)
    bone_shapes(BONE, -cs * 0.08, 0.08)
    for y in range(H):
        for x in range(W):
            if bone[y][x] and rng.random() < 0.55:
                pygame.draw.circle(surf, BONE_PORE,
                                   (x * cs + rng.uniform(cs * 0.2, cs * 0.8), y * cs + rng.uniform(cs * 0.2, cs * 0.7)),
                                   max(1, int(cs * rng.uniform(0.05, 0.1))))

    # 5. Injection zones: where each player's swarm enters the body.
    overlay = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    for zone in (m.injection_zones if zones else []):
        x, y, w, h = zone["rect"]
        col = T.player_color(zone["player"])
        r = pygame.Rect(x * cs, y * cs, w * cs, h * cs)
        pygame.draw.rect(overlay, T.with_alpha(col, 34), r, border_radius=max(2, cs // 2))
        pygame.draw.rect(overlay, T.with_alpha(col, 150), r, max(1, cs // 10), border_radius=max(2, cs // 2))
    surf.blit(overlay, (0, 0))
    return surf.convert() if pygame.display.get_init() and pygame.display.get_surface() else surf


# --- particles ---------------------------------------------------------------

class Particle:
    __slots__ = ("kind", "x", "y", "vx", "vy", "age", "life", "color", "size", "data")

    def __init__(self, kind, x, y, vx=0.0, vy=0.0, life=0.6, color=(255, 255, 255), size=1.0, data=None):
        self.kind, self.x, self.y, self.vx, self.vy = kind, x, y, vx, vy
        self.age, self.life, self.color, self.size, self.data = 0.0, life, color, size, data


class Arena:
    def __init__(self):
        self.map: MapData | None = None
        self._terrain: pygame.Surface | None = None
        self._terrain_cs = 0
        self._scaled: pygame.Surface | None = None
        self._scaled_cs = -1.0
        self._streams: list[tuple[int, int, int, int, float]] = []
        self.particles: list[Particle] = []
        self.shake = 0.0
        self.clock = 0.0

    # -- map ---------------------------------------------------------------

    def set_map(self, m: MapData) -> None:
        self.map = m
        self._terrain = None
        self._scaled = None
        self.particles.clear()
        rng = random.Random(7)
        self._streams = []
        for y in range(m.height):
            for x in range(m.width):
                sd = m.get_cell(x, y)["stream_dir"]
                if sd != StreamDir.NONE:
                    dx, dy = DIRS[sd]
                    for _ in range(2):
                        self._streams.append((x, y, dx, dy, rng.random()))

    def _terrain_at(self, cs: float) -> pygame.Surface:
        bake = max(4, min(MAX_BAKE_CS, int(round(cs))))
        if self._terrain is None or self._terrain_cs != bake:
            self._terrain = bake_terrain(self.map, bake)
            self._terrain_cs = bake
            self._scaled = None
        if self._scaled is None or abs(self._scaled_cs - cs) > 1e-6:
            size = (max(1, round(self.map.width * cs)), max(1, round(self.map.height * cs)))
            if size == self._terrain.get_size():
                self._scaled = self._terrain
            else:
                self._scaled = pygame.transform.smoothscale(self._terrain, size)
            self._scaled_cs = cs
        return self._scaled

    # -- per-frame ---------------------------------------------------------

    def update(self, dt: float) -> None:
        self.clock += dt
        self.shake = max(0.0, self.shake - dt * 3.0)
        alive = []
        for p in self.particles:
            p.age += dt
            if p.age >= p.life:
                continue
            if p.kind == "mote" and p.data is not None:
                pass  # homing motes are positioned from data at draw time
            else:
                p.x += p.vx * dt
                p.y += p.vy * dt
                p.vx *= 0.92
                p.vy *= 0.92
            alive.append(p)
        self.particles = alive[-MAX_PARTICLES:]

    def shake_offset(self) -> tuple[int, int]:
        if self.shake <= 0:
            return (0, 0)
        a = self.shake * 6
        return (int(math.sin(self.clock * 71) * a), int(math.cos(self.clock * 53) * a))

    # -- effects (called by the viewer when a new turn is shown) -----------

    def burst(self, x, y, color, n=16, speed=3.0, life=0.7, size=1.0):
        for _ in range(n):
            a = random.uniform(0, math.tau)
            s = random.uniform(0.3, 1.0) * speed
            self.particles.append(Particle("spark", x, y, math.cos(a) * s, math.sin(a) * s,
                                           random.uniform(life * 0.5, life), color, size))

    def ring(self, x, y, color, life=0.6, size=1.6):
        self.particles.append(Particle("ring", x, y, life=life, color=color, size=size))

    def shot(self, x0, y0, x1, y1, color, blocked=False):
        self.particles.append(Particle("shot", x0, y0, life=0.28 if not blocked else 0.2,
                                       color=color, data=(x1, y1, blocked)))

    def mote(self, x0, y0, x1, y1, color, life=0.5):
        self.particles.append(Particle("mote", x0, y0, life=life, color=color, data=(x0, y0, x1, y1)))

    def popup(self, x, y, s: str, color):
        self.particles.append(Particle("text", x, y, 0, -1.2, life=1.1, color=color, data=s))

    def explode(self, x, y, color):
        self.burst(x, y, color, n=22, speed=4.5, life=0.8, size=1.3)
        self.burst(x, y, (255, 240, 220), n=8, speed=2.5, life=0.4, size=0.9)
        self.ring(x, y, color, life=0.55, size=2.4)
        self.shake = min(1.0, self.shake + 0.6)

    # -- drawing -----------------------------------------------------------

    def draw_terrain(self, surface, origin, cs) -> pygame.Rect:
        terrain = self._terrain_at(cs)
        rect = terrain.get_rect(topleft=(round(origin[0]), round(origin[1])))
        # A faint rim of light around the tissue, then the tissue itself.
        T.panel(surface, rect.inflate(6, 6), color=T.VOID, border=T.LINE, radius=6)
        surface.blit(terrain, rect)
        return rect

    def draw_streams(self, surface, origin, cs, speed: float, clip: pygame.Rect) -> None:
        """Red blood cells drifting along the bloodstream channels."""
        if cs < 5:
            return
        ox, oy = origin
        r = max(1.5, cs * 0.17)
        flow = self.clock * 0.55 * max(0.5, min(speed, 3.0))
        for x, y, dx, dy, phase in self._streams:
            t = (phase + flow) % 1.0
            px = ox + (x + 0.5 + dx * (t - 0.5)) * cs + (-dy) * (phase - 0.5) * cs * 0.5
            py = oy + (y + 0.5 + dy * (t - 0.5)) * cs + dx * (phase - 0.5) * cs * 0.5
            if not clip.collidepoint(px, py):
                continue
            pygame.draw.ellipse(surface, (214, 58, 72),
                                (px - r * (1.3 if dx else 0.9), py - r * (0.9 if dx else 1.3),
                                 r * (2.6 if dx else 1.8), r * (1.8 if dx else 2.6)))
            pygame.draw.circle(surface, (150, 26, 44), (px, py), max(1, r * 0.45))

    def _draw_secret(self, surface, c, cs, color) -> None:
        """v0.0.52: a hidden node or point nobody has found yet — a faint
        dotted ring with a question mark, so a spectator knows it's there."""
        r = cs * 0.62
        for i in range(10):
            a = self.clock * 0.4 + i * math.tau / 10
            pygame.draw.circle(surface, T.mix(T.BG, color, 0.55), (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r),
                               max(1, cs * 0.06))
        f = T.font(max(9, int(cs * 0.8)), bold=True)
        img = f.render("?", True, T.mix(T.BG, color, 0.7))
        surface.blit(img, img.get_rect(center=(int(c[0]), int(c[1]))))

    def draw_azn(self, surface, origin, cs, nodes) -> None:
        ox, oy = origin
        for n in nodes:
            x, y = n["pos"]
            c = (ox + (x + 0.5) * cs, oy + (y + 0.5) * cs)
            if n.get("hidden") and not n.get("found"):
                self._draw_secret(surface, c, cs, T.GOOD)
                continue
            qty = n["qty"]
            if qty <= 0:
                _aacircle(surface, (70, 110, 84), c, max(2, cs * 0.25), 1)
                continue
            pulse = 0.85 + 0.15 * math.sin(self.clock * 3 + x * 0.7 + y)
            rad = cs * (0.22 + 0.12 * min(1.0, math.sqrt(qty / 60)))
            T.blit_glow(surface, c, int(cs * 1.4 * pulse), T.GOOD, 0.55)
            pygame.draw.circle(surface, (60, 170, 96), c, max(2, rad * 1.15))
            pygame.draw.circle(surface, T.GOOD, c, max(2, rad))
            pygame.draw.circle(surface, (220, 255, 230), (c[0] - rad * 0.3, c[1] - rad * 0.3), max(1, rad * 0.35))
            for i in range(3):
                a = self.clock * 1.6 + i * math.tau / 3 + x
                d = cs * 0.48
                pygame.draw.circle(surface, (170, 255, 200), (c[0] + math.cos(a) * d, c[1] + math.sin(a) * d * 0.7),
                                   max(1, cs * 0.06))

    def draw_habitas(self, surface, origin, cs, points) -> None:
        ox, oy = origin
        for hp in points:
            x, y = hp["pos"]
            c = (ox + (x + 0.5) * cs, oy + (y + 0.5) * cs)
            if hp.get("hidden") and not hp.get("found"):
                self._draw_secret(surface, c, cs, T.GOLD)
                continue
            owner = hp["owner"]
            col = T.player_color(owner) if owner >= 0 else T.GOLD
            pulse = (self.clock * 0.8 + x * 0.13) % 1.0
            T.blit_glow(surface, c, int(cs * (2.2 if owner >= 0 else 1.6)), col, 0.7)
            # Expanding pulse ring: owned points "broadcast".
            if owner >= 0:
                rr = cs * (0.6 + pulse * 1.6)
                s = pygame.Surface((rr * 2 + 4, rr * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(s, T.with_alpha(col, 200 * (1 - pulse)), (rr + 2, rr + 2), rr, max(1, int(cs * 0.08)))
                surface.blit(s, (c[0] - rr - 2, c[1] - rr - 2))
            # Rotating diamond.
            a = self.clock * (1.2 if owner >= 0 else 0.5)
            k = cs * 0.55
            pts = [(c[0] + math.cos(a + i * math.pi / 2) * k, c[1] + math.sin(a + i * math.pi / 2) * k) for i in range(4)]
            pygame.draw.polygon(surface, T.mix(col, (0, 0, 0), 0.55), pts)
            pygame.draw.polygon(surface, col, pts, max(1, int(cs * 0.1)))
            pygame.draw.circle(surface, T.mix(col, (255, 255, 255), 0.5), c, max(1, cs * 0.14))

    def draw_hazards(self, surface, origin, cs, hazards) -> None:
        """White cells: wobbling amoeba blobs with a nucleus."""
        ox, oy = origin
        for h in hazards:
            if not h.get("alive", True):
                continue
            x, y = h["pos"]
            c = (ox + (x + 0.5) * cs, oy + (y + 0.5) * cs)
            T.blit_glow(surface, c, int(cs * 1.6), (180, 190, 230), 0.45)
            pts = []
            n = 14
            for i in range(n):
                a = i * math.tau / n
                wob = 1 + 0.13 * math.sin(self.clock * 3.1 + i * 1.9 + h["id"]) + 0.08 * math.sin(self.clock * 5 + i * 3.3)
                pts.append((c[0] + math.cos(a) * cs * 0.62 * wob, c[1] + math.sin(a) * cs * 0.62 * wob))
            pygame.draw.polygon(surface, (214, 220, 240), pts)
            pygame.draw.polygon(surface, (250, 252, 255), pts, max(1, int(cs * 0.07)))
            pygame.draw.circle(surface, (150, 140, 200), (c[0] + cs * 0.08, c[1] - cs * 0.05), max(2, cs * 0.24))
            pygame.draw.circle(surface, (110, 96, 170), (c[0] + cs * 0.12, c[1] - cs * 0.02), max(1, cs * 0.1))

    def draw_trail(self, surface, pts, color, cs) -> None:
        if len(pts) < 2:
            return
        n = len(pts)
        for i in range(n - 1):
            t = (i + 1) / n
            pygame.draw.line(surface, T.mix(T.BG, color, 0.15 + 0.55 * t), pts[i], pts[i + 1],
                             max(1, int(cs * 0.16 * t)))

    def draw_bot(self, surface, c, cs, bot: dict, heading, selected: bool, max_hp: int, capacity: int) -> None:
        col = T.player_color(bot["owner"])
        typ = bot["type"]
        size = max(5.0, cs * 0.6)
        dark = T.mix(col, (6, 6, 10), 0.72)
        T.blit_glow(surface, c, int(max(9, cs * 1.5)), col, 0.85)
        if selected:
            rr = size * 1.9 + math.sin(self.clock * 6) * 1.5
            _aacircle(surface, (255, 255, 255), c, rr, 2)
        hx, hy = heading
        cx, cy = c

        def poly(points, fill=dark, edge=col, w=2):
            pygame.draw.polygon(surface, fill, points)
            pygame.draw.polygon(surface, edge, points, max(1, w))

        w = max(1, int(cs * 0.09))
        if typ == "NanoAI":
            k = size * 1.25
            pts = [(cx + math.cos(a) * k, cy + math.sin(a) * k) for a in (i * math.pi / 3 + math.pi / 6 for i in range(6))]
            poly(pts, w=w + 1)
            pygame.draw.circle(surface, col, c, max(2, k * 0.42))
            pygame.draw.circle(surface, (255, 255, 255), (cx + hx * k * 0.15, cy + hy * k * 0.15), max(1, k * 0.18))
        elif typ == "NanoExplorer":
            k = size * 1.1
            px, py = -hy, hx
            pts = [(cx + hx * k, cy + hy * k), (cx - hx * k * 0.7 + px * k * 0.75, cy - hy * k * 0.7 + py * k * 0.75),
                   (cx - hx * k * 0.3, cy - hy * k * 0.3), (cx - hx * k * 0.7 - px * k * 0.75, cy - hy * k * 0.7 - py * k * 0.75)]
            poly(pts, w=w)
        elif typ == "NanoCollector":
            k = size
            for i in range(3):
                a = self.clock * 2 + i * math.tau / 3
                pygame.draw.line(surface, col, c, (cx + math.cos(a) * k * 1.35, cy + math.sin(a) * k * 1.35), w)
            pygame.draw.circle(surface, dark, c, k)
            pygame.draw.circle(surface, col, c, k, w)
        elif typ == "NanoContainer":
            k = size * 1.05
            r = pygame.Rect(0, 0, k * 2, k * 1.5)
            r.center = c
            pygame.draw.rect(surface, dark, r, border_radius=int(k * 0.5))
            pygame.draw.rect(surface, col, r, w, border_radius=int(k * 0.5))
        elif typ == "NanoNeedle":
            k = size * 1.5
            pts = [(cx, cy - k), (cx + k * 0.45, cy), (cx, cy + k * 0.7), (cx - k * 0.45, cy)]
            poly(pts, w=w)
            pygame.draw.circle(surface, col, (cx, cy - k * 0.15), max(1, k * 0.16))
        elif typ == "NanoIPCreator":
            k = size * 1.05
            pygame.draw.circle(surface, dark, c, k)
            pygame.draw.circle(surface, col, c, k, w)
            pygame.draw.line(surface, col, (cx - k * 0.55, cy), (cx + k * 0.55, cy), w)
            pygame.draw.line(surface, col, (cx, cy - k * 0.55), (cx, cy + k * 0.55), w)
        elif typ == "NanoBlocker":
            k = size * 1.15
            pts = [(cx + math.cos(a) * k, cy + math.sin(a) * k) for a in (i * math.pi / 4 + math.pi / 8 for i in range(8))]
            poly(pts, w=w + 1)
        elif typ == "NanoWall":
            k = size * 1.15
            r = pygame.Rect(0, 0, k * 2, k * 2)
            r.center = c
            pygame.draw.rect(surface, dark, r, border_radius=2)
            pygame.draw.rect(surface, col, r, w + 1, border_radius=2)
            pygame.draw.line(surface, col, r.topleft, r.bottomright, w)
        else:
            pygame.draw.circle(surface, dark, c, size)
            pygame.draw.circle(surface, col, c, size, w)

        # Cargo: a green arc that fills with carried AZN.
        if capacity > 0 and bot.get("azn", 0) > 0 and cs >= 8:
            frac = min(1.0, bot["azn"] / capacity)
            r = pygame.Rect(0, 0, size * 3.0, size * 3.0)
            r.center = c
            pygame.draw.arc(surface, T.GOOD, r, math.pi / 2, math.pi / 2 + frac * math.tau, max(1, int(cs * 0.11)))
        # Damage: a short red/green health bar under hurt bots.
        if max_hp > 0 and bot["hp"] < max_hp and cs >= 7:
            frac = max(0.0, bot["hp"] / max_hp)
            bw = cs * 0.9
            bar = pygame.Rect(cx - bw / 2, cy + size * 1.55, bw, max(2, cs * 0.1))
            pygame.draw.rect(surface, (40, 10, 14), bar)
            pygame.draw.rect(surface, T.mix(T.DANGER, T.GOOD, frac), (bar.x, bar.y, bar.w * frac, bar.h))

    def draw_particles(self, surface, origin, cs) -> None:
        ox, oy = origin
        for p in self.particles:
            t = p.age / p.life
            if p.kind == "spark":
                c = (ox + (p.x + 0.5) * cs, oy + (p.y + 0.5) * cs)
                r = max(1, cs * 0.12 * p.size * (1 - t))
                T.blit_glow(surface, c, int(max(3, cs * 0.5 * p.size * (1 - t))), p.color, 0.9)
                pygame.draw.circle(surface, T.mix(p.color, (255, 255, 255), 0.5), c, r)
            elif p.kind == "ring":
                c = (ox + (p.x + 0.5) * cs, oy + (p.y + 0.5) * cs)
                rr = cs * p.size * (0.2 + t)
                s = pygame.Surface((rr * 2 + 6, rr * 2 + 6), pygame.SRCALPHA)
                pygame.draw.circle(s, T.with_alpha(p.color, 230 * (1 - t)), (rr + 3, rr + 3), rr, max(1, int(cs * 0.14 * (1 - t) + 1)))
                surface.blit(s, (c[0] - rr - 3, c[1] - rr - 3))
            elif p.kind == "shot":
                x1, y1, blocked = p.data
                a = (ox + (p.x + 0.5) * cs, oy + (p.y + 0.5) * cs)
                b = (ox + (x1 + 0.5) * cs, oy + (y1 + 0.5) * cs)
                col = (130, 130, 140) if blocked else T.mix(p.color, (255, 255, 255), 0.35)
                fade = 1 - t
                pygame.draw.line(surface, T.mix((0, 0, 0), col, fade), a, b, max(1, int(cs * 0.14 * fade + 1)))
                if not blocked:
                    T.blit_glow(surface, b, int(cs * 0.9 * fade + 3), p.color, 0.9)
            elif p.kind == "mote":
                x0, y0, x1, y1 = p.data
                e = t * t * (3 - 2 * t)
                arc = math.sin(t * math.pi) * 0.6
                x = x0 + (x1 - x0) * e
                y = y0 + (y1 - y0) * e - arc
                c = (ox + (x + 0.5) * cs, oy + (y + 0.5) * cs)
                T.blit_glow(surface, c, int(max(3, cs * 0.45)), p.color, 0.9)
                pygame.draw.circle(surface, (230, 255, 236), c, max(1, cs * 0.08))
            elif p.kind == "text":
                c = (ox + (p.x + 0.5) * cs, oy + (p.y + 0.5) * cs)
                alpha = 255 if t < 0.6 else int(255 * (1 - (t - 0.6) / 0.4))
                T.text(surface, p.data, (c[0] + 1, c[1] + 1), size=max(11, int(cs * 0.75)), color=(0, 0, 0),
                       bold=True, anchor="center", alpha=alpha)
                T.text(surface, p.data, c, size=max(11, int(cs * 0.75)), color=p.color, bold=True,
                       anchor="center", alpha=alpha)
