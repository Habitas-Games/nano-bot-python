#!/usr/bin/env python3
"""Which Spanish pages are behind their English original?

Every translated file starts with a marker naming the English file it was
translated from and a fingerprint of that file at the time:

    <!-- translated-from: docs/START_HERE.md sha256:1a2b3c4d5e6f -->

When the English file changes, the fingerprint no longer matches and this
tool lists the page as out of date, with the git command that shows what
changed in English since.

Usage:
  python tools/translations.py           list every translation and its state
  python tools/translations.py --stamp FILE   after updating FILE's Spanish,
                                         record the English version it now matches

The menu and footer of a page are left out of the fingerprint: they are
generated for every page at once by tools/build_docs.py, so a new menu item
doesn't make every translation look stale.
"""

from __future__ import annotations

import glob
import hashlib
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKER = re.compile(r"<!-- translated-from: (\S+) sha256:(\w+) -->")

# Where translations live. Add new folders here as the book is translated.
TRANSLATED = ["es/*.html", "docs/es/*.md", "nano-bot-book/es/**/*.md", "nano-bot-book/es/**/*.py"]


def fingerprint(path: str) -> str:
    text = open(os.path.join(ROOT, path), encoding="utf-8").read()
    text = re.sub(r"<nav>.*?</nav>", "", text, count=1, flags=re.S)
    text = re.sub(r"<footer>.*?</footer>", "", text, count=1, flags=re.S)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def translations() -> list[str]:
    found = []
    for pattern in TRANSLATED:
        found += glob.glob(os.path.join(ROOT, pattern), recursive=True)
    return sorted(os.path.relpath(p, ROOT).replace("\\", "/") for p in found)


def read_marker(path: str):
    head = open(os.path.join(ROOT, path), encoding="utf-8").read(2000)
    m = MARKER.search(head)
    return (m.group(1), m.group(2)) if m else (None, None)


def stamp(path: str) -> None:
    full = os.path.join(ROOT, path)
    text = open(full, encoding="utf-8").read()
    m = MARKER.search(text[:2000])
    if not m:
        raise SystemExit(f"{path}: no translated-from marker to stamp")
    source = m.group(1)
    new = f"<!-- translated-from: {source} sha256:{fingerprint(source)} -->"
    open(full, "w", encoding="utf-8").write(text.replace(m.group(0), new, 1))
    print(f"{path}: now matches {source} as it is today")


def status() -> list[tuple[str, str, str]]:
    """(translation, english source, state) where state is ok / stale / missing source / no marker."""
    rows = []
    for path in translations():
        source, recorded = read_marker(path)
        if source is None:
            rows.append((path, "?", "no marker"))
        elif not os.path.exists(os.path.join(ROOT, source)):
            rows.append((path, source, "missing source"))
        else:
            rows.append((path, source, "ok" if fingerprint(source) == recorded else "stale"))
    return rows


def main() -> int:
    if "--stamp" in sys.argv:
        for path in sys.argv[sys.argv.index("--stamp") + 1:]:
            stamp(path.replace("\\", "/"))
        return 0
    rows = status()
    for path, source, state in rows:
        print(f"{state:>14}  {path}  <-  {source}")
    stale = [r for r in rows if r[2] == "stale"]
    if stale:
        print("\nTo see what changed in English since a page was translated, e.g.:")
        print(f"  git log -p --follow -- {stale[0][1]}")
        print("Update the Spanish, then: python tools/translations.py --stamp " + stale[0][0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
