"""The test bench (v0.0.40): one strategy against the whole field.

Your strategy plays every opponent on every map, once as Cyan and once as
Amber, on a fixed seed. Matches run in worker processes (one per spare
CPU core), so the full field takes seconds, not minutes. Nothing is saved:
every game is reproducible from (map, cyan, amber, seed), so the match
screen reruns one to show it.

    bench = Bench(mine, opponents, maps, seed=1)
    bench.start(on_result=...)      # background; results also in bench.results
    bench.wait()
    bench.summary()                 # {"played", "wins", "draws", "losses", "win_rate"}
"""

from __future__ import annotations

import os
import threading
from concurrent.futures import ProcessPoolExecutor, as_completed


def _play(job: dict) -> dict:
    """One bench game, in a worker process. Returns the job plus the
    outcome from *your* point of view."""
    from nanobot.core.map_loader import load_from_file
    from nanobot.core.simulation_core import SimulationCore

    out = dict(job)
    try:
        map_data = load_from_file(job["map"])
        if map_data is None:
            raise ValueError(f"not a valid map: {os.path.basename(job['map'])}")
        players = [job["mine"], job["opponent"]] if job["side"] == 0 else [job["opponent"], job["mine"]]
        log = SimulationCore(map_data, players, seed=job["seed"]).run()
        me, them = job["side"], 1 - job["side"]
        scores = {int(k): int(v) for k, v in log.final_scores.items()}
        out.update(
            my_score=scores.get(me, 0), their_score=scores.get(them, 0), turns=log.total_turns,
            outcome="draw" if log.winner_id not in (0, 1) else ("win" if log.winner_id == me else "loss"),
            my_error=(log.errors.get(me) or {}).get("message"),
            my_timeouts=log.timeouts.get(me, 0),
        )
    except Exception as e:  # a broken file must not stop the bench
        out.update(outcome="error", error=f"{type(e).__name__}: {e}", my_score=0, their_score=0, turns=0,
                   my_error=None, my_timeouts=0)
    return out


def make_jobs(mine: str, opponents: list[str], maps: list[str], seed: int = 1) -> list[dict]:
    mine_abs = os.path.abspath(mine)
    jobs = []
    for opp in opponents:
        if os.path.abspath(opp) == mine_abs:
            continue
        for m in maps:
            for side in (0, 1):
                jobs.append({"mine": mine, "opponent": opp, "map": m, "side": side, "seed": seed})
    return jobs


def summarize(results: list[dict]) -> dict:
    played = [r for r in results if r.get("outcome") in ("win", "draw", "loss")]
    wins = sum(r["outcome"] == "win" for r in played)
    draws = sum(r["outcome"] == "draw" for r in played)
    losses = sum(r["outcome"] == "loss" for r in played)
    return {"played": len(played), "wins": wins, "draws": draws, "losses": losses,
            "errors": sum(r.get("outcome") == "error" for r in results),
            "crashed_in": sum(1 for r in played if r.get("my_error")),
            "win_rate": wins / len(played) if played else 0.0}


class Bench:
    def __init__(self, mine: str, opponents: list[str], maps: list[str], seed: int = 1,
                 workers: int | None = None):
        self.mine = mine
        self.jobs = make_jobs(mine, opponents, maps, seed)
        self.results: list[dict] = []
        self.workers = workers or max(1, (os.cpu_count() or 2) - 1)
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._cancel = False
        self.done = False
        self.failed: str | None = None   # why the bench itself stopped, if it did

    @property
    def total(self) -> int:
        return len(self.jobs)

    def start(self, on_result=None) -> None:
        def work():
            try:
                with ProcessPoolExecutor(max_workers=self.workers) as pool:
                    futures = [pool.submit(_play, j) for j in self.jobs]
                    for fut in as_completed(futures):
                        if self._cancel:
                            for f in futures:
                                f.cancel()
                            break
                        r = fut.result()
                        with self._lock:
                            self.results.append(r)
                        if on_result:
                            on_result(r)
            except Exception as e:  # e.g. worker processes could not start
                self.failed = f"{type(e).__name__}: {e}"
            finally:
                self.done = True

        self._thread = threading.Thread(target=work, daemon=True)
        self._thread.start()

    def cancel(self) -> None:
        self._cancel = True

    def wait(self) -> None:
        if self._thread is not None:
            self._thread.join()

    def snapshot(self) -> list[dict]:
        with self._lock:
            return list(self.results)

    def summary(self) -> dict:
        return summarize(self.snapshot())
