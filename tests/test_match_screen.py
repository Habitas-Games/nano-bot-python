"""Headless tests for the redesigned screens: the match screen (setup,
simulating, watching, result), the main menu and the shared arena
renderer. Runs with SDL's dummy video driver; never touches the real
prefs file or replays folder."""

import os
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from nanobot.core import user_prefs
from nanobot.core.map_data import Density, StreamDir
from nanobot.core.map_loader import load_from_file
from nanobot.ui import main_menu
from nanobot.ui.playback import playback_viewer as pv
from nanobot.ui.playback.arena import Arena, bake_terrain

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
MAP = os.path.join(ROOT, "maps", "marrow_junction.json")
P0 = os.path.join(ROOT, "strategies", "example_full_roster.py")
P1 = os.path.join(ROOT, "strategies", "example_combat.py")
SIZE = (1280, 800)


@pytest.fixture(scope="module")
def screen():
    pygame.init()
    yield pygame.display.set_mode(SIZE)
    pygame.quit()


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(user_prefs, "PREFS_PATH", str(tmp_path / "prefs.json"))
    monkeypatch.setattr(pv, "REPLAYS_DIR", str(tmp_path / "replays"))
    return tmp_path


def _viewer(screen):
    v = pv.PlaybackViewer(SIZE)
    v.selected_map, v.selected_p0, v.selected_p1 = MAP, P0, P1
    return v


def _run(v, screen, timeout=60):
    v._restart_match()
    assert v.running_match
    t0 = time.time()
    while v.running_match:
        v.update(0.05)
        v.draw(screen)  # the "Injecting the swarms…" overlay must draw while it runs
        time.sleep(0.01)
        assert time.time() - t0 < timeout
    assert v.log is not None, v.toast


def _key(v, key):
    v.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode=""))


def _click(v, pos):
    v.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
    v.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))


class TestSetup:
    def test_opens_on_new_match_card_with_defaults(self, screen, isolated):
        v = pv.PlaybackViewer(SIZE)
        assert v.overlay == "setup"
        # first run: a real matchup is pre-filled instead of an empty form
        assert v.selected_map and v.selected_p0 and v.selected_p1
        # nothing behind the card yet, so Escape should leave the screen
        assert v.modal is None
        v.draw(screen)

    def test_missing_strategy_stays_on_setup(self, screen, isolated):
        v = _viewer(screen)
        v.selected_p1 = None
        v._restart_match()
        assert not v.running_match
        assert v.overlay == "setup"
        assert "Pick a map" in v.toast

    def test_swap_sides(self, screen, isolated):
        v = _viewer(screen)
        v._swap_players()
        assert (v.selected_p0, v.selected_p1) == (P1, P0)

    def test_choice_is_remembered(self, screen, isolated):
        v = _viewer(screen)
        _run(v, screen)
        assert user_prefs.get("last_map") == MAP
        assert user_prefs.get("last_strategies") == [P0, P1]


class TestWatching:
    @pytest.fixture
    def match(self, screen, isolated):
        v = _viewer(screen)
        _run(v, screen)
        return v

    def test_match_starts_playing_and_advances(self, match, screen):
        assert match.overlay is None and match.playing
        start = match.current_frame
        for _ in range(30):
            match.update(1 / 30)
            match.draw(screen)
        assert match.current_frame > start

    def test_every_speed_draws(self, match, screen):
        for i in range(len(pv.SPEEDS)):
            match.speed_index = i
            for _ in range(5):
                match.update(1 / 60)
                match.draw(screen)

    def test_effects_follow_events(self, match, screen):
        # find a turn with a build or a kill and step onto it
        target = next(i for i, f in enumerate(match.log.frames)
                      if i > 0 and any(e["type"] in ("bot_built", "attack", "bot_destroyed") for e in f["events"]))
        match._jump_to(target - 1)
        match.arena.particles.clear()
        _key(match, pygame.K_RIGHT)
        assert match.current_frame == target
        assert not match.playing
        assert match.arena.particles

    def test_timeline_scrub(self, match, screen):
        r = match.timeline_rect
        _click(match, (r.x + r.width // 2, r.centery))
        n = len(match.log.frames) - 1
        assert abs(match.current_frame - n // 2) <= n // r.width + 2

    def test_click_selects_a_bot_and_follow(self, match, screen):
        match._set_playing(False)
        match._jump_to(50)
        bot = next(b for b in match.log.frames[50]["bots"] if b["alive"])
        cs = match._cs()
        ox, oy = match._origin()
        _click(match, (int(ox + (bot["pos"][0] + 0.5) * cs), int(oy + (bot["pos"][1] + 0.5) * cs)))
        assert match.selected_bot_id is not None
        _key(match, pygame.K_c)
        assert match.follow_selected
        match.update(1 / 60)
        match.draw(screen)  # inspector with a bot selected

    def test_panel_toggle_gives_arena_the_room(self, match, screen):
        w = match.canvas_rect.width
        _key(match, pygame.K_TAB)
        assert match.canvas_rect.width == w + pv.PANEL_W
        match.draw(screen)

    def test_speed_keys(self, match):
        i = match.speed_index
        _key(match, pygame.K_UP)
        assert match.speed_index == i + 1
        _key(match, pygame.K_DOWN)
        assert match.speed_index == i


class TestResult:
    def test_result_card_then_rematch_with_new_seed(self, screen, isolated):
        v = _viewer(screen)
        _run(v, screen)
        first_seed = v.match_seed
        v._jump_to(len(v.log.frames) - 1)
        v._set_playing(False)
        v.update(1 / 60)
        assert v.overlay == "result"
        assert v.modal == "result"
        v.draw(screen)
        _key(v, pygame.K_ESCAPE)
        assert v.overlay is None
        v.update(1 / 60)
        assert v.overlay is None  # dismissed stays dismissed on the last frame
        _key(v, pygame.K_r)
        assert v.running_match
        while v.running_match:
            v.update(0.05)
            time.sleep(0.01)
        assert v.log is not None and v.match_seed != first_seed

    def test_watch_again(self, screen, isolated):
        v = _viewer(screen)
        _run(v, screen)
        v._jump_to(len(v.log.frames) - 1)
        v._set_playing(False)
        v.update(1 / 60)
        v._watch_again()
        assert v.current_frame == 0 and v.playing and v.overlay is None

    def test_bad_replay_file_does_not_crash(self, screen, isolated):
        bad = isolated / "nope.json"
        bad.write_text("{}", encoding="utf-8")
        v = _viewer(screen)
        v._load_picked_replay(str(bad))
        assert v.overlay == "setup"
        v.draw(screen)


class TestMenu:
    def test_enter_plays(self, screen, monkeypatch, tmp_path):
        monkeypatch.setattr(main_menu, "LAST_MATCH", str(tmp_path / "none.json"))
        m = main_menu.MainMenu(SIZE)
        opened = []
        m.on_open_playback = opened.append
        m.update(0.1)
        assert not m.btn_watch.enabled  # no last match yet
        m.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r"))
        assert opened == [None]
        m.draw(screen)


class TestArena:
    def test_bake_sizes_and_zones(self, screen):
        m = load_from_file(MAP)
        assert bake_terrain(m, 10).get_size() == (m.width * 10, m.height * 10)
        with_z = bake_terrain(m, 10)
        without = bake_terrain(m, 10, zones=False)
        x, y, w, h = m.injection_zones[0]["rect"]
        px = (x * 10 + 2, y * 10 + 2)  # inside the zone's border
        assert with_z.get_at(px) != without.get_at(px)

    def test_terrain_cache_follows_zoom(self, screen):
        a = Arena()
        a.set_map(load_from_file(MAP))
        s1 = a._terrain_at(12.0)
        assert a._terrain_at(12.0) is s1
        assert a._terrain_at(13.5).get_width() == round(a.map.width * 13.5)

    def test_editor_terrain_rebakes_on_edit(self, screen):
        from nanobot.ui.map_editor.map_canvas_renderer import MapCanvasRenderer
        r = MapCanvasRenderer()
        m = load_from_file(MAP)
        rect = pygame.Rect(0, 0, 600, 600)
        r.draw_all(screen, m, rect, 1.0, 0, 0, (0, 0), {}, -1)
        first = r._bake
        r.draw_all(screen, m, rect, 1.0, 0, 0, (0, 0), {}, -1)
        assert r._bake is first
        m.set_cell(10, 10, Density.BONE, StreamDir.NONE)
        r.draw_all(screen, m, rect, 1.0, 0, 0, (0, 0), {}, -1)
        assert r._bake is not first
