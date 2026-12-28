"""Map probe: the economy plus exploring. Two explorers: one goes
everywhere (finds hidden points and nodes), one stands watch. Plants on
any point it knows about."""
from nanobot.tournament.probes import starter_with

C, N, E = "NanoCollector", "NanoNeedle", "NanoExplorer"


class ScoutProbe(starter_with(SHOPPING_LIST=[C, E, N, E, C, N, C, N, C, N, C, N, C, N],
                              SCOUTING=True, USE_WALLS=False, BRAVERY=99, SHOW_INPUTS=False)):
    pass
