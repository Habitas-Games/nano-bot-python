"""Read-only bot snapshot + action queue exposed to participant code.
Mirrors src/api/bot_proxy.gd. `_bot` and `_queued_action` are prefixed
with an underscore by convention only — same as the Godot version's
"not accessible by convention" comment; Python has no true private."""

from __future__ import annotations

from typing import cast

from nanobot.api.types import BotType, BuildableType, Position
from nanobot.core.action_request import ActionRequest
from nanobot.core.nanobot_data import NanoBotData


class BotProxy:
    """One of your bots, as your code sees it this turn.

    Read its state (``bot.position``, ``bot.azn``…) and give it at most one
    order per turn (``bot.move_to(...)``, ``bot.collect_from(...)``…). If you
    call two orders in the same turn, the last one wins. Orders that need a
    target cell take one ``(x, y)`` tuple, e.g. ``bot.move_to((4, 2))``.
    """

    id: int
    """A number unique to this bot for the whole match."""
    type: BotType
    """What kind of bot it is: "NanoAI", "NanoCollector", "NanoNeedle",
    "NanoContainer", "NanoExplorer", "NanoBlocker", "NanoWall" or
    "NanoIPCreator". Compare with ==, e.g. ``if bot.type == "NanoAI":``."""
    position: Position
    """Where it stands, as an (x, y) tuple: x counts right from the left
    edge, y counts down from the top. Compare with ==, e.g.
    ``bot.position == (4, 2)``."""
    hp: int
    """Health left. The bot is destroyed at 0."""
    max_hp: int
    """Health when undamaged."""
    azn: int
    """AZN it is carrying right now (collectors hold up to 20, needles 100)."""
    is_alive: bool
    """False once it has been destroyed. ``my_bots`` lists only living bots,
    but a bot you saved in a variable on an earlier turn may have died."""
    is_moving: bool
    """True while it is between cells (thick tissue takes several turns per
    step)."""
    has_path: bool
    """True while it still has steps left on its way to a move_to target."""

    def __init__(self, bot: NanoBotData):
        self._bot = bot
        self._queued_action: ActionRequest | None = None
        self._said: str | None = None
        self.id = 0
        self.type = "NanoAI"
        self.position = (0, 0)
        self.hp = 0
        self.max_hp = 0
        self.azn = 0
        self.is_alive = True
        self.is_moving = False
        self.has_path = False
        self._sync()

    def _sync(self) -> None:
        b = self._bot
        self.id = b.id
        self.type = cast(BotType, b.type)
        self.position = b.position
        self.hp = b.hp
        self.max_hp = b.max_hp
        self.azn = b.azn_carried
        self.is_alive = b.is_alive
        self.is_moving = b.turns_until_move > 0
        self.has_path = len(b.path_remaining) > 0

    def __repr__(self) -> str:
        # What print(bot) shows: the parts you usually want to check.
        state = "" if self.is_alive else ", destroyed"
        return f"<{self.type} #{self.id} at {self.position}, azn {self.azn}, hp {self.hp}/{self.max_hp}{state}>"

    # --- action queue: calling more than one method per turn, last call wins ---

    def move_to(self, target: tuple[int, int]) -> None:
        """Walk towards a cell, e.g. ``bot.move_to((10, 8))``. The game finds
        the path around bone; call it again every turn until
        ``bot.position == target``. Needles and walls can't move."""
        self._queued_action = ActionRequest.move(target)

    def collect_from(self, source_position: tuple[int, int]) -> None:
        """NanoCollector only: take up to 5 AZN from the AZN node you are
        standing on, e.g. ``bot.collect_from(node.position)``. Move onto the
        node first; this does nothing from a distance."""
        self._queued_action = ActionRequest.collect(source_position)

    def transfer_to(self, target_position: tuple[int, int]) -> None:
        """Hand up to 5 AZN to the friendly bot on the cell you are standing
        on (usually your needle), e.g. ``bot.transfer_to(needle.position)``.
        In one of your injection zones it banks the AZN instead."""
        self._queued_action = ActionRequest.transfer(target_position)

    def defend(self, enemy_position: tuple[int, int]) -> None:
        """NanoCollector only: shoot at an enemy bot or white cell in range,
        e.g. ``bot.defend(enemy["position"])``."""
        self._queued_action = ActionRequest.defend(enemy_position)

    def build(self, bot_type: BuildableType, at_position: Position) -> None:
        """NanoAI only: build a new bot on a cell next to you (exactly 1 step
        away), paid from ``map_info.azn_bank``, e.g.
        ``bot.build("NanoCollector", (x + 1, y))``. A NanoNeedle goes ON a
        Habitas Point. Costs: Collector 20, Needle 40, Container 25,
        Explorer 15, Blocker 20, Wall 25, IPCreator 30."""
        self._queued_action = ActionRequest.build(bot_type, at_position)

    def open_ip(self) -> None:
        """NanoIPCreator only: make the cell it stands on a new injection
        point (a place to bank AZN)."""
        self._queued_action = ActionRequest.open_ip()

    def stop(self) -> None:
        """Stand still this turn and forget the current path."""
        self._queued_action = ActionRequest.stop()

    def self_destruct(self) -> None:
        """Destroy this bot."""
        self._queued_action = ActionRequest.self_destruct()

    # --- debug (v0.0.40): a short note shown above the bot on the match screen ---

    def say(self, text: str) -> None:
        """Show a short note above this bot for this turn, e.g.
        bot.say("going home"). Up to 32 characters; the game never reads it."""
        self._said = str(text)[:32]

    def flush_action(self) -> ActionRequest | None:
        a = self._queued_action
        self._queued_action = None
        return a
