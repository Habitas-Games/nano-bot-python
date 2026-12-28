"""Map probe: defend what's near home. A lookout explorer, two blockers
on the way in, walls in a raid, and only points closer to home than to
the enemy."""
from nanobot.tournament.probes import starter_with

C, N, E, B = "NanoCollector", "NanoNeedle", "NanoExplorer", "NanoBlocker"


class TurtleProbe(starter_with(SHOPPING_LIST=[C, N, E, C, N, B, C, N, B, C, N, C, N],
                               SCOUTING=False, BRAVERY=0, USE_WALLS=True, SHOW_INPUTS=False)):
    pass
