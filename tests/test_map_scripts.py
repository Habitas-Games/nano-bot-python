"""v0.0.52: every tournament map has a script, and the tools that check
it work. The full check (tools/check_maps.py) plays hundreds of games and
is run by hand; these tests keep the scripts well-formed and prove the
probes and the starter strategy run cleanly."""

import glob
import io
import contextlib
import os

import pytest

from nanobot.core.map_loader import load_from_file
from nanobot.core.simulation_core import SimulationCore
import tools.check_maps as C

MAPS = sorted(glob.glob("maps/*.json"))
KINDS = {"beats", "wins_some", "wins_few", "not_only_combat", "holds", "finds", "misses", "coverage"}


@pytest.mark.parametrize("path", MAPS)
def test_every_map_has_a_script_with_checkable_beats(path):
    script = load_from_file(path).script
    assert script.get("title") and len(script.get("story", "")) > 40
    assert script.get("beats")
    for beat in script["beats"]:
        check = beat["check"]
        assert beat["text"] and check["kind"] in KINDS
        for key in ("probe", "over"):
            if key in check:
                assert check[key] in C.PROBES


@pytest.mark.parametrize("path", MAPS)
def test_maps_are_fair_mirrors(path):
    """Everything comes in mirrored pairs, one for each side. A lone item
    in the middle (an even-sized map has no centre cell) must be exactly
    as far from both bases."""
    m = load_from_file(path)
    w, h = m.width, m.height
    mirror = lambda p: (w - 1 - p[0], h - 1 - p[1])
    bases = [(z["rect"][0] + (z["rect"][2] - 1) / 2, z["rect"][1] + (z["rect"][3] - 1) / 2)
             for z in m.injection_zones[:2]]
    assert mirror(bases[0]) == bases[1]

    def fair(items):
        for p in items:
            if mirror(p) not in items:
                d = [abs(p[0] - b[0]) + abs(p[1] - b[1]) for b in bases]
                assert d[0] == d[1], f"{p} is {d[0]} steps from player 0 and {d[1]} from player 1"

    fair(set(m.habitas_points))
    assert {mirror(p) for p in m.hidden_points} == m.hidden_points
    fair({n["position"] for n in m.azn_nodes})
    nodes = {(n["position"], n["quantity"], bool(n.get("hidden"))) for n in m.azn_nodes}
    paired = {x for x in nodes if (mirror(x[0]), x[1], x[2]) in nodes}
    assert len(nodes) - len(paired) <= 1


def _play(path, a, b, turns=300):
    m = load_from_file(path)
    with contextlib.redirect_stdout(io.StringIO()):
        return SimulationCore(m, [a, b], seed=1, max_turns=turns).run()


@pytest.mark.parametrize("probe", sorted(C.PROBES))
def test_probes_load_and_play_without_errors(probe):
    log = _play("maps/bone_maze.json", C.PROBES[probe], "tools/map_probes/scout.py")
    assert not log.errors


def test_two_probes_from_the_starter_keep_their_own_knobs():
    from nanobot.tournament.probes import starter_with
    a = starter_with(SCOUTING=False)
    b = starter_with(SCOUTING=True)
    assert a.__module__ != b.__module__
    import sys
    assert sys.modules[a.__module__].SCOUTING is False if a.__module__ in sys.modules else True
    with pytest.raises(ValueError):
        starter_with(NOT_A_KNOB=1)


@pytest.mark.parametrize("path", MAPS)
def test_starter_strategy_plays_every_map_cleanly(path):
    log = _play(path, "strategies/starter.py", "strategies/example_combat.py", turns=400)
    assert not log.errors


def test_checker_grades_a_script():
    results = C.run_map(os.path.abspath("maps/starved_marrow.json"), [1])
    ok, measured = C.grade({"kind": "wins_some", "probe": "scout", "at_least": 0.0}, results,
                           "maps/starved_marrow.json")
    assert ok and "scout won" in measured
    ok, measured = C.grade({"kind": "nonsense"}, results, "maps/starved_marrow.json")
    assert not ok


def test_every_shipped_map_validates():
    """Every point, node and zone is on open ground. (Bone Maze's terrain is
    not an exact mirror everywhere, so a mirrored item can land on bone.)"""
    from nanobot.core.map_loader import validate
    assert MAPS
    for path in MAPS:
        assert validate(load_from_file(path)) == [], path


@pytest.mark.parametrize("path", MAPS)
def test_terrain_is_an_exact_mirror(path):
    """Bone and open ground match under the 180° turn, cell for cell.
    (Bone Maze's edge walls used to be one cell off, so its mirrored
    hidden items landed on bone.)"""
    m = load_from_file(path)
    W, H = m.width, m.height
    off = [(x, y) for x in range(W) for y in range(H)
           if m.is_passable(x, y) != m.is_passable(W - 1 - x, H - 1 - y)]
    assert off == [], f"{path}: {off[:6]}"
