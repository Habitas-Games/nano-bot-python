"""All drawing for the map editor canvas.

The map is drawn with the match screen's own art (arena.bake_terrain for
the tissue, Arena.draw_azn / draw_habitas / draw_hazards for the markers),
so what you build is exactly what you'll watch. On top of that come the
editing aids the match doesn't need: a faint grid, an arrow on every
bloodstream cell, zone outlines with their owner's name, patrol routes,
selection rings and the brush cursor."""

from __future__ import annotations

import math

import pygame

from nanobot.core.map_data import Density, MapData, StreamDir
from nanobot.ui import theme as T

CELL_SIZE = 16
BAKE_CS = 24          # tissue is baked once at this cell size, then scaled
LIVE_REBAKE_S = 0.12  # while a brush stroke is in progress, rebake at most this often


class MapCanvasRenderer:
    def __init__(self):
        from nanobot.ui.playback.arena import Arena
        self.arena = Arena()
        self._bake = None
        self._bake_sig = None
        self._bake_scaled = None
        self._last_bake_t = -1.0
        self._bake_cs = 0
        self._bake_cells = None
        self._bake_cost = 0.0
        self.live = False  # set by the editor while a brush stroke is in progress

    # --- public -----------------------------------------------------------

    def update(self, dt: float) -> None:
        self.arena.update(dt)

    def draw_all(self, surface: "pygame.Surface", m: MapData, canvas_rect: pygame.Rect,
                 zoom: float, scroll_x: int, scroll_y: int, brush_cursor_pos: tuple[int, int],
                 selection: dict, azn_hover_index: int,
                 preview_rect: tuple[int, int, int, int] | None = None,
                 pending_hazard: list[tuple[int, int]] | None = None,
                 brush_color=(255, 255, 255), show_grid: bool = True) -> None:
        pygame.draw.rect(surface, T.VOID, canvas_rect)
        prev_clip = surface.get_clip()
        surface.set_clip(canvas_rect)

        cs = CELL_SIZE * zoom
        origin = (canvas_rect.x - scroll_x, canvas_rect.y - scroll_y)
        map_rect = pygame.Rect(round(origin[0]), round(origin[1]), round(m.width * cs), round(m.height * cs))

        # A soft rim so the map reads as a specimen on a dark table.
        T.panel(surface, map_rect.inflate(8, 8), color=T.VOID, border=T.LINE, radius=6)
        self._draw_cells(surface, m, map_rect, cs)
        if show_grid and cs >= 7:
            self._draw_grid(surface, m, map_rect, cs, canvas_rect)
        self._draw_stream_arrows(surface, m, origin, cs, canvas_rect)
        self._draw_zones(surface, m, origin, cs, selection)

        a = self.arena
        a.draw_habitas(surface, origin, cs, [{"pos": tuple(p), "owner": -1} for p in m.habitas_points])
        a.draw_azn(surface, origin, cs, [{"pos": tuple(n["position"]), "qty": n["quantity"]} for n in m.azn_nodes])
        # v0.0.52: hidden items (set in the map file) get a dotted ring, the
        # same look the match uses before anyone has found them.
        for pos in list(m.hidden_points) + [n["position"] for n in m.azn_nodes if n.get("hidden")]:
            c = (origin[0] + (pos[0] + 0.5) * cs, origin[1] + (pos[1] + 0.5) * cs)
            for i in range(10):
                ang = i * math.tau / 10
                pygame.draw.circle(surface, (235, 235, 245), (c[0] + math.cos(ang) * cs * 1.1, c[1] + math.sin(ang) * cs * 1.1),
                                   max(1, cs * 0.07))
        self._draw_patrols(surface, m, origin, cs, selection)
        a.draw_hazards(surface, origin, cs, [{"pos": tuple(h["path"][0]), "id": i, "alive": True}
                                             for i, h in enumerate(m.hazards) if h.get("path")])
        self._draw_selection(surface, m, origin, cs, selection)
        self._draw_azn_labels(surface, m, origin, cs, azn_hover_index, selection)

        if pending_hazard:
            self._draw_pending_hazard(surface, pending_hazard, origin, cs)
        if preview_rect:
            self._draw_preview_rect(surface, preview_rect, origin, cs)
        if m.is_in_bounds(*brush_cursor_pos):
            self._draw_brush(surface, brush_cursor_pos, origin, cs, brush_color)

        surface.set_clip(prev_clip)

    # --- terrain ----------------------------------------------------------

    def _draw_cells(self, surface, m: MapData, map_rect: pygame.Rect, cs: float) -> None:
        cells = [(c["density"], c["stream_dir"]) for c in m._cells]
        sig = (m.width, m.height)
        now = pygame.time.get_ticks() / 1000.0
        # Big maps bake at a smaller cell size (the bake is scaled to the
        # zoom anyway, and a 200x200 map at 24 px would be 4800 px square).
        full_cs = max(6, min(BAKE_CS, 2400 // max(m.width, m.height)))
        stale = self._bake_sig != sig or self._bake_cells != cells
        if self.live:
            # Mid-stroke, re-bake only once the last bake's cost has been
            # paid back several times over, so the brush never stutters;
            # cells painted in between show as flat patches (below).
            gap = max(LIVE_REBAKE_S, self._bake_cost * 4)
            if stale and (self._bake is None or now - self._last_bake_t >= gap):
                self._rebake(m, sig, cells, full_cs, now)
        elif stale or self._bake_cs != full_cs:
            self._rebake(m, sig, cells, full_cs, now)
        if self._bake_scaled is None or self._bake_scaled.get_size() != map_rect.size:
            self._bake_scaled = pygame.transform.smoothscale(self._bake, (max(1, map_rect.w), max(1, map_rect.h)))
        surface.blit(self._bake_scaled, map_rect.topleft)
        if self._bake_cells != cells and self._bake_sig == sig:
            from nanobot.ui.playback.arena import BONE, STREAM, TISSUE
            for i, (now_c, was) in enumerate(zip(cells, self._bake_cells)):
                if now_c != was:
                    x, y = i % m.width, i // m.width
                    col = STREAM if now_c[1] != StreamDir.NONE else (BONE if now_c[0] == Density.BONE else TISSUE[now_c[0]])
                    pygame.draw.rect(surface, col, (map_rect.x + x * cs, map_rect.y + y * cs, math.ceil(cs), math.ceil(cs)))

    def _rebake(self, m, sig, cells, bake_cs, now) -> None:
        from nanobot.ui.playback.arena import bake_terrain
        t0 = pygame.time.get_ticks()
        self._bake = bake_terrain(m, bake_cs, zones=False)
        self._bake_cost = (pygame.time.get_ticks() - t0) / 1000.0
        self._bake_sig = sig
        self._bake_cells = cells
        self._bake_cs = bake_cs
        self._bake_scaled = None
        self._last_bake_t = pygame.time.get_ticks() / 1000.0

    def _draw_grid(self, surface, m: MapData, map_rect: pygame.Rect, cs: float, clip: pygame.Rect) -> None:
        area = map_rect.clip(clip)
        if not area.w or not area.h:
            return
        grid = pygame.Surface(area.size, pygame.SRCALPHA)
        alpha = 16 if cs < 14 else 22
        x0 = int((area.x - map_rect.x) / cs)
        for gx in range(x0, m.width + 1):
            px = round(map_rect.x + gx * cs) - area.x
            if px > area.w:
                break
            pygame.draw.line(grid, (255, 255, 255, alpha), (px, 0), (px, area.h))
        y0 = int((area.y - map_rect.y) / cs)
        for gy in range(y0, m.height + 1):
            py = round(map_rect.y + gy * cs) - area.y
            if py > area.h:
                break
            pygame.draw.line(grid, (255, 255, 255, alpha), (0, py), (area.w, py))
        surface.blit(grid, area.topleft)

    def _draw_stream_arrows(self, surface, m: MapData, origin, cs: float, clip: pygame.Rect) -> None:
        if cs < 8:
            return
        col = (255, 190, 200)
        for y in range(m.height):
            cy = origin[1] + (y + 0.5) * cs
            if cy < clip.top - cs or cy > clip.bottom + cs:
                continue
            for x in range(m.width):
                sd = m._cells[y * m.width + x]["stream_dir"]
                if sd == StreamDir.NONE:
                    continue
                cx = origin[0] + (x + 0.5) * cs
                if cx < clip.left - cs or cx > clip.right + cs:
                    continue
                draw_arrow(surface, (cx, cy), sd, cs * 0.34, col, max(1, int(cs * 0.09)))

    # --- zones, patrols, selection ---------------------------------------

    def _zone_rect(self, zone, origin, cs) -> pygame.Rect:
        rx, ry, rw, rh = zone["rect"]
        return pygame.Rect(round(origin[0] + rx * cs), round(origin[1] + ry * cs), round(rw * cs), round(rh * cs))

    def _draw_zones(self, surface, m: MapData, origin, cs: float, selection) -> None:
        for i, zone in enumerate(m.injection_zones):
            rect = self._zone_rect(zone, origin, cs)
            if rect.w <= 0 or rect.h <= 0:
                continue
            col = T.player_color(zone["player"])
            fill = pygame.Surface(rect.size, pygame.SRCALPHA)
            fill.fill(T.with_alpha(col, 46))
            surface.blit(fill, rect.topleft)
            pygame.draw.rect(surface, col, rect, width=2, border_radius=3)
            name = T.PLAYER_NAMES[zone["player"]].upper() if zone["player"] < len(T.PLAYER_NAMES) else f"P{zone['player'] + 1}"
            if rect.w >= 40 and rect.h >= 18:
                T.text(surface, name, (rect.x + 5, rect.y + 3), size=10, color=col, bold=True)
            if selection.get("type") == "zone" and selection.get("index") == i:
                pygame.draw.rect(surface, (255, 255, 255), rect.inflate(4, 4), width=1, border_radius=4)
                for corner in (rect.topleft, rect.topright, rect.bottomleft, rect.bottomright):
                    h = pygame.Rect(0, 0, 9, 9)
                    h.center = corner
                    pygame.draw.rect(surface, (255, 255, 255), h, border_radius=2)
                    pygame.draw.rect(surface, col, h, width=2, border_radius=2)

    def _draw_patrols(self, surface, m: MapData, origin, cs: float, selection) -> None:
        for i, hz in enumerate(m.hazards):
            path = hz.get("path") or []
            pts = [(origin[0] + (p[0] + 0.5) * cs, origin[1] + (p[1] + 0.5) * cs) for p in path]
            selected = selection.get("type") == "hazard" and selection.get("index") == i
            col = (235, 238, 255) if selected else (200, 205, 230)
            if len(pts) > 1:
                loop = pts + [pts[0]]
                for a, b in zip(loop, loop[1:]):
                    _dashed(surface, col, a, b, max(1, int(cs * 0.08)), max(4.0, cs * 0.5))
            for p in pts[1:]:
                pygame.draw.circle(surface, col, p, max(2, cs * 0.16))

    def _draw_selection(self, surface, m: MapData, origin, cs: float, selection) -> None:
        kind, idx = selection.get("type"), selection.get("index", -1)
        pos = None
        if kind == "habitas" and 0 <= idx < len(m.habitas_points):
            pos = m.habitas_points[idx]
        elif kind == "azn" and 0 <= idx < len(m.azn_nodes):
            pos = m.azn_nodes[idx]["position"]
        elif kind == "hazard" and 0 <= idx < len(m.hazards) and m.hazards[idx].get("path"):
            pos = m.hazards[idx]["path"][0]
        if pos is None:
            return
        c = (origin[0] + (pos[0] + 0.5) * cs, origin[1] + (pos[1] + 0.5) * cs)
        r = max(8, cs * 0.95) + math.sin(self.arena.clock * 6) * 1.5
        _aacircle(surface, (255, 255, 255), c, r, 2)

    def _draw_azn_labels(self, surface, m: MapData, origin, cs: float, hover: int, selection) -> None:
        """Quantities float above the nodes when zoomed in enough to read
        them, and always for the hovered / selected node."""
        sel = selection.get("index") if selection.get("type") == "azn" else -1
        for i, n in enumerate(m.azn_nodes):
            if cs < 22 and i not in (hover, sel):
                continue
            x, y = n["position"]
            c = (origin[0] + (x + 0.5) * cs, origin[1] + y * cs - 2)
            T.pill(surface, str(n["quantity"]), c, T.GOOD, size=10, anchor="midbottom")

    def _draw_pending_hazard(self, surface, path, origin, cs: float) -> None:
        """The patrol being drawn right now, numbered so the loop order is
        unambiguous; green to tell it apart from finished patrols."""
        pts = [(origin[0] + (p[0] + 0.5) * cs, origin[1] + (p[1] + 0.5) * cs) for p in path]
        if len(pts) > 1:
            pygame.draw.lines(surface, T.GOOD, False, pts, 2)
        for i, pt in enumerate(pts):
            r = max(7, cs * 0.32)
            pygame.draw.circle(surface, T.GOOD, pt, r)
            T.text(surface, str(i + 1), pt, size=10, color=(10, 30, 16), bold=True, anchor="center")

    def _draw_preview_rect(self, surface, preview_rect, origin, cs: float) -> None:
        rx, ry, rw, rh = preview_rect
        if rw <= 0 or rh <= 0:
            return
        rect = pygame.Rect(round(origin[0] + rx * cs), round(origin[1] + ry * cs), round(rw * cs), round(rh * cs))
        fill = pygame.Surface(rect.size, pygame.SRCALPHA)
        fill.fill((255, 255, 255, 34))
        surface.blit(fill, rect.topleft)
        pygame.draw.rect(surface, (255, 255, 255), rect, width=2, border_radius=3)
        T.pill(surface, f"{rw} × {rh}", (rect.centerx, rect.bottom + 4), T.TEXT, size=10, anchor="midtop")

    def _draw_brush(self, surface, pos, origin, cs: float, color) -> None:
        r = pygame.Rect(round(origin[0] + pos[0] * cs), round(origin[1] + pos[1] * cs), math.ceil(cs), math.ceil(cs))
        pygame.draw.rect(surface, (0, 0, 0), r.inflate(2, 2), width=1, border_radius=3)
        pygame.draw.rect(surface, color, r, width=2, border_radius=3)


# --- small drawing helpers (also used by the sidebar's previews) ----------

def stream_vec(direction: StreamDir) -> tuple[int, int]:
    return {StreamDir.NORTH: (0, -1), StreamDir.SOUTH: (0, 1),
            StreamDir.EAST: (1, 0), StreamDir.WEST: (-1, 0)}.get(direction, (0, 0))


def draw_arrow(surface, center, direction: StreamDir, length: float, color, width: int = 2) -> None:
    dx, dy = stream_vec(direction)
    cx, cy = center
    tip = (cx + dx * length, cy + dy * length)
    tail = (cx - dx * length, cy - dy * length)
    pygame.draw.line(surface, color, tail, tip, width)
    head = length * 0.65
    px, py = -dy, dx
    for s in (1, -1):
        pygame.draw.line(surface, color, tip, (tip[0] - dx * head + px * head * 0.7 * s,
                                               tip[1] - dy * head + py * head * 0.7 * s), width)


def _dashed(surface, color, a, b, width: int, dash: float) -> None:
    dx, dy = b[0] - a[0], b[1] - a[1]
    dist = math.hypot(dx, dy)
    if dist < 1:
        return
    n = max(1, int(dist / dash))
    for i in range(0, n, 2):
        t0, t1 = i / n, min(1.0, (i + 1) / n)
        pygame.draw.line(surface, color, (a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1), width)


def _aacircle(surface, color, center, radius, width) -> None:
    if hasattr(pygame.draw, "aacircle"):
        pygame.draw.aacircle(surface, color, center, radius, width)
    else:
        pygame.draw.circle(surface, color, center, radius, width)
