"""Read-only cell snapshot for participant code. Mirrors src/api/cell_info.gd."""

from __future__ import annotations

from dataclasses import dataclass

from nanobot.core.map_data import Density, MapData, StreamDir


@dataclass
class CellInfo:
    """One cell of the map, from ``map_info.get_cell(x, y)``. Check
    ``cell.is_bone`` before building or walking there."""

    position: tuple[int, int]
    """This cell, as (x, y)."""
    density: Density
    """Tissue thickness: LOW, MEDIUM or HIGH tissue takes 2, 3 or 4 turns per
    step to cross; BONE can't be entered."""
    stream_direction: StreamDir
    """A bloodstream flowing NORTH, SOUTH, EAST or WEST (moving with it is
    faster, against it slower), or NONE."""
    is_bone: bool
    """True for bone: no bot can walk, build or shoot through it."""

    @staticmethod
    def from_map(map_data: MapData, x: int, y: int) -> "CellInfo":
        cell = map_data.get_cell(x, y)
        density = cell["density"]
        return CellInfo(
            position=(x, y),
            density=density,
            stream_direction=cell["stream_dir"],
            is_bone=(density == Density.BONE),
        )
