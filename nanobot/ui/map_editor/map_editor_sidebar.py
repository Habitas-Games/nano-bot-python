"""Right-hand inspector for the map editor.

Drawn immediate-mode: every frame it lays out the panel for the active
tool, records a hit-rect + action for everything clickable, and the next
click is matched against those. That keeps the panel free to change shape
with the tool (terrain swatches, stream directions, zone owners, patrol
speed, the selected element...) without a widget tree to keep in sync.

Sections, top to bottom: the active tool and its options, the map's own
settings, and a live "Ready to play?" checklist."""

from __future__ import annotations

import pygame

from nanobot.core import map_loader
from nanobot.core.map_data import Density, MapData, StreamDir
from nanobot.ui import theme as T
from nanobot.ui.map_editor.map_canvas_renderer import draw_arrow

PANEL_WIDTH = 288
PAD = 16

TOOL_INFO = {
    # name: (title, key, hint)
    "terrain": ("Tissue brush", "B", "Click or drag to paint. Right-click fills a connected area."),
    "stream":  ("Bloodstream", "S", "Drag along a channel. With the current a step costs 2 turns less; against it, 2 more."),
    "habitas": ("Habitas Point", "H", "Click to place. A Needle on a point scores for its owner every turn."),
    "azn":     ("AZN node", "A", "Click to place. Collectors harvest AZN here to feed Needles."),
    "zone":    ("Injection zone", "Z", "Drag a rectangle. Each swarm's commander starts inside its own zone."),
    "hazard":  ("White cell", "W", "Click waypoints for a patrol; right-click or Enter to finish. One point makes a guard."),
    "edit":    ("Select & move", "V", "Click anything to select it, drag to move it. Drag a zone's corner to resize."),
    "delete":  ("Eraser", "X", "Click or drag to remove elements and reset tissue to Low."),
    "pan":     ("Hand", "Space", "Drag to move around. Middle-drag or hold Space with any tool."),
}

DENSITY_INFO = [
    (Density.LOW, "Low", "2 turns a step"),
    (Density.MEDIUM, "Medium", "3 turns a step"),
    (Density.HIGH, "High", "4 turns a step"),
    (Density.BONE, "Bone", "blocks all"),
]
STREAM_INFO = [
    (StreamDir.NORTH, "North"), (StreamDir.EAST, "East"),
    (StreamDir.SOUTH, "South"), (StreamDir.WEST, "West"),
]


def _swatch(density: Density, size: int) -> "pygame.Surface":
    from nanobot.ui.playback.arena import bake_terrain
    m = MapData(3, 3)
    for y in range(3):
        for x in range(3):
            m.set_cell(x, y, density, StreamDir.NONE)
    if density == Density.BONE:
        for x, y in ((0, 0), (2, 0), (0, 2), (2, 2)):
            m.set_cell(x, y, Density.LOW, StreamDir.NONE)
    s = bake_terrain(m, size, zones=False)
    return s.subsurface((size // 2, size // 2, size * 2, size * 2)).copy()


class MapEditorSidebar:
    def __init__(self, screen_size: tuple[int, int], top: int = 0, bottom: int = 0):
        self.top, self.bottom = top, bottom
        self.rect = pygame.Rect(0, 0, 0, 0)
        self.resize(screen_size)
        self._hits: list[tuple[pygame.Rect, callable, str]] = []
        self._hover = (-1, -1)
        self._swatches: dict[Density, pygame.Surface] = {}

    def resize(self, screen_size: tuple[int, int]) -> None:
        w, h = screen_size
        self.rect = pygame.Rect(w - PANEL_WIDTH, self.top, PANEL_WIDTH, h - self.top - self.bottom)

    # --- events -----------------------------------------------------------

    def handle_event(self, event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self._hover = event.pos
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            for rect, action, _tip in reversed(self._hits):
                if rect.collidepoint(event.pos) and action:
                    action()
                    return True
            return True  # clicks on the panel never fall through to the canvas
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEWHEEL):
            pos = getattr(event, "pos", None) or pygame.mouse.get_pos()
            return self.rect.collidepoint(pos)
        return False

    # --- drawing helpers --------------------------------------------------

    def _hit(self, rect, action, tip: str = "") -> bool:
        r = pygame.Rect(rect)
        self._hits.append((r, action, tip))
        return r.collidepoint(self._hover)

    def _button(self, s, rect, label: str, action, *, primary=False, danger=False, enabled=True, tip=""):
        r = pygame.Rect(rect)
        hov = self._hit(r, action if enabled else None, tip) and enabled
        if primary and enabled:
            col = T.mix(T.ACCENT, (255, 255, 255), 0.15) if hov else T.ACCENT
            pygame.draw.rect(s, col, r, border_radius=8)
            fg = T.BG
        else:
            base = T.PANEL_HI if hov else T.mix(T.PANEL, T.PANEL_HI, 0.5)
            pygame.draw.rect(s, base, r, border_radius=8)
            edge = T.DANGER if (danger and hov) else T.LINE
            pygame.draw.rect(s, edge, r, 1, border_radius=8)
            fg = (T.DANGER if danger else T.TEXT) if enabled else T.TEXT_FAINT
        T.text(s, label, r.center, size=13, color=fg, bold=primary, anchor="center")

    def _stepper(self, s, y, label, value_text, value_color, on_minus, on_plus, tip, minus="−", plus="+"):
        x = self.rect.x + PAD
        w = self.rect.w - 2 * PAD
        T.text(s, label, (x, y + 15), size=13, color=T.TEXT_DIM, anchor="midleft")
        bw = 30
        right = x + w
        self._button(s, (right - bw, y, bw, 30), plus, on_plus, tip=tip)
        self._button(s, (right - bw * 2 - 70, y, bw, 30), minus, on_minus, tip=tip)
        T.text(s, value_text, (right - bw - 35, y + 15), size=15, color=value_color, bold=True, anchor="center")
        return y + 38

    def _section(self, s, y, title, right: str = "") -> int:
        x = self.rect.x + PAD
        T.text(s, title, (x, y), size=11, color=T.TEXT_FAINT, bold=True)
        if right:
            T.text(s, right, (self.rect.right - PAD, y), size=11, color=T.TEXT_FAINT, anchor="topright")
        return y + 20

    def _wrap(self, s, text, x, y, w, size=12, color=T.TEXT_DIM, max_lines=4) -> int:
        f = T.font(size)
        words, line, lines = text.split(), "", []
        for word in words:
            test = (line + " " + word).strip()
            if f.size(test)[0] > w and line:
                lines.append(line)
                line = word
            else:
                line = test
        if line:
            lines.append(line)
        for ln in lines[:max_lines]:
            T.text(s, ln, (x, y), size=size, color=color)
            y += size + 5
        return y

    # --- main draw --------------------------------------------------------

    def draw(self, surface, ed) -> None:
        """`ed` is the MapEditorScreen — the panel reads its state and calls
        its methods directly."""
        self._hits = []
        r = self.rect
        pygame.draw.rect(surface, T.PANEL, r)
        pygame.draw.line(surface, T.LINE, r.topleft, r.bottomleft)
        prev_clip = surface.get_clip()
        surface.set_clip(r)
        x, w = r.x + PAD, r.w - 2 * PAD
        y = r.y + 16

        # ---- active tool ----
        title, key, hint = TOOL_INFO[ed.active_tool_name]
        T.text(surface, title, (x, y), size=17, color=T.TEXT, bold=True)
        T.pill(surface, key, (r.right - PAD, y + 1), T.TEXT_DIM, size=10, anchor="topright")
        y += 28
        status = ed.tool_notice()
        y = self._wrap(surface, status or hint, x, y, w, color=T.GOLD if status else T.TEXT_DIM)
        y += 10
        y = getattr(self, "_opts_" + ed.active_tool_name, self._opts_none)(surface, ed, y)

        # ---- map settings ----
        y += 8
        pygame.draw.line(surface, T.LINE, (x, y), (x + w, y))
        y += 14
        y = self._section(surface, y, "MAP", f"{ed.doc.width} × {ed.doc.height} cells")
        y = self._stepper(surface, y, "Starting AZN", str(ed.doc.starting_azn), T.GOOD,
                          lambda: ed._change_starting_azn(-25), lambda: ed._change_starting_azn(25),
                          "The AZN each swarm starts with")
        bonus = ed.doc.bonus_hold_all
        y = self._stepper(surface, y, "Hold-all bonus", f"+{bonus}" if bonus else "off",
                          T.GOLD if bonus else T.TEXT_FAINT,
                          lambda: ed._change_bonus(-10), lambda: ed._change_bonus(10),
                          "Extra points per turn while one swarm holds every Habitas Point")

        # ---- checklist ----
        y += 8
        pygame.draw.line(surface, T.LINE, (x, y), (x + w, y))
        y += 14
        checks = self.checklist(ed.doc)
        ready = all(level != "error" for level, _ in checks)
        y = self._section(surface, y, "READY TO PLAY?")
        for level, text in checks:
            if y > r.bottom - 56:
                T.text(surface, "…", (x, y), size=12, color=T.TEXT_FAINT)
                y += 16
                break
            col = {"ok": T.GOOD, "warn": T.GOLD, "error": T.DANGER}[level]
            mark = {"ok": "✓", "warn": "!", "error": "✗"}[level]
            T.text(surface, mark, (x + 6, y), size=13, color=col, bold=True, anchor="midtop")
            T.text(surface, T.ellipsize(text, 12, w - 22), (x + 20, y + 1), size=12,
                   color=T.TEXT if level == "ok" else col)
            y += 19
        if ready:
            T.text(surface, "Press ▶ Test play to try it.", (x, y + 4), size=11, color=T.TEXT_FAINT)

        # ---- danger zone ----
        self._button(surface, (x, r.bottom - 44, w, 30), "Clear map", ed._clear_map, danger=True,
                     tip="Wipe tissue and every element (Ctrl+Z undoes it)")
        surface.set_clip(prev_clip)
        self._draw_tooltip(surface)

    # --- per-tool options -------------------------------------------------

    def _opts_none(self, s, ed, y):
        return y

    def _opts_terrain(self, s, ed, y):
        x, w = self.rect.x + PAD, self.rect.w - 2 * PAD
        cw, ch = (w - 8) // 2, 58
        for i, (d, name, cost) in enumerate(DENSITY_INFO):
            cx, cy = x + (i % 2) * (cw + 8), y + (i // 2) * (ch + 8)
            rect = pygame.Rect(cx, cy, cw, ch)
            sel = ed.selected_density == d
            hov = self._hit(rect, lambda d=d: ed._on_density_selected(d), f"{name} tissue — key {i + 1}")
            T.panel(s, rect, color=T.PANEL_HI if (sel or hov) else T.mix(T.PANEL, T.PANEL_HI, 0.4),
                    border=T.ACCENT if sel else T.LINE, radius=8)
            if d not in self._swatches:
                self._swatches[d] = _swatch(d, 20)
            sw = self._swatches[d]
            s.blit(sw, (rect.x + 8, rect.y + 9))
            pygame.draw.rect(s, T.LINE, (rect.x + 8, rect.y + 9, 40, 40), 1, border_radius=4)
            T.text(s, name, (rect.x + 56, rect.y + 12), size=13, color=T.TEXT, bold=sel)
            T.text(s, T.ellipsize(cost, 11, rect.right - rect.x - 62), (rect.x + 56, rect.y + 31), size=11, color=T.TEXT_DIM)
            T.text(s, str(i + 1), (rect.right - 8, rect.y + 6), size=10, color=T.TEXT_FAINT, anchor="topright")
        return y + 2 * (ch + 8)

    def _opts_stream(self, s, ed, y):
        x, w = self.rect.x + PAD, self.rect.w - 2 * PAD
        cw, ch = (w - 8) // 2, 46
        for i, (sd, name) in enumerate(STREAM_INFO):
            cx, cy = x + (i % 2) * (cw + 8), y + (i // 2) * (ch + 8)
            rect = pygame.Rect(cx, cy, cw, ch)
            sel = ed.selected_stream_dir == sd
            hov = self._hit(rect, lambda sd=sd: ed._on_stream_selected(sd), f"Flow {name.lower()} — key {i + 1}")
            T.panel(s, rect, color=T.PANEL_HI if (sel or hov) else T.mix(T.PANEL, T.PANEL_HI, 0.4),
                    border=T.ACCENT if sel else T.LINE, radius=8)
            icon = pygame.Rect(rect.x + 8, rect.y + 7, 32, 32)
            pygame.draw.rect(s, (120, 26, 40), icon, border_radius=6)
            draw_arrow(s, icon.center, sd, 10, (255, 200, 208), 2)
            T.text(s, name, (rect.x + 50, rect.centery), size=13, color=T.TEXT, bold=sel, anchor="midleft")
            T.text(s, str(i + 1), (rect.right - 8, rect.y + 6), size=10, color=T.TEXT_FAINT, anchor="topright")
        return y + 2 * (ch + 8)

    def _opts_zone(self, s, ed, y):
        x, w = self.rect.x + PAD, self.rect.w - 2 * PAD
        cw = (w - 8) // 2
        for p in (0, 1):
            rect = pygame.Rect(x + p * (cw + 8), y, cw, 58)
            col = T.player_color(p)
            sel = ed.zone_player == p
            hov = self._hit(rect, lambda p=p: ed._set_zone_player(p), f"New zones belong to {T.PLAYER_NAMES[p]} — key {p + 1}")
            T.panel(s, rect, color=T.mix(T.PANEL, col, 0.14) if (sel or hov) else T.mix(T.PANEL, T.PANEL_HI, 0.4),
                    border=col if sel else T.LINE, radius=8)
            T.text(s, T.PLAYER_NAMES[p], (rect.x + 12, rect.y + 10), size=14, color=col, bold=True)
            n = sum(1 for z in ed.doc.injection_zones if z["player"] == p)
            T.text(s, f"{n} zone{'s' if n != 1 else ''}", (rect.x + 12, rect.y + 32), size=11, color=T.TEXT_DIM)
            T.text(s, str(p + 1), (rect.right - 8, rect.y + 6), size=10, color=T.TEXT_FAINT, anchor="topright")
        return y + 66

    def _opts_hazard(self, s, ed, y):
        x, w = self.rect.x + PAD, self.rect.w - 2 * PAD
        tool = ed.tools["hazard"]
        T.text(s, "Moves every", (x, y), size=12, color=T.TEXT_DIM)
        y += 20
        cw = (w - 16) // 3
        for i, n in enumerate((1, 2, 3)):
            rect = pygame.Rect(x + i * (cw + 8), y, cw, 30)
            sel = tool.move_every == n
            hov = self._hit(rect, lambda n=n: ed._set_hazard_speed(n), f"Key {n}")
            T.panel(s, rect, color=T.PANEL_HI if (sel or hov) else T.mix(T.PANEL, T.PANEL_HI, 0.4),
                    border=T.ACCENT if sel else T.LINE, radius=8)
            T.text(s, "turn" if n == 1 else f"{n} turns", rect.center, size=12,
                   color=T.TEXT if sel else T.TEXT_DIM, bold=sel, anchor="center")
        y += 40
        if tool.pending:
            hw = (w - 8) // 2
            self._button(s, (x, y, hw, 30), "Finish patrol", ed._finish_patrol, primary=True, tip="Enter / right-click")
            self._button(s, (x + hw + 8, y, hw, 30), "Undo point", ed._undo_patrol_point, tip="Backspace")
            y += 38
        T.text(s, f"{len(ed.doc.hazards)} white cell{'s' if len(ed.doc.hazards) != 1 else ''} on this map",
               (x, y), size=11, color=T.TEXT_FAINT)
        return y + 20

    def _opts_habitas(self, s, ed, y):
        n = len(ed.doc.habitas_points)
        T.text(s, f"{n} Habitas Point{'s' if n != 1 else ''} on this map", (self.rect.x + PAD, y), size=12, color=T.TEXT_DIM)
        return y + 24

    def _opts_azn(self, s, ed, y):
        total = sum(a["quantity"] for a in ed.doc.azn_nodes)
        y = self._stepper(s, y, "New nodes hold", str(ed.azn_default), T.GOOD,
                          lambda: ed._change_azn_default(-5), lambda: ed._change_azn_default(5),
                          "AZN in each node you place from now on")
        T.text(s, f"{len(ed.doc.azn_nodes)} nodes · {total} AZN in total", (self.rect.x + PAD, y),
               size=12, color=T.TEXT_DIM)
        return y + 24

    def _opts_edit(self, s, ed, y):
        x, w = self.rect.x + PAD, self.rect.w - 2 * PAD
        kind, idx = ed.edit_selected_type, ed.edit_selected_index
        if not kind or idx < 0:
            T.text(s, "Nothing selected", (x, y), size=12, color=T.TEXT_FAINT)
            return y + 24
        doc = ed.doc
        if kind == "azn" and idx < len(doc.azn_nodes):
            node = doc.azn_nodes[idx]
            T.text(s, f"AZN node at {tuple(node['position'])}", (x, y), size=13, color=T.TEXT, bold=True)
            y += 24
            y = self._stepper(s, y, "Holds", str(node["quantity"]), T.GOOD,
                              lambda: ed._nudge_selected_azn(-5), lambda: ed._nudge_selected_azn(5),
                              "AZN in this node (Enter to type a number)")
        elif kind == "habitas" and idx < len(doc.habitas_points):
            T.text(s, f"Habitas Point at {tuple(doc.habitas_points[idx])}", (x, y), size=13, color=T.TEXT, bold=True)
            y += 28
        elif kind == "zone" and idx < len(doc.injection_zones):
            z = doc.injection_zones[idx]
            rx, ry, rw, rh = z["rect"]
            T.text(s, f"{T.PLAYER_NAMES[z['player']]} zone", (x, y), size=13, color=T.player_color(z["player"]), bold=True)
            T.text(s, f"{rw} × {rh} at ({rx}, {ry})", (x, y + 20), size=12, color=T.TEXT_DIM)
            y += 44
            self._button(s, (x, y, w, 30), f"Give to {T.PLAYER_NAMES[1 - z['player']]}", ed._flip_selected_zone)
            y += 38
        else:
            T.text(s, "Selected", (x, y), size=13, color=T.TEXT)
            y += 28
        self._button(s, (x, y, w, 30), "Delete", ed._delete_selected, danger=True, tip="Delete key")
        return y + 38

    def _opts_delete(self, s, ed, y):
        return y

    def _opts_pan(self, s, ed, y):
        return y

    # --- checklist & tooltip ---------------------------------------------

    @staticmethod
    def checklist(doc: MapData) -> list[tuple[str, str]]:
        out: list[tuple[str, str]] = []
        for p in (0, 1):
            has = any(z["player"] == p for z in doc.injection_zones)
            if has:
                out.append(("ok", f"{T.PLAYER_NAMES[p]} injection zone"))
            else:
                out.append(("error" if not doc.injection_zones else "warn",
                            f"No {T.PLAYER_NAMES[p]} injection zone"))
        n = len(doc.habitas_points)
        out.append(("ok", f"{n} Habitas Point{'s' if n != 1 else ''}") if n else ("error", "No Habitas Points"))
        total = sum(a["quantity"] for a in doc.azn_nodes)
        out.append(("ok", f"{len(doc.azn_nodes)} AZN nodes · {total} AZN") if doc.azn_nodes else ("error", "No AZN nodes"))
        for e in map_loader.validate(doc):
            if e.startswith("Need at least"):
                continue  # already covered above
            out.append(("error", e.replace("Player 1", "Cyan").replace("Player 2", "Amber")))
        return out

    def _draw_tooltip(self, s) -> None:
        for rect, _a, tip in self._hits:
            if tip and rect.collidepoint(self._hover):
                f = T.font(12)
                tw, th = f.size(tip)
                box = pygame.Rect(0, 0, tw + 16, th + 10)
                box.bottomright = (rect.right, rect.top - 6)
                if box.left < self.rect.left + 4:
                    box.left = self.rect.left + 4
                T.panel(s, box, color=(12, 9, 16), border=T.LINE, radius=6)
                T.text(s, tip, (box.x + 8, box.y + 5), size=12, color=T.TEXT)
                return
