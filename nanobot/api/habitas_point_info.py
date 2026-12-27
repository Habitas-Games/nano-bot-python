"""Read-only Habitas Point snapshot. Mirrors src/api/habitas_point_info.gd."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class HabitasPointInfo:
    """A Habitas Point: build a NanoNeedle on it to score
    (``map_info.habitas_points``). ``owner_id`` is -1 while nobody holds it."""

    position: tuple[int, int]
    """Where it is. Build a NanoNeedle ON this cell, from a cell next to it."""
    owner_id: int  # -1 = unoccupied
    """-1 while free; otherwise the player number whose needle holds it."""
    azn_stored: int
    """AZN in the needle on it (it scores 20 + 2 per AZN each turn)."""

    @staticmethod
    def from_state(state: dict) -> "HabitasPointInfo":
        return HabitasPointInfo(
            position=state["position"],
            owner_id=state["owner"],
            azn_stored=state["azn_stored"],
        )
