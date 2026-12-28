"""The Academy (v0.0.41): missions, goals, error hints, the Academy screen
and the match screen's mission mode. Headless; uses temporary prefs, replay
and work folders so nothing real is touched."""

import json
import os
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from nanobot.academy import goals as G
from nanobot.academy import missions as M
from nanobot.academy import progress
from nanobot.core import user_prefs
from nanobot.core.hints import friendly_hint
from nanobot.core.map_loader import load_from_file
from nanobot.core.simulation_core import SimulationCore, load_strategy
from nanobot.ui.playback import lab
from nanobot.ui.playback import playback_viewer as pv

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
SOLUTIONS = os.path.join(ROOT, "tests", "academy_solutions")
SIZE = (1280, 800)


def run_mission(m, path):
    t = m.tracker()
    fed = [0]

    def stop(log):
        while fed[0] < len(log.frames):
            t.feed(log.frames[fed[0]])
            fed[0] += 1
        return t.should_stop()

    log = SimulationCore(load_from_file(M.map_path(m)), [path, m.opponent], seed=m.seed,
                         max_turns=m.max_turns, stop_when=stop).run()
    return log, t


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(user_prefs, "PREFS_PATH", str(tmp_path / "prefs.json"))
    monkeypatch.setattr(pv, "REPLAYS_DIR", str(tmp_path / "replays"))
    monkeypatch.setattr(pv, "STRATEGIES_DIR", str(tmp_path / "strategies"))
    monkeypatch.setattr(M, "WORK_DIR", str(tmp_path / "academy"))
    opened = []
    monkeypatch.setattr(lab, "OPENER", opened.append)
    return tmp_path, opened


class TestMissions:
    def test_every_mission_is_complete_and_its_map_file_is_current(self):
        assert [m.number for m in M.MISSIONS] == list(range(1, 12))
        for m in M.MISSIONS:
            assert m.required and m.bonus and m.hints and m.lesson and m.example
            assert os.path.exists(M.map_path(m)), m.id
            assert os.path.exists(m.opponent), m.id
            if m.art:
                data, _ = m.map_json()
                with open(m.map_path, encoding="utf-8") as f:
                    assert json.load(f) == data, f"{m.id}: run python tools/build_academy_maps.py"

    @pytest.mark.parametrize("m", M.MISSIONS, ids=lambda m: m.id)
    def test_starter_loads_and_does_not_pass(self, m, tmp_path):
        path = tmp_path / f"{m.id}.py"
        path.write_text(m.starter, encoding="utf-8")
        instance, err = load_strategy(str(path))
        assert err is None and instance is not None
        log, t = run_mission(m, str(path))
        assert not log.errors, log.errors
        assert t.stars() == 0

    @pytest.mark.parametrize("m", M.MISSIONS, ids=lambda m: m.id)
    def test_reference_solution_earns_every_star(self, m):
        log, t = run_mission(m, os.path.join(SOLUTIONS, f"{m.id}.py"))
        assert not log.errors, log.errors
        assert t.stars() == 1 + len(m.bonus), [(g.text, t.is_met(i)) for i, g in enumerate(t.goals)]

    def test_replay_gives_the_same_result_as_the_live_check(self, tmp_path):
        m = M.MISSIONS[4]
        log, live = run_mission(m, os.path.join(SOLUTIONS, f"{m.id}.py"))
        path = str(tmp_path / "r.json")
        assert log.save_to_file(path)
        from nanobot.core.match_log import MatchLog
        again = G.track(m, MatchLog.load_from_file(path).frames)
        assert again.met == live.met and again.stars() == live.stars()

    def test_a_mission_stops_once_everything_is_settled(self):
        m = M.MISSIONS[0]
        log, t = run_mission(m, os.path.join(SOLUTIONS, f"{m.id}.py"))
        assert log.total_turns == t.settled_at + G.Tracker.GRACE < m.max_turns


class TestGoals:
    def frame(self, turn=1, bots=(), points=(), events=(), scores=None, debug=None):
        f = {"turn": turn, "bots": list(bots), "habitas_points": list(points), "events": list(events),
             "scores": scores or {0: 0, 1: 0}}
        if debug:
            f["debug"] = debug
        return f

    def test_keep_goals_break_and_by_goals_expire(self):
        t = G.Tracker([G.Reach((1, 1))], [G.NoLosses(), G.By(G.Reach((1, 1)), 2)], 10)
        ai = {"id": 0, "owner": 0, "type": "NanoAI", "pos": [0, 0], "alive": True}
        t.feed(self.frame(1, [ai]))
        t.feed(self.frame(2, [ai], events=[{"type": "bot_destroyed", "owner": 0, "by": "hazard"}]))
        t.feed(self.frame(3, [dict(ai, pos=[1, 1])]))
        assert t.passed() and t.stars() == 1          # reached, but late and with a loss
        assert t.is_met(0, at_turn=2) is False and t.is_met(0, at_turn=3)

    def test_scores_work_with_int_and_str_keys(self):
        win = G.Win()
        assert win.check(self.frame(scores={0: 9, 1: 3}), None)
        assert win.check(self.frame(scores={"0": 9, "1": 3}), None)
        assert not win.check(self.frame(scores={"0": 3, "1": 9}), None)


class TestHints:
    def hint_for(self, code, src=""):
        class BotProxy:
            pass
        try:
            exec(code, {"BotProxy": BotProxy, "bot": BotProxy(), "my_bots": []})
        except Exception as e:
            return friendly_hint(e, src)

    def test_common_mistakes_get_a_plain_hint(self):
        assert "move_to" in self.hint_for("bot.moveto((1, 2))")
        assert "my_bots" in self.hint_for("my_bot")
        assert "pos[0]" in self.hint_for("(1, 2).x")
        assert "None" in self.hint_for("None.position")
        assert "my_bots" in self.hint_for("my_bots[1]", "my_bots[1]")
        assert "empty" in self.hint_for("min([])")
        assert ".get(" in self.hint_for("{}[3]")                 # a bot id not stored yet
        assert "'type'" in self.hint_for("{'type': 1}['Type']")  # a misspelt key
        assert "['position']" in self.hint_for("{}.position")    # a dot on a dictionary
        for src, word in (("if x = 3:\n  pass", "=="), ("if x == 3\n  pass", "colon"), ("print('hi)", "quotes")):
            try:
                compile(src, "f", "exec")
            except SyntaxError as e:
                assert word in friendly_hint(e)

    def test_hint_is_saved_with_the_error(self, tmp_path):
        p = tmp_path / "s.py"
        p.write_text("from nanobot.api.nano_strategy import NanoStrategy\n\n"
                     "class S(NanoStrategy):\n    def what_to_do_next(self, map_info, my_bots):\n"
                     "        my_bots[0].moveto((1, 1))\n", encoding="utf-8")
        log, _ = run_mission(M.MISSIONS[0], str(p))
        assert "move_to" in log.errors[0]["hint"]

    def test_file_without_a_strategy_class_gets_a_hint(self, tmp_path):
        p = tmp_path / "s.py"
        p.write_text("x = 1\n", encoding="utf-8")
        _, err = load_strategy(str(p))
        assert "NanoStrategy" in err["hint"]


class TestProgress:
    def test_stars_keep_the_best_and_missions_unlock_in_order(self, isolated):
        ms = M.MISSIONS
        assert progress.unlocked(ms, 0) and not progress.unlocked(ms, 1)
        progress.record_attempt(ms[0].id, 2, 30)
        progress.record_attempt(ms[0].id, 1, 50)
        e = progress.of(ms[0].id)
        assert e["stars"] == 2 and e["attempts"] == 2 and e["best_turn"] == 30
        assert progress.unlocked(ms, 1)
        assert progress.reveal_hint(ms[0].id, 2) == 1
        assert progress.reveal_hint(ms[0].id, 2) == 2 and progress.reveal_hint(ms[0].id, 2) == 2
        assert progress.totals(ms)[0] == 2


# ------------------------------------------------------------------ screens

@pytest.fixture(scope="module")
def screen():
    pygame.init()
    return pygame.display.set_mode(SIZE)


def wait(v, screen, timeout=60):
    t0 = time.time()
    while v.running_match:
        v.update(0.05)
        v.draw(screen)
        time.sleep(0.01)
        assert time.time() - t0 < timeout
    v.update(0.05)


def key(obj, k):
    obj.handle_event(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode=""))


class TestScreens:
    def test_menu_has_the_academy(self, screen, isolated):
        from nanobot.ui.main_menu import MainMenu
        m = MainMenu(SIZE)
        hit = []
        m.on_open_academy = lambda: hit.append(1)
        key(m, pygame.K_a)
        m.btn_academy.on_click()
        assert hit == [1, 1]
        for b in m.buttons:
            assert b.rect.bottom < SIZE[1] - 30

    def test_academy_screen_selects_and_starts(self, screen, isolated):
        from nanobot.ui.academy.academy_screen import AcademyScreen
        a = AcademyScreen(SIZE)
        started = []
        a.on_start = started.append
        assert a.selected == 0 and a.btn_start.text.endswith("Start mission")
        key(a, pygame.K_DOWN)
        assert a.selected == 1 and "anyway" in a.btn_start.text   # locked, but allowed
        a.draw(screen)
        key(a, pygame.K_RETURN)
        assert started == [M.MISSIONS[1]]

    def test_reset_asks_first(self, screen, isolated):
        from nanobot.ui.academy.academy_screen import AcademyScreen
        a = AcademyScreen(SIZE)
        m = M.MISSIONS[0]
        m.ensure_work_file()
        with open(m.work_path, "w", encoding="utf-8") as f:
            f.write("changed")
        a.refresh()
        a.btn_reset.on_click()
        assert open(m.work_path, encoding="utf-8").read() == "changed"
        a.btn_reset.on_click()
        assert open(m.work_path, encoding="utf-8").read() == m.starter

    def test_mission_run_fail_hint_then_pass_and_next(self, screen, isolated):
        tmp, opened = isolated
        m = M.MISSIONS[0]
        v = pv.PlaybackViewer(SIZE, mission=m)
        nxt = []
        v.on_next_mission = lambda: nxt.append(1)
        # v0.0.44: created and loaded into the in-game editor; nothing opens outside.
        assert opened == [] and os.path.exists(m.work_path)
        assert v.editor.path == m.work_path and "class MyStrategy" in v.editor.text
        assert not v.live and v.seed_locked and v.match_seed == m.seed
        wait(v, screen)
        # v0.0.45: opening shows the map only — nothing graded or counted.
        assert v._preview and v.mission_tracker is None and len(v.log.frames) == 1
        assert progress.of(m.id)["attempts"] == 0 and not v.playing and v.overlay is None
        v.update(0.5)
        assert v.overlay is None   # no result card for code that never ran
        v.draw(screen)
        key(v, pygame.K_SPACE)     # Play before any run = Run
        assert v.running_match and not v._preview
        wait(v, screen)
        assert v.mission_tracker.stars() == 0
        assert progress.of(m.id)["attempts"] == 1
        v._jump_to(len(v.log.frames) - 1)
        v._set_playing(False)
        v.update(0.05)
        assert v.overlay == "result" and v.btn_m_hint in v._active_buttons()
        v.draw(screen)
        key(v, pygame.K_h)
        assert progress.of(m.id)["hints"] == 1
        v.draw(screen)
        # Type a working version in the editor and press Ctrl+Enter.
        with open(os.path.join(SOLUTIONS, "01_hello_bot.py"), encoding="utf-8") as f:
            src = f.read()
        v.overlay = None
        v.editor.set_text(src)
        v.editor.dirty = True
        v.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=pygame.KMOD_CTRL, unicode="\r"))
        assert v.running_match and not v.editor.dirty
        with open(m.work_path, encoding="utf-8") as f:
            assert f.read().strip() == src.strip()   # Run saved it
        wait(v, screen)
        assert v.mission_tracker.stars() == 3 and progress.of(m.id)["stars"] == 3
        assert not os.path.exists(os.path.join(str(tmp), "prefs.json")) or \
            user_prefs.get("last_map") is None          # missions don't change the New match choice
        v._jump_to(len(v.log.frames) - 1)
        v._set_playing(False)
        v.update(0.05)
        v.draw(screen)
        assert v.btn_m_next in v._active_buttons()
        key(v, pygame.K_RETURN)
        assert nxt == [1]
        assert v.escape_back is not None

    def test_new_strategy_button(self, screen, isolated):
        tmp, opened = isolated
        v = pv.PlaybackViewer(SIZE)
        assert v.btn_new_strategy in v._active_buttons()
        v.btn_new_strategy.on_click()
        v.btn_new_strategy.on_click()
        made = sorted(os.listdir(tmp / "strategies"))
        assert made == ["my_strategy.py", "my_strategy_2.py"]
        assert v.selected_p0.endswith("my_strategy_2.py") and v.live and len(opened) == 2
        instance, err = load_strategy(v.selected_p0)
        assert err is None
        log = SimulationCore(load_from_file(os.path.join(ROOT, "maps", "marrow_junction.json")),
                             [v.selected_p0, os.path.join(ROOT, "strategies", "example_defense.py")],
                             seed=1, max_turns=300).run()
        assert not log.errors and log.final_scores[0] > 0


class TestCodingInTheGame:
    """v0.0.44: the editor, Toolbox and "what your code did" panel."""

    def editor(self):
        from nanobot.ui.academy.code_editor import CodeEditor
        e = CodeEditor((0, 0, 500, 400))
        e.set_text("def f():\n    return 1")
        e.focus()
        return e

    def test_typing_indent_undo_and_comment(self, screen):
        e = self.editor()
        e.row, e.col = 0, len(e.lines[0])
        key_ev = lambda k, mod=0: pygame.event.Event(pygame.KEYDOWN, key=k, mod=mod, unicode="")
        e.handle_event(key_ev(pygame.K_RETURN))
        for c in "x = 2":
            e.handle_event(pygame.event.Event(pygame.TEXTINPUT, text=c))
        assert e.text == "def f():\n    x = 2\n    return 1" and e.dirty
        e.handle_event(key_ev(pygame.K_z, pygame.KMOD_CTRL))
        assert e.lines[1] == "    "
        e.handle_event(key_ev(pygame.K_z, pygame.KMOD_CTRL | pygame.KMOD_SHIFT))
        assert e.lines[1] == "    x = 2"
        e.handle_event(key_ev(pygame.K_a, pygame.KMOD_CTRL))
        e.handle_event(key_ev(pygame.K_SLASH, pygame.KMOD_CTRL))
        assert all(ln.lstrip().startswith("#") for ln in e.lines)
        e.handle_event(key_ev(pygame.K_SLASH, pygame.KMOD_CTRL))
        assert e.text == "def f():\n    x = 2\n    return 1"
        e.anchor = None
        e.row, e.col = 2, len(e.lines[2])
        e.handle_event(key_ev(pygame.K_RETURN))
        e.handle_event(key_ev(pygame.K_BACKSPACE))   # one press removes a whole indent level
        assert e.lines[3] == "" and e.col == 0
        e.draw(screen)

    def test_letters_never_reach_the_match_shortcuts(self, screen):
        e = self.editor()
        assert e.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h, mod=0, unicode="h"))
        e.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0, unicode=""))
        assert not e.focused
        assert not e.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h, mod=0, unicode="h"))

    def test_toolbox_lists_the_files_helpers_and_live_values(self):
        from nanobot.ui.academy import code_panel
        groups = code_panel.toolbox_groups(M.by_id("06_production_line").starter)
        titles = [t for t, _ in groups]
        assert "Helpers in your file" in titles
        helpers = dict(groups)["Helpers in your file"]
        assert any(code.startswith("find(") for code, _, _ in helpers)
        frame = {"turn": 4, "habitas_points": [], "azn_nodes": [],
                 "bots": [{"id": 0, "owner": 0, "type": "NanoAI", "pos": [3, 5], "azn": 0, "hp": 20, "alive": True}]}
        v = code_panel.toolbox_values(frame, None)
        assert v["position"] == "(3, 5)" and v["type"] == '"NanoAI"' and v["turn"] == "4"

    def test_trace_explains_orders_and_crashes(self):
        from nanobot.ui.academy import code_panel
        prev = {"turn": 1, "bots": [{"id": 2, "owner": 0, "type": "NanoCollector", "pos": [1, 1], "alive": True}]}
        frame = {"turn": 2, "events": [],
                 "bots": [{"id": 2, "owner": 0, "type": "NanoCollector", "pos": [1, 1], "alive": True}],
                 "trace": {"0": {"orders": {"2": "collect_from((5, 5))"}, "out": ["hello"]}}}
        rows = code_panel.explain_turn(frame, prev, 0, None, False)
        text = " ".join(t for _, t in rows)
        assert "collect_from((5, 5))" in text and "must stand ON (5, 5)" in text and "hello" in text
        err = {"turn": 2, "line": 9, "message": "IndexError: list index out of range",
               "vars": [["self.next_stop", "3"]], "hint": "The list is shorter"}
        rows = code_panel.explain_turn(frame, prev, 0, err, True)
        assert rows[0] == ("crash", "Crashed on line 9: IndexError: list index out of range")
        assert ("var", "self.next_stop = 3") in rows

    def test_engine_records_orders_prints_and_crash_values(self, tmp_path):
        src = tmp_path / "s.py"
        src.write_text(
            "from nanobot.api.nano_strategy import NanoStrategy\n"
            "class S(NanoStrategy):\n"
            "    def __init__(self):\n"
            "        super().__init__()\n"
            "        self.step = 0\n"
            "    def what_to_do_next(self, map_info, my_bots):\n"
            "        self.step += 1\n"
            "        print('step', self.step)\n"
            "        my_bots[0].move_to((5, 5))\n"
            "        if self.step == 3:\n"
            "            [][self.step]\n", encoding="utf-8")
        m = load_from_file(os.path.join(ROOT, "maps", "marrow_junction.json"))
        log = SimulationCore(m, [str(src), str(src)], seed=1, max_turns=4, trace=True).run()
        t1 = log.frames[0]["trace"]["0"]
        assert t1["out"] == ["step 1"] and list(t1["orders"].values()) == ["move_to((5, 5))"]
        assert log.frames[2]["trace"]["0"].get("lost")
        err = log.errors.get(0) or log.errors.get("0")
        assert err["line"] == 11 and ["self.step", "3"] in err["vars"]
        # Without trace, replays stay as they were.
        log2 = SimulationCore(m, [str(src), str(src)], seed=1, max_turns=2).run()
        assert "trace" not in log2.frames[0]

    def test_a_syntax_error_is_shown_and_nothing_runs(self, screen, isolated):
        m = M.MISSIONS[0]
        v = pv.PlaybackViewer(SIZE, mission=m)
        wait(v, screen)
        v.editor.set_text("class MyStrategy(NanoStrategy)\n    pass\n")
        v._run_code()
        assert not v.running_match and v.editor.error_line == 1 and v._code_status_bad
        assert "Line 1" in v._code_status
        v.draw(screen)
