"""Per-turn snapshot recorder + JSON export/import. Mirrors src/core/match_log.gd."""

from __future__ import annotations

import json
import os

from nanobot.core.nanobot_data import NanoBotData


class MatchLog:
    def __init__(self):
        self.map_name = ""
        self.player_strategies: list[str] = []
        self.frames: list[dict] = []
        self.final_scores: dict = {}
        self.winner_id = -1
        self.total_turns = 0
        # RNG seed the match ran with, or None for replays saved before
        # this field existed — None keeps the viewer's seed display honest
        # ("—") instead of implying an old replay is reproducible with 0.
        self.seed: int | None = None
        # v0.0.40 Lab: {player: first error (message, line, traceback, turn,
        # count)} and {player: turns lost to the time limit}.
        self.errors: dict = {}
        self.timeouts: dict = {}

    def record_frame(self, turn: int, scores: dict, bots: list[NanoBotData],
                      azn_nodes: list[dict], habitas_points: list[dict], events: list[dict],
                      hazards: list[dict] | None = None, debug: dict | None = None,
                      rates: dict | None = None, trace: dict | None = None) -> None:
        frame = {
            "turn": turn,
            "scores": dict(scores),
            "bots": self._serialize_bots(bots),
            "azn_nodes": self._serialize_azn(azn_nodes),
            "habitas_points": self._serialize_habitas(habitas_points),
            "events": list(events),
        }
        if rates is not None:
            # v0.0.42: "scores" are match totals; "rates" this turn's points.
            frame["rates"] = dict(rates)
        if hazards:
            frame["hazards"] = [
                {"id": h["id"], "pos": [h["position"][0], h["position"][1]],
                 "hp": h["hp"], "alive": h["alive"]}
                for h in hazards
            ]
        if debug:
            # Strategy notes (marks, lines, bot.say) keyed by player.
            frame["debug"] = {str(p): d for p, d in debug.items()}
        if trace:
            # v0.0.44: what each player's code did this turn — every bot's
            # order and anything it print()ed. Keyed by player.
            frame["trace"] = {str(p): d for p, d in trace.items()}
        self.frames.append(frame)

    def save_to_file(self, path: str) -> bool:
        directory = os.path.dirname(path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, indent="\t")
        except OSError as e:
            # Confirmed reachable, not hypothetical: TournamentRunner calls
            # this from a background thread, and an unhandled OSError here
            # (disk full, permission denied) used to propagate straight out
            # of that thread — see tournament_runner.py's _run_one_match
            # fix. Matches map_loader.save_to_file's existing pattern.
            print(f"MatchLog: could not save to {path}: {e}")
            return False
        return True

    def to_dict(self) -> dict:
        data = {
            "map_name": self.map_name,
            "player_strategies": self.player_strategies,
            "total_turns": self.total_turns,
            "final_scores": self.final_scores,
            "winner_id": self.winner_id,
            "frames": self.frames,
        }
        if self.seed is not None:
            data["seed"] = self.seed
        if self.errors:
            data["errors"] = {str(p): e for p, e in self.errors.items()}
        if self.timeouts:
            data["timeouts"] = {str(p): n for p, n in self.timeouts.items()}
        return data

    @staticmethod
    def load_from_file(path: str) -> "MatchLog | None":
        if not os.path.exists(path):
            print(f"MatchLog: file not found: {path}")
            return None
        with open(path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                print(f"MatchLog: JSON parse error in {path}: {e}")
                return None
        if not isinstance(data, dict):
            # Syntactically valid JSON that isn't an object (e.g. a bare
            # array) parses without error but every data.get(...) call
            # below would crash with an AttributeError on first use. This
            # path matters more here than in most of this codebase's other
            # loaders: it's reachable directly from the playback viewer
            # opening a corrupted/incomplete replay file through the real
            # UI, not just from hand-edited input.
            print(f"MatchLog: expected a JSON object in {path}, got {type(data).__name__}")
            return None
        log = MatchLog()
        log.map_name = data.get("map_name", "")
        log.player_strategies = data.get("player_strategies", [])
        log.total_turns = int(data.get("total_turns", 0))
        log.final_scores = data.get("final_scores", {})
        log.winner_id = int(data.get("winner_id", -1))
        log.seed = int(data["seed"]) if "seed" in data else None
        log.frames = data.get("frames", [])
        log.errors = data.get("errors", {}) if isinstance(data.get("errors"), dict) else {}
        log.timeouts = data.get("timeouts", {}) if isinstance(data.get("timeouts"), dict) else {}
        return log

    @staticmethod
    def _serialize_bots(bots: list[NanoBotData]) -> list[dict]:
        return [b.to_log_dict() for b in bots]

    @staticmethod
    def _serialize_azn(nodes: list[dict]) -> list[dict]:
        return [MatchLog._with_found({"pos": [n["position"][0], n["position"][1]], "qty": n["quantity"]}, n)
                for n in nodes]

    @staticmethod
    def _serialize_habitas(points: list[dict]) -> list[dict]:
        return [
            MatchLog._with_found(
                {"pos": [hp["position"][0], hp["position"][1]], "owner": hp["owner"], "azn": hp["azn_stored"]}, hp)
            for hp in points
        ]

    @staticmethod
    def _with_found(out: dict, item: dict) -> dict:
        """v0.0.52 hidden items: the replay records which teams know it."""
        if item.get("hidden"):
            out["hidden"] = True
            out["found"] = sorted(item["found"])
        return out
