"""Map editor screen: layout, tools, inspector, dialogs and Test play.

Runs headless (SDL dummy driver) against a temporary maps/ folder, so it
never writes into the real one."""

import os
import shutil

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from nanobot.core import map_loader
from nanobot.core.map_data import Density, StreamDir
from nanobot.ui.map_editor import map_editor as me
from nanobot.ui.map_editor.map_canvas_renderer import CELL_SIZE

ROOT = os.path.join(os.path.dirname(__file__), "..")
SIZE = (1280, 800)


@pytest.fixture(scope="module")
def screen():
    pygame.init()
    return pygame.display.set_mode(SIZE)


@pytest.fixture
def ed(screen, tmp_path, monkeypatch):
    shutil.copy(os.path.join(ROOT, "maps", "bone_maze.json"), tmp_path / "bone_maze.json")
    shutil.copy(os.path.join(ROOT, "maps", "heart_chambers.json"), tmp_path / "heart_chambers.json")
    monkeypatch.setattr(me, "MAPS_DIR", str(tmp_path))
    e = me.MapEditorScreen(SIZE)
    e.screen = screen
    frame(e)
    return e


def frame(e, n=1):
    for _ in range(n):
        e.update(1 / 60)
        e.draw(pygame.display.get_surface())


def cell_pos(e, gx, gy):
    cs = CELL_SIZE * e.zoom
    return (int(e.canvas_rect.x + (gx + 0.5) * cs - e.scroll_x),
            int(e.canvas_rect.y + (gy + 0.5) * cs - e.scroll_y))


def click(e, pos, button=1):
    e.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0)))
    e.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=button))
    e.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=button))
    frame(e)


def key(e, k, mod=0, uni=""):
    e.handle_event(pygame.event.Event(pygame.KEYDOWN, key=k, mod=mod, unicode=uni))
    frame(e)


def hit_with_tip(e, text):
    for rect, _a, tip in e._hits:
        if text in tip:
            return rect.center
    raise AssertionError(f"no control with tooltip containing {text!r}")


class TestLayout:
    def test_map_is_fitted_and_centred(self, ed):
        cs = CELL_SIZE * ed.zoom
        mw, mh = ed.doc.width * cs, ed.doc.height * cs
        assert mw <= ed.canvas_rect.w and mh <= ed.canvas_rect.h
        left = ed.canvas_rect.x - ed.scroll_x
        assert abs((left - ed.canvas_rect.x) - (ed.canvas_rect.right - (left + mw))) <= 2

    def test_click_lands_on_the_cell_under_the_cursor(self, ed):
        ed.activate_tool("terrain")
        ed._on_density_selected(Density.HIGH)
        click(ed, cell_pos(ed, 3, 7))
        assert ed.doc.get_cell(3, 7)["density"] == Density.HIGH

    def test_clicks_outside_the_map_do_nothing(self, ed):
        before = map_loader.validate(ed.doc), len(ed.doc.habitas_points)
        ed.activate_tool("habitas")
        click(ed, (ed.canvas_rect.x + 3, ed.canvas_rect.y + 3))
        assert len(ed.doc.habitas_points) == before[1]

    def test_zoom_and_fit(self, ed):
        z = ed.zoom
        key(ed, pygame.K_EQUALS)
        assert ed.zoom > z
        key(ed, pygame.K_f)
        assert ed.zoom == pytest.approx(z)


class TestTools:
    def test_rail_click_and_keys_switch_tools(self, ed):
        click(ed, hit_with_tip(ed, "AZN node"))
        assert ed.active_tool_name == "azn"
        for k, name in ((pygame.K_b, "terrain"), (pygame.K_s, "stream"), (pygame.K_h, "habitas"),
                        (pygame.K_z, "zone"), (pygame.K_w, "hazard"), (pygame.K_v, "edit"),
                        (pygame.K_x, "delete")):
            key(ed, k)
            assert ed.active_tool_name == name

    def test_number_keys_pick_tool_options(self, ed):
        key(ed, pygame.K_b)
        key(ed, pygame.K_4)
        assert ed.selected_density == Density.BONE
        key(ed, pygame.K_s)
        key(ed, pygame.K_2)
        assert ed.selected_stream_dir == StreamDir.EAST
        key(ed, pygame.K_z)
        key(ed, pygame.K_2)
        assert ed.zone_player == 1

    def test_inspector_swatch_click_selects_density(self, ed):
        key(ed, pygame.K_b)
        frame(ed)
        target = next(r for r, _a, tip in ed.sidebar._hits if tip.startswith("Medium"))
        click(ed, target.center)
        assert ed.selected_density == Density.MEDIUM

    def test_new_azn_nodes_use_the_chosen_amount(self, ed):
        key(ed, pygame.K_a)
        ed._change_azn_default(15)
        x, y = 2, 25
        assert ed.doc.is_passable(x, y)
        click(ed, cell_pos(ed, x, y))
        node = next(n for n in ed.doc.azn_nodes if tuple(n["position"]) == (x, y))
        assert node["quantity"] == 45

    def test_patrol_finish_from_the_inspector(self, ed):
        key(ed, pygame.K_w)
        n = len(ed.doc.hazards)
        for c in ((2, 25), (2, 28)):
            click(ed, cell_pos(ed, *c))
        assert ed.wants_escape
        ed._finish_patrol()
        assert len(ed.doc.hazards) == n + 1
        assert not ed.wants_escape

    def test_space_drag_pans_without_painting(self, ed):
        ed.zoom = 3.0
        ed._clamp_scroll()
        key(ed, pygame.K_b)
        sig = [c["density"] for c in ed.doc._cells]
        sx = ed.scroll_x
        ed.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, mod=0, unicode=" "))
        p = ed.canvas_rect.center
        ed.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=p, button=1))
        ed.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(p[0] - 40, p[1]), rel=(-40, 0), buttons=(1, 0, 0)))
        ed.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(p[0] - 40, p[1]), button=1))
        ed.handle_event(pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE, mod=0))
        assert ed.scroll_x == sx + 40
        assert [c["density"] for c in ed.doc._cells] == sig


class TestSelection:
    def _select_first_azn(self, ed):
        key(ed, pygame.K_v)
        pos = ed.doc.azn_nodes[0]["position"]
        click(ed, cell_pos(ed, *pos))
        assert ed.edit_selected_type == "azn"

    def test_nudge_quantity_and_undo(self, ed):
        self._select_first_azn(ed)
        q = ed.doc.azn_nodes[0]["quantity"]
        ed._nudge_selected_azn(5)
        assert ed.doc.azn_nodes[0]["quantity"] == q + 5
        key(ed, pygame.K_z, mod=pygame.KMOD_CTRL)
        assert ed.doc.azn_nodes[0]["quantity"] == q

    def test_delete_key_removes_selection(self, ed):
        self._select_first_azn(ed)
        n = len(ed.doc.azn_nodes)
        key(ed, pygame.K_DELETE)
        assert len(ed.doc.azn_nodes) == n - 1
        assert ed.edit_selected_type == ""

    def test_give_zone_to_the_other_swarm(self, ed):
        key(ed, pygame.K_v)
        z = ed.doc.injection_zones[0]
        rx, ry, rw, rh = z["rect"]
        click(ed, cell_pos(ed, rx + rw // 2, ry + rh // 2))
        assert ed.edit_selected_type == "zone"
        owner = z["player"]
        ed._flip_selected_zone()
        assert ed.doc.injection_zones[ed.edit_selected_index]["player"] == 1 - owner

    def test_switching_tools_clears_selection(self, ed):
        self._select_first_azn(ed)
        key(ed, pygame.K_b)
        assert ed.edit_selected_type == ""


class TestChecklist:
    def test_shipped_map_is_ready(self, ed):
        assert all(level != "error" for level, _ in ed.sidebar.checklist(ed.doc))

    def test_cleared_map_lists_what_is_missing(self, ed):
        ed._clear_map()
        texts = [t for level, t in ed.sidebar.checklist(ed.doc) if level == "error"]
        assert "No Habitas Points" in texts and "No AZN nodes" in texts
        assert any("Cyan" in t for t in texts)
        key(ed, pygame.K_z, mod=pygame.KMOD_CTRL)
        assert ed.doc.habitas_points


class TestFiles:
    def test_open_dialog_loads_a_map(self, ed):
        key(ed, pygame.K_o, mod=pygame.KMOD_CTRL)
        assert ed.modal["type"] == "load_picker"
        frame(ed)
        card = next(r for r, a, _t in ed._modal_hits if a is not None and r.w > 150)
        click(ed, card.center)
        assert ed.modal is None and ed.current_filename == "bone_maze.json"

    def test_new_map_with_a_preset(self, ed):
        key(ed, pygame.K_n, mod=pygame.KMOD_CTRL)
        frame(ed)
        assert ed.modal["type"] == "new_map"
        ed.modal["buffer"] = "40x40"
        key(ed, pygame.K_RETURN)
        assert (ed.doc.width, ed.doc.height) == (40, 40)
        assert ed.current_filename is None

    def test_unsaved_changes_are_protected(self, ed):
        ed._clear_map()
        assert ed._is_dirty()
        ed._open_load_picker()
        assert ed.modal["type"] == "confirm_discard"
        key(ed, pygame.K_ESCAPE)
        assert ed.modal is None and ed._is_dirty()

    def test_save_writes_into_the_maps_folder(self, ed):
        ed._change_starting_azn(25)
        key(ed, pygame.K_s, mod=pygame.KMOD_CTRL)
        ed.modal["buffer"] = "my_body"
        key(ed, pygame.K_RETURN)
        path = os.path.join(me.MAPS_DIR, "my_body.json")
        assert os.path.exists(path)
        assert map_loader.load_from_file(path).starting_azn == ed.doc.starting_azn
        assert not ed._is_dirty()

    def test_test_play_saves_first_then_hands_over_the_map(self, ed):
        played = []
        ed.on_play_map = played.append
        ed._change_bonus(10)
        ed._test_play()
        assert ed.modal["type"] == "save_filename" and ed.modal["then"] == "play"
        key(ed, pygame.K_RETURN)
        assert played and played[0].endswith("bone_maze.json")
        assert map_loader.load_from_file(played[0]).bonus_hold_all == 10

    def test_test_play_refuses_an_unplayable_map(self, ed):
        played = []
        ed.on_play_map = played.append
        ed._clear_map()
        ed._test_play()
        assert not played and ed.modal["type"] == "message"


def test_app_test_play_opens_new_match_card_with_the_map(screen, tmp_path, monkeypatch):
    import main
    from nanobot.core import user_prefs
    from nanobot.ui.playback import playback_viewer as pv
    monkeypatch.setattr(user_prefs, "PREFS_PATH", str(tmp_path / "prefs.json"))
    monkeypatch.setattr(pv, "REPLAYS_DIR", str(tmp_path))
    app = main.App()
    path = os.path.abspath(os.path.join(ROOT, "maps", "heart_chambers.json"))
    app._play_map(path)
    assert app.current is app.playback
    assert app.playback.overlay == "setup"
    assert app.playback.selected_map == path
