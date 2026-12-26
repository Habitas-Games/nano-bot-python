"""Academy maps are drawn as text, so a mission's layout sits right next to
its goals and is easy to change. build_map() turns the drawing into the
normal map JSON; tools/build_academy_maps.py writes maps/academy/*.json.

    #  bone (wall)          .  low tissue        :  medium     %  high
    A  your NanoAI starts   E  the rival starts  H  Habitas Point
    *  AZN node             1-9  mission targets (plain tissue)
    > < ^ v  bloodstream flowing that way

Without an E, the rival sleeps in a sealed pocket under the map so it can
never get involved."""

from __future__ import annotations

DENSITY = {".": "low", ":": "medium", "%": "high", "#": "bone"}
STREAM = {">": "east", "<": "west", "^": "north", "v": "south"}


def build_map(name: str, art: str, *, starting_azn: int = 150, azn: int = 40,
              hazards: list | None = None) -> tuple[dict, dict]:
    """Returns (map_json, targets) where targets maps '1'..'9' to (x, y)."""
    rows = [r for r in art.strip("\n").split("\n")]
    rows = [r.strip() for r in rows]
    width = len(rows[0])
    for i, r in enumerate(rows):
        if len(r) != width:
            raise ValueError(f"{name}: row {i} is {len(r)} wide, expected {width}")
    if not any("E" in r for r in rows):
        rows.append("#" * width)
        rows.append("#" * (width - 3) + "E##")
    height = len(rows)

    cells, points, nodes, zones, targets = [], [], [], [], {}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            density = DENSITY.get(ch, "low")
            if density != "low":
                cells.append({"x": x, "y": y, "density": density})
            if ch in STREAM:
                cells.append({"x": x, "y": y, "density": "low", "stream": STREAM[ch]})
            if ch == "H":
                points.append({"x": x, "y": y})
            elif ch == "*":
                nodes.append({"x": x, "y": y, "quantity": azn})
            elif ch in "AE":
                zones.append({"player": 0 if ch == "A" else 1, "x1": x, "y1": y, "x2": x, "y2": y})
            elif ch.isdigit():
                targets[ch] = (x, y)
    zones.sort(key=lambda z: z["player"])
    data = {
        "name": name, "width": width, "height": height, "default_density": "low",
        "starting_azn": starting_azn, "cells": cells, "habitas_points": points,
        "azn_nodes": nodes, "injection_zones": zones, "hazards": hazards or [],
    }
    return data, targets
