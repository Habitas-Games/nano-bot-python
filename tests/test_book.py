"""Every code example in nano-bot-book/ does what the book says it does.

Each example names its Academy playground ("Playground: 01_hello_bot") and
the stars it should earn there ("Stars: 3"). Bug-hunt files earn 0 on purpose.
"""

import glob
import os
import re

import pytest

from nanobot.academy import goals as G
from nanobot.academy import missions as M
from nanobot.core.map_loader import load_from_file
from nanobot.core.simulation_core import SimulationCore

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
BOOK = os.path.join(ROOT, "nano-bot-book")
EXAMPLES = sorted(glob.glob(os.path.join(BOOK, "code", "**", "*.py"), recursive=True)
                  # the Spanish translation's examples must earn the same stars
                  + glob.glob(os.path.join(BOOK, "es", "code", "**", "*.py"), recursive=True))


def stars_promised(path):
    with open(path, encoding="utf-8") as f:
        found = re.search(r"^Stars:\s*(\d+)", f.read(4000), re.M)
    return int(found.group(1)) if found else None


def play(path):
    m = M.book_mission(path)
    t = m.tracker()
    fed = [0]

    def stop(log):
        while fed[0] < len(log.frames):
            t.feed(log.frames[fed[0]])
            fed[0] += 1
        return t.should_stop()

    log = SimulationCore(load_from_file(M.map_path(m)), [path, m.opponent], seed=m.seed,
                         max_turns=m.max_turns, stop_when=stop).run()
    return m, log, t


def test_the_book_has_examples():
    assert len(EXAMPLES) >= 10


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: os.path.relpath(p, BOOK))
def test_example_earns_the_stars_it_promises(path):
    promised = stars_promised(path)
    assert promised is not None, "add a 'Stars: N' line to the docstring"
    m, log, t = play(path)
    assert t.stars() == promised, [(g.text, t.is_met(i)) for i, g in enumerate(t.goals)]
    if os.path.basename(path) not in ("bug_hunt.py", "caza_de_errores.py"):
        assert not log.errors, log.errors     # only bug hunts may crash


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: os.path.relpath(p, BOOK))
def test_example_says_how_to_run_it(path):
    rel = os.path.relpath(path, ROOT).replace("\\", "/")     # the book writes "/" on every system
    with open(path, encoding="utf-8") as f:
        head = f.read(4000)
    assert f"./run.sh --book {rel}" in head
    assert f"Windows: run --book {rel}" in head


def test_every_book_command_has_its_windows_line():
    """A reader on Windows must never meet a ./run.sh command without its `run` twin."""
    import glob, re
    pages = [os.path.join(ROOT, "nano-bot-book", "README.md")] + sorted(
        glob.glob(os.path.join(ROOT, "nano-bot-book", "chapters", "*.md"))
        + glob.glob(os.path.join(ROOT, "nano-bot-book", "appendices", "*.md"))
        + glob.glob(os.path.join(ROOT, "nano-bot-book", "es", "**", "*.md"), recursive=True))
    missing = []
    for page in pages:
        text = open(page, encoding="utf-8").read()
        for block in re.findall(r"```bash\n(.*?)```", text, flags=re.S):
            for line in block.splitlines():
                if line.startswith("./run.sh"):
                    twin = "run" + line.split("#")[0].rstrip()[len("./run.sh"):]
                    if twin not in text:
                        missing.append(f"{os.path.basename(page)}: {line.strip()}")
    assert not missing, "no Windows line for:\n" + "\n".join(missing)


def test_book_mission_plays_the_book_file_and_never_the_academy_one():
    path = EXAMPLES[0]
    m = M.book_mission(path)
    assert m.work_path == os.path.abspath(path)
    assert m.ensure_work_file() is False


def test_unknown_playground_is_a_clear_error(tmp_path):
    p = tmp_path / "x.py"
    p.write_text('"""Playground: 99_nope"""\n', encoding="utf-8")
    with pytest.raises(ValueError, match="Playground"):
        M.book_mission(str(p))


def test_book_playgrounds_are_not_academy_missions():
    ids = {m.id for m in M.MISSIONS}
    for m in M.BOOK_PLAYGROUNDS:
        assert m.id not in ids                      # never listed in the Academy
        assert m.number == 0 and m.heading == "BOOK PLAYGROUND"
        assert os.path.exists(M.map_path(m))        # a real map
    assert M.MISSIONS[0].heading == "MISSION 1"


def test_every_page_links_to_the_next():
    """Every chapter and appendix has Previous / Contents / Next bars that
    match the order in the book's README (python tools/book_nav.py)."""
    import subprocess
    import sys
    done = subprocess.run([sys.executable, "tools/book_nav.py", "--check"], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout
