from __future__ import annotations

import math

from nanobot.api.azn_node_info import AZNNodeInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.habitas_point_info import HabitasPointInfo
from nanobot.api.map_info import MapInfo
from nanobot.api.nano_strategy import NanoStrategy
from nanobot.api.reactive_defense import ReactiveDefenseMixin

BUILD_COLLECTOR_COST = 20
BUILD_NEEDLE_COST = 40
BUILD_EXPLORER_COST = 15
BUILD_WALL_COST = 25
THREAT_RADIUS = 16


class WinningStrategy(ReactiveDefenseMixin, NanoStrategy):
    def __init__(self) -> None:
        super().__init__()
        self._spawn_pos: tuple[int, int] | None = None
        self.turn = 0
        # Persistent state tracking: bot.id -> "GATHER" or "DELIVER"
        self.bot_states: dict[int, str] = {}

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        return (0, 0)

    def get_distance(self, pos1: tuple[int, int], pos2: tuple[int, int]) -> float:
        return math.hypot(pos1[0] - pos2[0], pos1[1] - pos2[1])

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        self.turn += 1
        
        nano_ai = self._find_bot(my_bots, "NanoAI")
        collectors = [b for b in my_bots if b.type == "NanoCollector" and b.is_alive]
        scout = self._find_bot(my_bots, "NanoExplorer")
        needles = [b for b in my_bots if b.type == "NanoNeedle" and b.is_alive]

        if nano_ai is None:
            return
        if self._spawn_pos is None:
            self._spawn_pos = nano_ai.position

        # ---------------------------------------------------------
        # 1. NanoAI Logic: Safe Sequential Fleet Scaling & Expansion
        # ---------------------------------------------------------
        num_collectors = len(collectors)
        num_explorers = 1 if scout else 0
        num_needles = len(needles)

        # Reactive Defense Check: If our primary needle is under threat and AI is nearby, drop a wall.
        if num_needles > 0 and map_info.azn_bank >= BUILD_WALL_COST:
            primary_needle = needles[0]
            threat = self._nearest_threat(map_info, primary_needle.position)
            if threat is not None:
                shield_cell = self._intercept_cell(primary_needle.position, threat["position"], map_info)
                if shield_cell is not None:
                    walls = [b for b in my_bots if b.type == "NanoWall" and b.is_alive]
                    if not any(w.position == shield_cell for w in walls):
                        if self._manhattan(nano_ai.position, shield_cell) == 1:
                            nano_ai.build("NanoWall", shield_cell)
                            return # End AI actions for this turn

        # PHASE 1: Startup Economy (Build 2 collectors before moving)
        if num_collectors < 2 and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            spawn_cell = self._adjacent_free(nano_ai.position, map_info)
            if spawn_cell != (-1, -1):
                nano_ai.build("NanoCollector", spawn_cell)
        
        # PHASE 2: Build baseline fleet (4 collectors, 1 explorer)
        elif num_collectors < 4 and map_info.azn_bank >= BUILD_COLLECTOR_COST:
            spawn_cell = self._adjacent_free(nano_ai.position, map_info)
            if spawn_cell != (-1, -1):
                nano_ai.build("NanoCollector", spawn_cell)
        elif num_explorers < 1 and map_info.azn_bank >= BUILD_EXPLORER_COST:
            spawn_cell = self._adjacent_free(nano_ai.position, map_info)
            if spawn_cell != (-1, -1):
                nano_ai.build("NanoExplorer", spawn_cell)

        # PHASE 3: Active Multi-Needle Expansion
        else:
            my_needle_positions = {n.position for n in needles}
            target_hp = None
            min_hp_dist = 9999
            
            # Scan for the closest unoccupied Habitas Point
            for hp_info in map_info.habitas_points:
                if hp_info.position not in my_needle_positions and hp_info.owner_id == -1:
                    dist = self.get_distance(nano_ai.position, hp_info.position)
                    if dist < min_hp_dist:
                        min_hp_dist = dist
                        target_hp = hp_info

            if target_hp:
                build_stand_pos = self._approach_pos(target_hp.position, nano_ai.position, map_info)
                if build_stand_pos != (-1, -1):
                    if nano_ai.position != build_stand_pos:
                        nano_ai.move_to(build_stand_pos)
                    else:
                        # Arrived adjacent to target point. Build the needle.
                        if map_info.azn_bank >= BUILD_NEEDLE_COST:
                            nano_ai.build("NanoNeedle", target_hp.position)
            else:
                # All points claimed. Build extra collectors with surplus bank.
                if map_info.azn_bank >= 50 and num_collectors < 6:
                    spawn_cell = self._adjacent_free(nano_ai.position, map_info)
                    if spawn_cell != (-1, -1):
                        nano_ai.build("NanoCollector", spawn_cell)
                else:
                    nano_ai.stop()

        # ---------------------------------------------------------
        # 2. NanoExplorer Logic: Watchtower Setup
        # ---------------------------------------------------------
        if scout is not None:
            if needles:
                primary_needle = needles[0] # Guard our original primary scoring point
                if scout.position != primary_needle.position:
                    scout.move_to(primary_needle.position)
                else:
                    scout.stop()
            else:
                # Scout center of the map while waiting for the first needle
                w, h = map_info.size
                center = (w // 2, h // 2)
                if scout.position != center:
                    scout.move_to(center)
                else:
                    scout.stop()

        # ---------------------------------------------------------
        # 3. NanoCollector Logic: High-Throughput Hysteresis & Auto-Defense
        # ---------------------------------------------------------
        active_nodes = [node for node in map_info.azn_nodes if node.quantity > 0]

        for idx, collector in enumerate(collectors):
            bot_id = collector.id
            health_pct = collector.hp / collector.max_hp if collector.max_hp > 0 else 1.0

            # Initialize state if not tracked yet
            if bot_id not in self.bot_states:
                self.bot_states[bot_id] = "GATHER"

            # 0. Self-Preservation: Flee to base if heavily damaged
            if health_pct < 0.30 and self._spawn_pos:
                if collector.position == self._spawn_pos:
                    collector.stop()
                else:
                    collector.move_to(self._spawn_pos)
                continue

            # 1. Combat Override: Shoot back at any raider in range 12
            if self.shoot_back(map_info, collector):
                continue

            # State Transitions (Hysteresis Loop)
            if self.bot_states[bot_id] == "GATHER" and collector.azn >= 20:
                self.bot_states[bot_id] = "DELIVER"
            elif self.bot_states[bot_id] == "DELIVER" and collector.azn == 0:
                self.bot_states[bot_id] = "GATHER"

            # 2. Delivery Cycle
            if self.bot_states[bot_id] == "DELIVER":
                # If bank is critically low, fund AI expansion/fleet scaling first
                if map_info.azn_bank < 45 and self._spawn_pos:
                    if collector.position == self._spawn_pos:
                        collector.transfer_to(collector.position)
                    else:
                        collector.move_to(self._spawn_pos)
                
                # Otherwise, deliver resources to the closest owned needle
                elif needles:
                    closest_needle = min(needles, key=lambda n: self.get_distance(collector.position, n.position))
                    if collector.position == closest_needle.position:
                        collector.transfer_to(closest_needle.position)
                    else:
                        collector.move_to(closest_needle.position)
                
                elif self._spawn_pos:
                    if collector.position == self._spawn_pos:
                        collector.transfer_to(collector.position)
                    else:
                        collector.move_to(self._spawn_pos)

            # 3. Harvesting Cycle
            elif self.bot_states[bot_id] == "GATHER":
                if active_nodes:
                    # Sort active nodes relative to this specific collector
                    sorted_nodes = sorted(active_nodes, key=lambda n: self.get_distance(collector.position, n.position))
                    # Prevent crowding by distributing collectors across closest available nodes
                    assigned_node = sorted_nodes[min(idx, len(sorted_nodes) - 1)]
                    
                    if collector.position == assigned_node.position:
                        collector.collect_from(assigned_node.position)
                    else:
                        collector.move_to(assigned_node.position)
                else:
                    if self._spawn_pos:
                        collector.move_to(self._spawn_pos)

    # ---------------------------------------------------------
    # Utility Helper Functions (Verified Engine-Proof)
    # ---------------------------------------------------------
    @staticmethod
    def _find_bot(bots: list[BotProxy], type_name: str) -> BotProxy | None:
        for bot in bots:
            if bot.type == type_name and bot.is_alive:
                return bot
        return None

    @staticmethod
    def _nearest_threat(map_info: MapInfo, needle_pos: tuple[int, int]) -> dict | None:
        best, best_d = None, THREAT_RADIUS
        for e in map_info.visible_enemies:
            if e["type"] != "NanoCollector":
                continue
            d = math.hypot(e["position"][0] - needle_pos[0], e["position"][1] - needle_pos[1])
            if d <= best_d:
                best_d, best = d, e
        return best

    @staticmethod
    def _intercept_cell(needle_pos: tuple[int, int], enemy_pos: tuple[int, int],
                         map_info: MapInfo) -> tuple[int, int] | None:
        sx = (enemy_pos[0] > needle_pos[0]) - (enemy_pos[0] < needle_pos[0])
        sy = (enemy_pos[1] > needle_pos[1]) - (enemy_pos[1] < needle_pos[1])
        c = (needle_pos[0] + sx, needle_pos[1] + sy)
        if c == needle_pos:
            return None
        if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
            return None
        cell = map_info.get_cell(c[0], c[1])
        if cell is None or cell.is_bone:
            return None
        return c

    @staticmethod
    def _nearest_unoccupied_hp(map_info: MapInfo, from_pos: tuple[int, int]) -> HabitasPointInfo | None:
        best = None
        best_dist = math.inf
        for hp in map_info.habitas_points:
            if hp.owner_id != -1:
                continue
            d = abs(hp.position[0] - from_pos[0]) + abs(hp.position[1] - from_pos[1])
            if d < best_dist:
                best_dist = d
                best = hp
        return best

    @staticmethod
    def _nearest_azn(map_info: MapInfo, from_pos: tuple[int, int]) -> AZNNodeInfo | None:
        best = None
        best_dist = math.inf
        for node in map_info.azn_nodes:
            if node.quantity == 0:
                continue
            d = abs(node.position[0] - from_pos[0]) + abs(node.position[1] - from_pos[1])
            if d < best_dist:
                best_dist = d
                best = node
        return best

    @classmethod
    def _approach_pos(cls, target: tuple[int, int], from_pos: tuple[int, int],
                       map_info: MapInfo) -> tuple[int, int]:
        best = from_pos
        best_dist = math.inf
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            c = (target[0] + dx, target[1] + dy)
            if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
                continue
            cell = map_info.get_cell(c[0], c[1])
            if cell is None or cell.is_bone:
                continue
            d = cls._manhattan(c, from_pos)
            if d < best_dist:
                best_dist = d
                best = c
        return best

    @staticmethod
    def _adjacent_free(pos: tuple[int, int], map_info: MapInfo) -> tuple[int, int]:
        for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            c = (pos[0] + dx, pos[1] + dy)
            if c[0] < 0 or c[1] < 0 or c[0] >= map_info.size[0] or c[1] >= map_info.size[1]:
                continue
            cell = map_info.get_cell(c[0], c[1])
            if cell is not None and not cell.is_bone:
                return c
        return (-1, -1)

    @staticmethod
    def _manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])