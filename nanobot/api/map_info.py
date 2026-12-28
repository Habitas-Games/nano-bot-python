"""Read-only per-turn map snapshot built by SimulationCore.

Fog of war (GAME-01): `visible_enemies` and `hazards` contain only what
lies within the scan radius of at least one of *your* alive bots — the
engine computes visibility before building this snapshot, so a strategy
never sees the ground truth. Terrain is always fully visible, and so are
Habitas Points and AZN nodes, except the ones a map marks hidden (v0.0.52):
those appear in `habitas_points` / `azn_nodes` from the first turn one of
your bots comes within 5 cells of them, and stay there for the rest of the
match."""

from __future__ import annotations

from nanobot.api.azn_node_info import AZNNodeInfo
from nanobot.api.cell_info import CellInfo
from nanobot.api.habitas_point_info import HabitasPointInfo
from nanobot.api.types import EnemyInfo, HazardInfo, Position
from nanobot.core.map_data import MapData


class MapInfo:
    """What your code knows about the world this turn.

    ``map_info.turn``, ``map_info.azn_bank`` (AZN you can spend on builds),
    ``map_info.habitas_points`` and ``map_info.azn_nodes`` (lists you can
    loop over), ``map_info.visible_enemies`` and ``map_info.hazards`` (only
    what your bots can see), and ``map_info.get_cell(x, y)``.
    """

    size: Position
    """The map's width and height in cells, e.g. ``w, h = map_info.size``."""
    turn: int
    """This turn's number, from 1 to 1500 (0 in choose_injection_point)."""
    habitas_points: list[HabitasPointInfo]
    """Every Habitas Point (scoring spot). Each has ``.position``,
    ``.owner_id`` (-1 = free, otherwise the player holding it) and
    ``.azn_stored``. Loop over it: ``for p in map_info.habitas_points:``."""
    azn_nodes: list[AZNNodeInfo]
    """Every AZN node (where collectors pick up AZN). Each has ``.position``,
    ``.quantity`` (AZN left) and ``.max_quantity`` (what it grows back to)."""
    visible_enemies: list[EnemyInfo]
    """Enemy bots one of your bots can see right now (fog of war). Each is a
    dict: ``e["id"]``, ``e["type"]``, ``e["position"]``, ``e["hp"]``."""
    hazards: list[HazardInfo]
    """White blood cells your bots can see: ``h["position"]``, ``h["hp"]``.
    They patrol and hurt bots near them; collectors can shoot them."""
    azn_bank: int
    """AZN you can spend on building (start: 150 on most maps). Collectors
    add to it by handing AZN over inside one of your injection zones."""
    bonus_hold_all: int
    """Extra points per turn while you hold every Habitas Point (0 = none)."""
    dose_every: int
    """A needle holding AZN burns 1 AZN every this many turns (0 = never)."""
    regrow_every: int
    """Each AZN node grows back 1 every this many turns, up to its start (0 = never)."""

    def __init__(self):
        self.size: tuple[int, int] = (0, 0)
        self.turn: int = 0
        self.habitas_points: list[HabitasPointInfo] = []
        self.azn_nodes: list[AZNNodeInfo] = []
        self.visible_enemies: list[EnemyInfo] = []  # scan-limited
        self.hazards: list[HazardInfo] = []          # scan-limited white cells
        self.azn_bank: int = 0
        # SCO-03: extra points/turn for holding every Habitas Point on
        # this map (0 = the map offers no such bonus).
        self.bonus_hold_all: int = 0
        # v0.0.42: a fed needle releases 1 AZN every dose_every turns; AZN
        # nodes grow back 1 every regrow_every turns (0 = never).
        self.dose_every: int = 0
        self.regrow_every: int = 0
        self._map: MapData | None = None

    def __repr__(self) -> str:
        return (f"<MapInfo turn {self.turn}, size {self.size}, azn_bank {self.azn_bank}, "
                f"{len(self.habitas_points)} habitas_points, {len(self.azn_nodes)} azn_nodes, "
                f"{len(self.visible_enemies)} visible_enemies>")

    @staticmethod
    def build(map_data: MapData, turn_number: int, habitas_state: list[dict],
              azn_state: list[dict], visible_enemies: list[EnemyInfo],
              hazards: list[HazardInfo], bank: int) -> "MapInfo":
        mi = MapInfo()
        mi._map = map_data
        mi.size = (map_data.width, map_data.height)
        mi.turn = turn_number
        mi.azn_bank = bank
        mi.bonus_hold_all = map_data.bonus_hold_all
        mi.dose_every = map_data.dose_every
        mi.regrow_every = map_data.regrow_every

        mi.habitas_points = [HabitasPointInfo.from_state(s) for s in habitas_state]
        mi.azn_nodes = [AZNNodeInfo.from_state(s) for s in azn_state]
        mi.visible_enemies = visible_enemies
        mi.hazards = hazards

        return mi

    def get_cell(self, x: int, y: int) -> CellInfo | None:
        """The cell at (x, y), or None outside the map. Note: two separate
        numbers here, ``map_info.get_cell(4, 2)``, not a tuple."""
        if self._map is None or not self._map.is_in_bounds(x, y):
            return None
        return CellInfo.from_map(self._map, x, y)
