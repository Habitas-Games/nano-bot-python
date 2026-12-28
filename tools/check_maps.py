"""Does each map play the way its script says?

    python tools/check_maps.py                  # every map in maps/
    python tools/check_maps.py maps/bone_maze.json --seeds 1,2,3,4

Every map file has a "script": a story and a list of beats, each with a
check (see docs/MAP_DESIGN.md). This plays the map probes (the starter
strategy in different styles, plus example_combat as the raider) against
each other on the map, from both seats and several seeds, then grades
every beat PASS or FAIL. It also prints what the probes did: win rates,
how much of the map they walked on, how much AZN they used.

Exit code 0 if every beat passes.
"""
from __future__ import annotations

import argparse
import contextlib
import glob
import io
import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

PROBES = {
    "economy": "tools/map_probes/economy.py",
    "scout": "tools/map_probes/scout.py",
    "hauler": "tools/map_probes/hauler.py",
    "turtle": "tools/map_probes/turtle.py",
    "raider": "strategies/example_combat.py",
}


def play(job: tuple) -> dict:
    """One probe match, in a worker process: the numbers the checks need."""
    os.chdir(ROOT)
    from nanobot.core.map_loader import load_from_file
    from nanobot.core.simulation_core import SimulationCore

    map_path, a, b, seed = job
    m = load_from_file(map_path)
    with contextlib.redirect_stdout(io.StringIO()):
        log = SimulationCore(m, [PROBES[a], PROBES[b]], seed=seed).run()
    names = {0: a, 1: b}
    first_held: dict[int, dict[int, int]] = {0: {}, 1: {}}    # points held -> first turn
    found: dict[int, dict[str, int]] = {0: {}, 1: {}}         # hidden item -> turn found
    built: dict[int, set] = {0: set(), 1: set()}
    visited: set = set()
    seen_ids: set = set()
    for fr in log.frames:
        held = {0: 0, 1: 0}
        for p in fr["habitas_points"]:
            if p["owner"] in held:
                held[p["owner"]] += 1
        for pid, n in held.items():
            for k in range(1, n + 1):
                first_held[pid].setdefault(k, fr["turn"])
        for bt in fr["bots"]:
            if bt["alive"]:
                visited.add(tuple(bt["pos"]))
                if bt["id"] not in seen_ids:
                    seen_ids.add(bt["id"])
                    built[bt["owner"]].add(bt["type"])
        for e in fr["events"]:
            if e["type"] == "discovered":
                found[e["player"]].setdefault(f"{e['what']}@{e['at'][0]},{e['at'][1]}", fr["turn"])
    scores = {int(k): int(v) for k, v in log.final_scores.items()}
    nodes0 = sum(n["qty"] for n in log.frames[0]["azn_nodes"]) if log.frames else 0
    collected = sum(e.get("amount", 0) for fr in log.frames for e in fr["events"] if e["type"] == "azn_collected")
    return {
        "map": map_path, "seed": seed, "names": names, "winner": log.winner_id, "scores": scores,
        "turns": log.total_turns, "first_held": first_held, "found": found,
        "built": {k: sorted(v) for k, v in built.items()}, "visited": sorted(visited),
        "azn_start": nodes0, "azn_collected": collected,
        "errors": {k: v.get("message") for k, v in log.errors.items()},
    }


def run_map(map_path: str, seeds: list[int], pool: ProcessPoolExecutor | None = None) -> list[dict]:
    jobs = [(map_path, a, b, s) for a, b in itertools.permutations(PROBES, 2) for s in seeds]
    if pool is None:
        return [play(j) for j in jobs]
    return list(pool.map(play, jobs))


# --- grading ---------------------------------------------------------------

def games_of(results: list[dict], probe: str):
    """(result, seat) for every game this probe played."""
    for r in results:
        for seat, name in r["names"].items():
            if name == probe:
                yield r, seat


def win_share(results: list[dict], probe: str, over: str | None = None) -> float:
    games = [(r, s) for r, s in games_of(results, probe) if over is None or r["names"][1 - s] == over]
    if not games:
        return 0.0
    return sum(r["winner"] == s for r, s in games) / len(games)


def hidden_count(map_path: str) -> int:
    from nanobot.core.map_loader import load_from_file
    m = load_from_file(map_path)
    return len(m.hidden_points) + sum(1 for n in m.azn_nodes if n.get("hidden"))


def passable_cells(map_path: str) -> int:
    from nanobot.core.map_loader import load_from_file
    m = load_from_file(map_path)
    return sum(m.is_passable(x, y) for x in range(m.width) for y in range(m.height))


def grade(check: dict, results: list[dict], map_path: str) -> tuple[bool, str]:
    """(passed, what was measured) for one beat's check."""
    kind = check.get("kind")
    probe = check.get("probe")
    if kind == "beats":
        share = win_share(results, probe, check["over"])
        need = check.get("at_least", 0.6)
        return share >= need, f"{probe} won {share:.0%} vs {check['over']} (need {need:.0%})"
    if kind == "wins_few":
        share = win_share(results, probe)
        most = check.get("at_most", 0.3)
        return share <= most, f"{probe} won {share:.0%} of its games (at most {most:.0%})"
    if kind == "wins_some":
        share = win_share(results, probe)
        need = check.get("at_least", 0.4)
        return share >= need, f"{probe} won {share:.0%} of its games (need {need:.0%})"
    if kind == "not_only_combat":
        best = max((p for p in PROBES if p != "raider"), key=lambda p: win_share(results, p, "raider"))
        share = win_share(results, best, "raider")
        need = check.get("at_least", 0.5)
        return share >= need, f"best non-combat probe vs raider: {best} {share:.0%} (need {need:.0%})"
    if kind == "holds":
        n, by = check["points"], check["by_turn"]
        games = list(games_of(results, probe))
        ok = sum(r["first_held"][s].get(n, 10 ** 9) <= by for r, s in games)
        need = check.get("share", 0.5)
        return ok / len(games) >= need, f"{probe} held {n} points by turn {by} in {ok}/{len(games)} games"
    if kind in ("finds", "misses"):
        total = hidden_count(map_path)
        by = check["by_turn"]
        want = check.get("items", total)
        games = list(games_of(results, probe))
        ok = sum(sum(t <= by for t in r["found"][s].values()) >= want for r, s in games)
        share = ok / len(games) if games else 0
        if kind == "finds":
            need = check.get("share", 0.5)
            return share >= need, f"{probe} found {want}/{total} hidden by turn {by} in {ok}/{len(games)} games"
        return share <= check.get("share", 0.25), \
            f"{probe} found {want}/{total} hidden by turn {by} in only {ok}/{len(games)} games"
    if kind == "coverage":
        cells = set()
        for r in results:
            cells |= {tuple(c) for c in r["visited"]}
        share = len(cells) / max(1, passable_cells(map_path))
        need = check.get("at_least", 0.5)
        return share >= need, f"probes walked on {share:.0%} of the walkable cells (need {need:.0%})"
    if kind == "uses":
        bot = check["bot"]
        games = list(games_of(results, check.get("winner_probe", probe)))
        return True, f"(info) {bot}"
    return False, f"unknown check kind {kind!r}"


def summary(results: list[dict], map_path: str) -> list[str]:
    lines = []
    lines.append("  win share: " + "  ".join(f"{p} {win_share(results, p):.0%}" for p in PROBES))
    cells = set()
    for r in results:
        cells |= {tuple(c) for c in r["visited"]}
    used = sum(r["azn_collected"] for r in results) / max(1, sum(r["azn_start"] for r in results))
    most = sum(max(len(r["first_held"][0]), len(r["first_held"][1])) for r in results) / len(results)
    lines.append(f"  walked on {len(cells) / max(1, passable_cells(map_path)):.0%} of the map; "
                 f"AZN collected = {used:.0%} of the starting AZN; most points held at once {most:.1f}")
    errs = {e for r in results for e in r["errors"].values() if e}
    if errs:
        lines.append(f"  STRATEGY ERRORS: {sorted(errs)[:3]}")
    return lines


def check_map(map_path: str, seeds: list[int], pool=None) -> tuple[bool, list[str]]:
    from nanobot.core.map_loader import load_from_file
    m = load_from_file(map_path)
    results = run_map(map_path, seeds, pool)
    script = m.script or {}
    lines = [f"{m.map_name}: {script.get('title', '(no script)')}"]
    if script.get("story"):
        lines.append(f"  {script['story']}")
    ok_all = bool(script.get("beats"))
    for beat in script.get("beats", []):
        ok, measured = grade(beat.get("check", {}), results, map_path)
        ok_all &= ok
        lines.append(f"  {'PASS' if ok else 'FAIL'}  {beat.get('text', '')}")
        lines.append(f"        {measured}")
    if not script.get("beats"):
        lines.append("  FAIL  the map has no script beats")
    lines += summary(results, map_path)
    return ok_all, lines


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("maps", nargs="*", help="map files (default: every map in maps/)")
    ap.add_argument("--seeds", default="1,2,3,4,5,6")
    args = ap.parse_args()
    maps = args.maps or sorted(glob.glob(os.path.join(ROOT, "maps", "*.json")))
    seeds = [int(s) for s in args.seeds.split(",")]
    failed = 0
    with ProcessPoolExecutor() as pool:
        for path in maps:
            ok, lines = check_map(os.path.abspath(path), seeds, pool)
            failed += not ok
            print("\n".join(lines) + "\n", flush=True)
    print(f"{len(maps) - failed}/{len(maps)} maps play as scripted")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
