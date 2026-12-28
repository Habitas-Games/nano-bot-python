"""The Lab (v0.0.40): strategy notes, crash reports, Live rerun and the
test bench — engine, replay format and match screen. Headless; never
touches the real prefs file or replays folder."""

import json
import os
import time
import textwrap

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from nanobot.core import user_prefs
from nanobot.core.map_loader import load_from_file
from nanobot.core.match_log import MatchLog
from nanobot.core.simulation_core import SimulationCore, load_strategy
from nanobot.tournament.bench import Bench, make_jobs, summarize
from nanobot.ui.playback import playback_viewer as pv

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
MAP = os.path.join(ROOT, "maps", "marrow_junction.json")
STARTER = os.path.join(ROOT, "strategies", "example_strategy.py")
COMBAT = os.path.join(ROOT, "strategies", "example_combat.py")
SIZE = (1280, 800)

HEADER = "from nanobot.api.nano_strategy import NanoStrategy\n\n"


def _write(tmp_path, name, body):
    p = tmp_path / name
    p.write_text(HEADER + textwrap.dedent(body), encoding="utf-8")
    return str(p)


def _run(paths, seed=3):
    return SimulationCore(load_from_file(MAP), paths, seed=seed).run()


CHATTY = """
class Chatty(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        for b in my_bots:
            b.say("hello " * 20)
            self.mark(b.position, "a very long label that gets cut", "nope")
            self.line(b.position, (0, 0), "pink")
        for i in range(200):
            self.mark((1, 1))
"""

CRASHER = """
class Crasher(NanoStrategy):
    def what_to_do_next(self, map_info, my_bots):
        if map_info.turn >= 5:
            self.boom()

    def boom(self):
        return {}["missing"]
"""


class TestNotes:
    def test_say_mark_line_are_recorded_capped_and_cleaned(self, tmp_path):
        log = _run([_write(tmp_path, "chatty.py", CHATTY), COMBAT])
        d = log.frames[0]["debug"]["0"]
        assert len(d["marks"]) == 64                       # capped
        x, y, label, color = d["marks"][0]
        assert len(label) <= 24 and color == "team"        # unknown colour → team
        assert d["lines"][0][4] == "pink"
        said = next(iter(d["say"].values()))
        assert len(said) <= 32
        assert "1" not in log.frames[0].get("debug", {})   # the other side wrote nothing

    def test_notes_do_not_change_the_match(self, tmp_path):
        quiet = (tmp_path / "quiet.py")
        src = open(STARTER, encoding="utf-8").read()
        # Same strategy with every note call removed.
        import re
        stripped = re.sub(r"^\s*(\w+\.say\(.*\)|self\.mark\(.*\)|self\.line\(.*\))\s*$", "", src, flags=re.M)
        assert stripped != src
        quiet.write_text(stripped, encoding="utf-8")
        a = _run([STARTER, COMBAT], seed=11)
        b = _run([str(quiet), COMBAT], seed=11)
        assert a.final_scores == b.final_scores and a.total_turns == b.total_turns

    def test_replay_round_trip_keeps_notes_errors_and_timeouts(self, tmp_path):
        log = _run([_write(tmp_path, "c.py", CRASHER), STARTER])
        log.timeouts = {1: 2}
        path = str(tmp_path / "r.json")
        assert log.save_to_file(path)
        back = MatchLog.load_from_file(path)
        assert back.errors["0"]["message"].startswith("KeyError")
        assert back.timeouts == {"1": 2}
        assert any("debug" in f for f in back.frames)       # the starter leaves notes


class TestCrashReports:
    def test_runtime_error_has_turn_line_count_and_own_frames(self, tmp_path):
        path = _write(tmp_path, "crasher.py", CRASHER)
        log = _run([path, COMBAT])
        e = log.errors[0]
        assert e["turn"] == 5
        assert e["message"] == "KeyError: 'missing'"
        want = open(path, encoding="utf-8").read().splitlines().index('        return {}["missing"]') + 1
        assert e["line"] == want
        assert e["count"] == log.total_turns - 4  # every turn from 5 on was lost
        assert "simulation_core" not in e["traceback"]
        assert "in boom" in e["traceback"]

    def test_syntax_error_is_a_load_error_on_turn_zero(self, tmp_path):
        path = _write(tmp_path, "broken.py", "class Broken(NanoStrategy):\n    def what_to_do_next(self, m, b)\n        pass\n")
        instance, err = load_strategy(path)
        assert instance is None
        assert err["turn"] == 0 and "SyntaxError" in err["message"] and err["line"] == 4
        log = _run([path, COMBAT])
        assert log.errors[0]["turn"] == 0

    def test_timeouts_are_counted(self, tmp_path):
        path = _write(tmp_path, "slow.py", """
            import time
            class Slow(NanoStrategy):
                def what_to_do_next(self, map_info, my_bots):
                    if map_info.turn <= 3:
                        time.sleep(0.06)
            """)
        log = _run([path, COMBAT])
        assert log.timeouts.get(0) == 3


class TestBench:
    def test_jobs_skip_yourself_and_cover_both_sides(self):
        jobs = make_jobs(STARTER, [STARTER, COMBAT], [MAP, MAP], seed=4)
        assert len(jobs) == 4
        assert {j["side"] for j in jobs} == {0, 1}
        assert all(j["opponent"] == COMBAT and j["seed"] == 4 for j in jobs)

    def test_runs_in_worker_processes_and_summarizes(self):
        b = Bench(STARTER, [COMBAT], [MAP], seed=2, workers=2)
        b.start()
        b.wait()
        assert b.failed is None and len(b.results) == 2
        s = b.summary()
        assert s["played"] == 2 and s["wins"] + s["draws"] + s["losses"] == 2
        for r in b.results:
            assert r["outcome"] in ("win", "draw", "loss") and r["turns"] > 0

    def test_a_broken_map_is_an_error_not_a_crash(self, tmp_path):
        bad = tmp_path / "bad.json"
        bad.write_text("[]", encoding="utf-8")
        b = Bench(STARTER, [COMBAT], [str(bad)], workers=1)
        b.start()
        b.wait()
        assert all(r["outcome"] == "error" for r in b.results)
        assert summarize(b.results)["errors"] == 2


# ----------------------------------------------------------- match screen

@pytest.fixture(scope="module")
def screen():
    pygame.init()
    # No pygame.quit(): later modules reuse cached fonts.
    return pygame.display.set_mode(SIZE)


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(user_prefs, "PREFS_PATH", str(tmp_path / "prefs.json"))
    monkeypatch.setattr(pv, "REPLAYS_DIR", str(tmp_path / "replays"))
    return tmp_path


def _play(v, screen, timeout=60):
    v._restart_match()
    t0 = time.time()
    while v.running_match:
        v.update(0.05)
        v.draw(screen)
        time.sleep(0.01)
        assert time.time() - t0 < timeout
    v.update(0.05)
    assert v.log is not None, v.toast


def _key(v, key):
    v.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode=""))


def _click(v, pos):
    v.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
    v.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))


class TestMatchScreen:
    def test_notes_default_to_the_side_that_wrote_them_and_cycle(self, screen, isolated):
        v = pv.PlaybackViewer(SIZE)
        v.selected_map, v.selected_p0, v.selected_p1 = MAP, COMBAT, STARTER
        _play(v, screen)
        assert v._has_notes == [False, True] and v.notes_for == 1
        v._jump_to_turn(40)
        v.draw(screen)
        _key(v, pygame.K_d)
        assert v.notes_for is None
        _key(v, pygame.K_d)
        assert v.notes_for == 1

    def test_crash_card_jumps_to_the_turn_and_opens_the_traceback(self, screen, isolated):
        v = pv.PlaybackViewer(SIZE)
        v.selected_map, v.selected_p0, v.selected_p1 = MAP, _write(isolated, "c.py", CRASHER), COMBAT
        _play(v, screen)
        v.overlay = None
        v._jump_to(0)
        v.draw(screen)
        links = {a: r for r, a, p in v._err_links}
        assert set(links) == {"close", "goto", "details"}
        _click(v, links["goto"].center)
        assert v.log.frames[v.current_frame]["turn"] == 5
        v.draw(screen)
        _click(v, {a: r for r, a, p in v._err_links}["details"].center)
        assert v.overlay == "error" and v.error_player == 0
        v.draw(screen)
        _key(v, pygame.K_ESCAPE)
        assert v.overlay is None
        v.draw(screen)
        _click(v, {a: r for r, a, p in v._err_links}["close"].center)
        v.draw(screen)
        assert v._err_links == []

    def test_live_reruns_on_save_and_comes_back_to_the_same_turn(self, screen, isolated):
        mine = _write(isolated, "mine.py", CRASHER)
        v = pv.PlaybackViewer(SIZE)
        v.selected_map, v.selected_p0, v.selected_p1 = MAP, mine, COMBAT
        _play(v, screen)
        assert v.log.errors
        v.overlay = None
        v._jump_to_turn(30)
        _key(v, pygame.K_l)
        assert v.live
        fixed = open(mine, encoding="utf-8").read().replace('return {}["missing"]', "return None")
        with open(mine, "w", encoding="utf-8") as f:
            f.write(fixed)
        os.utime(mine, (time.time() + 5, time.time() + 5))
        v.update(0.6)
        assert v.running_match and v.seed_locked
        t0 = time.time()
        while v.running_match:
            v.update(0.05)
            time.sleep(0.01)
            assert time.time() - t0 < 60
        v.update(0.05)
        assert not v.log.errors
        assert v.log.frames[v.current_frame]["turn"] == 30
        assert v.overlay is None

    def test_bench_opens_fills_in_and_a_result_can_be_watched(self, screen, isolated, monkeypatch):
        strategies = isolated / "strategies"
        strategies.mkdir()
        for src in (STARTER, COMBAT):
            (strategies / os.path.basename(src)).write_text(open(src, encoding="utf-8").read())
        maps = isolated / "maps"
        maps.mkdir()
        (maps / "m.json").write_text(open(MAP, encoding="utf-8").read())
        monkeypatch.setattr(pv, "STRATEGIES_DIR", str(strategies))
        monkeypatch.setattr(pv, "MAPS_DIR", str(maps))
        v = pv.PlaybackViewer(SIZE)
        v.selected_map = str(maps / "m.json")
        v.selected_p0 = str(strategies / "example_strategy.py")
        v.selected_p1 = str(strategies / "example_combat.py")
        v._start_bench()
        assert v.overlay == "bench" and v.bench.total == 2
        t0 = time.time()
        while not v.bench.done:
            v.draw(screen)
            time.sleep(0.05)
            assert time.time() - t0 < 60
        v.draw(screen)
        assert len(v._bench_cells) == 2
        rect, result = v._bench_cells[0]
        _click(v, rect.center)
        assert v.running_match and v.match_seed == result["seed"]
        while v.running_match:
            v.update(0.05)
            time.sleep(0.01)
        v.update(0.05)
        assert v.log is not None and v.bench is not None
        assert v.btn_bench_top in v._active_buttons()
