"""The match screen: set up a match, watch it, and see who won.

Layout
  top     scoreboard: both strategies, live scores and a tug-of-war bar
  centre  the arena (arena.py): the body, the swarms, the action
  right   side panel (Tab hides it): army sizes, score race graph,
          play-by-play and the bot inspector
  bottom  transport: play / step / speed, a timeline with the match's
          key moments marked on it, and New match / Replays

Overlays: "New match" (pick a map and two strategies), "Simulating…",
and the end-of-match result card.

The Lab (v0.0.40, lab.py draws it): a strategy's own notes (marks, lines,
bot.say) over the arena (D), crash cards with the traceback, Live rerun
when a strategy file is saved (L), and the test bench (B).

Only presentation lives here; matches run in SimulationCore on a
background thread (a strategy-heavy match takes real time and must not
freeze the window), and replays are the same MatchLog JSON as always."""

from __future__ import annotations

import glob
import math
import os
import random
import threading
import time

import pygame

from nanobot.core import bot_type_registry as BotTypeRegistry
from nanobot.core import user_prefs
from nanobot.core.map_data import MapData
from nanobot.core.map_loader import load_from_file
from nanobot.core.match_log import MatchLog
from nanobot.core.simulation_core import SimulationCore
from nanobot.ui import icons
from nanobot.ui import theme as T
from nanobot.tournament.bench import Bench
from nanobot.ui.playback import lab
from nanobot.academy import goals as academy_goals
from nanobot.academy import progress as academy_progress
from nanobot.academy.missions import map_path as mission_map_path
from nanobot.ui.academy import mission_ui
from nanobot.ui.academy import code_panel
from nanobot.ui.academy.code_editor import CodeEditor
from nanobot.ui.playback.arena import Arena, bake_terrain
from nanobot.ui.widgets import Button, FileBrowserModal, FilePickerModal, draw_hover_tooltips, shown_path

CELL_SIZE = 14
TOP_H = 64
BOTTOM_H = 64
PANEL_W = 290
CODE_HEAD_H = 44   # the bar above the in-game code editor (v0.0.44)
_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STRATEGIES_DIR = os.path.join(_ROOT, "strategies")
MAPS_DIR = os.path.join(_ROOT, "maps")
REPLAYS_DIR = os.path.join(_ROOT, "replays")

SPEEDS = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0]

NEW_STRATEGY = '''"""My strategy.

what_to_do_next() runs every turn: look at the map, then give each bot one
command. Save this file while the match screen is open with Live on and the
match plays again by itself. New to Python? Try the Academy first.

Docs: docs/STRATEGY_API.md · Notes on screen: bot.say(), self.mark(), self.line()
In VS Code: hover any name for its docs, type "bot." for the list (docs/VSCODE.md).
"""

from nanobot.api.bot_proxy import BotProxy
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.types import BUILD_COST, Position


def distance(a: Position, b: Position) -> int:
    """Steps between two cells (no diagonals)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class MyStrategy(NanoStrategy):
    def __init__(self):
        super().__init__()
        # Anything you store on self is remembered between turns.

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        nano_ai = next((b for b in my_bots if b.type == "NanoAI"), None)
        if nano_ai is None:
            return

        # Plant a needle on the nearest free Habitas Point.
        free = [p for p in map_info.habitas_points if p.owner_id == -1]
        if not free:
            nano_ai.say("all taken")
            return
        target = min(free, key=lambda p: distance(nano_ai.position, p.position)).position
        self.mark(target, "target", "yellow")
        if distance(nano_ai.position, target) == 1:
            if map_info.azn_bank >= BUILD_COST["NanoNeedle"]:
                nano_ai.build("NanoNeedle", target)
            else:
                nano_ai.say("saving AZN")
                nano_ai.stop()
        else:
            nano_ai.move_to(target)

        # Next: build NanoCollectors to carry AZN into your needles.
'''
TURNS_PER_SECOND = 8.0
MIN_ZOOM, MAX_ZOOM = 0.5, 6.0
MOBILE = {"NanoAI", "NanoExplorer", "NanoCollector", "NanoContainer", "NanoIPCreator", "NanoBlocker"}
TYPE_ORDER = ["NanoAI", "NanoCollector", "NanoContainer", "NanoNeedle", "NanoExplorer",
              "NanoBlocker", "NanoWall", "NanoIPCreator"]
TYPE_SHORT = {"NanoAI": "Commander", "NanoCollector": "Collector", "NanoContainer": "Container",
              "NanoNeedle": "Needle", "NanoExplorer": "Explorer", "NanoBlocker": "Blocker",
              "NanoWall": "Wall", "NanoIPCreator": "IP creator"}

# Shown on a first run, before the player has ever picked anything: a
# real, lively matchup instead of an empty form.
FIRST_RUN = ("marrow_junction.json", "example_full_roster.py", "example_combat.py")


def _stem(path: str | None) -> str:
    return os.path.basename(path).rsplit(".", 1)[0] if path else ""


def _pretty(path: str | None) -> str:
    s = _stem(path)
    return s.replace("_", " ") if s else "—"


class PlaybackViewer:
    def __init__(self, screen_size: tuple[int, int], replay_path: str | None = None,
                 autostart: bool = False, mission=None):
        self.screen_size = screen_size
        self.on_back_to_menu = None
        # Academy (v0.0.41): a mission runs the player's academy/ file on the
        # mission's map against its opponent, with goals checked as it plays.
        self.mission = mission
        self.on_next_mission = None             # callback(): open the next mission
        self.mission_tracker = None
        self._mission_hints = 0
        self._mission_runs = 0
        self._mission_card_rect = None
        # v0.0.44: missions are written in an editor next to the arena, with
        # a Toolbox of the API and a panel saying what the code did each turn.
        self.editor = CodeEditor((0, 0, 10, 10)) if mission is not None else None
        if self.editor is not None:
            self.editor.on_run = self._run_code
        self._toolbox_groups = []
        self._toolbox_hits: list = []
        self._toolbox_scroll = 0
        self._trace_scroll = 0
        self._trace_h = 0
        self._pause_at_turn: int | None = None
        # Opening a mission only shows the map (one turn, not graded, not
        # counted) until the player presses Run (v0.0.45).
        self._preview = False
        self._code_status = ""          # shown in the editor bar
        self._code_status_bad = False

        self.arena = Arena()
        self.picker = FilePickerModal()
        self.browser = FileBrowserModal()

        self.match_seed: int | None = None
        self.seed_locked = False
        self.playing = False
        self.speed_index = 2
        self._accum = 0.0
        self.zoom = 1.5
        self.scroll_x = 0
        self.scroll_y = 0
        self.selected_bot_id: int | None = None
        self.follow_selected = False
        self.panel_open = True
        self._left_down_pos = None
        self._left_dragged = False
        self._scrubbing = False
        self._feed_rects: list = []
        self.toast = ""
        self._toast_t = 0.0

        # The Lab.
        self.notes_for: int | None = None       # whose notes are drawn (D)
        self._notes_off = False                  # the player turned them off
        self._has_notes = [False, False]
        self._dismissed_errors: set = set()
        self._err_links: list = []               # (rect, action, player) for the crash cards
        self.error_player: int | None = None     # traceback overlay
        self.live = False                         # rerun when a strategy file is saved (L)
        self._live_mtimes: dict = {}
        self._live_poll = 0.0
        self._live_resume: tuple[int, bool] | None = None
        self._live_queued = ""
        self._rerun_reason = ""
        self.bench: Bench | None = None
        self._bench_mine: str | None = None
        self._bench_opponents: list[str] = []
        self._bench_maps: list[str] = []
        self._bench_map_names: dict = {}
        self._bench_cells: list = []
        self._bench_hover: dict | None = None

        self.running_match = False
        self._match_thread: threading.Thread | None = None
        self._match_result: dict | None = None
        self._match_started_at = 0.0

        # Overlays: "setup" | "result" | None. Exposed as .modal so the
        # app's Escape handling closes an overlay before leaving the screen.
        self.overlay: str | None = None
        self._result_dismissed = False

        self.log: MatchLog | None = None
        self.map: MapData | None = None
        self.missing_map_name: str | None = None
        self.current_frame = 0
        self._frame_index_cache: dict[int, dict[int, dict]] = {}
        self._headings: dict[int, tuple[float, float]] = {}
        self._fx_frame = -1
        self._popup_acc = [0, 0]
        self._popup_clock = 0.0
        self._thumbs: dict = {}
        self._scripts: dict = {}

        self.canvas_rect = pygame.Rect(0, TOP_H, 0, 0)
        self._recompute_canvas_rect()

        self.selected_map = user_prefs.existing_file("last_map")
        last = user_prefs.existing_files("last_strategies")
        self.selected_p0 = last[0] if len(last) > 0 else None
        self.selected_p1 = last[1] if len(last) > 1 else None
        self._fill_first_run_defaults()

        self._build_controls()
        if mission is not None:
            self._start_mission()
        elif replay_path is not None:
            self._load_replay(replay_path)
            self._init_selection_from_log()
        else:
            self._index_replay()
            self.overlay = "setup"
        if autostart and self.log is None and mission is None:
            self._restart_match()

    @property
    def modal(self):
        if self.overlay == "setup" and self.log is None:
            return None  # nothing behind it: Escape should leave the screen
        return self.overlay

    # ------------------------------------------------------------------ setup

    def _fill_first_run_defaults(self) -> None:
        m, a, b = FIRST_RUN
        if self.selected_map is None and os.path.exists(os.path.join(MAPS_DIR, m)):
            self.selected_map = os.path.join(MAPS_DIR, m)
        if self.selected_p0 is None and os.path.exists(os.path.join(STRATEGIES_DIR, a)):
            self.selected_p0 = os.path.join(STRATEGIES_DIR, a)
        if self.selected_p1 is None and os.path.exists(os.path.join(STRATEGIES_DIR, b)):
            self.selected_p1 = os.path.join(STRATEGIES_DIR, b)

    def _init_selection_from_log(self) -> None:
        strategies = list(self.log.player_strategies) if self.log else []
        if len(strategies) > 0 and os.path.exists(strategies[0]):
            self.selected_p0 = strategies[0]
        if len(strategies) > 1 and os.path.exists(strategies[1]):
            self.selected_p1 = strategies[1]
        map_path = self._resolve_map_path(self.log.map_name) if self.log else None
        if map_path is not None:
            self.selected_map = map_path

    def _load_replay(self, replay_path: str) -> None:
        self.log = MatchLog.load_from_file(replay_path)
        if self.log is not None and not self.log.frames:
            self.log = None  # valid JSON but not a match (or an empty one)
        self.map = None
        self.missing_map_name = None
        if self.log is not None:
            map_path = self._resolve_map_path(self.log.map_name)
            self.map = load_from_file(map_path) if map_path else None
            if self.map is None:
                self.missing_map_name = self.log.map_name or "(unnamed)"
        if self.map is None:
            self.map = MapData(40, 40)
        self.arena.set_map(self.map)
        self.current_frame = 0
        self.selected_bot_id = None
        self.follow_selected = False
        self._accum = 0.0
        self._frame_index_cache = {}
        self._headings = {}
        self._fx_frame = 0
        self._result_dismissed = False
        self.overlay = None
        self._index_replay()
        if not self._notes_off and (self.notes_for is None or not self._has_notes[self.notes_for]):
            self.notes_for = next((p for p in (0, 1) if self._has_notes[p]), None)
        self._dismissed_errors = set()
        if self.log is not None and self.log.seed is not None:
            self.match_seed = self.log.seed
        self._refresh_seed_label()
        self._fit_view()
        self._set_playing(self.log is not None)

    def _resolve_map_path(self, map_name: str) -> str | None:
        if self.selected_map and os.path.exists(self.selected_map):
            chosen = load_from_file(self.selected_map)
            if chosen is not None and chosen.map_name == map_name:
                return self.selected_map
        if not os.path.exists(MAPS_DIR):
            return None
        for fname in sorted(os.listdir(MAPS_DIR)):
            if fname.endswith(".json"):
                candidate = load_from_file(os.path.join(MAPS_DIR, fname))
                if candidate is not None and candidate.map_name == map_name:
                    return os.path.join(MAPS_DIR, fname)
        return None

    def _index_replay(self) -> None:
        """One pass over the match: who owns which bot, the play-by-play,
        timeline markers, per-player stats and the score race."""
        self._bot_meta: dict[int, tuple[int, str]] = {}
        self._timeline: list[tuple[int, str, int]] = []      # (turn, text, player or -1)
        self._marks: list[tuple[int, str, int]] = []         # (frame, kind, player)
        self._stats = [dict(built=0, lost=0, azn=0, kills=0, peak=0) for _ in range(2)]
        self._score_series: list[tuple[int, int]] = []
        self._rate_series: list[tuple[int, int]] = []  # v0.0.42+ replays: points earned each turn
        self._has_hazards = False
        self._has_notes = [False, False]
        if self.log is None:
            return
        for i, f in enumerate(self.log.frames):
            if f.get("hazards"):
                self._has_hazards = True
            for p in f.get("debug", {}):
                if p in ("0", "1"):
                    self._has_notes[int(p)] = True
            for b in f["bots"]:
                if b["id"] not in self._bot_meta:
                    self._bot_meta[b["id"]] = (b["owner"], b["type"])
            s0 = int(f["scores"].get("0", 0))
            s1 = int(f["scores"].get("1", 0))
            self._score_series.append((s0, s1))
            r = f.get("rates")
            if r is not None:
                self._rate_series.append((int(r.get("0", r.get(0, 0))), int(r.get("1", r.get(1, 0)))))
            for e in f.get("events", []):
                t = e.get("type")
                owner = None
                if t == "bot_built":
                    owner = self._bot_meta.get(e["new_bot"], (None,))[0]
                    if owner in (0, 1):
                        self._stats[owner]["built"] += 1
                        self._marks.append((i, "built", owner))
                elif t == "bot_destroyed":
                    owner = e.get("owner", self._bot_meta.get(e["bot_id"], (None,))[0])
                    if owner in (0, 1):
                        self._stats[owner]["lost"] += 1
                        if e.get("by") == "attack":
                            self._stats[1 - owner]["kills"] += 1
                        self._marks.append((i, "kill", owner))
                elif t == "azn_collected":
                    o = self._bot_meta.get(e.get("bot_id"), (None,))[0]
                    if o in (0, 1):
                        self._stats[o]["azn"] += e.get("amount", 0)
                elif t in ("strategy_error", "strategy_timeout"):
                    self._marks.append((i, "error", e.get("player", 0)))
                text = self._event_text(e)
                if text and not (self._timeline and self._timeline[-1][1] == text):
                    player = e.get("player", owner if owner is not None else -1)
                    self._timeline.append((f["turn"], text, player if player is not None else -1))
        for p in (0, 1):
            self._stats[p]["peak"] = max((s[p] for s in self._score_series), default=0)
        # Lead changes are the story beats worth marking on the timeline.
        lead = None
        for i, (a, b) in enumerate(self._score_series):
            now = 0 if a > b else (1 if b > a else lead)
            if now is not None and now != lead and lead is not None:
                self._marks.append((i, "lead", now))
            lead = now

    def _event_text(self, e: dict) -> str | None:
        t = e.get("type")

        def name(p):
            return T.PLAYER_NAMES[p % len(T.PLAYER_NAMES)]

        if t == "discovered":
            what = "a hidden point" if e.get("what") == "habitas_point" else "a hidden AZN node"
            x, y = e.get("at", ("?", "?"))
            return f"{name(e.get('player', 0))} found {what} at ({x}, {y})"
        if t == "bot_built":
            owner, typ = self._bot_meta.get(e["new_bot"], (None, e.get("type_name", "?")))
            what = TYPE_SHORT.get(e.get("type_name", typ), typ)
            article = "an" if what[0].lower() in "aeiou" else "a"
            return f"{name(owner)} built {article} {what}" if owner is not None else None
        if t == "bot_destroyed":
            owner, typ = self._bot_meta.get(e["bot_id"], (e.get("owner"), "bot"))
            cause = {"attack": "was shot down", "hazard": "was eaten by a white cell"}.get(e.get("by"), "was destroyed")
            return f"{name(owner)} {TYPE_SHORT.get(typ, typ)} {cause}"
        if t in ("auto_destruct", "self_destruct"):
            owner, typ = self._bot_meta.get(e["bot_id"], (None, "bot"))
            if owner is None:
                return None
            verb = "crumbled" if t == "auto_destruct" else "self-destructed"
            return f"{name(owner)} {TYPE_SHORT.get(typ, typ)} {verb}"
        if t == "hazard_destroyed":
            return "A white cell was destroyed"
        if t == "injection_point_created":
            return f"{name(e['player'])} opened a new injection point"
        if t == "strategy_error":
            return f"{name(e['player'])} strategy crashed: {e.get('error', '?')} — turn lost"
        if t == "strategy_timeout":
            return f"{name(e['player'])} strategy took {e.get('ms', '?')} ms — turn lost"
        return None

    # ----------------------------------------------------------------- layout

    def resize(self, screen_size):
        self.screen_size = screen_size
        self._recompute_canvas_rect()
        self._build_controls()
        self._clamp_scroll()
        if self.overlay == "result":
            self._layout_result()

    @property
    def escape_back(self):
        """Where Escape goes when nothing is open: a mission returns to the Academy."""
        return self._back if self.mission is not None else None

    def _code_w(self) -> int:
        """Width of the code column in a mission (0 otherwise)."""
        if self.editor is None:
            return 0
        return max(420, min(640, int(self.screen_size[0] * 0.36)))

    def _recompute_canvas_rect(self):
        pw = PANEL_W if self.panel_open else 0
        cw = self._code_w()
        self.canvas_rect = pygame.Rect(cw, TOP_H, max(0, self.screen_size[0] - pw - cw),
                                       max(0, self.screen_size[1] - TOP_H - BOTTOM_H))
        if self.editor is not None:
            W, H = self.screen_size
            body = H - TOP_H - BOTTOM_H - CODE_HEAD_H
            trace_h = max(150, min(320, int(body * 0.36)))
            self.code_head_rect = pygame.Rect(0, TOP_H, cw, CODE_HEAD_H)
            self.editor.rect = pygame.Rect(0, TOP_H + CODE_HEAD_H, cw, body - trace_h)
            self.trace_rect = pygame.Rect(0, self.editor.rect.bottom, cw, trace_h)
            self.toolbox_rect = pygame.Rect(W - PANEL_W, TOP_H, PANEL_W, H - TOP_H - BOTTOM_H)

    def _build_controls(self):
        W, H = self.screen_size
        y = H - BOTTOM_H + (BOTTOM_H - 40) // 2
        self.btn_play = Button((14, y, 40, 40), "", on_click=self._toggle_play, tooltip="Play / pause (Space)")
        self.btn_play.primary = True
        self.btn_step_back = Button((60, y + 4, 32, 32), "", icon=icons.step_back_icon(18, T.TEXT),
                                    on_click=lambda: self._step(-1), tooltip="Previous turn (←)")
        self.btn_step_fwd = Button((96, y + 4, 32, 32), "", icon=icons.step_forward_icon(18, T.TEXT),
                                   on_click=lambda: self._step(1), tooltip="Next turn (→)")
        self._set_playing(self.playing)

        self.btn_new = Button((W - 128, y + 2, 116, 36), "New match", on_click=self._open_setup,
                              tooltip="Pick a map and strategies (N)")
        self.btn_replays = Button((W - 128 - 96, y + 2, 88, 36), "Replays", on_click=self._open_replay_picker,
                                  tooltip="Open a saved match")
        self.btn_fit = Button((W - 128 - 96 - 60, y + 2, 52, 36), "Fit", on_click=self._refit,
                              tooltip="Fit the whole body on screen (F)")
        self.btn_live = Button((self.btn_fit.rect.x - 74, y + 2, 66, 36), "Live", on_click=self._toggle_live,
                               tooltip="Rerun the match on the same seed whenever you save a strategy file (L)")
        x = 142
        self.speed_rects = []
        for i, s in enumerate(SPEEDS):
            label = {0.25: "¼", 0.5: "½"}.get(s, f"{int(s)}")
            self.speed_rects.append((pygame.Rect(x, y + 6, 30, 28), i, label + "×"))
            x += 32
        self.timeline_rect = pygame.Rect(x + 16, y + 4, max(60, self.btn_live.rect.left - 16 - (x + 16)), 32)

        self.btn_menu = Button((12, 14, 84, 36), "‹ Menu", on_click=self._back, tooltip="Back to the main menu (Esc)")
        self.btn_panel = Button((W - 84, 14, 72, 36), "Panel", on_click=self._toggle_panel,
                                tooltip="Show / hide the side panel (Tab)")
        self.btn_notes = Button((W - 84 - 130, 14, 122, 36), "Notes", on_click=self._cycle_notes,
                                tooltip="Show a strategy's own notes: self.mark, self.line, bot.say (D)")
        self.btn_bench_top = Button((104, 14, 84, 36), "Bench", on_click=self._show_bench,
                                    tooltip="Back to the test bench (B)")

        # Setup overlay.
        cw, ch = 760, 500
        card = pygame.Rect(0, 0, cw, ch)
        card.center = (W // 2, H // 2)
        self.setup_rect = card
        col_w = (cw - 48 - 24) // 3
        top = card.y + 80
        self.card_map = pygame.Rect(card.x + 24, top, col_w, 226)
        self.card_p0 = pygame.Rect(self.card_map.right + 12, top, col_w, 226)
        self.card_p1 = pygame.Rect(self.card_p0.right + 12, top, col_w, 226)
        self.btn_swap = Button((0, 0, 52, 26), "Swap", on_click=self._swap_players, tooltip="Swap sides")
        self.btn_start = Button((card.right - 24 - 200, card.bottom - 24 - 48, 200, 48), "▶  Start match",
                                on_click=self._restart_match)
        self.btn_start.primary = True
        self.btn_seed = Button((card.x + 24, card.bottom - 24 - 44, 200, 40), "", on_click=self._toggle_seed_lock,
                               tooltip="Locked: the next match plays out exactly the same way")
        self.btn_setup_replays = Button((self.btn_seed.rect.right + 10, card.bottom - 24 - 44, 140, 40),
                                        "Open a replay…", on_click=self._open_replay_picker)
        self.btn_setup_bench = Button((self.btn_setup_replays.rect.right + 10, card.bottom - 24 - 44, 130, 40),
                                      "Test bench…", on_click=self._start_bench,
                                      tooltip="Play Cyan's strategy against every other one on every map (B)")
        self.btn_new_strategy = Button((card.right - 52 - 150, card.y + 18, 150, 30), "+ New strategy",
                                       on_click=self._new_strategy,
                                       tooltip="Create a strategy file to edit, play it as Cyan and rerun on every save")
        self.btn_setup_close = Button((card.right - 44, card.y + 16, 28, 28), "×", on_click=self._close_overlay,
                                      tooltip="Back to the match (Esc)")
        self._refresh_seed_label()

        # Result overlay.
        rw, rh = 560, 380
        rc = pygame.Rect(0, 0, rw, rh)
        rc.center = (self.canvas_rect.centerx, self.canvas_rect.centery)
        self.result_rect = rc
        bw = (rw - 48 - 20) // 3
        by = rc.bottom - 24 - 44
        self.btn_rematch = Button((rc.x + 24, by, bw, 44), "Rematch", on_click=self._rematch,
                                  tooltip="Same matchup, new random seed (R)")
        self.btn_rematch.primary = True
        self.btn_watch = Button((rc.x + 24 + bw + 10, by, bw, 44), "Watch again", on_click=self._watch_again)
        self.btn_result_new = Button((rc.x + 24 + 2 * (bw + 10), by, bw, 44), "New match", on_click=self._open_setup)

        # Academy buttons.
        if self.editor is not None:
            hr = self.code_head_rect
            self.btn_run = Button((hr.right - 12 - 150, hr.y + 6, 150, 32), "▶  Run  Ctrl+Enter",
                                  on_click=self._run_code,
                                  tooltip="Save your code and play the mission with it (Ctrl+Enter)")
            self.btn_run.primary = True
        self.btn_m_code = Button((W - 128 - 96 - 40, y + 2, 120, 36), "Open my code", on_click=self._open_mission_code,
                                 tooltip="Open your file for this mission in your editor (O)")
        self.btn_m_hint_bar = Button((W - 128, y + 2, 116, 36), "Hint", on_click=self._show_mission_hint_bar,
                                     tooltip="Show the next hint for this mission (H)")
        self.btn_m_next = Button((0, 0, 10, 10), "Next mission ›", on_click=self._next_mission)
        self.btn_m_code_result = Button((0, 0, 10, 10), "Edit my code", on_click=self._edit_code_from_result)
        self.btn_m_hint = Button((0, 0, 10, 10), "Show a hint", on_click=self._show_mission_hint)
        if self.mission is not None:
            if self.mission.book_file:
                self.btn_menu.text = "‹ Menu"
                self.btn_menu.tooltip = "Back to the main menu (Esc)"
            else:
                self.btn_menu.text = "‹ Academy"
                self.btn_menu.tooltip = "Back to the Academy (Esc)"
            self.btn_fit.rect.x = self.btn_m_hint_bar.rect.x - 60
            self.btn_live.rect.x = self.btn_fit.rect.x - 74
            self.timeline_rect.width = max(60, self.btn_fit.rect.left - 16 - self.timeline_rect.x)

        # Traceback overlay.
        ec = pygame.Rect(0, 0, min(760, W - 80), min(520, H - 80))
        ec.center = (W // 2, H // 2)
        self.error_rect = ec
        self.btn_err_open = Button((ec.x + 24, ec.bottom - 24 - 44, 170, 44), "Open in editor",
                                   on_click=self._open_error_file, tooltip="Open the strategy file in your editor")
        self.btn_err_open.primary = True
        self.btn_err_goto = Button((ec.x + 24 + 180, ec.bottom - 24 - 44, 150, 44), "Go to that turn",
                                   on_click=self._goto_error_turn)
        self.btn_err_close = Button((ec.right - 24 - 110, ec.bottom - 24 - 44, 110, 44), "Close",
                                    on_click=self._close_overlay)

        # Test bench overlay.
        bc = pygame.Rect(0, 0, max(640, W - 120), max(420, H - 100))
        bc.center = (W // 2, H // 2)
        self.bench_rect = bc
        self.btn_bench_close = Button((bc.right - 44, bc.y + 16, 28, 28), "×", on_click=self._close_overlay,
                                      tooltip="Close (Esc) — the results stay; B brings them back")
        self.btn_bench_stop = Button((bc.right - 24 - 120, bc.bottom - 24 - 36, 120, 36), "Stop",
                                     on_click=self._stop_bench)
        self.btn_bench_again = Button((bc.right - 24 - 120, bc.bottom - 24 - 36, 120, 36), "Run again",
                                      on_click=self._rerun_bench)

    def _active_buttons(self):
        if self.running_match:
            return []
        if self.overlay == "setup":
            b = [self.btn_start, self.btn_seed, self.btn_setup_replays, self.btn_setup_bench, self.btn_swap,
                 self.btn_new_strategy]
            if self.log is not None:
                b.append(self.btn_setup_close)
            return b + [self.btn_menu]
        if self.overlay == "result" and self.mission is not None:
            passed = self.mission_tracker is not None and self.mission_tracker.stars() > 0
            b = [self.btn_watch, self.btn_m_code_result, self.btn_menu]
            if passed and self.on_next_mission:
                b.insert(0, self.btn_m_next)
            if not passed:
                b.insert(0, self.btn_m_hint)
            return b
        if self.overlay == "result":
            return [self.btn_rematch, self.btn_watch, self.btn_result_new, self.btn_menu]
        if self.overlay == "error":
            b = [self.btn_err_close, self.btn_menu]
            err = self._error_of(self.error_player)
            if self._error_path(self.error_player):
                b.insert(0, self.btn_err_open)
            if err and err.get("turn", 0) > 0:
                b.insert(0, self.btn_err_goto)
            return b
        if self.overlay == "bench":
            b = [self.btn_bench_close, self.btn_menu]
            if self.bench is not None:
                b.insert(0, self.btn_bench_again if self.bench.done else self.btn_bench_stop)
            return b
        if self.log is None:
            return [self.btn_menu] + ([self.btn_bench_top] if self.bench is not None else [])
        if self.mission is not None:
            b = [self.btn_play, self.btn_step_back, self.btn_step_fwd, self.btn_fit,
                 self.btn_m_hint_bar, self.btn_menu, self.btn_panel, self.btn_run]
            if any(self._has_notes):
                b.append(self.btn_notes)
            return b
        b = [self.btn_play, self.btn_step_back, self.btn_step_fwd, self.btn_fit, self.btn_live, self.btn_replays,
             self.btn_new, self.btn_menu, self.btn_panel]
        if any(self._has_notes):
            b.append(self.btn_notes)
        if self.bench is not None:
            b.append(self.btn_bench_top)
        return b

    # ---------------------------------------------------------------- camera

    def _cs(self) -> float:
        return CELL_SIZE * self.zoom

    def _fit_view(self):
        if self.map is None or self.canvas_rect.width <= 0:
            return
        pad = 28
        inset = self._top_inset()
        fit = min((self.canvas_rect.width - pad) / (self.map.width * CELL_SIZE),
                  (self.canvas_rect.height - pad - inset) / (self.map.height * CELL_SIZE))
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, fit))
        self._clamp_scroll()

    def _top_inset(self) -> int:
        """Room kept free above the map for the mission card."""
        if self.mission is None:
            return 0
        rows = len(self.mission.required) + len(self.mission.bonus)
        return 12 + mission_ui.mission_card_height([None] * rows) + 4

    def _refit(self):
        self.follow_selected = False
        self._fit_view()

    def _clamp_scroll(self):
        size = self._cs()
        mw = int(self.map.width * size) if self.map else 0
        mh = int(self.map.height * size) if self.map else 0
        inset = self._top_inset()
        for attr, mp, cp in (("scroll_x", mw, self.canvas_rect.width), ("scroll_y", mh, self.canvas_rect.height)):
            if attr == "scroll_y" and inset and mp <= cp - inset:
                self.scroll_y = -(inset + (cp - inset - mp) // 2)
            elif mp <= cp:
                setattr(self, attr, -(cp - mp) // 2)
            else:
                setattr(self, attr, max(-40, min(getattr(self, attr), mp - cp + 40)))

    def _origin(self):
        sx, sy = self.arena.shake_offset()
        return (self.canvas_rect.x - self.scroll_x + sx, self.canvas_rect.y - self.scroll_y + sy)

    # ---------------------------------------------------------------- actions

    def _set_playing(self, playing: bool):
        self.playing = playing
        if hasattr(self, "btn_play"):
            self.btn_play.icon = icons.pause_icon(20, T.BG) if playing else icons.play_icon(20, T.BG)

    def _toggle_play(self):
        if self.log is None:
            return
        if self._preview:
            return self._run_code()  # nothing to watch yet: Play means Run
        if not self.playing and self.current_frame >= len(self.log.frames) - 1:
            self._jump_to(0)
        self._set_playing(not self.playing)

    def _step(self, delta: int):
        if self.log is None:
            return
        self._set_playing(False)
        self._jump_to(self.current_frame + delta, effects=delta == 1)

    def _jump_to(self, frame_index: int, effects: bool = False):
        if self.log is None or not self.log.frames:
            return
        self.current_frame = max(0, min(len(self.log.frames) - 1, frame_index))
        self._accum = 0.0
        if effects:
            self._spawn_effects(self.current_frame)
        self._fx_frame = self.current_frame
        if self.current_frame < len(self.log.frames) - 1:
            self._result_dismissed = False

    def _jump_to_turn(self, turn: int):
        if self.log is None:
            return
        for i, f in enumerate(self.log.frames):
            if f["turn"] >= turn:
                return self._jump_to(i)
        self._jump_to(len(self.log.frames) - 1)

    def _change_speed(self, delta: int):
        self.speed_index = max(0, min(len(SPEEDS) - 1, self.speed_index + delta))

    def _toggle_panel(self):
        self.panel_open = not self.panel_open
        self._recompute_canvas_rect()
        self._build_controls()
        self._fit_view()

    def _back(self):
        if self.editor is not None:
            if self.editor.dirty:
                self.editor.save()
            self.editor.blur()
        if self.on_back_to_menu:
            self.on_back_to_menu()

    # ------------------------------------------------------------- Academy

    def _start_mission(self):
        m = self.mission
        self.selected_map = mission_map_path(m)
        self.selected_p0 = m.work_path
        self.selected_p1 = m.opponent
        self.match_seed, self.seed_locked = m.seed, True
        # Slow enough to follow "what your code did" (v0.0.44): 2x for short
        # missions, 4x for the long ones, 8x for the full-match exam.
        self.speed_index = 5 if m.max_turns > 900 else (4 if m.max_turns > 450 else 3)
        self._mission_hints = 0 if m.book_file else academy_progress.of(m.id)["hints"]
        self.overlay = None
        m.ensure_work_file()
        self.editor.load(m.work_path)
        self._toolbox_groups = code_panel.toolbox_groups(self.editor.text)
        self.live = False
        self._code_status = "Read the goals, change the code, then press Run (Ctrl+Enter)."
        self._preview = True
        self._restart_match()

    def _mission_loaded(self):
        """A mission run finished: check the goals, save progress, play it."""
        m = self.mission
        self.mission_tracker = academy_goals.track(m, self.log.frames)
        t = self.mission_tracker
        stars = t.stars()
        first = None
        if stars:
            first = max([t.met.get(i, 0) for i, g in enumerate(m.required) if g.kind == "event"] or [0])
        if not m.book_file:          # book examples never touch Academy progress
            academy_progress.record_attempt(m.id, stars, first)
        self._mission_runs += 1
        if self._mission_runs > 1:
            total = 1 + len(m.bonus)
            self._flash(f"Run {self._mission_runs} · " + (f"{stars} of {total} stars" if stars else "not passed yet"))
        self._live_resume = None
        self._jump_to(0)
        self._set_playing(True)
        # Point the editor at the first problem, and stop the replay there.
        err = self._error_of(0)
        self.editor.error_line = err.get("line") if err else None
        self._pause_at_turn = err["turn"] if err and err.get("turn", 0) > 0 else None
        if err:
            where = f"line {err['line']}" if err.get("line") else "your file"
            when = f" on turn {err['turn']}" if err.get("turn", 0) > 0 else ""
            self._code_status, self._code_status_bad = f"Crashed at {where}{when}: {err['message']}", True
            if err.get("line"):
                self.editor.show_line(err["line"])
            if not err.get("turn"):
                self._set_playing(False)
        else:
            total = 1 + len(m.bonus)
            self._code_status = (f"Run {self._mission_runs}: {stars} of {total} stars." if stars
                                 else f"Run {self._mission_runs}: the goals aren't met yet — watch what happens.")
            self._code_status_bad = False

    def _preview_loaded(self):
        """The mission is open but nothing has run: show the map, wait."""
        self.mission_tracker = None
        self._jump_to(0)
        self._set_playing(False)
        self._result_dismissed = True
        self._pause_at_turn = None

    # ---- the code side (v0.0.44)

    def _run_code(self):
        """Check the code compiles, save it and play the mission with it."""
        if self.editor is None or self.running_match:
            return
        try:
            compile(self.editor.text, self.editor.path or "<code>", "exec")
        except SyntaxError as e:
            from nanobot.core.hints import friendly_hint
            line_src = self.editor.lines[e.lineno - 1] if e.lineno and e.lineno <= len(self.editor.lines) else ""
            hint = friendly_hint(e, line_src) or ""
            self.editor.error_line = e.lineno
            if e.lineno:
                self.editor.show_line(e.lineno)
            self._code_status = f"Line {e.lineno}: {e.msg}" + (f" — {hint}" if hint else "")
            self._code_status_bad = True
            return
        err = self.editor.save()
        if err:
            self._code_status, self._code_status_bad = err, True
            return
        self.editor.error_line = None
        self._preview = False
        self._code_status, self._code_status_bad = "Running…", False
        self._dismissed_errors = set()
        self.overlay = None
        self._restart_match()

    def _edit_code_from_result(self):
        self._close_overlay()
        self._result_dismissed = True
        self.editor.focus()

    def _insert_snippet(self, code: str):
        self.editor.focus()
        self.editor.insert(code, "snippet")

    def _draw_code_side(self, surface):
        hr = self.code_head_rect
        pygame.draw.rect(surface, T.PANEL, hr)
        pygame.draw.line(surface, T.LINE, hr.bottomleft, hr.bottomright)
        name = "your code"
        if self.editor.path:
            rel = shown_path(self.editor.path, _ROOT)
            name = rel if not rel.startswith("..") else os.path.basename(self.editor.path)
        name = T.ellipsize(name, 12, self.btn_run.rect.x - hr.x - 40)
        T.text(surface, "YOUR CODE", (hr.x + 14, hr.y + 8), size=10, color=T.TEXT_DIM, bold=True)
        T.text(surface, name + ("  ●" if self.editor.dirty else ""), (hr.x + 14, hr.y + 22), size=12,
               color=T.TEXT, mono=True)
        self.btn_run.draw(surface)
        self.editor.draw(surface)
        pygame.draw.line(surface, T.LINE, (hr.right - 1, hr.y), (hr.right - 1, self.trace_rect.bottom))
        # Status line over the bottom of the editor.
        if self._code_status:
            er = self.editor.rect
            col = T.DANGER if self._code_status_bad else T.TEXT_DIM
            lines = code_panel._wrap(self._code_status, 12, self._code_status_bad, False, er.width - 28)[:3]
            h = 10 + 18 * len(lines)
            box = pygame.Rect(er.x, er.bottom - h, er.width, h)
            pygame.draw.rect(surface, (38, 20, 30) if self._code_status_bad else (24, 23, 35), box)
            for i, ln in enumerate(lines):
                T.text(surface, ln, (box.x + 14, box.y + 5 + 18 * i), size=12, color=col, bold=self._code_status_bad)
        if self.log is None or not self.log.frames:
            return
        frame = self.log.frames[self.current_frame]
        if self._preview:
            rows = [("hint", "Nothing has run yet."),
                    ("dim", "Read the goals on the map, change your code, then press Run (Ctrl+Enter). "
                            "Each turn, this panel will show what your code told every bot to do.")]
            self._trace_h = code_panel.draw_trace(surface, self.trace_rect, 0, rows, 0)
            return
        prev = self.log.frames[self.current_frame - 1] if self.current_frame > 0 else None
        crashed = any(e.get("type") == "strategy_error" and e.get("player") == 0 for e in frame.get("events", []))
        rows = code_panel.explain_turn(frame, prev, 0, self._error_of(0), crashed)
        self._trace_h = code_panel.draw_trace(surface, self.trace_rect, frame["turn"], rows, self._trace_scroll)

    def _draw_toolbox(self, surface):
        frame = self.log.frames[self.current_frame] if self.log and self.log.frames else None
        values = code_panel.toolbox_values(frame, self.selected_bot_id)
        self._toolbox_hits = code_panel.draw_toolbox(surface, self.toolbox_rect, self._toolbox_groups, values,
                                                     self._toolbox_scroll, pygame.mouse.get_pos())

    def _code_event(self, event) -> bool:
        """Events for the editor, Toolbox and trace panel. True = used."""
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) \
                and event.mod & (pygame.KMOD_CTRL | pygame.KMOD_META):
            self._run_code()
            return True
        if self.editor.handle_event(event):
            return True
        if event.type == pygame.MOUSEWHEEL:
            m = pygame.mouse.get_pos()
            if self.panel_open and self.toolbox_rect.collidepoint(m):
                limit = max(0, code_panel.toolbox_height(self._toolbox_groups) + 30 - self.toolbox_rect.height)
                self._toolbox_scroll = max(0, min(limit, self._toolbox_scroll - event.y * 40))
                return True
            if self.trace_rect.collidepoint(m):
                limit = max(0, self._trace_h - self.trace_rect.height)
                self._trace_scroll = max(0, min(limit, self._trace_scroll - event.y * 30))
                return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.panel_open \
                and self.toolbox_rect.collidepoint(event.pos):
            for r, code in self._toolbox_hits:
                if r.collidepoint(event.pos):
                    self._insert_snippet(code)
                    return True
            return True
        return False

    def _mission_rows(self, finished: bool):
        turn = self.log.frames[self.current_frame]["turn"] if self.log else 0
        return mission_ui.goal_rows(self.mission, self.mission_tracker, turn, finished)

    def _mission_finished_view(self) -> bool:
        return self.log is not None and self.current_frame >= len(self.log.frames) - 1

    def _open_mission_code(self):
        err = lab.open_in_editor(self.mission.work_path)
        self._flash(err or f"Opening {shown_path(self.mission.work_path, _ROOT)}…")

    def _show_mission_hint(self):
        hints = self.mission.hints
        if self._mission_hints >= len(hints):
            self._flash("That's every hint for this mission.")
            return
        if self.mission.book_file:
            self._mission_hints += 1
        else:
            self._mission_hints = academy_progress.reveal_hint(self.mission.id, len(hints))
        self._layout_result()

    def _next_mission(self):
        if self.on_next_mission:
            self.on_next_mission()

    def _layout_result(self):
        """The mission result card grows with the hints shown."""
        if self.mission is None or self.log is None:
            return
        passed = self.mission_tracker is not None and self.mission_tracker.stars() > 0
        rows = self._mission_rows(True)
        w = 560
        h = mission_ui.mission_result_height(rows, self.mission.hints, self._mission_hints, w, passed)
        h = min(h, self.canvas_rect.height - 20)
        rc = pygame.Rect(0, 0, w, h)
        rc.center = self.canvas_rect.center
        self.result_rect = rc
        bw = (w - 48 - 20) // 3
        by = rc.bottom - 24 - 44
        primary = self.btn_m_next if passed and self.on_next_mission else self.btn_m_hint
        primary.rect = pygame.Rect(rc.x + 24, by, bw, 44)
        self.btn_m_next.primary = passed
        self.btn_m_hint.primary = not passed
        self.btn_m_hint.enabled = self._mission_hints < len(self.mission.hints)
        self.btn_m_hint.text = "Show a hint" if self._mission_hints == 0 else "Another hint"
        self.btn_watch.rect = pygame.Rect(rc.x + 24 + bw + 10, by, bw, 44)
        self.btn_m_code_result.rect = pygame.Rect(rc.x + 24 + 2 * (bw + 10), by, bw, 44)

    def _open_setup(self):
        self.overlay = "setup"
        self._set_playing(False)

    def _close_overlay(self):
        if self.overlay in ("error", "bench"):
            self.overlay = None if self.log is not None else "setup"
            return
        if self.overlay == "result":
            self._result_dismissed = True
        if self.overlay == "setup" and self.log is None:
            return
        self.overlay = None

    # ------------------------------------------------------------------ the Lab

    def _cycle_notes(self):
        """Cyan's notes → Amber's → off (only sides that wrote any)."""
        order = [p for p in (0, 1) if self._has_notes[p]] + [None]
        i = order.index(self.notes_for) if self.notes_for in order else -1
        self.notes_for = order[(i + 1) % len(order)]
        self._notes_off = self.notes_for is None
        self._flash("Notes off" if self.notes_for is None else f"Showing {T.PLAYER_NAMES[self.notes_for]}'s notes")

    def _notes_label(self) -> str:
        return "Notes · off" if self.notes_for is None else f"Notes · {T.PLAYER_NAMES[self.notes_for]}"

    def _live_files(self) -> list[str]:
        return [p for p in (self.selected_p0, self.selected_p1, self.selected_map) if p and os.path.exists(p)]

    def _snapshot_mtimes(self) -> dict:
        out = {}
        for p in self._live_files():
            try:
                out[p] = os.path.getmtime(p)
            except OSError:
                pass
        return out

    def _toggle_live(self):
        self.live = not self.live
        self.btn_live.pressed = self.live
        if self.live:
            self._live_mtimes = self._snapshot_mtimes()
            names = ", ".join(os.path.basename(p) for p in self._live_files()[:2])
            self._flash(f"Live: save {names} and the match reruns on the same seed")
        else:
            self._flash("Live off")

    def _poll_code_file(self, dt: float):
        """Another editor saved the mission file: load it if nothing typed
        here would be lost (once a second)."""
        self._code_poll = getattr(self, "_code_poll", 0.0) + dt
        if self._code_poll < 1.0:
            return
        self._code_poll = 0.0
        if self.editor.changed_on_disk():
            if self.editor.dirty:
                self._code_status = "The file changed in another program; Run saves your version over it."
                self.editor._mtime = os.path.getmtime(self.editor.path)
            else:
                row, col = self.editor.row, self.editor.col
                self.editor.load(self.editor.path)
                self.editor.row, self.editor.col = min(row, len(self.editor.lines) - 1), 0
                self._code_status = "Loaded the version saved in another program. Press Run to play it."
            self._code_status_bad = False

    def _poll_live(self, dt: float):
        self._live_poll += dt
        if self._live_poll < 0.5:
            return
        self._live_poll = 0.0
        now = self._snapshot_mtimes()
        changed = [p for p, t in now.items() if p in self._live_mtimes and t != self._live_mtimes[p]]
        self._live_mtimes = now
        if changed:
            self._live_queued = os.path.basename(changed[0])
        if self._live_queued and not self.running_match:
            name, self._live_queued = self._live_queued, ""
            turn = self.log.frames[self.current_frame]["turn"] if self.log and self.log.frames else 0
            self._live_resume = (turn, self.playing)
            self._rerun_reason = f"{name} changed"
            self.seed_locked = True
            self._refresh_seed_label()
            self._restart_match()

    def _error_of(self, player) -> dict | None:
        if self.log is None or player is None:
            return None
        e = self.log.errors.get(str(player)) or self.log.errors.get(player)
        return e if isinstance(e, dict) else None

    def _timeouts_of(self, player) -> int:
        if self.log is None:
            return 0
        return int(self.log.timeouts.get(str(player), self.log.timeouts.get(player, 0)) or 0)

    def _error_path(self, player) -> str | None:
        s = self.log.player_strategies if self.log else []
        return s[player] if player is not None and player < len(s) and os.path.exists(s[player]) else None

    def _show_error(self, player: int):
        self.error_player = player
        self.overlay = "error"
        self._set_playing(False)

    def _open_error_file(self):
        path = self._error_path(self.error_player)
        if not path:
            return
        err = lab.open_in_editor(path)
        self._flash(err or f"Opening {os.path.basename(path)}…")

    def _goto_error_turn(self):
        err = self._error_of(self.error_player)
        self.overlay = None
        if err and err.get("turn", 0) > 0:
            self._set_playing(False)
            self._jump_to_turn(err["turn"])

    # --- test bench

    def _start_bench(self):
        mine = self.selected_p0
        if not mine or not os.path.exists(mine):
            self._flash("Pick Cyan's strategy first — that's the one the bench tests.")
            return
        opponents = sorted(glob.glob(os.path.join(STRATEGIES_DIR, "*.py")))
        maps = sorted(glob.glob(os.path.join(MAPS_DIR, "*.json")))
        if self.bench is not None and not self.bench.done:
            self.bench.cancel()
        self.bench = Bench(mine, opponents, maps, seed=1)
        if not self.bench.total:
            self.bench = None
            self._flash("Nothing to play against: add strategies to strategies/ and maps to maps/.")
            return
        self._bench_mine = mine
        self._bench_opponents = [o for o in opponents if os.path.abspath(o) != os.path.abspath(mine)]
        self._bench_maps = maps
        self._bench_map_names = {}
        for m in maps:
            md = load_from_file(m)
            self._bench_map_names[m] = (md.map_name if md and md.map_name else _pretty(m))
        self.bench.start()
        self.overlay = "bench"
        self._set_playing(False)

    def _show_bench(self):
        if self.bench is not None:
            self.overlay = "bench"
            self._set_playing(False)

    def _stop_bench(self):
        if self.bench is not None:
            self.bench.cancel()

    def _rerun_bench(self):
        if self._bench_mine:
            self.selected_p0 = self._bench_mine
        self._start_bench()

    def _watch_bench_result(self, r: dict):
        if r.get("outcome") == "error":
            self._flash(r.get("error", "That game could not be played."))
            return
        mine, opp = r["mine"], r["opponent"]
        self.selected_map = r["map"]
        self.selected_p0, self.selected_p1 = (mine, opp) if r["side"] == 0 else (opp, mine)
        self.match_seed = r["seed"]
        self.seed_locked = True
        self._refresh_seed_label()
        self.overlay = None
        self._rerun_reason = "from the test bench"
        self._restart_match()

    def _bench_results_by_key(self) -> dict:
        return {(r["opponent"], r["map"], r["side"]): r for r in self.bench.snapshot()} if self.bench else {}

    def _swap_players(self):
        self.selected_p0, self.selected_p1 = self.selected_p1, self.selected_p0

    def _rematch(self):
        if self.mission is None:
            self.seed_locked = False
        self._restart_match()

    def _watch_again(self):
        self.overlay = None
        self._result_dismissed = False
        self._jump_to(0)
        self._set_playing(True)

    def _toggle_seed_lock(self):
        self.seed_locked = not self.seed_locked
        self._refresh_seed_label()

    def _refresh_seed_label(self):
        if not hasattr(self, "btn_seed"):
            return
        if self.seed_locked and self.match_seed is not None:
            self.btn_seed.text = f"Same seed ({self.match_seed})"
        elif self.seed_locked:
            self.btn_seed.text = "Same seed (next run)"
        else:
            self.btn_seed.text = "New random seed"
        self.btn_seed.pressed = self.seed_locked

    def _flash(self, msg: str):
        self.toast = msg
        self._toast_t = 4.0

    def _open_map_picker(self):
        start = user_prefs.existing_dir("last_map_dir", os.path.abspath(MAPS_DIR))
        self.browser.open("Choose a map (.json)", start, (".json",), lambda p: self._apply_choice("map", p[0]))

    def _open_strategy_picker(self, slot: str):
        start = user_prefs.existing_dir("last_strategy_dir", os.path.abspath(STRATEGIES_DIR))
        who = "Cyan" if slot == "p0" else "Amber"
        self.browser.open(f"Choose the {who} strategy (.py)", start, (".py",), lambda p: self._apply_choice(slot, p[0]))

    def _apply_choice(self, slot: str, path: str):
        if slot == "map":
            self.selected_map = path
            user_prefs.update(last_map_dir=os.path.dirname(path))
        else:
            setattr(self, "selected_" + slot, path)
            user_prefs.update(last_strategy_dir=os.path.dirname(path))

    def _new_strategy(self):
        """Write strategies/my_strategy.py (or _2, _3…) from a commented
        starter, make it Cyan, open it in the editor and turn Live on."""
        n, path = 1, os.path.join(STRATEGIES_DIR, "my_strategy.py")
        while os.path.exists(path):
            n += 1
            path = os.path.join(STRATEGIES_DIR, f"my_strategy_{n}.py")
        try:
            os.makedirs(STRATEGIES_DIR, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(NEW_STRATEGY)
        except OSError as e:
            self._flash(f"Couldn't create {os.path.basename(path)}: {e}")
            return
        self.selected_p0 = path
        self.live = True
        err = lab.open_in_editor(path)
        self._flash(err or f"Created strategies/{os.path.basename(path)} as Cyan — start the match, "
                           "then save the file to rerun it.")

    def _open_replay_picker(self):
        files = sorted(glob.glob(os.path.join(REPLAYS_DIR, "*.json")), key=os.path.getmtime, reverse=True)
        files = [f for f in files if not f.endswith("tournament_results.json")]
        if not files:
            self._flash("No saved matches yet — play one first.")
            return
        labels = [f"{os.path.basename(f)}   ({self._age_label(os.path.getmtime(f))})" for f in files]
        self.picker.open(f"Open a saved match ({len(files)}, newest first)", files,
                         self._load_picked_replay, labels=labels, on_delete=self._delete_replay)

    def _delete_replay(self, path: str):
        try:
            os.remove(path)
        except OSError as e:
            self._flash(f"Could not delete {os.path.basename(path)}: {e}")

    @staticmethod
    def _age_label(mtime: float) -> str:
        age = max(0, time.time() - mtime)
        if age < 90:
            return "just now"
        if age < 3600:
            return f"{int(age // 60)} min ago"
        if age < 86400:
            return f"{int(age // 3600)} h ago"
        return f"{int(age // 86400)} d ago"

    def _load_picked_replay(self, path: str):
        self._load_replay(path)
        if self.log is None:
            self._flash(f"{os.path.basename(path)} isn't a match replay.")
            self.overlay = "setup"
            return
        self._init_selection_from_log()

    def _restart_match(self):
        if self.running_match:
            return
        missing = [p for p in (self.selected_map, self.selected_p0, self.selected_p1) if not p or not os.path.exists(p)]
        if missing:
            self.overlay = "setup"
            self._flash("Pick a map and both strategies first.")
            return
        if self.mission is None:
            user_prefs.update(last_map=self.selected_map, last_strategies=[self.selected_p0, self.selected_p1])
        if not (self.seed_locked and self.match_seed is not None):
            self.match_seed = random.randrange(1_000_000)
        self._refresh_seed_label()
        self._set_playing(False)
        self.running_match = True
        self._match_result = None
        self._match_started_at = time.monotonic()
        self._match_thread = threading.Thread(
            target=self._match_worker,
            args=(self.selected_map, [self.selected_p0, self.selected_p1], self.match_seed), daemon=True)
        self._match_thread.start()

    def _match_worker(self, map_path, strategy_paths, seed):
        try:
            map_data = load_from_file(map_path)
            if map_data is None:
                self._match_result = {"error": f"Not a valid map file: {os.path.basename(map_path)}"}
                return
            m = self.mission
            if m is not None and self._preview:
                # Just the map and the bots' starting places: nothing is graded.
                log = SimulationCore(map_data, strategy_paths, seed=seed, max_turns=1).run()
            elif m is not None:
                tracker, fed = m.tracker(), [0]

                def stop_when(log):
                    while fed[0] < len(log.frames):
                        tracker.feed(log.frames[fed[0]])
                        fed[0] += 1
                    return tracker.should_stop()

                log = SimulationCore(map_data, strategy_paths, seed=seed, max_turns=m.max_turns,
                                     stop_when=stop_when, trace=True).run()
            else:
                log = SimulationCore(map_data, strategy_paths, seed=seed, trace=True).run()
            os.makedirs(REPLAYS_DIR, exist_ok=True)
            out = os.path.join(REPLAYS_DIR, "academy_last.json" if m is not None else "last_match.json")
            if not log.save_to_file(out):
                self._match_result = {"error": f"The match ran but its replay could not be saved to {out}"}
                return
            self._match_result = {"path": out}
        except Exception as e:  # a broken strategy file must not take the app down
            self._match_result = {"error": f"Match failed: {e}"}

    # ------------------------------------------------------------ frame data

    def _bots_by_id(self, i: int) -> dict[int, dict]:
        d = self._frame_index_cache.get(i)
        if d is None:
            d = {b["id"]: b for b in self.log.frames[i]["bots"]}
            self._frame_index_cache[i] = d
            if len(self._frame_index_cache) > 64:
                self._frame_index_cache.pop(next(iter(self._frame_index_cache)))
        return d

    def _interp(self) -> float:
        if not self.playing or self.log is None or self.current_frame >= len(self.log.frames) - 1:
            return 0.0
        t = min(1.0, self._accum * TURNS_PER_SECOND)
        return t * t * (3 - 2 * t)

    def _bot_world_pos(self, bot_id: int) -> tuple[float, float] | None:
        a = self._bots_by_id(self.current_frame).get(bot_id)
        if a is None:
            return None
        f = self._interp()
        if f > 0:
            b = self._bots_by_id(self.current_frame + 1).get(bot_id)
            if b is not None and b["alive"]:
                return (a["pos"][0] + (b["pos"][0] - a["pos"][0]) * f, a["pos"][1] + (b["pos"][1] - a["pos"][1]) * f)
        return (float(a["pos"][0]), float(a["pos"][1]))

    def _spawn_effects(self, i: int):
        """Turn the events of the turn just reached into something you can see."""
        if self.log is None or i <= 0:
            return
        frame = self.log.frames[i]
        fast = SPEEDS[self.speed_index] >= 8
        bots = self._bots_by_id(i)
        prev = self._bots_by_id(i - 1)
        A = self.arena

        def pos(bid, src=None):
            src = src or bots
            b = src.get(bid) or prev.get(bid)
            return (b["pos"][0], b["pos"][1]) if b else None

        for e in frame.get("events", []):
            t = e.get("type")
            if t == "attack":
                p0, at = pos(e.get("attacker")), e.get("at")
                owner = self._bot_meta.get(e.get("attacker"), (0,))[0]
                if p0 and at and not fast:
                    A.shot(p0[0], p0[1], at[0], at[1], T.player_color(owner))
                if at:
                    A.burst(at[0], at[1], T.player_color(owner), n=4 if fast else 7, speed=2.2, life=0.35, size=0.8)
            elif t == "attack_blocked" and not fast:
                p0, at = pos(e.get("attacker")), e.get("at")
                if p0 and at:
                    A.shot(p0[0], p0[1], at[0], at[1], (150, 150, 160), blocked=True)
            elif t == "hazard_attack":
                at = e.get("at")
                if at:
                    A.burst(at[0], at[1], (235, 238, 255), n=6, speed=2.0, life=0.4, size=0.8)
            elif t == "bot_built":
                p = pos(e.get("new_bot"))
                owner = self._bot_meta.get(e.get("new_bot"), (0,))[0]
                if p:
                    A.ring(p[0], p[1], T.player_color(owner), life=0.7, size=1.8)
                    A.burst(p[0], p[1], T.player_color(owner), n=10, speed=2.0, life=0.6)
            elif t == "azn_collected" and not fast:
                node, p = e.get("node"), pos(e.get("bot_id"))
                if node and p:
                    A.mote(node[0], node[1], p[0], p[1], T.GOOD)
            elif t == "azn_transferred" and not fast:
                a, b = pos(e.get("from")), pos(e.get("to"))
                if a and b and a != b:
                    A.mote(a[0], a[1], b[0], b[1], T.GOOD, life=0.4)
            elif t in ("bot_destroyed", "hazard_destroyed"):
                at = e.get("at")
                owner = e.get("owner", 0)
                if at:
                    A.explode(at[0], at[1], (235, 238, 255) if t == "hazard_destroyed" else T.player_color(owner))
            elif t in ("auto_destruct", "self_destruct"):
                p = pos(e.get("bot_id"), prev)
                if p:
                    A.burst(p[0], p[1], (200, 190, 170), n=12, speed=2.0, life=0.6)

        cur = self._score_series[i]
        before = self._score_series[i - 1]
        for p in (0, 1):
            self._popup_acc[p] += max(0, cur[p] - before[p])

    def _flush_popups(self, frame):
        """"+points" over the beacon that earned them, batched so 16x
        doesn't turn into a blizzard of numbers."""
        for p in (0, 1):
            if self._popup_acc[p] <= 0:
                continue
            owned = [h for h in frame["habitas_points"] if h["owner"] == p]
            if owned:
                h = max(owned, key=lambda h: h.get("azn", 0))
                self.arena.popup(h["pos"][0], h["pos"][1] - 0.8, f"+{self._popup_acc[p]}", T.player_color(p))
            self._popup_acc[p] = 0

    # ----------------------------------------------------------------- update

    def update(self, dt: float):
        self.arena.update(dt)
        self._toast_t = max(0.0, self._toast_t - dt)
        if self.running_match:
            if self._match_thread is not None and not self._match_thread.is_alive():
                self.running_match = False
                result = self._match_result or {}
                if "error" in result:
                    self._flash(result["error"])
                    self.overlay = "setup" if self.mission is None else None
                else:
                    self._load_replay(result["path"])
                    self._init_selection_from_log()
                    if self.mission is not None and self.log is not None:
                        if self._preview:
                            self._preview_loaded()
                        else:
                            self._mission_loaded()
                    if self._live_resume is not None:
                        turn, was_playing = self._live_resume
                        self._live_resume = None
                        self._jump_to_turn(turn)
                        self._set_playing(was_playing and self.current_frame < len(self.log.frames) - 1)
                        self._result_dismissed = True
                        self._flash(f"Rerun done · {self._rerun_reason} · back at turn "
                                    f"{self.log.frames[self.current_frame]['turn']}")
                    if self.live:
                        self._live_mtimes = self._snapshot_mtimes()
                self._rerun_reason = ""
            return
        if self.live:
            self._poll_live(dt)
        if self.editor is not None:
            self._poll_code_file(dt)
        if self.log is None or not self.log.frames:
            return

        if self.playing:
            self._accum += dt * SPEEDS[self.speed_index]
            step = 1.0 / TURNS_PER_SECOND
            while self._accum >= step:
                self._accum -= step
                if self.current_frame < len(self.log.frames) - 1:
                    self.current_frame += 1
                    self._spawn_effects(self.current_frame)
                    self._fx_frame = self.current_frame
                    if self._pause_at_turn is not None and \
                            self.log.frames[self.current_frame]["turn"] >= self._pause_at_turn:
                        self._pause_at_turn = None
                        self._set_playing(False)
                        self._accum = 0.0
                        self._flash("Paused where your code crashed — see below your code.")
                        break
                else:
                    self._set_playing(False)
                    self._accum = 0.0
                    break
            self._popup_clock += dt
            if self._popup_clock >= 0.45:
                self._popup_clock = 0.0
                self._flush_popups(self.log.frames[self.current_frame])
        elif any(self._popup_acc):
            self._flush_popups(self.log.frames[self.current_frame])

        at_end = self.current_frame >= len(self.log.frames) - 1
        if at_end and not self.playing and self.overlay is None and not self._result_dismissed:
            self.overlay = "result"
            self._layout_result()

        if self.follow_selected and self.selected_bot_id is not None:
            p = self._bot_world_pos(self.selected_bot_id)
            if p is not None:
                cs = self._cs()
                tx = (p[0] + 0.5) * cs - self.canvas_rect.width / 2
                ty = (p[1] + 0.5) * cs - self.canvas_rect.height / 2
                k = min(1.0, dt * 8)
                self.scroll_x += (tx - self.scroll_x) * k
                self.scroll_y += (ty - self.scroll_y) * k

    # ----------------------------------------------------------------- events

    def handle_event(self, event):
        if self.browser.handle_event(event):
            return
        if self.picker.handle_event(event):
            return
        if self.running_match:
            return
        if self.editor is not None and self.overlay is None and self._code_event(event):
            return
        for b in self._active_buttons():
            if b.handle_event(event):
                return

        if event.type == pygame.KEYDOWN:
            k = event.key
            if k == pygame.K_ESCAPE:
                self._close_overlay()
                return
            if self.overlay == "setup":
                if k in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self._restart_match()
                return
            if self.overlay == "error":
                return
            if self.overlay == "bench":
                if k == pygame.K_b:
                    self._close_overlay()
                return
            if self.mission is not None:
                if k == pygame.K_h:
                    return self._show_mission_hint_bar()
                if k == pygame.K_o:
                    return self._open_mission_code()
                if self.overlay == "result" and k in (pygame.K_RETURN, pygame.K_KP_ENTER) \
                        and self.mission_tracker and self.mission_tracker.stars() and self.on_next_mission:
                    return self._next_mission()
                if k in (pygame.K_b, pygame.K_n, pygame.K_r):
                    return
            if k == pygame.K_b:
                return self._show_bench() if self.bench is not None else self._start_bench()
            if k == pygame.K_l and self.log is not None:
                return self._toggle_live()
            if k == pygame.K_d and self.log is not None and any(self._has_notes):
                return self._cycle_notes()
            if k == pygame.K_n:
                return self._open_setup()
            if k == pygame.K_r and self.log is not None:
                return self._rematch()
            if self.overlay == "result":
                if k in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self._rematch()
                return
            if k == pygame.K_TAB:
                self._toggle_panel()
            elif k == pygame.K_SPACE:
                self._toggle_play()
            elif k == pygame.K_LEFT:
                self._step(-1)
            elif k == pygame.K_RIGHT:
                self._step(1)
            elif k == pygame.K_HOME:
                self._jump_to(0)
            elif k == pygame.K_END and self.log:
                self._jump_to(len(self.log.frames) - 1)
            elif k == pygame.K_f:
                self._refit()
            elif k == pygame.K_c and self.selected_bot_id is not None:
                self.follow_selected = not self.follow_selected
            elif k in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS, pygame.K_UP):
                self._change_speed(1)
            elif k in (pygame.K_MINUS, pygame.K_KP_MINUS, pygame.K_DOWN):
                self._change_speed(-1)
            return

        if self.overlay == "setup":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.card_map.collidepoint(event.pos):
                    self._open_map_picker()
                elif self.card_p0.collidepoint(event.pos):
                    self._open_strategy_picker("p0")
                elif self.card_p1.collidepoint(event.pos):
                    self._open_strategy_picker("p1")
            return
        if self.overlay == "result":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.result_rect.collidepoint(event.pos):
                self._close_overlay()
            return
        if self.overlay == "error":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.error_rect.collidepoint(event.pos):
                self._close_overlay()
            return
        if self.overlay == "bench":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for r, res in self._bench_cells:
                    if r.collidepoint(event.pos):
                        return self._watch_bench_result(res)
            return
        if self.log is None:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for r, action, player in self._err_links:
                if r.collidepoint(event.pos):
                    if action == "close":
                        self._dismissed_errors.add(player)
                    elif action == "goto":
                        err = self._error_of(player)
                        self._set_playing(False)
                        self._jump_to_turn(err["turn"] if err else 0)
                    elif action == "details":
                        self._show_error(player)
                    return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for r, i, _ in self.speed_rects:
                if r.collidepoint(event.pos):
                    self.speed_index = i
                    return
            if self.timeline_rect.inflate(0, 8).collidepoint(event.pos):
                self._scrubbing = True
                self._scrub(event.pos[0])
                return
            for r, turn in self._feed_rects:
                if r.collidepoint(event.pos):
                    self._jump_to_turn(turn)
                    return
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self._scrubbing:
            self._scrubbing = False
            return
        if event.type == pygame.MOUSEMOTION and self._scrubbing:
            self._scrub(event.pos[0])
            return

        if event.type == pygame.MOUSEWHEEL:
            mx, my = pygame.mouse.get_pos()
            if self.canvas_rect.collidepoint((mx, my)):
                old = self.zoom
                self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, old * (1.15 ** event.y)))
                if self.zoom != old:
                    wx = (mx - self.canvas_rect.x + self.scroll_x) / old
                    wy = (my - self.canvas_rect.y + self.scroll_y) / old
                    self.scroll_x = int(wx * self.zoom - (mx - self.canvas_rect.x))
                    self.scroll_y = int(wy * self.zoom - (my - self.canvas_rect.y))
                    self._clamp_scroll()
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.canvas_rect.collidepoint(event.pos):
            self._left_down_pos = event.pos
            self._left_dragged = False
            return
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._left_down_pos is not None and not self._left_dragged and self.canvas_rect.collidepoint(event.pos):
                self._handle_canvas_click(event.pos)
            self._left_down_pos = None
            return
        if event.type == pygame.MOUSEMOTION and (
                (event.buttons[0] and self._left_down_pos is not None) or event.buttons[1]):
            if abs(event.rel[0]) + abs(event.rel[1]) > 0:
                self._left_dragged = True
            self.follow_selected = False
            self.scroll_x -= event.rel[0]
            self.scroll_y -= event.rel[1]
            self._clamp_scroll()

    def _scrub(self, x: int):
        r = self.timeline_rect
        t = max(0.0, min(1.0, (x - r.x) / max(1, r.width)))
        self._jump_to(round(t * (len(self.log.frames) - 1)))

    def _handle_canvas_click(self, screen_pos):
        cs = self._cs()
        ox, oy = self._origin()
        gx = (screen_pos[0] - ox) / cs - 0.5
        gy = (screen_pos[1] - oy) / cs - 0.5
        best, best_d = None, 1.2
        for b in self.log.frames[self.current_frame]["bots"]:
            if not b["alive"]:
                continue
            p = self._bot_world_pos(b["id"])
            d = math.hypot(p[0] - gx, p[1] - gy)
            if d < best_d:
                best, best_d = b["id"], d
        self.selected_bot_id = best
        if best is None:
            self.follow_selected = False

    # ------------------------------------------------------------------- draw

    def draw(self, surface):
        surface.fill(T.BG)
        if self.log is not None and self.log.frames:
            self._draw_arena(surface)
            self._draw_scoreboard(surface)
            if self.panel_open:
                if self.editor is not None:
                    self._draw_toolbox(surface)
                else:
                    self._draw_panel(surface)
            self._draw_transport(surface)
        else:
            self._draw_empty_backdrop(surface)

        if self.overlay == "setup" and not self.running_match:
            self._draw_setup(surface)
        elif self.overlay == "result" and not self.running_match and self.mission is not None:
            self._draw_mission_result(surface)
        elif self.overlay == "result" and not self.running_match:
            self._draw_result(surface)
        elif self.overlay == "error" and not self.running_match:
            self._draw_error(surface)
        elif self.overlay == "bench" and not self.running_match:
            self._draw_bench(surface)
        if self.bench is not None and self.overlay != "bench" and not self.running_match:
            self.btn_bench_top.text = "Bench" if self.bench.done else f"Bench {len(self.bench.results)}/{self.bench.total}"
            self.btn_bench_top.draw(surface)
        if self.editor is not None:
            if self.log is None or not self.log.frames:
                pygame.draw.rect(surface, T.PANEL, (0, 0, self.screen_size[0], TOP_H))
                if self.panel_open:
                    self._draw_toolbox(surface)
            self._draw_code_side(surface)
        if self.running_match:
            self._draw_simulating(surface)
        self.btn_menu.draw(surface)
        if self._toast_t > 0 and self.toast:
            self._draw_toast(surface)
        draw_hover_tooltips(surface, self._active_buttons())
        self.picker.draw(surface, self.screen_size)
        self.browser.draw(surface, self.screen_size)

    def _draw_error(self, surface):
        self._dim(surface, 170)
        p = self.error_player
        err = self._error_of(p) or {"message": "No error recorded.", "turn": 0}
        lab.draw_error_detail(surface, self.error_rect, p, self._names()[p], self._error_path(p), err)
        for b in self._active_buttons():
            if b is not self.btn_menu:
                b.draw(surface)

    def _draw_bench(self, surface):
        self._dim(surface, 180)
        if self.bench is None:
            return
        results = self._bench_results_by_key()
        self._bench_cells, self._bench_hover = lab.draw_bench(
            surface, self.bench_rect, self._bench_mine, self._bench_opponents, self._bench_maps,
            results, self.bench.summary(), self.bench.total, not self.bench.done, self._bench_map_names,
            pygame.mouse.get_pos())
        for b in self._active_buttons():
            if b is not self.btn_menu:
                b.draw(surface)
        if self.bench.failed:
            T.text(surface, f"The bench stopped: {self.bench.failed}",
                   (self.bench_rect.x + 24, self.btn_bench_again.rect.centery), size=12, color=T.DANGER,
                   anchor="midleft")
        if not self.bench.done:
            T.text(surface, f"Playing… {len(results)} of {self.bench.total} games",
                   (self.btn_bench_stop.rect.x - 14, self.btn_bench_stop.rect.centery), size=12,
                   color=T.TEXT_DIM, anchor="midright")
        if self._bench_hover is not None:
            m = pygame.mouse.get_pos()
            T.pill(surface, lab.bench_tooltip(self._bench_hover, self._bench_map_names), (m[0] + 14, m[1] - 10),
                   T.TEXT, size=11, anchor="bottomleft")

    def _draw_empty_backdrop(self, surface):
        W, H = self.screen_size
        t = time.monotonic()
        for i in range(18):
            x = (i * 197 + t * 10 * (1 + i % 3)) % (W + 120) - 60
            y = (i * 89 + math.sin(t * 0.4 + i) * 30) % H
            T.blit_glow(surface, (x, y), 40 + (i % 4) * 14, (80, 24, 52), 0.6)

    # --- arena

    def _draw_arena(self, surface):
        frame = self.log.frames[self.current_frame]
        cs = self._cs()
        origin = self._origin()
        clip = surface.get_clip()
        surface.set_clip(self.canvas_rect)
        surface.fill(T.VOID, self.canvas_rect)
        A = self.arena
        A.draw_terrain(surface, origin, cs)
        A.draw_streams(surface, origin, cs, SPEEDS[self.speed_index] if self.playing else 0.6, self.canvas_rect)
        A.draw_azn(surface, origin, cs, frame["azn_nodes"])
        A.draw_habitas(surface, origin, cs, frame["habitas_points"])
        if self.mission is not None and self.mission.art:
            mission_ui.draw_targets(surface, origin, cs, self.mission.targets, self.mission.target_labels,
                                    time.monotonic(), self._visited_targets())

        last = len(self.log.frames) - 1
        nxt = self.log.frames[min(self.current_frame + 1, last)]
        f = self._interp()
        nmap = {h["id"]: h for h in nxt.get("hazards", [])}
        hz = []
        for h in frame.get("hazards", []):
            n = nmap.get(h["id"])
            if f > 0 and n is not None:
                h = dict(h, pos=(h["pos"][0] + (n["pos"][0] - h["pos"][0]) * f,
                                 h["pos"][1] + (n["pos"][1] - h["pos"][1]) * f))
            hz.append(h)
        A.draw_hazards(surface, origin, cs, hz)

        ox, oy = origin
        nxt_bots = self._bots_by_id(min(self.current_frame + 1, last))
        for b in sorted(frame["bots"], key=lambda b: b["type"] in MOBILE):
            if not b["alive"]:
                continue
            p = self._bot_world_pos(b["id"])
            nb = nxt_bots.get(b["id"])
            dx = (nb["pos"][0] - b["pos"][0]) if nb else 0
            dy = (nb["pos"][1] - b["pos"][1]) if nb else 0
            if dx or dy:
                n = math.hypot(dx, dy)
                self._headings[b["id"]] = (dx / n, dy / n)
            heading = self._headings.get(b["id"], (1.0, 0.0) if b["owner"] == 0 else (-1.0, 0.0))
            c = (ox + (p[0] + 0.5) * cs, oy + (p[1] + 0.5) * cs)
            if cs >= 6 and b["type"] in MOBILE:
                pts = []
                for k in range(5, 0, -1):
                    j = self.current_frame - k
                    if j < 0:
                        continue
                    old = self._bots_by_id(j).get(b["id"])
                    if old is not None:
                        q = (ox + (old["pos"][0] + 0.5) * cs, oy + (old["pos"][1] + 0.5) * cs)
                        if not pts or pts[-1] != q:
                            pts.append(q)
                pts.append(c)
                if len(pts) > 1:
                    A.draw_trail(surface, pts, T.player_color(b["owner"]), cs)
            spec = BotTypeRegistry.get_type(b["type"])
            A.draw_bot(surface, c, cs, b, heading, b["id"] == self.selected_bot_id,
                       spec.get("hp", 0), spec.get("capacity", 0))

        if self.notes_for is not None:
            notes = frame.get("debug", {}).get(str(self.notes_for))
            if notes:
                lab.draw_notes(surface, notes, self.notes_for, origin, cs, self._bot_world_pos)

        A.draw_particles(surface, origin, cs)
        if getattr(self, "_vignette", None) is None or self._vignette.get_size() != self.canvas_rect.size:
            self._vignette = T.vignette(self.canvas_rect.size, 140)
        surface.blit(self._vignette, self.canvas_rect.topleft)

        if self.missing_map_name:
            T.pill(surface, f"Map “{self.missing_map_name}” not found — walls and streams are missing",
                   (self.canvas_rect.centerx, self.canvas_rect.y + 12), T.DANGER, anchor="midtop")
        py = self.canvas_rect.y + 12
        if self.mission is not None:
            rows = self._mission_rows(self._mission_finished_view())
            w = min(400, self.canvas_rect.width - 24)
            rect = pygame.Rect(self.canvas_rect.x + 12, py, w, mission_ui.mission_card_height(rows))
            mission_ui.draw_mission_card(surface, rect, self.mission, rows, 0 if self._preview else frame["turn"],
                                         shown_path(self.mission.work_path, _ROOT))
            self._mission_card_rect = rect
            py = rect.bottom + 8
        if self.live and self.mission is None:
            r = T.pill(surface, "● LIVE · save a strategy to rerun · L to stop",
                       (self.canvas_rect.x + 12, py), T.DANGER)
            py = r.bottom + 6
        if self.follow_selected:
            r = T.pill(surface, "Following bot · C to stop", (self.canvas_rect.x + 12, py), T.ACCENT)
            py = r.bottom + 6
        self._draw_crash_cards(surface, py + 2)
        surface.set_clip(clip)

    def _visited_targets(self) -> set:
        """Target cells your bots have stood on up to the current turn."""
        cells = {tuple(c) for c in self.mission.targets.values()}
        seen = set()
        for f in self.log.frames[:self.current_frame + 1]:
            for b in f["bots"]:
                if b["owner"] == 0 and b["alive"] and tuple(b["pos"]) in cells:
                    seen.add(tuple(b["pos"]))
        return seen

    def _draw_crash_cards(self, surface, y):
        self._err_links = []
        if self.log is None:
            return
        names = self._names()
        mouse = pygame.mouse.get_pos()
        for p in (0, 1):
            if p in self._dismissed_errors or (p == 0 and self.editor is not None):
                continue  # in a mission, the editor and "what your code did" show it
            err, tos = self._error_of(p), self._timeouts_of(p)
            if not err and not tos:
                continue
            title, msg, detail, color = lab.crash_card_lines(err, tos, p, names[p])
            w = min(460, self.canvas_rect.width - 24)
            hint = (err or {}).get("hint", "")
            rect = pygame.Rect(self.canvas_rect.x + 12, y, w, (104 + (20 if hint else 0)) if err else 72)
            links = [("×", pygame.Rect(rect.right - 30, rect.y + 4, 24, 24))]
            if err:
                bx = rect.x + 14
                if err.get("turn", 0) > 0:
                    links.append((f"Go to turn {err['turn']}", pygame.Rect(bx, rect.bottom - 32, 120, 24)))
                    bx += 128
                links.append(("Show traceback", pygame.Rect(bx, rect.bottom - 32, 130, 24)))
            lab.draw_crash_card(surface, rect, title, msg, detail, color, links, mouse, hint)
            for label, r in links:
                action = "close" if label == "×" else ("goto" if label.startswith("Go to") else "details")
                self._err_links.append((r, action, p))
            y = rect.bottom + 8

    # --- top: scoreboard

    def _names(self):
        if self.mission is not None:
            return ["your code", self.mission.opponent_name]
        s = list(self.log.player_strategies) if self.log else []
        return [_pretty(s[0]) if s else "Player 1", _pretty(s[1]) if len(s) > 1 else "Player 2"]

    def _draw_scoreboard(self, surface):
        W = self.screen_size[0]
        pygame.draw.rect(surface, T.PANEL, (0, 0, W, TOP_H))
        pygame.draw.line(surface, T.LINE, (0, TOP_H - 1), (W, TOP_H - 1))
        frame = self.log.frames[self.current_frame]
        s0 = int(frame["scores"].get("0", 0))
        s1 = int(frame["scores"].get("1", 0))
        rates = frame.get("rates")  # v0.0.42+: scores are match totals, rates the points this turn
        rate = ["", ""]
        if rates is not None:
            rate = [f" · +{int(rates.get(k, rates.get(int(k), 0)))}/turn" for k in ("0", "1")]
        t0, t1 = f"{s0:,}", f"{s1:,}"
        names = self._names()
        cx = W // 2
        c0, c1 = T.player_color(0), T.player_color(1)

        bar = pygame.Rect(0, 0, max(140, min(340, W - 720)), 10)
        bar.center = (cx, 42)
        share = 0.5 if s0 + s1 == 0 else s0 / (s0 + s1)
        split = bar.x + int(bar.width * share)
        pygame.draw.rect(surface, T.BG, bar, border_radius=5)
        if split > bar.x:
            pygame.draw.rect(surface, T.mix(T.PANEL, c0, 0.85), (bar.x, bar.y, split - bar.x, bar.h),
                             border_top_left_radius=5, border_bottom_left_radius=5)
        if split < bar.right:
            pygame.draw.rect(surface, T.mix(T.PANEL, c1, 0.85), (split, bar.y, bar.right - split, bar.h),
                             border_top_right_radius=5, border_bottom_right_radius=5)
        T.blit_glow(surface, (split, bar.centery), 16, (255, 255, 255), 0.5)
        pygame.draw.line(surface, (255, 255, 255), (split, bar.y - 3), (split, bar.bottom + 2), 2)
        turn_label = "NOT RUN YET" if self._preview else f"TURN {frame['turn']} / {self.log.total_turns}"
        T.text(surface, turn_label, (cx, 18), size=11, color=T.TEXT_DIM,
               bold=True, anchor="center")

        f28 = T.font(28, True)
        T.text(surface, t0, (bar.x - 16, 33), size=28, color=c0, bold=True, anchor="midright")
        T.text(surface, t1, (bar.right + 16, 33), size=28, color=c1, bold=True, anchor="midleft")
        nx0 = bar.x - 16 - f28.size(t0)[0] - 16
        nx1 = bar.right + 16 + f28.size(t1)[0] + 16
        lead = 0 if s0 > s1 else (1 if s1 > s0 else None)
        T.text(surface, T.ellipsize(names[0], 15, max(60, nx0 - 112), True), (nx0, 25), size=15,
               color=T.TEXT, bold=True, anchor="midright")
        T.text(surface, ("LEADING · " if lead == 0 else "") + "CYAN" + rate[0], (nx0, 45), size=10,
               color=c0, bold=True, anchor="midright")
        T.text(surface, T.ellipsize(names[1], 15, max(60, W - 62 - nx1), True), (nx1, 25), size=15,
               color=T.TEXT, bold=True, anchor="midleft")
        T.text(surface, "AMBER" + rate[1] + (" · LEADING" if lead == 1 else ""), (nx1, 45), size=10,
               color=c1, bold=True, anchor="midleft")
        self.btn_panel.pressed = self.panel_open
        self.btn_panel.draw(surface)
        if any(self._has_notes):
            self.btn_notes.text = self._notes_label()
            self.btn_notes.pressed = self.notes_for is not None
            self.btn_notes.draw(surface)

    # --- right: panel

    def _draw_panel(self, surface):
        W, H = self.screen_size
        x0 = W - PANEL_W
        rect = pygame.Rect(x0, TOP_H, PANEL_W, H - TOP_H - BOTTOM_H)
        pygame.draw.rect(surface, T.PANEL, rect)
        pygame.draw.line(surface, T.LINE, rect.topleft, rect.bottomleft)
        frame = self.log.frames[self.current_frame]
        x = x0 + 16
        y = rect.y + 14
        iw = PANEL_W - 32

        T.text(surface, (self.log.map_name or "Unknown map").upper(), (x, y), size=11, color=T.TEXT_DIM, bold=True)
        if self.match_seed is not None:
            T.text(surface, f"seed {self.match_seed}", (x + iw, y), size=11, color=T.TEXT_FAINT, anchor="topright")
        y += 26

        # Swarms: what each side has on the board right now.
        counts = [{}, {}]
        for b in frame["bots"]:
            if b["alive"] and b["owner"] in (0, 1):
                counts[b["owner"]][b["type"]] = counts[b["owner"]].get(b["type"], 0) + 1
        for p in (0, 1):
            col = T.player_color(p)
            T.text(surface, f"{T.PLAYER_NAMES[p]} swarm", (x, y), size=12, color=col, bold=True)
            T.text(surface, f"{sum(counts[p].values())} bots", (x + iw, y), size=12, color=T.TEXT_DIM, anchor="topright")
            y += 22
            gx = x
            for typ in TYPE_ORDER:
                n = counts[p].get(typ, 0)
                if not n:
                    continue
                self.arena.draw_bot(surface, (gx + 9, y + 9), 15, {"owner": p, "type": typ, "hp": 1, "azn": 0},
                                    (1, 0), False, 0, 0)
                T.text(surface, str(n), (gx + 21, y + 2), size=12, color=T.TEXT, bold=True)
                gx += 46
                if gx > x + iw - 40:
                    gx = x
                    y += 24
            if not counts[p]:
                T.text(surface, "wiped out", (x, y + 2), size=11, color=T.DANGER)
            y += 30

        # Points per turn (v0.0.42+): the match totals climb almost together,
        # so plot what each side earns every turn — a needle running dry or a
        # new one planted shows up as a step. Older replays have only scores.
        rated = len(self._rate_series) == len(self._score_series) > 0
        T.text(surface, "POINTS PER TURN" if rated else "SCORE RACE", (x, y), size=11, color=T.TEXT_DIM, bold=True)
        y += 18
        g = pygame.Rect(x, y, iw, 66)
        T.panel(surface, g, color=T.BG, border=T.LINE, radius=8)
        series = self._rate_series if rated else self._score_series
        top = max(1, max(max(a, b) for a, b in series))
        n = len(series)
        upto = self.current_frame
        step = max(1, n // iw)
        for p in (0, 1):
            pts = []
            for i in list(range(0, upto + 1, step)) + [upto]:
                pts.append((g.x + 6 + (g.width - 12) * i / max(1, n - 1),
                            g.bottom - 6 - (g.height - 12) * series[i][p] / top))
            if len(pts) > 1:
                pygame.draw.lines(surface, T.player_color(p), False, pts, 2)
        y = g.bottom + 18

        # Play-by-play.
        insp_h = 172 if self.selected_bot_id is not None else 62
        feed_bottom = rect.bottom - insp_h - 18
        T.text(surface, "PLAY-BY-PLAY", (x, y), size=11, color=T.TEXT_DIM, bold=True)
        T.text(surface, "click to jump", (x + iw, y), size=10, color=T.TEXT_FAINT, anchor="topright")
        y += 22
        rows = max(0, (feed_bottom - y) // 22)
        recent = [e for e in self._timeline if e[0] <= frame["turn"]][-rows:] if rows else []
        self._feed_rects = []
        mouse = pygame.mouse.get_pos()
        if not recent and rows:
            T.text(surface, "Nothing yet — the swarms are deploying.", (x, y), size=11, color=T.TEXT_FAINT)
        for turn, txt, player in reversed(recent):
            r = pygame.Rect(x - 6, y - 3, iw + 12, 21)
            if r.collidepoint(mouse):
                pygame.draw.rect(surface, T.PANEL_HI, r, border_radius=5)
            bad = "crashed" in txt or "ms —" in txt
            col = T.DANGER if bad else (T.player_color(player) if player in (0, 1) else T.TEXT_DIM)
            pygame.draw.circle(surface, col, (x + 3, y + 7), 4)
            T.text(surface, f"{turn}", (x + 13, y), size=10, color=T.TEXT_FAINT, mono=True)
            T.text(surface, T.ellipsize(txt, 11, iw - 52), (x + 48, y), size=11, color=T.DANGER if bad else T.TEXT)
            self._feed_rects.append((r, turn))
            y += 22

        # Inspector.
        ir = pygame.Rect(x0 + 10, rect.bottom - insp_h - 10, PANEL_W - 20, insp_h)
        T.panel(surface, ir, color=T.PANEL_HI, border=T.LINE, radius=10)
        bot = self._bots_by_id(self.current_frame).get(self.selected_bot_id) if self.selected_bot_id is not None else None
        if bot is None or not bot["alive"]:
            msg = "That bot is gone." if self.selected_bot_id is not None else "Click any bot to inspect it."
            T.text(surface, msg, (ir.x + 14, ir.y + 13), size=12, color=T.TEXT_DIM)
            T.text(surface, "C follows it with the camera.", (ir.x + 14, ir.y + 33), size=11, color=T.TEXT_FAINT)
            return
        col = T.player_color(bot["owner"])
        spec = BotTypeRegistry.get_type(bot["type"])
        self.arena.draw_bot(surface, (ir.x + 26, ir.y + 27), 24, dict(bot, hp=1, azn=0), (1, 0), False, 0, 0)
        T.text(surface, TYPE_SHORT.get(bot["type"], bot["type"]), (ir.x + 52, ir.y + 12), size=14, color=T.TEXT, bold=True)
        T.text(surface, f"{T.PLAYER_NAMES[bot['owner']]} · #{bot['id']}", (ir.x + 52, ir.y + 31), size=11, color=col)
        yy = ir.y + 54
        said = (frame.get("debug", {}).get(str(bot["owner"]), {}).get("say", {}).get(str(bot["id"])))
        if said:
            T.text(surface, T.ellipsize(f"“{said}”", 12, ir.width - 28, True), (ir.x + 14, yy), size=12,
                   color=col, bold=True)
            yy += 20
        line, lines = "", []
        for w in BotTypeRegistry.get_description(bot["type"]).split():
            if T.font(11).size((line + " " + w).strip())[0] > ir.width - 28:
                lines.append(line)
                line = w
            else:
                line = (line + " " + w).strip()
        lines.append(line)
        keep = 2 if said else 3
        if len(lines) > keep:
            lines = lines[:keep]
            lines[-1] = T.ellipsize(lines[-1] + " …", 11, ir.width - 28)
        for ln in lines[:keep]:
            T.text(surface, ln, (ir.x + 14, yy), size=11, color=T.TEXT_DIM)
            yy += 15
        yy += 8
        max_hp = spec.get("hp", 0) or 1
        self._stat_bar(surface, ir.x + 14, yy, ir.width - 28, "HP", bot["hp"], max_hp,
                       T.mix(T.DANGER, T.GOOD, max(0.0, min(1.0, bot["hp"] / max_hp))))
        yy += 22
        cap = spec.get("capacity", 0)
        if cap:
            self._stat_bar(surface, ir.x + 14, yy, ir.width - 28, "AZN", bot["azn"], cap, T.GOOD)
        else:
            T.text(surface, f"Doing: {bot['action'] or 'nothing'}", (ir.x + 14, yy), size=11, color=T.TEXT_DIM)

    def _stat_bar(self, surface, x, y, w, label, v, vmax, color):
        T.text(surface, label, (x, y), size=10, color=T.TEXT_FAINT, bold=True)
        r = pygame.Rect(x + 34, y + 3, w - 34 - 60, 8)
        pygame.draw.rect(surface, T.BG, r, border_radius=4)
        pygame.draw.rect(surface, color, (r.x, r.y, r.width * max(0, min(1, v / vmax)), r.height), border_radius=4)
        T.text(surface, f"{v} / {vmax}", (x + w, y), size=10, color=T.TEXT_DIM, anchor="topright")

    # --- bottom: transport

    def _draw_transport(self, surface):
        W, H = self.screen_size
        rect = pygame.Rect(0, H - BOTTOM_H, W, BOTTOM_H)
        pygame.draw.rect(surface, T.PANEL, rect)
        pygame.draw.line(surface, T.LINE, rect.topleft, rect.topright)
        self.btn_live.pressed = self.live
        right = (self.btn_m_hint_bar,) if self.mission is not None else (self.btn_replays, self.btn_new)
        if self.mission is not None:
            left = len(self.mission.hints) - self._mission_hints
            self.btn_m_hint_bar.text = f"Hint ({left} left)" if left else "No more hints"
            self.btn_m_hint_bar.enabled = left > 0
        live = () if self.editor is not None else (self.btn_live,)
        for b in (self.btn_play, self.btn_step_back, self.btn_step_fwd, self.btn_fit) + live + right:
            b.draw(surface)
        mouse = pygame.mouse.get_pos()
        for r, i, label in self.speed_rects:
            on = i == self.speed_index
            if on:
                pygame.draw.rect(surface, T.mix(T.PANEL, T.ACCENT, 0.22), r, border_radius=6)
                pygame.draw.rect(surface, T.ACCENT, r, 1, border_radius=6)
            elif r.collidepoint(mouse):
                pygame.draw.rect(surface, T.PANEL_HI, r, border_radius=6)
            T.text(surface, label, r.center, size=11, color=T.ACCENT if on else T.TEXT_DIM, bold=on, anchor="center")

        # Timeline with the match's key moments: ▼ lead changes, | kills,
        # · new bots, red dots for strategy crashes.
        tl = self.timeline_rect
        n = max(1, len(self.log.frames) - 1)
        track = pygame.Rect(tl.x, tl.centery - 3, tl.width, 6)
        pygame.draw.rect(surface, T.BG, track, border_radius=3)
        done = int(tl.width * self.current_frame / n)
        if done > 0:
            pygame.draw.rect(surface, T.mix(T.PANEL, T.ACCENT, 0.55), (track.x, track.y, done, track.h), border_radius=3)
        for i, kind, p in self._marks:
            mx = tl.x + int(tl.width * i / n)
            col = T.player_color(p)
            if kind == "kill":
                pygame.draw.line(surface, col, (mx, tl.y + 1), (mx, tl.y + 9), 2)
            elif kind == "built":
                pygame.draw.circle(surface, T.mix(T.PANEL, col, 0.7), (mx, tl.bottom - 4), 2)
            elif kind == "lead":
                pygame.draw.polygon(surface, col, [(mx - 5, tl.y - 1), (mx + 5, tl.y - 1), (mx, tl.y + 6)])
            elif kind == "error":
                pygame.draw.circle(surface, T.DANGER, (mx, tl.bottom - 4), 2)
        hx = tl.x + done
        T.blit_glow(surface, (hx, tl.centery), 16, T.ACCENT, 0.6)
        pygame.draw.circle(surface, T.TEXT, (hx, tl.centery), 7)
        pygame.draw.circle(surface, T.ACCENT, (hx, tl.centery), 7, 2)
        if tl.inflate(0, 8).collidepoint(mouse):
            t = max(0.0, min(1.0, (mouse[0] - tl.x) / tl.width))
            turn = self.log.frames[round(t * n)]["turn"]
            T.pill(surface, f"turn {turn}", (mouse[0], tl.y - 6), T.TEXT, anchor="midbottom")

    # --- overlays

    def _dim(self, surface, alpha=170):
        s = pygame.Surface(self.screen_size, pygame.SRCALPHA)
        s.fill((6, 4, 8, alpha))
        surface.blit(s, (0, 0))

    def _map_script(self, path) -> dict:
        """v0.0.52: the selected map's script (title + story), cached."""
        if path not in self._scripts:
            m = load_from_file(path) if path and os.path.exists(path) else None
            self._scripts[path] = (m.script if m else {}) or {}
        return self._scripts[path]

    def _draw_map_story(self, surface, top: int):
        """The map's title and story under the three cards: what this map
        is about, so a player knows what to expect before pressing Start."""
        script = self._map_script(self.selected_map)
        if not script.get("title"):
            return
        card = self.setup_rect
        x, w = card.x + 24, card.width - 48
        from nanobot.ui.playback.lab import wrap
        T.text(surface, script["title"].upper(), (x, top), size=11, color=T.GOLD, bold=True)
        for k, line in enumerate(wrap(script.get("story", ""), 12, w)[:4]):
            T.text(surface, line, (x, top + 18 + 16 * k), size=12, color=T.TEXT_DIM)

    def _thumb(self, path):
        if path not in self._thumbs:
            m = load_from_file(path) if path and os.path.exists(path) else None
            self._thumbs[path] = bake_terrain(m, 4) if m else None
        return self._thumbs[path]

    def _draw_setup(self, surface):
        if self.log is not None:
            self._dim(surface)
        card = self.setup_rect
        T.blit_glow(surface, card.center, card.width // 2, (60, 20, 50), 0.5)
        T.panel(surface, card, color=T.PANEL, border=T.LINE, radius=16)
        T.text(surface, "New match", (card.x + 24, card.y + 22), size=24, color=T.TEXT, bold=True)
        T.text(surface, "Choose the body to fight in and the two programs that steer each swarm.",
               (card.x + 24, card.y + 54), size=12, color=T.TEXT_DIM)
        mouse = pygame.mouse.get_pos()
        self._choice_card(surface, self.card_map, "BODY MAP", _pretty(self.selected_map), T.GOLD, mouse,
                          thumb=self._thumb(self.selected_map), hint="Click to choose a map")
        self._choice_card(surface, self.card_p0, "CYAN", _pretty(self.selected_p0), T.player_color(0), mouse,
                          player=0, hint="Click to choose a strategy")
        self._choice_card(surface, self.card_p1, "AMBER", _pretty(self.selected_p1), T.player_color(1), mouse,
                          player=1, hint="Click to choose a strategy")
        self._draw_map_story(surface, self.card_map.bottom + 14)
        vs = ((self.card_p0.right + self.card_p1.left) // 2, self.card_p0.y + 88)
        pygame.draw.circle(surface, T.BG, vs, 18)
        pygame.draw.circle(surface, T.LINE, vs, 18, 1)
        T.text(surface, "VS", vs, size=12, color=T.TEXT, bold=True, anchor="center")
        self.btn_swap.rect.center = (vs[0], vs[1] + 38)
        for b in self._active_buttons():
            if b is not self.btn_menu:
                b.draw(surface)
        T.text(surface, "or press Enter", (self.btn_start.rect.centerx, self.btn_start.rect.bottom + 5),
               size=10, color=T.TEXT_FAINT, anchor="midtop")

    def _choice_card(self, surface, r, label, value, color, mouse, thumb=None, player=None, hint=""):
        hover = r.collidepoint(mouse) and not self.btn_swap.rect.collidepoint(mouse)
        T.panel(surface, r, color=T.PANEL_HI if hover else T.BG, border=color if hover else T.LINE, radius=12)
        T.text(surface, label, (r.x + 14, r.y + 12), size=11, color=color, bold=True)
        inner = pygame.Rect(r.x + 14, r.y + 34, r.width - 28, 118)
        if thumb is not None:
            th = pygame.transform.smoothscale(thumb, (inner.height, inner.height))
            surface.blit(th, th.get_rect(center=inner.center))
        elif player is not None:
            T.blit_glow(surface, inner.center, 64, color, 0.8)
            for k, typ in enumerate(("NanoCollector", "NanoAI", "NanoNeedle")):
                self.arena.draw_bot(surface, (inner.centerx + (k - 1) * 46, inner.centery + (10 if k != 1 else -6)),
                                    32 if k == 1 else 24, {"owner": player, "type": typ, "hp": 1, "azn": 0},
                                    (1 if player == 0 else -1, 0), False, 0, 0)
        T.text(surface, T.ellipsize(value, 16, r.width - 28, True), (r.x + 14, inner.bottom + 14),
               size=16, color=T.TEXT, bold=True)
        T.text(surface, hint, (r.x + 14, inner.bottom + 40), size=11, color=T.TEXT_FAINT)

    def _draw_simulating(self, surface):
        self._dim(surface, 190)
        W, H = self.screen_size
        t = time.monotonic() - self._match_started_at
        c = (W // 2, H // 2 - 30)
        for i in range(12):
            a = t * 3 + i * math.tau / 12
            k = (i + 1) / 12
            T.blit_glow(surface, (c[0] + math.cos(a) * 46, c[1] + math.sin(a) * 46), int(10 + 10 * k),
                        T.player_color(i % 2), k)
        T.text(surface, "Rerunning…" if self._rerun_reason else "Injecting the swarms…", (c[0], c[1] + 84), size=20,
               color=T.TEXT, bold=True, anchor="center")
        if self._rerun_reason:
            T.text(surface, f"{self._rerun_reason} · same seed {self.match_seed}", (c[0], c[1] + 136), size=12,
                   color=T.TEXT_FAINT, anchor="center")
        T.text(surface, f"Simulating {_pretty(self.selected_p0)} vs {_pretty(self.selected_p1)} · {t:.1f}s",
               (c[0], c[1] + 112), size=12, color=T.TEXT_DIM, anchor="center")

    def _draw_mission_result(self, surface):
        self._dim(surface, 150)
        mission_ui.draw_mission_result(surface, self.result_rect, self.mission, self.mission_tracker,
                                       self._mission_rows(True), self.mission.hints, self._mission_hints,
                                       self.on_next_mission is not None)
        for b in self._active_buttons():
            if b is not self.btn_menu:
                b.draw(surface)
        passed = self.mission_tracker and self.mission_tracker.stars()
        keys = "Enter next mission · " if passed and self.on_next_mission else "H hint · "
        T.text(surface, keys + "change your code and press Ctrl+Enter to try again · Esc to look around",
               (self.result_rect.centerx, self.result_rect.bottom + 12), size=11, color=T.TEXT_DIM, anchor="midtop")

    def _show_mission_hint_bar(self):
        """The Hint button under the arena: show the hint on the result card."""
        self._show_mission_hint()
        self._set_playing(False)
        self.overlay = "result"
        self._layout_result()

    def _draw_result(self, surface):
        self._dim(surface, 150)
        rc = self.result_rect
        fs = self.log.final_scores
        s0 = int(fs.get("0", fs.get(0, 0)))
        s1 = int(fs.get("1", fs.get(1, 0)))
        w = self.log.winner_id
        tie = s0 == s1 or w is None or w < 0
        col = T.GOLD if tie else T.player_color(w)
        T.blit_glow(surface, (rc.centerx, rc.y + 60), 220, col, 0.5)
        T.panel(surface, rc, color=T.PANEL, border=col, radius=18)
        names = self._names()
        title = "DRAW" if tie else f"{T.PLAYER_NAMES[w].upper()} WINS"
        T.text(surface, title, (rc.centerx, rc.y + 46), size=40, color=col, bold=True, anchor="center")
        if not tie:
            T.text(surface, names[w], (rc.centerx, rc.y + 82), size=14, color=T.TEXT, anchor="center")
        c0, c1 = T.player_color(0), T.player_color(1)
        T.text(surface, f"{s0:,}", (rc.centerx - 26, rc.y + 122), size=34, color=c0, bold=True, anchor="midright")
        T.text(surface, ":", (rc.centerx, rc.y + 120), size=30, color=T.TEXT_FAINT, bold=True, anchor="center")
        T.text(surface, f"{s1:,}", (rc.centerx + 26, rc.y + 122), size=34, color=c1, bold=True, anchor="midleft")
        y = rc.y + 166
        for label, key in (("Bots built", "built"), ("Bots lost", "lost"), ("Kills", "kills"), ("AZN harvested", "azn")):
            T.text(surface, str(self._stats[0][key]), (rc.centerx - 92, y), size=14, color=c0, bold=True, anchor="midright")
            T.text(surface, label, (rc.centerx, y), size=12, color=T.TEXT_DIM, anchor="center")
            T.text(surface, str(self._stats[1][key]), (rc.centerx + 92, y), size=14, color=c1, bold=True, anchor="midleft")
            y += 25
        for b in (self.btn_rematch, self.btn_watch, self.btn_result_new):
            b.draw(surface)
        T.text(surface, "R rematch · N new match · Esc to look around", (rc.centerx, rc.bottom + 12),
               size=11, color=T.TEXT_DIM, anchor="midtop")

    def _draw_toast(self, surface):
        W, H = self.screen_size
        T.pill(surface, self.toast, (W // 2, H - BOTTOM_H - 16), T.GOLD, size=12, anchor="midbottom")
