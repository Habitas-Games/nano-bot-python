"""Tournament screen ("The Trials"): field setup, running, podium, watching.

Runs headless (SDL dummy driver). Prefs, replays and the results file are
redirected into a temporary folder, so the real ones are never touched."""

import json
import os
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from nanobot.core import user_prefs
from nanobot.tournament.tournament_runner import TournamentRunner
from nanobot.ui import theme as T
from nanobot.ui.tournament import tournament_ui as tu

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
SIZE = (1280, 800)
STRATS = [os.path.join(ROOT, "strategies", f"{n}.py") for n in ("example_full_roster", "example_combat", "example_defense")]


@pytest.fixture(scope="module")
def screen():
    pygame.init()
    # Another test module may have quit pygame, which invalidates cached fonts.
    T._FONT_CACHE.clear()
    return pygame.display.set_mode(SIZE)


@pytest.fixture
def scratch(tmp_path, monkeypatch):
    monkeypatch.setattr(user_prefs, "PREFS_PATH", str(tmp_path / "prefs.json"))
    monkeypatch.setattr(tu, "REPLAYS_DIR", str(tmp_path / "replays"))
    monkeypatch.setattr(tu, "RESULTS_PATH", str(tmp_path / "replays" / "results.json"))
    return tmp_path


@pytest.fixture
def ts(screen, scratch):
    t = tu.TournamentScreen(SIZE)
    frame(t)
    return t


def frame(t, n=1):
    for _ in range(n):
        t.update(1 / 60)
        t.draw(pygame.display.get_surface())


def run_to_end(t, timeout=120):
    t0 = time.time()
    while not t.finished:
        frame(t)
        time.sleep(0.01)
        assert time.time() - t0 < timeout, "tournament did not finish"
    frame(t, 5)


def hit_for(t, action):
    for rect, act, _tip in t._hits:
        if act == action:
            return rect
    raise AssertionError(f"no button for {action}")


def click(t, pos):
    t.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0)))
    t.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
    t.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))
    frame(t)


def one_map():
    return tu.TournamentScreen._shipped_maps()[:1]


# --- schedule ------------------------------------------------------------------

def test_both_sides_doubles_schedule_with_mirrored_seeds():
    one = TournamentRunner._build_schedule(STRATS, one_map(), both_sides=False)
    two = TournamentRunner._build_schedule(STRATS, one_map(), both_sides=True)
    assert len(one) == 3 and len(two) == 6
    pairs = {(e["player_a"], e["player_b"]): e["seed"] for e in two}
    for (a, b), seed in pairs.items():
        assert pairs[(b, a)] == seed


# --- setup --------------------------------------------------------------------

def test_starts_with_every_shipped_map_and_empty_field(ts):
    assert ts.competitors == []
    assert ts.selected_maps == tu.TournamentScreen._shipped_maps()
    assert ts.match_count() == 0


def test_field_edits_update_count_and_persist(ts, scratch):
    ts._add_competitors(STRATS)
    ts._add_competitors(STRATS[:1])  # duplicates are ignored
    assert len(ts.competitors) == 3
    ts.selected_maps = []
    ts._toggle_map(one_map()[0])
    ts.both_sides = False
    ts._toggle_both_sides()
    assert ts.match_count() == 6
    ts._remove_competitor(ts.competitors[0])
    assert ts.match_count() == 2
    frame(ts)

    again = tu.TournamentScreen(SIZE)  # a new screen reads the saved field back
    assert again.competitors == ts.competitors
    assert again.selected_maps == one_map()
    assert again.both_sides is True
    prefs = json.loads((scratch / "prefs.json").read_text(encoding="utf-8"))
    assert "tournament_field" in prefs


def test_start_needs_two_competitors_and_a_map(ts):
    ts._add_competitors(STRATS[:1])
    ts._start()
    assert not ts.started
    ts._add_competitors(STRATS[1:2])
    ts.selected_maps = []
    ts._start()
    assert not ts.started


def test_setup_buttons_are_clickable(ts):
    click(ts, hit_for(ts, ts._add_all_shipped).center)
    assert len(ts.competitors) >= 2
    click(ts, hit_for(ts, ts._clear_field).center)
    assert ts.competitors == []


# --- running ------------------------------------------------------------------

def test_full_run_reaches_podium_and_saves(ts, scratch):
    ts._add_competitors(STRATS)
    ts.selected_maps = one_map()
    ts.both_sides = True
    ts.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r"))
    assert ts.started and ts.total == 6
    ts.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB, mod=0, unicode="\t"))
    assert ts.tab == 1
    run_to_end(ts)

    assert ts.completed == 6 and len(ts.results) == 6
    assert all("error" not in r for r in ts.results)
    assert all("seed" in r and "duration" in r for r in ts.results)
    standings = ts._standings()
    assert len(standings) == 3
    assert sum(e["wins"] + e["draws"] + e["losses"] for e in standings) == 12
    assert ts._confetti, "the podium celebrates"
    assert not ts.save_failed and (scratch / "replays" / "results.json").exists()
    assert all(os.path.dirname(r["replay_path"]) == tu.REPLAYS_DIR for r in ts.results)
    assert user_prefs.get("tournament_sec_per_match") > 0
    for tab in range(len(tu.TABS)):  # every tab draws with results in it
        ts.tab = tab
        frame(ts)

    # Edit field goes back to setup with the same field.
    click(ts, hit_for(ts, ts._edit_field).center)
    assert not ts.started and len(ts.competitors) == 3


def test_clicking_a_result_watches_its_replay(ts):
    ts._add_competitors(STRATS[:2])
    ts.selected_maps = one_map()
    ts.both_sides = False
    watched = []
    ts.on_watch = watched.append
    ts._start()
    run_to_end(ts)
    ts.tab = 2  # Matches
    frame(ts)
    rects = [r for r, _act, tip in ts._hits if tip == "Watch this match"]
    assert rects, "result rows are clickable"
    click(ts, rects[0].center)
    assert watched and os.path.isfile(watched[0])


def test_broken_map_shows_as_error_and_run_finishes(ts, scratch):
    bad = scratch / "broken.json"
    bad.write_text("{ not json", encoding="utf-8")
    ts._add_competitors(STRATS[:2])
    ts.selected_maps = []
    ts._add_maps([str(bad)])
    ts.both_sides = False
    ts._start()
    run_to_end(ts)
    assert len(ts.results) == 1 and "error" in ts.results[0]
    assert ts._standings() == [] or all(e["wins"] + e["losses"] + e["draws"] == 0 for e in ts._standings())
    frame(ts)  # the podium handles an empty table


def test_stop_ends_early(ts):
    ts._add_competitors(STRATS)
    ts.selected_maps = tu.TournamentScreen._shipped_maps()
    ts.both_sides = True
    ts._start()
    frame(ts)
    ts._stop()
    run_to_end(ts)
    assert ts.stopped and ts.completed < ts.total


# --- app hand-off --------------------------------------------------------------

def test_watching_from_tournament_returns_to_it(screen, scratch, monkeypatch):
    import main as app_main

    app = app_main.App.__new__(app_main.App)
    app.screen = screen
    app.menu = None
    app.playback = None
    app.tournament = None
    app._back_to_menu = lambda: None
    app._open_tournament()
    assert app.current is app.tournament
    monkeypatch.setattr(app_main, "PlaybackViewer",
                        lambda size, path: type("PV", (), {"on_back_to_menu": None, "path": path})())
    app.tournament.on_watch("/tmp/x.json")
    assert app.current is app.playback and app.playback.path == "/tmp/x.json"
    app.playback.on_back_to_menu()
    assert app.current is app.tournament


def test_many_arenas_fit_or_scroll(ts, scratch):
    import shutil
    extra = []
    for i, src in enumerate(tu.TournamentScreen._shipped_maps() * 2):
        dst = scratch / f"extra_{i}.json"
        shutil.copy(src, dst)
        extra.append(str(dst))
    ts._add_maps(extra)
    ts.arena_scroll = 999
    frame(ts)  # clamps instead of drawing past the end
    assert 0 < ts.arena_scroll < len(ts.all_maps())
    shown = [tip for _r, _a, tip in ts._hits if tip == "Click to include or leave out"]
    assert 0 < len(shown) < len(ts.all_maps())
