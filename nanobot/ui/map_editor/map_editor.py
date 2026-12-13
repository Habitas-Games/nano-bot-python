"""The map editor screen.

Layout (same family as the match screen):
  top bar      ‹ Menu · map name + unsaved badge · Undo Redo · New Open Save · ▶ Test play
  left rail    the tools, each with its key (B S H A Z W · V X Space)
  canvas       the map, drawn with the match's own art, centred and fitted
  right panel  the active tool's options, the map's settings and a live
               "Ready to play?" checklist (map_editor_sidebar.py)
  status bar   what's under the cursor, zoom, grid

The document, undo history, file I/O and the tool classes are unchanged:
tools still talk to this screen through doc / history / selected_density /
selected_stream_dir / zone_player / brush_cursor_pos / last_paint_pos /
preview_rect / edit_selected_type|index / zone_resize_corner."""

from __future__ import annotations

import glob
import math
import os

import pygame

from nanobot.core import map_loader
from nanobot.core.map_data import Density, MapData, StreamDir
from nanobot.ui import icons
from nanobot.ui import theme as T
from nanobot.ui.map_editor import map_document_ops as ops
from nanobot.ui.map_editor.map_canvas_renderer import CELL_SIZE, MapCanvasRenderer, draw_arrow
from nanobot.ui.map_editor.map_editor_sidebar import PANEL_WIDTH, MapEditorSidebar
from nanobot.ui.map_editor.map_history import MapHistory
from nanobot.ui.map_editor.tools.azn_tool import AznTool, DEFAULT_QUANTITY
from nanobot.ui.map_editor.tools.delete_tool import DeleteTool
from nanobot.ui.map_editor.tools.edit_tool import EditTool
from nanobot.ui.map_editor.tools.habitas_tool import HabitasTool
from nanobot.ui.map_editor.tools.hazard_tool import HazardTool
from nanobot.ui.map_editor.tools.pan_tool import PanTool
from nanobot.ui.map_editor.tools.stream_tool import StreamTool
from nanobot.ui.map_editor.tools.terrain_tool import TerrainTool
from nanobot.ui.map_editor.tools.zone_tool import ZoneTool

TOP_H = 56
BOTTOM_H = 30
RAIL_W = 64
STATUS_BAR_HEIGHT = TOP_H  # kept for older callers
MIN_ZOOM, MAX_ZOOM, ZOOM_FACTOR = 0.15, 4.0, 1.15
MAPS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "maps")

# New Map size limits: below 10 nothing meaningful fits (two zones plus
# an objective); above 200 is the requirements' recommended maximum.
MIN_MAP_SIZE, MAX_MAP_SIZE = 10, 200
SIZE_PRESETS = ["40x40", "60x60", "80x80", "100x60"]

RAIL = [  # (tool, key label, pygame key, tooltip)
    ("terrain", "B", pygame.K_b, "Tissue brush"),
    ("stream", "S", pygame.K_s, "Bloodstream"),
    ("habitas", "H", pygame.K_h, "Habitas Point"),
    ("azn", "A", pygame.K_a, "AZN node"),
    ("zone", "Z", pygame.K_z, "Injection zone"),
    ("hazard", "W", pygame.K_w, "White cell patrol"),
    None,
    ("edit", "V", pygame.K_v, "Select & move"),
    ("delete", "X", pygame.K_x, "Eraser"),
    ("pan", "Spc", None, "Hand (or hold Space)"),
]
TOOL_KEYS = {k: t for item in RAIL if item for t, _l, k, _tip in [item] if k}
TOOL_KEYS[pygame.K_e] = "edit"
TOOL_KEYS[pygame.K_d] = "delete"

DENSITY_NAMES = {Density.LOW: "Low tissue", Density.MEDIUM: "Medium tissue",
                 Density.HIGH: "High tissue", Density.BONE: "Bone"}
STREAM_NAMES = {StreamDir.NORTH: "north", StreamDir.SOUTH: "south",
                StreamDir.EAST: "east", StreamDir.WEST: "west"}

_cursor_setting_broken = False


def _set_cursor_safe(cursor: int) -> None:
    """pygame.mouse.set_cursor() can raise without a real cursor theme
    (SDL's dummy driver, some minimal window managers): fail once, then
    stop trying rather than raising on every mouse move."""
    global _cursor_setting_broken
    if _cursor_setting_broken:
        return
    try:
        pygame.mouse.set_cursor(cursor)
    except pygame.error:
        _cursor_setting_broken = True


class MapEditorScreen:
    def __init__(self, screen_size: tuple[int, int]):
        self.screen_size = screen_size
        self.doc: MapData = ops.init_blank(60, 60)
        self.history = MapHistory()
        self.renderer = MapCanvasRenderer()
        self.sidebar = MapEditorSidebar(screen_size, top=TOP_H, bottom=BOTTOM_H)

        self.zoom = 1.0
        self.scroll_x = 0
        self.scroll_y = 0
        self.canvas_rect = pygame.Rect(0, 0, 0, 0)
        self._recompute_canvas_rect()

        self.is_dragging = False
        self._panning = False
        self._space_held = False
        self.show_grid = True
        self.hover_cell: tuple[int, int] = (-1, -1)
        self.brush_cursor_pos: tuple[int, int] = (-1, -1)
        self.last_paint_pos: tuple[int, int] = (-1, -1)
        self.selected_density = Density.LOW
        self.selected_stream_dir = StreamDir.NORTH
        self.zone_player = 0
        self.azn_default = DEFAULT_QUANTITY
        self.edit_selected_type = ""
        self.edit_selected_index = -1
        self.zone_resize_corner = ""
        self.preview_rect: tuple[int, int, int, int] | None = None
        self.azn_hover_index = -1

        self.status_text = ""
        self._toast = ""
        self._toast_t = 0.0
        self.modal: dict | None = None
        self.on_back_to_menu = None  # callback(), set by main.py
        self.on_play_map = None      # callback(map_path), set by main.py — "▶ Test play"
        self.current_filename: str | None = None
        self._saved_history_pos = 0
        self._hits: list[tuple[pygame.Rect, object, str]] = []
        self._mouse = (0, 0)
        self._thumbs: dict = {}
        self._modal_hits: list = []
        self._modal_box = pygame.Rect(0, 0, 0, 0)

        self.tools = {
            "terrain": TerrainTool(self),
            "stream": StreamTool(self),
            "habitas": HabitasTool(self),
            "azn": AznTool(self),
            "zone": ZoneTool(self),
            "hazard": HazardTool(self),
            "pan": PanTool(self),
            "edit": EditTool(self),
            "delete": DeleteTool(self),
        }
        self.active_tool_name = "terrain"
        self.current_tool = self.tools["terrain"]

        self._load_default_map()
        self.activate_tool("terrain")

    # --- layout -----------------------------------------------------------

    def resize(self, screen_size: tuple[int, int]) -> None:
        self.screen_size = screen_size
        self.sidebar.resize(screen_size)
        self._recompute_canvas_rect()
        self._clamp_scroll()

    def _recompute_canvas_rect(self) -> None:
        w = self.screen_size[0] - PANEL_WIDTH - RAIL_W
        h = self.screen_size[1] - TOP_H - BOTTOM_H
        self.canvas_rect = pygame.Rect(RAIL_W, TOP_H, max(0, w), max(0, h))

    def fit_view(self) -> None:
        cw, ch = self.canvas_rect.size
        z = min(cw / (self.doc.width * CELL_SIZE), ch / (self.doc.height * CELL_SIZE)) * 0.92
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, z))
        self.scroll_x = self.scroll_y = 0
        self._clamp_scroll()

    @property
    def wants_escape(self) -> bool:
        """True while Esc means "cancel this" rather than "back to menu"
        (main.py asks before leaving the screen)."""
        return (self.modal is not None or bool(self.tools["hazard"].pending)
                or self.tools["edit"].editing_quantity or self.preview_rect is not None)

    # --- tools ------------------------------------------------------------

    def activate_tool(self, name: str) -> None:
        self.current_tool.on_deactivate()
        self.is_dragging = False
        self.brush_cursor_pos = (-1, -1)
        self.preview_rect = None
        if name != "edit":
            self.edit_selected_type, self.edit_selected_index = "", -1
        self.active_tool_name = name
        self.current_tool = self.tools[name]
        self.current_tool.on_activate()
        self._update_status()

    def _on_density_selected(self, d: Density) -> None:
        self.selected_density = d
        self.activate_tool("terrain")

    def _on_stream_selected(self, sd: StreamDir) -> None:
        self.selected_stream_dir = sd
        self.activate_tool("stream")

    def _set_zone_player(self, idx: int) -> None:
        self.zone_player = idx
        self._update_status()

    def _set_hazard_speed(self, n: int) -> None:
        self.tools["hazard"].move_every = n

    def _finish_patrol(self) -> None:
        self.tools["hazard"]._commit()

    def _undo_patrol_point(self) -> None:
        if self.tools["hazard"].pending:
            self.tools["hazard"].pending.pop()

    def _change_azn_default(self, delta: int) -> None:
        self.azn_default = max(5, min(995, self.azn_default + delta))

    def tool_notice(self) -> str:
        if self.active_tool_name == "hazard":
            t = self.tools["hazard"]
            if t.pending:
                n = len(t.pending)
                return f"{n} waypoint{'s' if n != 1 else ''} — click to add, right-click or Enter to finish."
            return t._notice
        if self.active_tool_name == "edit" and self.tools["edit"].editing_quantity:
            return f"Type the AZN amount: {self.tools['edit'].quantity_buffer}_   (Enter to confirm)"
        return ""

    def _update_status(self) -> None:
        self.status_text = self.current_tool.get_status_text()

    # --- selection editing (Select tool) ----------------------------------

    def _nudge_selected_azn(self, delta: int) -> None:
        i = self.edit_selected_index
        if self.edit_selected_type != "azn" or not (0 <= i < len(self.doc.azn_nodes)):
            return
        q = max(1, min(9999, self.doc.azn_nodes[i]["quantity"] + delta))
        if q != self.doc.azn_nodes[i]["quantity"]:
            self.history.save_state(self.doc)
            ops.set_azn_quantity(self.doc, i, q)

    def _flip_selected_zone(self) -> None:
        i = self.edit_selected_index
        if self.edit_selected_type == "zone" and 0 <= i < len(self.doc.injection_zones):
            self.history.save_state(self.doc)
            z = self.doc.injection_zones[i]
            z["player"] = 1 - z["player"]

    def _delete_selected(self) -> None:
        kind, i = self.edit_selected_type, self.edit_selected_index
        lists = {"habitas": self.doc.habitas_points, "azn": self.doc.azn_nodes, "zone": self.doc.injection_zones}
        if kind in lists and 0 <= i < len(lists[kind]):
            self.history.save_state(self.doc)
            lists[kind].pop(i)
            self.edit_selected_type, self.edit_selected_index = "", -1
            self._flash("Deleted")

    # --- map load / save ----------------------------------------------------

    def _load_default_map(self) -> None:
        for path in sorted(glob.glob(os.path.join(MAPS_DIR, "*.json"))):
            if self._load_map_from_file(path):
                return
        self.doc = ops.init_blank(60, 60)
        self.history.reset()
        self.history.save_state(self.doc)
        self.fit_view()

    def _load_map_from_file(self, path: str) -> bool:
        loaded = map_loader.load_from_file(path)
        if loaded is None:
            self._show_message(f"Couldn't open {os.path.basename(path)} — it isn't a valid map file.")
            return False
        self.doc = loaded
        self.history.reset()
        self.history.save_state(self.doc)
        self.current_filename = os.path.basename(path)
        self._saved_history_pos = self.history.position
        self.edit_selected_type, self.edit_selected_index = "", -1
        self.fit_view()
        self._flash(f"Opened {self.current_filename}")
        return True

    def _is_dirty(self) -> bool:
        return self.history.position != self._saved_history_pos

    def _change_starting_azn(self, delta: int) -> None:
        new_value = max(0, min(995, self.doc.starting_azn + delta))
        if new_value != self.doc.starting_azn:
            self.history.save_state(self.doc)
            self.doc.starting_azn = new_value

    def _change_bonus(self, delta: int) -> None:
        new_value = max(0, min(500, self.doc.bonus_hold_all + delta))
        if new_value != self.doc.bonus_hold_all:
            self.history.save_state(self.doc)
            self.doc.bonus_hold_all = new_value

    def _start_new_map_flow(self) -> None:
        if self._is_dirty():
            self.modal = {"type": "confirm_discard", "next": "new"}
            return
        self.modal = {"type": "new_map", "buffer": "60x60"}

    def _create_new_map(self, spec: str) -> None:
        try:
            w_str, h_str = spec.lower().replace(" ", "").split("x")
            w, h = int(w_str), int(h_str)
        except ValueError:
            self._show_message(f"Size must look like 60x60 (got: {spec})")
            return
        w = max(MIN_MAP_SIZE, min(MAX_MAP_SIZE, w))
        h = max(MIN_MAP_SIZE, min(MAX_MAP_SIZE, h))
        self.doc = ops.init_blank(w, h)
        self.current_filename = None
        self.history.reset()
        self.history.save_state(self.doc)
        self._saved_history_pos = self.history.position
        self.edit_selected_type, self.edit_selected_index = "", -1
        self.fit_view()
        self._flash(f"New {w} × {h} map")

    def _open_load_picker(self) -> None:
        if self._is_dirty():
            self.modal = {"type": "confirm_discard", "next": "load"}
            return
        self._open_load_picker_now()

    def _open_load_picker_now(self) -> None:
        files = sorted(glob.glob(os.path.join(MAPS_DIR, "*.json")))
        if not files:
            self._show_message("No maps found in maps/")
            return
        self.modal = {"type": "load_picker", "files": files}

    def _save_buffer_default(self) -> str:
        return self.current_filename or "my_map.json"

    def _start_save_flow(self, then: str | None = None) -> None:
        errors = map_loader.validate(self.doc)
        self.modal = {"type": "save_filename", "buffer": self._save_buffer_default(),
                      "errors": errors, "then": then}

    def _do_save(self, filename: str) -> bool:
        filename = filename.strip()
        if not filename:
            return False
        if not filename.endswith(".json"):
            filename += ".json"
        path = os.path.join(MAPS_DIR, filename)
        # The display name doubles as the replay->map resolution key.
        self.doc.map_name = map_loader.derive_map_name(filename)
        if map_loader.save_to_file(self.doc, path):
            self.current_filename = filename
            self._saved_history_pos = self.history.position
            self._flash(f"Saved {filename}")
            return True
        self._show_message(f"Couldn't save {filename}")
        return False

    def _current_path(self) -> str | None:
        if not self.current_filename:
            return None
        p = os.path.join(MAPS_DIR, self.current_filename)
        return p if os.path.exists(p) else None

    def _test_play(self) -> None:
        errors = map_loader.validate(self.doc)
        if errors:
            self._show_message("Not playable yet: " + errors[0].replace("Player 1", "Cyan").replace("Player 2", "Amber"))
            return
        path = self._current_path()
        if path is None or self._is_dirty():
            self._start_save_flow(then="play")
            return
        if self.on_play_map:
            self.on_play_map(os.path.abspath(path))

    def _clear_map(self) -> None:
        self.history.save_state(self.doc)
        ops.clear_all(self.doc)
        self.edit_selected_type, self.edit_selected_index = "", -1
        self._flash("Map cleared — Ctrl+Z brings it back")

    def _undo(self) -> None:
        if self.history.can_undo():
            self.history.undo(self.doc)
            self.edit_selected_type, self.edit_selected_index = "", -1

    def _redo(self) -> None:
        if self.history.can_redo():
            self.history.redo(self.doc)

    def _show_message(self, text: str) -> None:
        self.modal = {"type": "message", "text": text}

    def _flash(self, text: str) -> None:
        self._toast, self._toast_t = text, 3.0

    def _back(self) -> None:
        if self.on_back_to_menu:
            self.on_back_to_menu()

    # --- coordinates --------------------------------------------------------

    def _clamp_scroll(self) -> None:
        cs = CELL_SIZE * self.zoom
        mw, mh = self.doc.width * cs, self.doc.height * cs
        cw, ch = self.canvas_rect.size
        margin = 80
        if mw <= cw:
            self.scroll_x = int(-(cw - mw) / 2)
        else:
            self.scroll_x = int(max(-margin, min(self.scroll_x, mw - cw + margin)))
        if mh <= ch:
            self.scroll_y = int(-(ch - mh) / 2)
        else:
            self.scroll_y = int(max(-margin, min(self.scroll_y, mh - ch + margin)))

    def _to_grid_pos(self, screen_pos: tuple[int, int]) -> tuple[int, int]:
        size = CELL_SIZE * self.zoom
        gx = math.floor((screen_pos[0] - self.canvas_rect.x + self.scroll_x) / size)
        gy = math.floor((screen_pos[1] - self.canvas_rect.y + self.scroll_y) / size)
        return (gx, gy)

    def _is_in_canvas(self, pos: tuple[int, int]) -> bool:
        return self.canvas_rect.collidepoint(pos)

    def _zoom_at(self, factor: float, anchor: tuple[int, int] | None = None) -> None:
        old = self.zoom
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, old * factor))
        if self.zoom == old:
            return
        ax, ay = anchor or self.canvas_rect.center
        wx = (ax - self.canvas_rect.x + self.scroll_x) / old
        wy = (ay - self.canvas_rect.y + self.scroll_y) / old
        self.scroll_x = int(wx * self.zoom - (ax - self.canvas_rect.x))
        self.scroll_y = int(wy * self.zoom - (ay - self.canvas_rect.y))
        self._clamp_scroll()

    # --- events -------------------------------------------------------------

    def update(self, dt: float) -> None:
        self.renderer.update(dt)
        self._toast_t = max(0.0, self._toast_t - dt)

    def handle_event(self, event: "pygame.event.Event") -> None:
        if event.type == pygame.MOUSEMOTION:
            self._mouse = event.pos
        if self.modal is not None:
            self._handle_modal_event(event)
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action, _tip in reversed(self._hits):
                if rect.collidepoint(event.pos):
                    if action:
                        action()
                    return
        if self.sidebar.handle_event(event):
            return

        if event.type == pygame.KEYDOWN:
            if self._handle_key(event):
                return
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            self._space_held = False
            return

        if event.type == pygame.MOUSEWHEEL:
            mx, my = pygame.mouse.get_pos()
            if self._is_in_canvas((mx, my)):
                self._zoom_at(ZOOM_FACTOR ** event.y, (mx, my))
            return

        # Panning: middle-drag from any tool, or left-drag while Space is held.
        if event.type == pygame.MOUSEBUTTONDOWN and self._is_in_canvas(event.pos) and (
                event.button == 2 or (event.button == 1 and self._space_held)):
            self._panning = True
            return
        if event.type == pygame.MOUSEBUTTONUP and event.button in (1, 2) and self._panning:
            self._panning = False
            return
        if event.type == pygame.MOUSEMOTION and (self._panning or getattr(event, "buttons", (0, 0, 0))[1]):
            self.scroll_x -= event.rel[0]
            self.scroll_y -= event.rel[1]
            self._clamp_scroll()
            return

        if event.type == pygame.MOUSEBUTTONDOWN and self._is_in_canvas(event.pos) and event.button in (1, 3):
            grid_pos = self._to_grid_pos(event.pos)
            if self.current_tool.handle_press(grid_pos, event.button):
                if event.button == 1:
                    self.is_dragging = True
                    self.renderer.live = True
                self._update_status()
            return

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.is_dragging:
            self.is_dragging = False
            self.renderer.live = False
            self.current_tool.handle_release()
            return

        if event.type == pygame.MOUSEMOTION:
            self.hover_cell = self._to_grid_pos(event.pos) if self._is_in_canvas(event.pos) else (-1, -1)
            if self.is_dragging:
                self.current_tool.handle_drag(self._to_grid_pos(event.pos), event.rel)
            else:
                _set_cursor_safe(pygame.SYSTEM_CURSOR_SIZEALL if self._space_held
                                 else self.current_tool.get_cursor())
                self._update_azn_hover(event.pos)

    def _handle_key(self, event) -> bool:
        ctrl = event.mod & pygame.KMOD_CTRL
        if ctrl:
            k = event.key
            if k == pygame.K_z and (event.mod & pygame.KMOD_SHIFT) or k == pygame.K_y:
                self._redo()
            elif k == pygame.K_z:
                self._undo()
            elif k == pygame.K_s:
                self._start_save_flow()
            elif k == pygame.K_o:
                self._open_load_picker()
            elif k == pygame.K_n:
                self._start_new_map_flow()
            elif k == pygame.K_RETURN:
                self._test_play()
            else:
                return False
            return True
        # The tool gets first go (patrol Enter/Backspace/1-3, AZN quantity typing).
        if self.current_tool.handle_key(event):
            self._update_status()
            return True
        if event.key == pygame.K_ESCAPE:
            if self.preview_rect is not None or self.edit_selected_type:
                self.preview_rect = None
                self.edit_selected_type, self.edit_selected_index = "", -1
            return True
        if event.key == pygame.K_SPACE:
            self._space_held = True
            _set_cursor_safe(pygame.SYSTEM_CURSOR_SIZEALL)
            return True
        if event.key in TOOL_KEYS:
            self.activate_tool(TOOL_KEYS[event.key])
            return True
        if event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
            n = event.key - pygame.K_1
            if self.active_tool_name == "terrain":
                self._on_density_selected([Density.LOW, Density.MEDIUM, Density.HIGH, Density.BONE][n])
            elif self.active_tool_name == "stream":
                self._on_stream_selected([StreamDir.NORTH, StreamDir.EAST, StreamDir.SOUTH, StreamDir.WEST][n])
            elif self.active_tool_name == "zone" and n < 2:
                self._set_zone_player(n)
            return True
        if event.key in (pygame.K_DELETE, pygame.K_BACKSPACE) and self.active_tool_name == "edit":
            self._delete_selected()
            return True
        if event.key == pygame.K_f:
            self.fit_view()
            return True
        if event.key == pygame.K_g:
            self.show_grid = not self.show_grid
            return True
        if event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
            self._zoom_at(ZOOM_FACTOR)
            return True
        if event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self._zoom_at(1 / ZOOM_FACTOR)
            return True
        return False

    def _update_azn_hover(self, screen_pos) -> None:
        self.azn_hover_index = -1
        if not self._is_in_canvas(screen_pos):
            return
        gp = self._to_grid_pos(screen_pos)
        for i, azn in enumerate(self.doc.azn_nodes):
            if tuple(azn["position"]) == gp:
                self.azn_hover_index = i
                return

    # --- modal events -----------------------------------------------------

    def _handle_modal_event(self, event) -> None:
        m = self.modal
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action, _tip in reversed(self._modal_hits):
                if rect.collidepoint(event.pos):
                    if action:
                        action()
                    return
            if not self._modal_box.collidepoint(event.pos) and m["type"] not in ("save_filename", "new_map"):
                self.modal = None
            return
        if event.type != pygame.KEYDOWN:
            return
        key = event.key
        if key == pygame.K_ESCAPE:
            self.modal = None
            return
        t = m["type"]
        if t == "message":
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.modal = None
        elif t == "confirm_discard":
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._discard_and_continue()
        elif t in ("new_map", "save_filename"):
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._confirm_modal()
            elif key == pygame.K_BACKSPACE:
                m["buffer"] = m["buffer"][:-1]
            elif t == "new_map":
                if event.unicode and (event.unicode.isdigit() or event.unicode.lower() == "x") and len(m["buffer"]) < 8:
                    m["buffer"] += event.unicode.lower()
            elif event.unicode and event.unicode.isprintable() and event.unicode not in "/\\" and len(m["buffer"]) < 60:
                m["buffer"] += event.unicode

    def _confirm_modal(self) -> None:
        m = self.modal
        if m["type"] == "new_map":
            self.modal = None
            self._create_new_map(m["buffer"])
        elif m["type"] == "save_filename":
            then = m.get("then")
            self.modal = None
            if self._do_save(m["buffer"]) and then == "play":
                self._test_play()

    def _discard_and_continue(self) -> None:
        nxt = self.modal.get("next", "load")
        self.modal = None
        if nxt == "new":
            self.modal = {"type": "new_map", "buffer": "60x60"}
        else:
            self._open_load_picker_now()

    # --- drawing ------------------------------------------------------------

    def draw(self, surface: "pygame.Surface") -> None:
        surface.fill(T.BG)
        self._hits = []
        selection = {"type": self.edit_selected_type, "index": self.edit_selected_index}
        pending = self.tools["hazard"].pending if self.active_tool_name == "hazard" else None
        brush = self.brush_cursor_pos
        if self.active_tool_name in ("terrain", "stream", "delete", "habitas", "azn") and not self.is_dragging:
            brush = self.hover_cell
        brush_col = {"delete": T.DANGER, "zone": T.player_color(self.zone_player)}.get(self.active_tool_name, (255, 255, 255))
        self.renderer.draw_all(surface, self.doc, self.canvas_rect, self.zoom, self.scroll_x, self.scroll_y,
                               brush, selection, self.azn_hover_index, self.preview_rect,
                               pending_hazard=pending, brush_color=brush_col, show_grid=self.show_grid)
        self._draw_rail(surface)
        self._draw_top_bar(surface)
        self._draw_status_bar(surface)
        self.sidebar.draw(surface, self)
        self._draw_tooltips(surface)
        if self.modal is not None:
            self._draw_modal(surface)

    # small immediate-mode helpers ------------------------------------------

    def _hit(self, rect, action, tip="", hits=None) -> bool:
        r = pygame.Rect(rect)
        (self._hits if hits is None else hits).append((r, action, tip))
        return r.collidepoint(self._mouse)

    def _btn(self, s, rect, label, action, *, primary=False, enabled=True, tip="", hits=None, danger=False):
        r = pygame.Rect(rect)
        hov = self._hit(r, action if enabled else None, tip, hits) and enabled
        if primary and enabled:
            col = T.mix(T.ACCENT, (255, 255, 255), 0.15) if hov else T.ACCENT
            T.blit_glow(s, r.center, r.w // 2 + 10, T.ACCENT, 0.25)
            pygame.draw.rect(s, col, r, border_radius=8)
            fg = T.BG
        elif danger and enabled:
            pygame.draw.rect(s, T.mix(T.PANEL, T.DANGER, 0.9 if hov else 0.75), r, border_radius=8)
            fg = (255, 255, 255)
        else:
            pygame.draw.rect(s, T.PANEL_HI if hov else T.PANEL, r, border_radius=8)
            pygame.draw.rect(s, T.LINE, r, 1, border_radius=8)
            fg = T.TEXT if enabled else T.TEXT_FAINT
        T.text(s, label, r.center, size=13, color=fg, bold=primary, anchor="center")

    def _draw_top_bar(self, s) -> None:
        w = self.screen_size[0]
        pygame.draw.rect(s, T.PANEL, (0, 0, w, TOP_H))
        pygame.draw.line(s, T.LINE, (0, TOP_H - 1), (w, TOP_H - 1))
        self._btn(s, (12, 12, 84, 32), "‹ Menu", self._back, tip="Back to the main menu (Esc)")

        # Title block: map name, file and an unsaved badge.
        name = self.doc.map_name if self.current_filename and self.doc.map_name else (
            map_loader.derive_map_name(self.current_filename) if self.current_filename else "New map")
        x = 112
        T.text(s, T.ellipsize(name, 16, 300, bold=True), (x, 9), size=16, color=T.TEXT, bold=True)
        sub = f"maps/{self.current_filename}" if self.current_filename else "not saved yet"
        T.text(s, f"{sub}  ·  {self.doc.width} × {self.doc.height}", (x, 31), size=11, color=T.TEXT_FAINT)
        if self._is_dirty():
            nw = T.font(16, bold=True).size(T.ellipsize(name, 16, 300, bold=True))[0]
            T.pill(s, "unsaved", (x + nw + 10, 10), T.GOLD, size=10)

        # Right-hand actions.
        right = w - 16
        bw = 120
        self._btn(s, (right - bw, 12, bw, 32), "▶  Test play", self._test_play, primary=True,
                  tip="Save and open this map in a new match (Ctrl+Enter)")
        right -= bw + 16
        for label, action, tip, bwid in (("Save", self._start_save_flow, "Ctrl+S", 64),
                                          ("Open", self._open_load_picker, "Ctrl+O", 64),
                                          ("New", self._start_new_map_flow, "Ctrl+N", 58)):
            self._btn(s, (right - bwid, 12, bwid, 32), label, action, tip=tip)
            right -= bwid + 6
        right -= 12
        self._btn(s, (right - 60, 12, 60, 32), "Redo", self._redo, enabled=self.history.can_redo(), tip="Ctrl+Y")
        self._btn(s, (right - 126, 12, 60, 32), "Undo", self._undo, enabled=self.history.can_undo(), tip="Ctrl+Z")

    def _draw_rail(self, s) -> None:
        h = self.screen_size[1]
        pygame.draw.rect(s, T.PANEL, (0, TOP_H, RAIL_W, h - TOP_H))
        pygame.draw.line(s, T.LINE, (RAIL_W - 1, TOP_H), (RAIL_W - 1, h))
        y = TOP_H + 10
        for item in RAIL:
            if item is None:
                pygame.draw.line(s, T.LINE, (14, y + 4), (RAIL_W - 14, y + 4))
                y += 10
                continue
            tool, key, _k, tip = item
            r = pygame.Rect(8, y, RAIL_W - 16, 48)
            active = self.active_tool_name == tool
            hov = self._hit(r, lambda t=tool: self.activate_tool(t), f"{tip}  ({key if key != 'Spc' else 'Space'})")
            if active:
                T.blit_glow(s, r.center, 34, T.ACCENT, 0.3)
                T.panel(s, r, color=T.mix(T.PANEL, T.ACCENT, 0.16), border=T.ACCENT, radius=10)
            elif hov:
                T.panel(s, r, color=T.PANEL_HI, border=T.LINE, radius=10)
            self._draw_tool_icon(s, tool, (r.centerx, r.centery - 4), active)
            T.text(s, key, (r.right - 5, r.bottom - 3), size=9, color=T.ACCENT if active else T.TEXT_FAINT,
                   bold=True, anchor="bottomright")
            y += 52

    def _draw_tool_icon(self, s, tool, c, active) -> None:
        a = self.renderer.arena
        cx, cy = c
        dim = T.TEXT if active else T.TEXT_DIM
        if tool == "terrain":
            sw = self.sidebar._swatches.get(self.selected_density)
            if sw is None:
                from nanobot.ui.map_editor.map_editor_sidebar import _swatch
                sw = self.sidebar._swatches[self.selected_density] = _swatch(self.selected_density, 20)
            small = pygame.transform.smoothscale(sw, (24, 24))
            s.blit(small, (cx - 12, cy - 12))
            pygame.draw.rect(s, dim, (cx - 12, cy - 12, 24, 24), 1, border_radius=5)
        elif tool == "stream":
            pygame.draw.rect(s, (120, 26, 40), (cx - 12, cy - 12, 24, 24), border_radius=5)
            draw_arrow(s, (cx, cy), self.selected_stream_dir, 8, (255, 200, 208), 2)
        elif tool == "habitas":
            a.draw_habitas(s, (cx - 9, cy - 9), 18, [{"pos": (0, 0), "owner": -1}])
        elif tool == "azn":
            a.draw_azn(s, (cx - 9, cy - 9), 18, [{"pos": (0, 0), "qty": 40}])
        elif tool == "zone":
            col = T.player_color(self.zone_player)
            r = pygame.Rect(cx - 12, cy - 10, 24, 20)
            fill = pygame.Surface(r.size, pygame.SRCALPHA)
            fill.fill(T.with_alpha(col, 60))
            s.blit(fill, r.topleft)
            pygame.draw.rect(s, col, r, 2, border_radius=3)
        elif tool == "hazard":
            a.draw_hazards(s, (cx - 8, cy - 8), 16, [{"pos": (0, 0), "id": 3, "alive": True}])
        elif tool == "edit":
            pts = [(cx - 7, cy - 10), (cx - 7, cy + 8), (cx - 2, cy + 3), (cx + 2, cy + 11),
                   (cx + 5, cy + 9), (cx + 1, cy + 1), (cx + 7, cy + 1)]
            pygame.draw.polygon(s, dim, pts)
        elif tool == "delete":
            s.blit(icons.delete_icon(24, dim), (cx - 12, cy - 12))
        elif tool == "pan":
            s.blit(icons.pan_icon(24, dim), (cx - 12, cy - 12))

    def _draw_status_bar(self, s) -> None:
        w, h = self.screen_size
        y = h - BOTTOM_H
        bar = pygame.Rect(RAIL_W, y, w - RAIL_W - PANEL_WIDTH, BOTTOM_H)
        pygame.draw.rect(s, T.PANEL, bar)
        pygame.draw.line(s, T.LINE, bar.topleft, bar.topright)
        cy = y + BOTTOM_H // 2
        # Right: zoom and grid.
        right = bar.right - 8
        gw = 58
        self._btn(s, (right - gw, y + 4, gw, BOTTOM_H - 8), "Grid", self._toggle_grid, tip="Show or hide the grid (G)")
        right -= gw + 6
        self._btn(s, (right - 44, y + 4, 44, BOTTOM_H - 8), "Fit", self.fit_view, tip="Fit the whole map (F)")
        right -= 52
        T.text(s, f"{round(self.zoom * 100)}%", (right, cy), size=12, color=T.TEXT_DIM, anchor="midright")
        right -= 56
        # Left: toast, else what's under the cursor.
        x = bar.x + 14
        if self._toast_t > 0:
            T.text(s, "✓  " + self._toast, (x, cy), size=12, color=T.GOOD, anchor="midleft")
            return
        gx, gy = self.hover_cell
        if not self.doc.is_in_bounds(gx, gy):
            T.text(s, "Scroll to zoom · Space-drag or middle-drag to move · F to fit", (x, cy), size=12,
                   color=T.TEXT_FAINT, anchor="midleft")
            return
        cell = self.doc.get_cell(gx, gy)
        parts = [f"x {gx}  y {gy}", DENSITY_NAMES.get(cell["density"], "")]
        if cell["stream_dir"] != StreamDir.NONE:
            parts.append(f"stream flowing {STREAM_NAMES[cell['stream_dir']]}")
        if (gx, gy) in [tuple(p) for p in self.doc.habitas_points]:
            parts.append("Habitas Point")
        for n in self.doc.azn_nodes:
            if tuple(n["position"]) == (gx, gy):
                parts.append(f"AZN node · {n['quantity']}")
        for z in self.doc.injection_zones:
            rx, ry, rw, rh = z["rect"]
            if rx <= gx < rx + rw and ry <= gy < ry + rh:
                parts.append(f"{T.PLAYER_NAMES[z['player']]} zone")
                break
        T.text(s, T.ellipsize("   ·   ".join(parts), 12, right - x), (x, cy), size=12, color=T.TEXT_DIM, anchor="midleft")

    def _toggle_grid(self) -> None:
        self.show_grid = not self.show_grid

    def _draw_tooltips(self, s) -> None:
        for rect, _a, tip in self._hits:
            if tip and rect.collidepoint(self._mouse):
                f = T.font(12)
                tw, th = f.size(tip)
                box = pygame.Rect(0, 0, tw + 16, th + 10)
                if rect.x < RAIL_W:
                    box.midleft = (rect.right + 10, rect.centery)
                elif rect.y < TOP_H:
                    box.midtop = (rect.centerx, rect.bottom + 8)
                else:
                    box.midbottom = (rect.centerx, rect.top - 8)
                box.clamp_ip(pygame.Rect(0, 0, *self.screen_size))
                T.panel(s, box, color=(12, 9, 16), border=T.LINE, radius=6)
                T.text(s, tip, (box.x + 8, box.y + 5), size=12, color=T.TEXT)
                return

    # --- dialogs ------------------------------------------------------------

    def _draw_modal(self, s) -> None:
        shade = pygame.Surface(self.screen_size, pygame.SRCALPHA)
        shade.fill((4, 2, 8, 170))
        s.blit(shade, (0, 0))
        self._modal_hits = []
        m = self.modal
        draw = getattr(self, "_modal_" + m["type"])
        draw(s, m)

    def _modal_card(self, s, w, h, title, subtitle="") -> pygame.Rect:
        box = pygame.Rect(0, 0, w, h)
        box.center = (self.screen_size[0] // 2, self.screen_size[1] // 2)
        self._modal_box = box
        T.panel(s, box.inflate(2, 2), color=T.LINE, border=None, radius=16)
        T.panel(s, box, color=T.PANEL, border=T.LINE, radius=14)
        T.text(s, title, (box.x + 24, box.y + 20), size=20, color=T.TEXT, bold=True)
        if subtitle:
            T.text(s, subtitle, (box.x + 24, box.y + 50), size=12, color=T.TEXT_DIM)
        self._btn(s, (box.right - 40, box.y + 16, 26, 26), "×", self._close_modal, hits=self._modal_hits)
        return box

    def _close_modal(self) -> None:
        self.modal = None

    def _field(self, s, rect, text, caret=True) -> None:
        r = pygame.Rect(rect)
        pygame.draw.rect(s, T.VOID, r, border_radius=8)
        pygame.draw.rect(s, T.ACCENT, r, 1, border_radius=8)
        shown = text + ("|" if caret and (pygame.time.get_ticks() // 500) % 2 == 0 else "")
        T.text(s, shown, (r.x + 12, r.centery), size=15, color=T.TEXT, anchor="midleft", mono=True)

    def _modal_message(self, s, m) -> None:
        box = self._modal_card(s, 460, 170, "Heads up")
        self._wrap_text(s, m["text"], box.x + 24, box.y + 58, box.w - 48)
        self._btn(s, (box.right - 124, box.bottom - 52, 100, 34), "OK", self._close_modal,
                  primary=True, hits=self._modal_hits)

    def _wrap_text(self, s, text, x, y, w, size=13, color=T.TEXT_DIM) -> int:
        f = T.font(size)
        line = ""
        for word in text.split():
            test = (line + " " + word).strip()
            if f.size(test)[0] > w and line:
                T.text(s, line, (x, y), size=size, color=color)
                y += size + 6
                line = word
            else:
                line = test
        if line:
            T.text(s, line, (x, y), size=size, color=color)
            y += size + 6
        return y

    def _modal_confirm_discard(self, s, m) -> None:
        name = self.current_filename or "this map"
        box = self._modal_card(s, 460, 180, "Discard your changes?")
        nxt = {"new": "Starting a new map", "load": "Opening another map"}.get(m.get("next"), "Continuing")
        self._wrap_text(s, f"{nxt} throws away the unsaved edits to {name}.", box.x + 24, box.y + 60, box.w - 48)
        self._btn(s, (box.right - 236, box.bottom - 54, 100, 34), "Keep editing", self._close_modal, hits=self._modal_hits)
        self._btn(s, (box.right - 124, box.bottom - 54, 100, 34), "Discard", self._discard_and_continue,
                  danger=True, hits=self._modal_hits)

    def _modal_confirm_save_anyway(self, s, m) -> None:  # older flow, kept for compatibility
        self.modal = {"type": "save_filename", "buffer": self._save_buffer_default(), "errors": m.get("errors", [])}

    def _modal_new_map(self, s, m) -> None:
        box = self._modal_card(s, 480, 250, "New map", "Pick a size — width × height in cells.")
        x, y = box.x + 24, box.y + 82
        for i, preset in enumerate(SIZE_PRESETS):
            r = pygame.Rect(x + i * 106, y, 98, 40)
            sel = m["buffer"] == preset
            hov = self._hit(r, lambda p=preset: m.__setitem__("buffer", p), "", self._modal_hits)
            T.panel(s, r, color=T.PANEL_HI if (sel or hov) else T.mix(T.PANEL, T.PANEL_HI, 0.4),
                    border=T.ACCENT if sel else T.LINE, radius=8)
            T.text(s, preset.replace("x", " × "), r.center, size=14, color=T.TEXT if sel else T.TEXT_DIM,
                   bold=sel, anchor="center")
        y += 56
        T.text(s, "or type a size", (x, y + 6), size=12, color=T.TEXT_FAINT)
        self._field(s, (x + 110, y, 150, 34), m["buffer"])
        T.text(s, f"{MIN_MAP_SIZE}–{MAX_MAP_SIZE} per side", (x + 272, y + 17), size=11,
               color=T.TEXT_FAINT, anchor="midleft")
        self._btn(s, (box.right - 236, box.bottom - 54, 100, 34), "Cancel", self._close_modal, hits=self._modal_hits)
        self._btn(s, (box.right - 124, box.bottom - 54, 100, 34), "Create", self._confirm_modal,
                  primary=True, hits=self._modal_hits)

    def _modal_save_filename(self, s, m) -> None:
        errors = m.get("errors") or []
        h = 220 + (26 + 20 * min(4, len(errors)) if errors else 0)
        then_play = m.get("then") == "play"
        box = self._modal_card(s, 500, h, "Save map", "Saved in the maps/ folder." +
                               ("  Then it opens in a new match." if then_play else ""))
        x, y = box.x + 24, box.y + 82
        self._field(s, (x, y, box.w - 48, 38), m["buffer"])
        y += 52
        if errors:
            T.text(s, "Not playable yet:", (x, y), size=12, color=T.GOLD, bold=True)
            y += 22
            for e in errors[:4]:
                T.text(s, "•  " + T.ellipsize(e.replace("Player 1", "Cyan").replace("Player 2", "Amber"), 12, box.w - 60),
                       (x, y), size=12, color=T.GOLD)
                y += 20
        label = "Save anyway" if errors else ("Save & play" if then_play else "Save")
        self._btn(s, (box.right - 266, box.bottom - 54, 110, 34), "Cancel", self._close_modal, hits=self._modal_hits)
        self._btn(s, (box.right - 144, box.bottom - 54, 120, 34), label, self._confirm_modal,
                  primary=True, hits=self._modal_hits)

    def _thumb(self, path: str) -> "pygame.Surface | None":
        try:
            key = (path, os.path.getmtime(path))
        except OSError:
            return None
        if key not in self._thumbs:
            m = map_loader.load_from_file(path)
            if m is None:
                return None
            from nanobot.ui.playback.arena import bake_terrain
            t = bake_terrain(m, 4, zones=True)
            for hp in m.habitas_points:
                pygame.draw.circle(t, T.GOLD, (hp[0] * 4 + 2, hp[1] * 4 + 2), 3)
            for n in m.azn_nodes:
                pygame.draw.circle(t, T.GOOD, (n["position"][0] * 4 + 2, n["position"][1] * 4 + 2), 2)
            self._thumbs[key] = (t, m)
        return self._thumbs[key]

    def _modal_load_picker(self, s, m) -> None:
        files = m["files"]
        cols = 3
        cw, ch = 196, 214
        rows = (len(files) + cols - 1) // cols
        w = cols * cw + (cols - 1) * 12 + 48
        h = 96 + rows * (ch + 12) + 12
        h = min(h, self.screen_size[1] - 40)
        box = self._modal_card(s, w, h, "Open a map", "Maps in the maps/ folder.")
        for i, path in enumerate(files):
            r = pygame.Rect(box.x + 24 + (i % cols) * (cw + 12), box.y + 84 + (i // cols) * (ch + 12), cw, ch)
            if r.bottom > box.bottom - 8:
                break
            current = self.current_filename == os.path.basename(path)
            hov = self._hit(r, lambda p=path: self._pick_file(p), "", self._modal_hits)
            T.panel(s, r, color=T.PANEL_HI if hov else T.mix(T.PANEL, T.PANEL_HI, 0.4),
                    border=T.ACCENT if (hov or current) else T.LINE, radius=10)
            got = self._thumb(path)
            tr = pygame.Rect(r.x + 12, r.y + 12, cw - 24, 136)
            pygame.draw.rect(s, T.VOID, tr, border_radius=6)
            if got:
                t, mm = got
                k = min(tr.w / t.get_width(), tr.h / t.get_height())
                img = pygame.transform.smoothscale(t, (max(1, int(t.get_width() * k)), max(1, int(t.get_height() * k))))
                s.blit(img, img.get_rect(center=tr.center))
                T.text(s, T.ellipsize(map_loader.derive_map_name(path), 14, cw - 24, bold=True),
                       (r.x + 12, r.y + 158), size=14, color=T.TEXT, bold=True)
                T.text(s, f"{mm.width} × {mm.height} · {len(mm.habitas_points)} points · {len(mm.azn_nodes)} nodes",
                       (r.x + 12, r.y + 182), size=11, color=T.TEXT_DIM)
            else:
                T.text(s, os.path.basename(path), (r.x + 12, r.y + 158), size=13, color=T.DANGER)

    def _pick_file(self, path: str) -> None:
        self.modal = None
        self._load_map_from_file(path)
