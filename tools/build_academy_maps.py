"""Write maps/academy/*.json from the text maps in nanobot/academy/missions.py.

Usage:  python tools/build_academy_maps.py
Run it after changing a mission's map; tests/test_academy.py checks the
files are up to date."""
import json
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..")))

from nanobot.academy.missions import MAPS_DIR, MISSIONS  # noqa: E402


def render(mission) -> str:
    return json.dumps(mission.map_json()[0], indent=1) + "\n"


def main() -> None:
    os.makedirs(MAPS_DIR, exist_ok=True)
    for m in MISSIONS:
        if not m.art:
            continue
        with open(m.map_path, "w", encoding="utf-8") as f:
            f.write(render(m))
        print("wrote", os.path.relpath(m.map_path))


if __name__ == "__main__":
    main()
