"""Map probe: the plain economy. Collectors and needles, banking, and
one explorer that only stands watch (no exploring, no walls)."""
from nanobot.tournament.probes import starter_with

C, N, E = "NanoCollector", "NanoNeedle", "NanoExplorer"


class EconomyProbe(starter_with(SHOPPING_LIST=[C, N, E, C, N, C, N, C, N, C, N, C, N, C, N],
                                SCOUTING=False, USE_WALLS=False, SHOW_INPUTS=False)):
    pass
