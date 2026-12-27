"""Names for the shapes your strategy works with (v0.0.46).

Editors with completion (VS Code + Pylance, PyCharm) read these: typing
``bot.build("`` offers every bot type, and ``enemy["`` offers its keys.
Nothing here changes how the game runs.
"""

from __future__ import annotations

from typing import Literal, TypedDict

Position = tuple[int, int]
"""A cell as an (x, y) tuple: x counts right from the left edge, y counts
down from the top. ``(0, 0)`` is the top-left corner."""

BotType = Literal[
    "NanoAI", "NanoCollector", "NanoNeedle", "NanoContainer",
    "NanoExplorer", "NanoBlocker", "NanoWall", "NanoIPCreator",
]
"""Every kind of bot. NanoAI: your commander, the only builder (if it dies
you lose). NanoCollector: harvests and carries AZN, the only one that
shoots. NanoNeedle: sits ON a Habitas Point and scores. NanoContainer: a
mobile AZN store. NanoExplorer: fast scout with wide vision. NanoBlocker:
slows enemies on its cell. NanoWall: blocks enemies and shots for 50 turns.
NanoIPCreator: opens a new place to bank AZN."""

BuildableType = Literal[
    "NanoCollector", "NanoNeedle", "NanoContainer",
    "NanoExplorer", "NanoBlocker", "NanoWall", "NanoIPCreator",
]
"""What a NanoAI can build (everything but another NanoAI)."""

def _costs() -> dict[str, int]:
    from nanobot.core import bot_type_registry
    return {t: int(bot_type_registry.get_type(t)["build_cost"])
            for t in bot_type_registry.all_types() if t != "NanoAI"}


BUILD_COST: dict[str, int] = _costs()
"""AZN each build costs, paid from ``map_info.azn_bank``.
Example: ``if map_info.azn_bank >= BUILD_COST["NanoNeedle"]:``."""

NoteColor = Literal["team", "red", "green", "blue", "yellow", "white", "pink", "cyan", "amber"]
"""Colours for ``self.mark`` and ``self.line``; "team" is your side's colour."""


class EnemyInfo(TypedDict):
    """An enemy bot one of your bots can see (``map_info.visible_enemies``)."""
    id: int
    type: BotType
    position: Position
    hp: int


class HazardInfo(TypedDict):
    """A white blood cell your bots can see (``map_info.hazards``). It
    patrols a fixed route and hurts bots near it; collectors can shoot it."""
    id: int
    position: Position
    hp: int
