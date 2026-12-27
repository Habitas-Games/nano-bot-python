"""Read-only AZN node snapshot. Mirrors src/api/azn_node_info.gd."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AZNNodeInfo:
    """An AZN node: where collectors pick up AZN (``map_info.azn_nodes``)."""

    position: tuple[int, int]
    """Where it is. A collector must stand exactly here to collect_from it."""
    quantity: int
    """AZN left in it right now. 0 = empty (it grows back over time)."""
    max_quantity: int = 0   # it grows back towards this (v0.0.42)
    """The most it holds; it regrows towards this."""

    @staticmethod
    def from_state(state: dict) -> "AZNNodeInfo":
        return AZNNodeInfo(position=state["position"], quantity=state["quantity"],
                           max_quantity=state.get("max", state["quantity"]))
