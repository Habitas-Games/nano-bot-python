"""Base class participants subclass. Mirrors src/api/nano_strategy.gd."""

from __future__ import annotations

from nanobot.api.map_info import MapInfo
from nanobot.api.bot_proxy import BotProxy
from nanobot.api.types import NoteColor, Position


# Debug drawing limits per turn — notes are for you, not the match, so they
# are capped to keep replays small.
MAX_MARKS = 64
MAX_LINES = 64
MAX_LABEL = 24
DEBUG_COLORS = ("team", "red", "green", "blue", "yellow", "white", "pink", "cyan", "amber")


class NanoStrategy:
    """Subclass this once per strategy file and fill in what_to_do_next.

    ::

        class MyStrategy(NanoStrategy):
            def what_to_do_next(self, map_info, my_bots):
                for bot in my_bots:
                    if bot.type == "NanoAI":
                        bot.move_to((10, 10))

    Store anything you want to remember between turns on ``self`` (set it
    up in ``__init__`` and call ``super().__init__()`` first).
    """

    def choose_injection_point(self, map_info: MapInfo) -> tuple[int, int]:
        """Override to pick where your NanoAI enters the map.
        map_info.turn is 0 here (pre-match). Must return a cell within the
        injection zone assigned to your player; an invalid cell falls back
        to the zone cell nearest the middle of the map."""
        return (0, 0)

    def what_to_do_next(self, map_info: MapInfo, my_bots: list[BotProxy]) -> None:
        """Called once per turn (up to 1500 times). Queue actions on your
        bots via the BotProxy methods. Each bot accepts only its
        last-queued action per turn. Budget: 50ms wall-clock — exceeding
        it forfeits your turn."""
        pass

    # --- debug drawing (v0.0.40): shown on the match screen, never read by the game ---

    def mark(self, cell: Position, label: str = "", color: NoteColor = "team") -> None:
        """Draw a marker on a cell for this turn only, with an optional short
        label — e.g. self.mark(target, "target"). Colors: team, red, green,
        blue, yellow, white, pink, cyan, amber. Up to 64 marks per turn."""
        notes = self.__dict__.setdefault("_debug_marks", [])
        if len(notes) < MAX_MARKS:
            notes.append([int(cell[0]), int(cell[1]), str(label)[:MAX_LABEL],
                          color if color in DEBUG_COLORS else "team"])

    def line(self, a: Position, b: Position, color: NoteColor = "team") -> None:
        """Draw a line between two cells for this turn only — e.g. from a
        bot to where it is heading. Up to 64 lines per turn."""
        notes = self.__dict__.setdefault("_debug_lines", [])
        if len(notes) < MAX_LINES:
            notes.append([int(a[0]), int(a[1]), int(b[0]), int(b[1]),
                          color if color in DEBUG_COLORS else "team"])

    def _take_debug(self) -> dict:
        """Engine-side: collect and clear this turn's marks and lines."""
        out = {}
        marks = self.__dict__.pop("_debug_marks", None)
        lines = self.__dict__.pop("_debug_lines", None)
        if marks:
            out["marks"] = marks
        if lines:
            out["lines"] = lines
        return out
