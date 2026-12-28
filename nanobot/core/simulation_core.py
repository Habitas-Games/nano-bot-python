"""The turn loop. Mirrors src/core/simulation_core.gd phase-for-phase:
(1) decrement timers, (2) advance movement, (3) call strategies,
(4) apply action queues, (5) resolve attacks, (6) tick auto-destruct,
(7) check NanoAI deaths, (8) update scores, (9) record frame, (10) check
end conditions. Comments below flag the few places this matters."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import random
import time
import traceback

from nanobot.core.hints import friendly_hint

from nanobot.core.action_request import ActionRequest, ActionType
from nanobot.core import bot_type_registry as BotTypeRegistry
from nanobot.core.grid_pathfinder import GridPathfinder
from nanobot.core.map_data import MapData
from nanobot.core.match_log import MatchLog
from nanobot.core.nanobot_data import NanoBotData
from nanobot.api.map_info import MapInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.nano_strategy import NanoStrategy

MAX_TURNS = 1500
# v0.0.52: a hidden node or point is found when one of a team's bots comes
# this close (straight line). Sight alone isn't enough: someone has to go
# and look, so a lookout parked at home finds nothing far away.
DISCOVER_RANGE = 5
STRATEGY_TIMEOUT_MS = 50
# Set by the VS Code debug configs (v0.0.46): stopping on a breakpoint must
# not count as a slow turn and forfeit it.
NO_TIMEOUT = os.environ.get("NANOBOT_NO_TIMEOUT", "") not in ("", "0")
# Fog of war (GAME-01): every alive bot grants sight in at least this
# radius even if its scan stat is 0 — a bot that can't notice an enemy
# standing next to it reads as a bug, not a mechanic.
SCAN_FLOOR = 2


def strategy_error(exc: BaseException, path: str, turn: int) -> dict:
    """A strategy's exception as something a participant can act on: the
    message, the line in *their* file, and a traceback trimmed to their
    own frames (the engine's frames are noise to them)."""
    want = os.path.abspath(path) if path else ""
    frames = [f for f in traceback.extract_tb(exc.__traceback__)
              if want and os.path.abspath(f.filename) == want]
    lines = [f"line {f.lineno}, in {f.name}\n    {(f.line or '').strip()}" for f in frames]
    line = frames[-1].lineno if frames else None
    if isinstance(exc, SyntaxError):
        line = exc.lineno
        lines = [f"line {exc.lineno}\n    {(exc.text or '').strip()}"]
        message = f"SyntaxError: {exc.msg}"
    else:
        message = f"{type(exc).__name__}: {exc}"
    err = {"turn": turn, "message": message[:300], "line": line,
           "traceback": "\n".join(lines + [message])[:2000], "count": 1}
    values = _frame_values(exc, want)
    if values:
        err["vars"] = values
    try:
        hint = friendly_hint(exc, (frames[-1].line or "") if frames else "")
    except Exception:  # a hint must never hide the real error
        hint = None
    if hint:
        err["hint"] = hint
    return err


def _describe(action) -> str:
    """An order as the line of code that gave it, e.g. "move_to((4, 2))";
    "" when the bot got no order this turn."""
    if action is None:
        return ""
    t = action.action_type.value
    p = tuple(action.target_position)
    return {
        "move": f"move_to({p})", "collect": f"collect_from({p})", "transfer": f"transfer_to({p})",
        "defend": f"defend({p})", "build": f'build("{action.build_type}", {p})', "open_ip": "open_ip()",
        "stop": "stop()", "self_destruct": "self_destruct()",
    }.get(t, t)


def _short_repr(v) -> str:
    try:
        if isinstance(v, (list, tuple, dict, set)) and len(v) > 6:
            kind = type(v).__name__
            return f"{kind} of {len(v)} items: {repr(v)[:60]}…"
        r = repr(v)
    except Exception:
        r = f"<{type(v).__name__}>"
    return r if len(r) <= 80 else r[:79] + "…"


def _frame_values(exc: BaseException, want: str) -> list[list[str]]:
    """The variables in the participant's own code at the line that failed
    (v0.0.44): what a debugger would show — names and short values, plus
    self.<attribute>s, so "IndexError: list index out of range" comes with
    "self.next_stop = 3". Engine frames and modules/functions are skipped."""
    import types
    if not want:
        return []
    tb, frame = exc.__traceback__, None
    while tb is not None:
        if os.path.abspath(tb.tb_frame.f_code.co_filename) == want:
            frame = tb.tb_frame
        tb = tb.tb_next
    if frame is None:
        return []
    out = []
    skip = (types.ModuleType, types.FunctionType, type, types.BuiltinFunctionType, types.MethodType)
    for name, v in list(frame.f_locals.items()):
        if name.startswith("__") or isinstance(v, skip):
            continue
        if name == "self":
            for k, a in list(vars(v).items())[:12]:
                if not k.startswith("_") and not isinstance(a, skip):
                    out.append([f"self.{k}", _short_repr(a)])
            continue
        out.append([name, _short_repr(v)])
    return out[:16]


def load_strategy(path: str) -> tuple[NanoStrategy | None, dict | None]:
    """Load a participant's .py strategy file and instantiate its
    NanoStrategy subclass. Returns (instance, None) or (None, error) where
    error is a strategy_error()-style dict the match screen can show."""
    def fail(message: str, exc: BaseException | None = None):
        print(f"SimulationCore: {message}")
        if exc is not None:
            err = strategy_error(exc, path, 0)
            err["message"] = f"{message.split(':', 1)[0]}: {err['message']}"[:300]
        else:
            err = {"turn": 0, "message": message[:300], "line": None, "traceback": message, "count": 1}
            if "no NanoStrategy subclass" in message:
                err["hint"] = ("The file needs one class built on NanoStrategy, e.g. "
                               "`class MyStrategy(NanoStrategy):` with `from nanobot.api.nano_strategy "
                               "import NanoStrategy` at the top.")
            elif "multiple NanoStrategy subclasses" in message:
                err["hint"] = "Keep one strategy class per file; move the others to their own files."
        return None, err

    if not path:
        return None, None
    if not os.path.exists(path):
        return fail(f"strategy file not found: {path}")

    module_name = f"_nanobot_strategy_{abs(hash(path))}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        return fail(f"failed to load strategy: {path}")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        return fail(f"The file could not be loaded: {e}", e)

    # Restrict to classes actually *defined* in this file (attr.__module__
    # matches), not ones merely visible in its namespace via an import.
    # dir(module) is sorted, so "the first one found" would silently prefer
    # whichever class name sorts first — more than one candidate is a
    # participant error, reported instead of guessed at.
    candidates = [
        getattr(module, name) for name in dir(module)
        if isinstance(getattr(module, name), type)
        and issubclass(getattr(module, name), NanoStrategy)
        and getattr(module, name) is not NanoStrategy
        and getattr(module, name).__module__ == module.__name__
    ]
    if not candidates:
        return fail(f"no NanoStrategy subclass found in {os.path.basename(path)}")
    if len(candidates) > 1:
        names = ", ".join(c.__name__ for c in candidates)
        return fail(f"multiple NanoStrategy subclasses found in {os.path.basename(path)} "
                    f"({names}) — a strategy file must define exactly one")
    try:
        return candidates[0](), None
    except Exception as e:
        return fail(f"The strategy could not be created: {e}", e)


def _load_strategy_instance(path: str) -> NanoStrategy | None:
    """Back-compatible wrapper: just the instance (or None)."""
    return load_strategy(path)[0]


class SimulationCore:
    def __init__(self, map_data: MapData, strategy_paths: list[str], seed: int = 0,
                 max_turns: int = MAX_TURNS, stop_when=None, trace: bool = False):
        """max_turns and stop_when (v0.0.41 Academy) let a mission run a
        shorter match: stop_when(log) is called after every recorded frame
        and ends the match early when it returns True."""
        self._max_turns = max(1, int(max_turns))
        self._stop_when = stop_when
        # trace (v0.0.44): record every bot's order and each player's print()
        # output per turn, so the match screen can show what the code did.
        self._trace = bool(trace)
        self._turn_trace: dict[int, dict] = {}
        self._map = map_data
        self._strategy_paths = strategy_paths
        self._pathfinder = GridPathfinder(map_data)
        self._seed = seed
        self._rng = random.Random(seed)
        self._player_count = max(len(strategy_paths), 2)

        self._bots: list[NanoBotData] = []
        self._next_bot_id = 0
        # _scores is this turn's points (the rate); _totals adds them up over
        # the match and decides the winner (v0.0.42).
        self._scores: dict[int, int] = {}
        self._totals: dict[int, int] = {}
        self._nano_ai_alive: dict[int, bool] = {}
        self._player_azn_bank: dict[int, int] = {}
        self._azn_nodes: list[dict] = []
        self._habitas_state: list[dict] = []
        # Starts as a copy of the map's static zones, then grows during the
        # match as NanoIPCreator.open_ip() registers new ones — see
        # _action_open_ip. A copy, not self._map.injection_zones itself,
        # since the map object may be reused (e.g. across tournament
        # matches) and shouldn't accumulate one match's IP creations into
        # the next.
        self._injection_zones: list[dict] = []
        # Runtime immune-system hazards (GAME-02), built from map.hazards
        # at match start: {"id", "path", "path_index", "position", "hp",
        # "max_hp", "damage", "range", "move_every", "cooldown", "alive"}.
        self._hazards: list[dict] = []
        self._strategies: list[NanoStrategy | None] = []
        self._strategies_loaded = False
        # v0.0.40 Lab: the first error each player hit (with a traceback
        # trimmed to their own file), how often it happened, and how many
        # turns were lost to the time limit — saved in the replay.
        self._errors: dict[int, dict] = {}
        self._timeouts: dict[int, int] = {}
        self._turn_debug: dict[int, dict] = {}

    def preload_strategies(self) -> None:
        if not self._strategies_loaded:
            self._load_strategies()

    def run(self) -> MatchLog:
        log = MatchLog()
        log.map_name = self._map.map_name
        log.player_strategies = list(self._strategy_paths)
        # Recorded so any saved replay can be rerun exactly: the playback
        # viewer's seed display/lock reads this instead of only knowing
        # seeds for matches it launched itself.
        log.seed = self._seed

        self._init_match_state()
        log.errors = self._errors
        log.timeouts = self._timeouts

        last_turn = self._max_turns
        for turn in range(1, self._max_turns + 1):
            events: list[dict] = []
            self._turn = turn

            self._decrement_timers()
            self._advance_movement(events)
            self._advance_hazards(events)
            self._turn_debug = {}
            self._turn_trace = {}
            self._discover(events)
            self._call_strategies(turn, events)
            self._apply_action_queues(events)
            self._resolve_attacks(events)
            self._tick_auto_destruct(events)
            self._check_nano_ai_deaths()
            self._metabolize(turn)
            self._update_scores()
            for pid, pts in self._scores.items():
                self._totals[pid] = self._totals.get(pid, 0) + pts

            log.record_frame(turn, dict(self._totals), self._bots,
                              self._azn_nodes, self._habitas_state, events,
                              hazards=self._hazards, debug=self._turn_debug, rates=dict(self._scores),
                              trace=self._turn_trace)

            if self._check_end_conditions() or (self._stop_when is not None and self._stop_when(log)):
                last_turn = turn
                break

        log.total_turns = last_turn
        log.final_scores = dict(self._totals)
        log.winner_id = self._determine_winner()
        return log

    # --- initialisation ---

    def _init_match_state(self) -> None:
        # Use the map's own declared starting budget (MapData.starting_azn,
        # defaulting to 150 there) — previously hardcoded to a constant
        # unconditionally here, so a map's "starting_azn" JSON field was
        # silently never read by anyone.
        starting_azn = self._map.starting_azn

        self._azn_nodes = [
            {"position": n["position"], "quantity": n["quantity"], "max": n["quantity"]}
            for n in self._map.azn_nodes
        ]
        self._habitas_state = [
            {"position": pos, "owner": -1, "azn_stored": 0} for pos in self._map.habitas_points
        ]
        # v0.0.52 hidden items: a team only learns about one once a bot of
        # its own scans it, and then knows it for good.
        for node, spec in zip(self._azn_nodes, self._map.azn_nodes):
            if spec.get("hidden"):
                node["hidden"], node["found"] = True, set()
        for hp in self._habitas_state:
            if hp["position"] in self._map.hidden_points:
                hp["hidden"], hp["found"] = True, set()
        self._injection_zones = [dict(z) for z in self._map.injection_zones]
        self._hazards = [
            {"id": i, "path": list(hz["path"]), "path_index": 0,
             "position": hz["path"][0], "hp": hz["hp"], "max_hp": hz["hp"],
             "damage": hz["damage"], "range": hz["range"],
             "move_every": hz["move_every"], "cooldown": hz["move_every"],
             "alive": True}
            for i, hz in enumerate(self._map.hazards)
        ]

        if not self._strategies_loaded:
            self._load_strategies()

        for player_id in range(self._player_count):
            self._scores[player_id] = 0
            self._totals[player_id] = 0
            self._nano_ai_alive[player_id] = True
            self._player_azn_bank[player_id] = starting_azn

            spawn = self._choose_injection_point(player_id)
            stats = BotTypeRegistry.get_type("NanoAI")
            bot = NanoBotData(self._next_bot_id, player_id, "NanoAI", spawn, stats)
            self._next_bot_id += 1
            self._bots.append(bot)

    def _load_strategies(self) -> None:
        self._strategies_loaded = True
        self._strategies = []
        for player_id, path in enumerate(self._strategy_paths):
            instance, error = load_strategy(path)
            if error is not None:
                self._errors[player_id] = error
            self._strategies.append(instance)
        while len(self._strategies) < self._player_count:
            self._strategies.append(None)

    def _choose_injection_point(self, player_id: int) -> tuple[int, int]:
        default_point = self._default_injection_point(player_id)
        strategy = self._strategies[player_id] if player_id < len(self._strategies) else None
        if strategy is None:
            return default_point
        map_info = self._build_map_info(player_id, 0)
        try:
            chosen = strategy.choose_injection_point(map_info)
        except Exception as e:
            print(f"SimulationCore: player {player_id} choose_injection_point raised: {e}")
            self._record_error(player_id, e, 0)
            return default_point
        for zone in self._injection_zones:
            if zone["player"] == player_id:
                rx, ry, rw, rh = zone["rect"]
                if rx <= chosen[0] < rx + rw and ry <= chosen[1] < ry + rh \
                        and self._map.is_passable(chosen[0], chosen[1]):
                    return chosen
        return default_point

    def _default_injection_point(self, player_id: int) -> tuple[int, int]:
        """Where a NanoAI enters when its strategy doesn't pick a valid cell:
        the passable zone cell nearest the middle of the map (v0.0.42).

        It used to be the zone's top-left corner, which on a map with 180°
        symmetry is not symmetric: Amber's corner sits nearer the middle
        than Cyan's. Once scores became match totals that head start alone
        decided games, so both sides now get the cell closest to the centre
        — the same distance on any symmetric map. Ties go to the first in
        reading order, so it stays reproducible."""
        cx, cy = (self._map.width - 1) / 2, (self._map.height - 1) / 2
        for zone in self._injection_zones:
            if zone["player"] == player_id:
                rx, ry, rw, rh = zone["rect"]
                candidates = [(xx, yy) for yy in range(ry, ry + rh) for xx in range(rx, rx + rw)
                              if self._map.is_passable(xx, yy)]
                if candidates:
                    return min(candidates, key=lambda c: (c[0] - cx) ** 2 + (c[1] - cy) ** 2)
                return (rx, ry)  # zone is entirely impassable; nothing better to offer
        corners = [
            (0, 0),
            (self._map.width - 1, self._map.height - 1),
            (self._map.width - 1, 0),
            (0, self._map.height - 1),
        ]
        return corners[player_id % len(corners)]

    # --- per-turn phases ---

    def _decrement_timers(self) -> None:
        for bot in self._bots:
            if not bot.is_alive:
                continue
            if bot.turns_until_move > 0:
                bot.turns_until_move -= 1
            if bot.auto_destruct_countdown > 0:
                bot.auto_destruct_countdown -= 1

    def _advance_movement(self, events: list[dict]) -> None:
        for bot in self._bots:
            if not bot.is_alive or bot.is_stationary:
                continue
            if bot.turns_until_move > 0 or not bot.path_remaining:
                continue

            next_cell = bot.path_remaining.pop(0)

            wall_here = self._find_enemy_wall(next_cell, bot.owner_id)
            if wall_here is not None or not self._map.is_passable(next_cell[0], next_cell[1]):
                bot.path_remaining.clear()
                events.append({"type": "path_blocked", "bot_id": bot.id, "at": [next_cell[0], next_cell[1]]})
                continue

            cost = self._map.movement_cost(bot.position, next_cell, density_immune=bot.density_immune)
            if not bot.density_immune:
                blocker = self._find_enemy_blocker(next_cell, bot.owner_id)
                if blocker is not None:
                    cost += blocker.traversal_penalty
            bot.position = next_cell
            bot.turns_until_move = cost

    def _call_strategies(self, turn: int, events: list[dict]) -> None:
        for player_id in range(self._player_count):
            if not self._nano_ai_alive.get(player_id, False):
                continue
            strategy = self._strategies[player_id]
            if strategy is None:
                continue
            map_info = self._build_map_info(player_id, turn)
            proxies = self._build_proxies(player_id)
            out = io.StringIO() if self._trace else None
            t_start = time.perf_counter()
            try:
                if out is not None:
                    with contextlib.redirect_stdout(out):
                        strategy.what_to_do_next(map_info, proxies)
                else:
                    strategy.what_to_do_next(map_info, proxies)
            except Exception as e:
                self._trace_turn(player_id, out, None)
                self._record_error(player_id, e, turn)
                self._collect_debug(player_id, strategy, proxies)
                # Into the replay, not just the console: a crashing
                # strategy used to be completely invisible in the GUI —
                # its bots simply froze with no explanation (confirmed:
                # 1500 console warnings, zero on-screen signals). The
                # viewer's ticker narrates these events.
                print(f"Player {player_id}: strategy raised an exception — turn forfeited: {e}")
                events.append({"type": "strategy_error", "player": player_id,
                                "error": f"{type(e).__name__}: {e}"[:100]})
                continue
            elapsed_ms = (time.perf_counter() - t_start) * 1000.0
            if elapsed_ms > STRATEGY_TIMEOUT_MS and not NO_TIMEOUT:
                print(f"Player {player_id}: strategy exceeded {STRATEGY_TIMEOUT_MS} ms — turn forfeited")
                events.append({"type": "strategy_timeout", "player": player_id,
                                "ms": round(elapsed_ms, 1)})
                self._timeouts[player_id] = self._timeouts.get(player_id, 0) + 1
                self._collect_debug(player_id, strategy, proxies)
                continue
            self._collect_debug(player_id, strategy, proxies)
            self._trace_turn(player_id, out, proxies)
            self._flush_proxies(proxies)

    def _trace_turn(self, player_id: int, out, proxies) -> None:
        """What this player's code did this turn: its print() lines (up to
        20, 160 characters each) and each bot's order, read before the
        orders are handed to the engine. proxies=None: the turn was lost."""
        if not self._trace:
            return
        t: dict = {}
        if out is not None:
            lines = out.getvalue().splitlines()
            if lines:
                t["out"] = [ln[:160] for ln in lines[:20]] + (["…"] if len(lines) > 20 else [])
        if proxies is not None:
            t["orders"] = {str(p.id): _describe(p._queued_action) for p in proxies}
        else:
            t["lost"] = True
        self._turn_trace[player_id] = t

    def _record_error(self, player_id: int, exc: BaseException, turn: int) -> None:
        path = self._strategy_paths[player_id] if player_id < len(self._strategy_paths) else ""
        if player_id in self._errors:
            self._errors[player_id]["count"] += 1
        else:
            self._errors[player_id] = strategy_error(exc, path, turn)

    def _collect_debug(self, player_id: int, strategy, proxies: list[BotProxy]) -> None:
        """This turn's notes — marks, lines and bot.say() text — for the
        replay. Recorded even on a lost turn: that is when you need them."""
        try:
            notes = strategy._take_debug() if hasattr(strategy, "_take_debug") else {}
        except Exception:
            notes = {}
        said = {str(p.id): p._said for p in proxies if getattr(p, "_said", None)}
        if said:
            notes["say"] = said
        if notes:
            self._turn_debug[player_id] = notes

    def _turn_order(self) -> list[NanoBotData]:
        """The bots in the order their actions resolve this turn. Which
        player goes first is drawn each turn from the match's seeded RNG
        (v0.0.42): a fixed order let player 0 win every tie — two needles
        for one point, two collectors on one node — and strictly alternating
        just moved the advantage to whoever arrives on the right parity.
        Drawn once per turn so both phases agree, and reproducible per seed."""
        if getattr(self, "_order_turn", None) != getattr(self, "_turn", 0):
            self._order_turn = getattr(self, "_turn", 0)
            self._first_player = self._rng.randrange(self._player_count)
        first = self._first_player
        return sorted(self._bots, key=lambda b: ((b.owner_id - first) % self._player_count, b.id))

    def _apply_action_queues(self, events: list[dict]) -> None:
        for bot in self._turn_order():
            if not bot.is_alive or bot.pending_action is None:
                continue
            action = bot.pending_action
            bot.pending_action = None
            self._execute_action(bot, action, events)

    def _resolve_attacks(self, events: list[dict]) -> None:
        for bot in self._turn_order():
            if not bot.is_alive or bot.pending_action is None:
                continue
            if bot.pending_action.action_type != ActionType.DEFEND:
                continue
            action = bot.pending_action
            bot.pending_action = None
            stats = BotTypeRegistry.get_type(bot.type)
            max_damage = int(stats.get("max_damage", 0))
            atk_range = float(stats.get("attack_range", 0.0))
            if max_damage == 0:
                continue
            target_pos = action.target_position
            dist = ((bot.position[0] - target_pos[0]) ** 2 + (bot.position[1] - target_pos[1]) ** 2) ** 0.5
            if dist > atk_range:
                continue
            if self._line_blocked(bot.position, target_pos):
                events.append({"type": "attack_blocked", "attacker": bot.id,
                                "at": [target_pos[0], target_pos[1]]})
                continue
            hit = False
            for target in self._bots:
                if target.owner_id != bot.owner_id and target.is_alive and target.position == target_pos:
                    dmg = self._rng.randint(1, max_damage)
                    target.take_damage(dmg)
                    events.append({"type": "attack", "attacker": bot.id, "target": target.id,
                                    "damage": dmg, "at": [target_pos[0], target_pos[1]]})
                    if not target.is_alive:
                        events.append({"type": "bot_destroyed", "bot_id": target.id,
                                        "owner": target.owner_id, "by": "attack",
                                        "at": [target_pos[0], target_pos[1]]})
                    hit = True
                    break
            if not hit:
                # No enemy bot there — a white-cell hazard on that cell can
                # be attacked instead (collectors can fight the immune system).
                for hz in self._hazards:
                    if hz["alive"] and hz["position"] == target_pos:
                        dmg = self._rng.randint(1, max_damage)
                        hz["hp"] = max(0, hz["hp"] - dmg)
                        events.append({"type": "attack", "attacker": bot.id, "target": f"hazard_{hz['id']}",
                                        "damage": dmg, "at": [target_pos[0], target_pos[1]]})
                        if hz["hp"] == 0:
                            hz["alive"] = False
                            events.append({"type": "hazard_destroyed", "hazard": hz["id"],
                                            "at": [target_pos[0], target_pos[1]]})
                        break

    def _tick_auto_destruct(self, events: list[dict]) -> None:
        for bot in self._bots:
            if bot.is_alive and bot.auto_destruct_countdown == 0:
                bot.is_alive = False
                events.append({"type": "auto_destruct", "bot_id": bot.id, "owner": bot.owner_id})

    def _check_nano_ai_deaths(self) -> None:
        for bot in self._bots:
            if bot.type == "NanoAI" and not bot.is_alive:
                if self._nano_ai_alive.get(bot.owner_id, True):
                    self._nano_ai_alive[bot.owner_id] = False

    def _metabolize(self, turn: int) -> None:
        """The body at work (v0.0.42): a fed needle releases one AZN of
        medicine every dose_every turns, so it must keep being fed, and each
        AZN node grows back one every regrow_every turns up to where it
        started. Without this a match freezes once needles are full or the
        AZN runs out."""
        dose, regrow = self._map.dose_every, self._map.regrow_every
        if dose and turn % dose == 0:
            for bot in self._bots:
                if bot.type == "NanoNeedle" and bot.is_alive and bot.azn_carried > 0:
                    bot.azn_carried -= 1
        if regrow and turn % regrow == 0:
            for node in self._azn_nodes:
                if node["quantity"] < node.get("max", node["quantity"]):
                    node["quantity"] += 1

    def _update_scores(self) -> None:
        for hp in self._habitas_state:
            hp["owner"] = -1
            hp["azn_stored"] = 0

        for bot in self._bots:
            if bot.type != "NanoNeedle" or not bot.is_alive:
                continue
            for hp in self._habitas_state:
                if hp["position"] == bot.position:
                    hp["owner"] = bot.owner_id
                    hp["azn_stored"] = bot.azn_carried
                    break

        for pid in range(self._player_count):
            self._scores[pid] = 0
        for hp in self._habitas_state:
            if hp["owner"] == -1:
                continue
            owner = hp["owner"]
            azn = hp["azn_stored"]
            self._scores[owner] += (20 + 2 * azn) if azn > 0 else 5

        # SCO-03: per-map hold-all bonus — extra points per turn while a
        # single player owns EVERY Habitas Point. Stateless like the rest
        # of scoring: lose any point, lose the bonus the same turn.
        bonus = self._map.bonus_hold_all
        if bonus > 0 and self._habitas_state:
            owners = {hp["owner"] for hp in self._habitas_state}
            if len(owners) == 1 and -1 not in owners:
                self._scores[owners.pop()] += bonus

    def _check_end_conditions(self) -> bool:
        living = 0
        for pid in range(self._player_count):
            for bot in self._bots:
                if bot.owner_id == pid and bot.is_alive:
                    living += 1
                    break
        return living <= 1

    def _determine_winner(self) -> int:
        """Highest score wins; ties broken per requirements.md SCO-04:
        (1) bots still alive, (2) AZN collected. ("(3) turns elapsed" from
        the spec is a single value for the whole match, not one per
        player, so it can never actually discriminate between two tied
        players — there is no way to "implement" it as a real tie-break,
        so it's omitted here rather than coded as a no-op.)

        Previously this just returned whichever player had the
        first-seen highest score, defaulting to player 0 on any tie —
        identical in the Godot original, which has the same gap between
        this docstring's spec and what the code did. Confirmed this
        wasn't a hypothetical: a "do nothing" strategy at 0 points used
        to literally beat another "do nothing" strategy whenever it
        happened to be listed first, with no regard for which one still
        had bots standing."""
        # Elimination wins (v0.0.43): with points summed over the match, a
        # side that wiped the other out early could still lose on the
        # total it had at that moment, so an aggressor was punished for
        # winning the fight. The last side with bots standing wins.
        standing = {b.owner_id for b in self._bots if b.is_alive}
        if len(standing) == 1 and self._player_count > 1:
            return next(iter(standing))

        best_score = max(self._totals.values(), default=0)
        tied = [pid for pid, score in self._totals.items() if score == best_score]
        if len(tied) == 1:
            return tied[0]

        alive_counts = {
            pid: sum(1 for b in self._bots if b.owner_id == pid and b.is_alive)
            for pid in tied
        }
        most_alive = max(alive_counts.values())
        tied = [pid for pid in tied if alive_counts[pid] == most_alive]
        if len(tied) == 1:
            return tied[0]

        bank_counts = {pid: self._player_azn_bank.get(pid, 0) for pid in tied}
        most_banked = max(bank_counts.values())
        tied = [pid for pid in tied if bank_counts[pid] == most_banked]
        return tied[0]  # still tied after both criteria — first player_id, same as before


    # --- immune-system hazards (GAME-02) ---

    def _advance_hazards(self, events: list[dict]) -> None:
        for hz in self._hazards:
            if not hz["alive"]:
                continue

            # Movement: one Manhattan step toward the next waypoint every
            # move_every turns. Bone and alive NanoWalls (either player's)
            # block the step; a NanoBlocker on the target cell doubles the
            # wait instead — walls stop the immune response, blockers slow
            # it, exactly like they treat enemy bots.
            hz["cooldown"] -= 1
            if hz["cooldown"] <= 0 and len(hz["path"]) > 1:
                target = hz["path"][hz["path_index"]]
                if hz["position"] == target:
                    hz["path_index"] = (hz["path_index"] + 1) % len(hz["path"])
                    target = hz["path"][hz["path_index"]]
                step = self._step_toward(hz["position"], target)
                blocked = (not self._map.is_passable(step[0], step[1])
                           or any(b.type == "NanoWall" and b.is_alive and b.position == step
                                  for b in self._bots))
                slowed = any(b.type == "NanoBlocker" and b.is_alive and b.position == step
                             for b in self._bots)
                if not blocked and not slowed:
                    hz["position"] = step
                    hz["cooldown"] = hz["move_every"]
                elif slowed and not blocked:
                    hz["position"] = step
                    hz["cooldown"] = hz["move_every"] * 2
                else:
                    hz["cooldown"] = hz["move_every"]  # wait and retry

            # Attack: the nearest alive bot of either player within range.
            best, best_d2 = None, float("inf")
            r2 = hz["range"] * hz["range"]
            for b in self._bots:
                if not b.is_alive:
                    continue
                d2 = (b.position[0] - hz["position"][0]) ** 2 + (b.position[1] - hz["position"][1]) ** 2
                if d2 <= r2 and d2 < best_d2:
                    best_d2, best = d2, b
            if best is not None:
                dmg = self._rng.randint(1, hz["damage"])
                best.take_damage(dmg)
                events.append({"type": "hazard_attack", "hazard": hz["id"],
                                "target": best.id, "damage": dmg,
                                "at": [best.position[0], best.position[1]]})
                if not best.is_alive:
                    events.append({"type": "bot_destroyed", "bot_id": best.id,
                                    "owner": best.owner_id, "by": "hazard",
                                    "at": [best.position[0], best.position[1]]})

    @staticmethod
    def _step_toward(pos: tuple[int, int], target: tuple[int, int]) -> tuple[int, int]:
        dx, dy = target[0] - pos[0], target[1] - pos[1]
        if abs(dx) >= abs(dy) and dx != 0:
            return (pos[0] + (1 if dx > 0 else -1), pos[1])
        if dy != 0:
            return (pos[0], pos[1] + (1 if dy > 0 else -1))
        return pos

    # --- action handlers ---

    def _execute_action(self, bot: NanoBotData, action: ActionRequest, events: list[dict]) -> None:
        if action.action_type == ActionType.MOVE:
            self._action_move(bot, action)
        elif action.action_type == ActionType.COLLECT:
            self._action_collect(bot, action, events)
        elif action.action_type == ActionType.TRANSFER:
            self._action_transfer(bot, action, events)
        elif action.action_type == ActionType.BUILD:
            self._action_build(bot, action, events)
        elif action.action_type == ActionType.OPEN_IP:
            self._action_open_ip(bot, events)
        elif action.action_type == ActionType.STOP:
            bot.path_remaining.clear()
        elif action.action_type == ActionType.SELF_DESTRUCT:
            bot.is_alive = False
            events.append({"type": "self_destruct", "bot_id": bot.id})
        elif action.action_type == ActionType.DEFEND:
            bot.pending_action = action  # re-attach for _resolve_attacks to consume

    def _action_move(self, bot: NanoBotData, action: ActionRequest) -> None:
        if bot.is_stationary:
            return
        target = action.target_position
        if bot.position == target:
            bot.path_remaining.clear()
            bot.cached_target = target
            return
        if target == bot.cached_target and bot.path_remaining:
            return
        path = self._pathfinder.find_path(bot.position, target, density_immune=bot.density_immune)
        if len(path) <= 1:
            return
        bot.path_remaining = path[1:]
        bot.cached_target = target

    def _action_collect(self, bot: NanoBotData, action: ActionRequest, events: list[dict]) -> None:
        stats = BotTypeRegistry.get_type(bot.type)
        capacity = int(stats.get("capacity", 0))
        rate = int(stats.get("transfer", 0))
        if capacity == 0 or rate == 0:
            return
        for node in self._azn_nodes:
            if node["position"] != action.target_position:
                continue
            if bot.position != action.target_position:
                return
            room = capacity - bot.azn_carried
            amount = min(rate, room, int(node["quantity"]))
            if amount <= 0:
                return
            bot.azn_carried += amount
            node["quantity"] -= amount
            events.append({"type": "azn_collected", "bot_id": bot.id, "amount": amount,
                            "node": [action.target_position[0], action.target_position[1]]})
            return

    def _action_transfer(self, bot: NanoBotData, action: ActionRequest, events: list[dict]) -> None:
        if bot.azn_carried == 0:
            return
        stats = BotTypeRegistry.get_type(bot.type)
        rate = int(stats.get("transfer", 0))
        if rate == 0:
            return

        # Any friendly bot with storage capacity can receive a transfer —
        # not just NanoNeedle. NanoContainer's whole advertised purpose
        # ("high-capacity storage for long supply chains," 60 AZN capacity
        # in data/bot_types.json) was previously unreachable: this loop
        # only ever matched NanoNeedle, so a NanoContainer could never
        # actually receive or hold anything despite having a capacity stat.
        for target in self._bots:
            if target is bot or not target.is_alive:
                continue
            target_stats = BotTypeRegistry.get_type(target.type)
            cap = int(target_stats.get("capacity", 0))
            if cap <= 0:
                continue
            if target.owner_id != bot.owner_id or target.position != action.target_position:
                continue
            if bot.position != action.target_position:
                return
            room = cap - target.azn_carried
            amount = min(rate, bot.azn_carried, room)
            bot.azn_carried -= amount
            target.azn_carried += amount
            events.append({"type": "azn_transferred", "from": bot.id, "to": target.id, "amount": amount})
            return

        if self._is_at_injection_point(bot):
            amount = min(rate, bot.azn_carried)
            bot.azn_carried -= amount
            self._player_azn_bank[bot.owner_id] = self._player_azn_bank.get(bot.owner_id, 0) + amount
            events.append({"type": "azn_banked", "player": bot.owner_id, "amount": amount})

    def _action_build(self, bot: NanoBotData, action: ActionRequest, events: list[dict]) -> None:
        if bot.type != "NanoAI":
            events.append({"type": "build_failed", "bot_id": bot.id, "reason": "only_nano_ai_can_build"})
            return
        if not BotTypeRegistry.is_valid_type(action.build_type):
            events.append({"type": "build_failed", "bot_id": bot.id, "reason": "unknown_type"})
            return
        dist = abs(action.target_position[0] - bot.position[0]) + abs(action.target_position[1] - bot.position[1])
        if dist != 1 or not self._map.is_passable(action.target_position[0], action.target_position[1]):
            events.append({"type": "build_failed", "bot_id": bot.id, "reason": "invalid_position"})
            return
        if action.build_type == "NanoNeedle" and any(
                b.type == "NanoNeedle" and b.is_alive and b.position == action.target_position
                for b in self._bots):
            # GAME-04: first claim holds. Without this, two needles could
            # stack on one Habitas Point and the later-built one silently
            # took 100% of the score every turn (confirmed in v0.0.8's
            # contested-point trace). The point reopens if the needle dies.
            events.append({"type": "build_failed", "bot_id": bot.id, "reason": "habitas_occupied"})
            return
        new_stats = BotTypeRegistry.get_type(action.build_type)
        cost = int(new_stats.get("build_cost", 0))
        bank = self._player_azn_bank.get(bot.owner_id, 0)
        if bank < cost:
            events.append({"type": "build_failed", "bot_id": bot.id, "reason": "insufficient_azn",
                            "have": bank, "need": cost})
            return
        self._player_azn_bank[bot.owner_id] = bank - cost
        new_bot = self.spawn_bot(bot.owner_id, action.build_type, action.target_position)
        events.append({"type": "bot_built", "builder": bot.id, "new_bot": new_bot.id,
                        "type_name": action.build_type, "cost": cost})

    def _action_open_ip(self, bot: NanoBotData, events: list[dict]) -> None:
        if bot.type != "NanoIPCreator":
            return
        pos = bot.position
        # A 1x1 zone at the creator's current position — permanent for the
        # rest of the match, independent of the creator bot's own later
        # fate (it auto-destructs on its own countdown; the depot it left
        # behind doesn't go with it). Guarded against creating a duplicate
        # if the same player's strategy calls open_ip() again from the
        # same spot, since move_to-style "fire every turn" is the idiom
        # the rest of this API encourages.
        already = any(z["player"] == bot.owner_id and z["rect"] == (pos[0], pos[1], 1, 1)
                       for z in self._injection_zones)
        if already:
            return
        self._injection_zones.append({"player": bot.owner_id, "rect": (pos[0], pos[1], 1, 1)})
        events.append({"type": "injection_point_created", "player": bot.owner_id,
                        "pos": [pos[0], pos[1]]})


    # --- fog of war & line of sight ---

    def _visible_to(self, player_id: int, pos: tuple[int, int]) -> bool:
        """True if pos is within scan radius (Euclidean, min SCAN_FLOOR)
        of any of this player's alive bots — GAME-01."""
        for b in self._bots:
            if b.owner_id != player_id or not b.is_alive:
                continue
            r = max(b.scan, SCAN_FLOOR)
            if (b.position[0] - pos[0]) ** 2 + (b.position[1] - pos[1]) ** 2 <= r * r:
                return True
        return False

    def _discover(self, events: list[dict]) -> None:
        """v0.0.52: a hidden node or point becomes known to a team, for
        good, the first turn one of its bots comes within DISCOVER_RANGE."""
        for kind, items in (("azn_node", self._azn_nodes), ("habitas_point", self._habitas_state)):
            for item in items:
                if not item.get("hidden"):
                    continue
                for pid in range(self._player_count):
                    if pid not in item["found"] and self._near_own_bot(pid, item["position"], DISCOVER_RANGE):
                        item["found"].add(pid)
                        events.append({"type": "discovered", "player": pid, "what": kind,
                                       "at": [item["position"][0], item["position"][1]]})

    def _near_own_bot(self, player_id: int, pos: tuple[int, int], radius: float) -> bool:
        return any(b.owner_id == player_id and b.is_alive
                   and (b.position[0] - pos[0]) ** 2 + (b.position[1] - pos[1]) ** 2 <= radius * radius
                   for b in self._bots)

    def _known(self, items: list[dict], player_id: int) -> list[dict]:
        return [i for i in items if not i.get("hidden") or player_id in i["found"]]

    def _line_blocked(self, a: tuple[int, int], b: tuple[int, int]) -> bool:
        """GAME-03: an attack is blocked if any cell strictly between
        attacker and target is Bone or holds an alive NanoWall (either
        player's — a wall is a physical barrier, it has no idea whose
        shot is passing through). Bresenham over the segment."""
        wall_cells = {bot.position for bot in self._bots
                      if bot.type == "NanoWall" and bot.is_alive}
        x0, y0 = a
        x1, y1 = b
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x1 > x0 else -1
        sy = 1 if y1 > y0 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            if (x, y) != a and (x, y) != b:
                if not self._map.is_passable(x, y) or (x, y) in wall_cells:
                    return True
            if (x, y) == (x1, y1):
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
        return False

    # --- helpers ---

    def _build_map_info(self, player_id: int, turn: int) -> MapInfo:
        visible_enemies = [
            {"id": b.id, "type": b.type, "position": b.position, "hp": b.hp}
            for b in self._bots
            if b.owner_id != player_id and b.is_alive and self._visible_to(player_id, b.position)
        ]
        visible_hazards = [
            {"id": h["id"], "position": h["position"], "hp": h["hp"]}
            for h in self._hazards
            if h["alive"] and self._visible_to(player_id, h["position"])
        ]
        return MapInfo.build(self._map, turn, self._known(self._habitas_state, player_id),
                              self._known(self._azn_nodes, player_id),
                              visible_enemies, visible_hazards,
                              self._player_azn_bank.get(player_id, 0))

    def _build_proxies(self, player_id: int) -> list[BotProxy]:
        return [BotProxy(bot) for bot in self._bots if bot.owner_id == player_id and bot.is_alive]

    def _flush_proxies(self, proxies: list[BotProxy]) -> None:
        for proxy in proxies:
            action = proxy.flush_action()
            if action is not None:
                proxy._bot.pending_action = action

    def _find_enemy_wall(self, cell: tuple[int, int], owner_id: int) -> NanoBotData | None:
        for bot in self._bots:
            if bot.type == "NanoWall" and bot.is_alive and bot.owner_id != owner_id:
                if bot.position == cell:
                    return bot
        return None

    def _find_enemy_blocker(self, cell: tuple[int, int], owner_id: int) -> NanoBotData | None:
        for bot in self._bots:
            if bot.type == "NanoBlocker" and bot.is_alive and bot.owner_id != owner_id:
                if bot.position == cell:
                    return bot
        return None

    def _is_at_injection_point(self, bot: NanoBotData) -> bool:
        for zone in self._injection_zones:
            if zone["player"] == bot.owner_id:
                rx, ry, rw, rh = zone["rect"]
                if rx <= bot.position[0] < rx + rw and ry <= bot.position[1] < ry + rh:
                    return True
        return False

    def spawn_bot(self, owner_id: int, bot_type: str, position: tuple[int, int]) -> NanoBotData | None:
        stats = BotTypeRegistry.get_type(bot_type)
        if not stats:
            print(f"SimulationCore: unknown bot type '{bot_type}'")
            return None
        bot = NanoBotData(self._next_bot_id, owner_id, bot_type, position, stats)
        self._next_bot_id += 1
        self._bots.append(bot)
        return bot

    def get_pathfinder(self) -> GridPathfinder:
        return self._pathfinder
