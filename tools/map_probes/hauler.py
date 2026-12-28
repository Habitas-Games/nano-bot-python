"""Map probe: the economy plus long-distance logistics: two containers
and an IP Creator (a second bank by far-away AZN). Its one explorer only
stands watch."""
from nanobot.tournament.probes import starter_with

C, N, E, K, I = "NanoCollector", "NanoNeedle", "NanoExplorer", "NanoContainer", "NanoIPCreator"


class HaulerProbe(starter_with(SHOPPING_LIST=[C, N, E, C, N, I, K, C, N, K, C, N, C, N, C, N],
                               SCOUTING=False, USE_WALLS=False, LONG_HAUL=12, SHOW_INPUTS=False)):
    pass
