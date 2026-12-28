"""Map probes (v0.0.52): the starter strategy with different knobs.

A map's script says how it should play ("an economy team holds two
points by turn 300", "scouting beats not scouting"). tools/check_maps.py
proves it by playing probes against each other: each probe is
strategies/starter.py with its shopping list and knobs changed, so every
probe runs the same well-tested code and differs only in style.

A probe file is a normal strategy file:

    from nanobot.tournament.probes import starter_with
    class EconomyProbe(starter_with(SHOPPING_LIST=[...], USE_WALLS=False)):
        pass

starter_with() loads a fresh copy of starter.py, so two probes in one
match never share knobs."""

from __future__ import annotations

import importlib.util
import itertools
import os

STARTER = os.path.join(os.path.dirname(__file__), "..", "..", "strategies", "starter.py")
_count = itertools.count()


def starter_with(**knobs):
    """The StarterStrategy class from a fresh copy of starter.py, with
    these module-level knobs (SHOPPING_LIST, FULL, BRAVERY, ...) changed."""
    name = f"_starter_probe_{next(_count)}_{os.getpid()}"
    spec = importlib.util.spec_from_file_location(name, os.path.abspath(STARTER))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for key, value in knobs.items():
        if not hasattr(module, key):
            raise ValueError(f"starter.py has no knob called {key}")
        setattr(module, key, value)
    return module.StarterStrategy
