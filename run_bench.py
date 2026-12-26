#!/usr/bin/env python3
"""Test bench: one strategy against every other strategy on every map,
from both sides. Prints a win-rate table.

    python run_bench.py strategies/my_strategy.py
    python run_bench.py strategies/my_strategy.py --maps "maps/spinal*.json" --seed 7
"""

import argparse
import glob
import os
import sys

from nanobot.tournament.bench import Bench


def _name(path: str) -> str:
    return os.path.basename(path).rsplit(".", 1)[0]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("strategy", help="your strategy .py file")
    ap.add_argument("--opponents", default="strategies/*.py", help="glob of opponent strategies")
    ap.add_argument("--maps", default="maps/*.json", help="glob of maps")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    if not os.path.exists(args.strategy):
        print(f"Strategy not found: {args.strategy}")
        return 1
    opponents = sorted(glob.glob(args.opponents))
    maps = sorted(glob.glob(args.maps))
    bench = Bench(args.strategy, opponents, maps, seed=args.seed)
    if not bench.total:
        print("Nothing to play: no opponents or no maps.")
        return 1
    print(f"{_name(args.strategy)} vs {len(opponents) - (args.strategy in opponents)} opponents "
          f"on {len(maps)} maps, both sides — {bench.total} games on {bench.workers} cores")

    def progress(_r):
        n = len(bench.results)
        print(f"\r  {n}/{bench.total}", end="", flush=True)

    bench.start(on_result=progress)
    bench.wait()
    print()

    results = bench.snapshot()
    by_opp: dict[str, list[dict]] = {}
    for r in results:
        by_opp.setdefault(r["opponent"], []).append(r)
    width = max(len(_name(o)) for o in by_opp) if by_opp else 10
    print(f"\n{'opponent'.ljust(width)}   W   D   L   win%")
    for opp in sorted(by_opp):
        rs = by_opp[opp]
        w = sum(r["outcome"] == "win" for r in rs)
        d = sum(r["outcome"] == "draw" for r in rs)
        l = sum(r["outcome"] == "loss" for r in rs)
        played = w + d + l
        print(f"{_name(opp).ljust(width)} {w:3d} {d:3d} {l:3d}   {100 * w / played if played else 0:4.0f}%")
    s = bench.summary()
    print(f"\nOverall: {s['wins']}W {s['draws']}D {s['losses']}L — {100 * s['win_rate']:.0f}% wins")
    if s["crashed_in"]:
        first = next(r for r in results if r.get("my_error"))
        print(f"Your strategy crashed in {s['crashed_in']} games, e.g. {first['my_error']}")
    if s["errors"]:
        print(f"{s['errors']} games could not be played (bad map or file).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
