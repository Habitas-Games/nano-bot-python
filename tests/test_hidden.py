"""v0.0.52 hidden map items: a map can hide AZN nodes and Habitas Points
until one of a team's bots comes within 5 cells; then that team knows
them for good."""

import json

from nanobot.core.map_data import Density, MapData
from nanobot.core.map_loader import load_from_file, save_to_file
from nanobot.core.simulation_core import SimulationCore


def make(width=40, height=10):
    m = MapData(width, height)
    for cell in m._cells:
        cell["density"] = Density.LOW
    m.injection_zones = [{"player": 0, "rect": (0, 0, 2, 2)}, {"player": 1, "rect": (38, 8, 2, 2)}]
    m.habitas_points = [(3, 3), (30, 5)]
    m.hidden_points = {(30, 5)}
    m.azn_nodes = [{"position": (4, 4), "quantity": 10},
                   {"position": (20, 5), "quantity": 40, "hidden": True}]
    sim = SimulationCore(m, [""] * 2, seed=0)
    sim._init_match_state()
    return sim


def known(sim, pid):
    mi = sim._build_map_info(pid, 1)
    return {p.position for p in mi.habitas_points}, {n.position for n in mi.azn_nodes}


def test_hidden_items_are_left_out_until_scanned():
    sim = make()
    sim._discover([])
    points, nodes = known(sim, 0)
    assert points == {(3, 3)} and nodes == {(4, 4)}


def test_a_scan_finds_them_for_good_and_only_for_that_team():
    sim = make()
    ai = next(b for b in sim._bots if b.owner_id == 0)
    ai.position = (12, 5)                       # 8 cells away: not close enough
    sim._discover([])
    assert (20, 5) not in known(sim, 0)[1]
    ai.position = (16, 5)                       # 4 cells: found
    events = []
    sim._discover(events)
    assert [e["what"] for e in events] == ["azn_node"]
    assert (20, 5) in known(sim, 0)[1]
    assert (20, 5) not in known(sim, 1)[1]      # the other team still doesn't know
    ai.position = (0, 0)                        # walk away: still known
    sim._discover([])
    assert (20, 5) in known(sim, 0)[1]
    assert (30, 5) not in known(sim, 0)[0]


def test_hidden_survives_save_and_load(tmp_path):
    sim = make()
    path = str(tmp_path / "h.json")
    assert save_to_file(sim._map, path)
    data = json.load(open(path, encoding="utf-8"))
    assert [p.get("hidden", False) for p in data["habitas_points"]] == [False, True]
    assert [n.get("hidden", False) for n in data["azn_nodes"]] == [False, True]
    m = load_from_file(path)
    assert m.hidden_points == {(30, 5)} and m.azn_nodes[1]["hidden"]


def test_replay_frames_record_who_found_what():
    sim = make()
    frames = []
    from nanobot.core.match_log import MatchLog
    node = MatchLog._serialize_azn(sim._azn_nodes)[1]
    assert node["hidden"] and node["found"] == []
    assert "hidden" not in MatchLog._serialize_azn(sim._azn_nodes)[0]


def test_viewer_narrates_a_find():
    """The play-by-play says who found what, and where."""
    import os
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    from nanobot.ui.playback.playback_viewer import PlaybackViewer
    text = PlaybackViewer._event_text.__get__(type("V", (), {"_bot_meta": {}})())(
        {"type": "discovered", "player": 1, "what": "azn_node", "at": [12, 40]})
    assert "found a hidden AZN node at (12, 40)" in text
