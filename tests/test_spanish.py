"""The Spanish pages: they exist, they're marked as Spanish, every link and
image on them works, they share one Spanish menu, every page can switch
language, and every translation says which English file it came from."""

import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_docs      # noqa: E402
import translations    # noqa: E402

ES_PAGES = ["es/index.html", "docs/es/start_here.html", "docs/es/lore.html", "docs/es/tutorial.html",
            "docs/es/strategy_api.html", "docs/es/participant_guide.html",
            "docs/es/learn_to_program.html", "docs/es/vscode.html", "docs/es/map_design.html"]
EN_PAGES = ["index.html", "docs/start_here.html", "docs/lore.html", "docs/tutorial.html",
            "docs/strategy_api.html", "docs/participant_guide.html",
            "docs/learn_to_program.html", "docs/vscode.html", "docs/map_design.html"]


def _read(page):
    return open(os.path.join(ROOT, page), encoding="utf-8").read()


def _block(page, tag):
    m = re.search(rf"<{tag}>.*?</{tag}>", _read(page), re.S)
    assert m, f"{page} has no <{tag}>"
    return m.group(0)


def test_spanish_pages_say_they_are_spanish():
    for page in ES_PAGES:
        assert '<html lang="es">' in _read(page), page


def test_spanish_pages_share_one_spanish_menu_and_footer():
    for tag in ("nav", "footer"):
        seen = {tuple(re.findall(r">([^<>]+)</a>", _block(p, tag))) for p in ES_PAGES}
        assert len(seen) == 1, f"Spanish pages disagree on the {tag}: {seen}"
    labels = re.findall(r">([^<>]+)</a>", _block("es/index.html", "nav"))
    assert "Empieza aquí" in labels and "English" in labels


def test_every_link_and_image_on_a_spanish_page_exists():
    for page in ES_PAGES:
        base = os.path.dirname(os.path.join(ROOT, page))
        for ref in re.findall(r'(?:href|src)="([^"]+)"', _read(page)):
            if ref.startswith(("http", "#", "mailto", "javascript")):
                continue
            target = os.path.normpath(os.path.join(base, ref.split("#")[0]))
            assert os.path.exists(target), f"{page} -> missing {ref}"


def test_every_page_can_switch_language():
    """English pages offer Español, Spanish pages offer English, and the
    switch goes to the twin page when there is one."""
    for page in EN_PAGES + ES_PAGES:
        m = re.search(r'<a href="([^"]+)" class="nav-lang"[^>]*>([^<]+)</a>', _block(page, "nav"))
        assert m, f"{page} has no language switch"
        href, label = m.groups()
        assert label == ("English" if page in ES_PAGES else "Español"), page
        target = os.path.normpath(os.path.join(os.path.dirname(os.path.join(ROOT, page)), href))
        assert os.path.exists(target), f"{page} switch -> missing {href}"
        twin = build_docs.TWINS.get(page)
        if twin:
            assert target == os.path.normpath(os.path.join(ROOT, twin)), f"{page} switch should open {twin}"


def test_every_translation_names_its_english_source():
    rows = translations.status()
    assert {r[0] for r in rows} >= {"es/index.html", "docs/es/START_HERE.md",
                                    "nano-bot-book/es/README.md",
                                    "nano-bot-book/es/code/ch01/primera_orden.py"}
    broken = [r for r in rows if r[2] in ("no marker", "missing source")]
    assert not broken, broken


def test_translations_tool_runs():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "translations.py")],
                         capture_output=True, text=True, cwd=ROOT)
    assert out.returncode == 0 and "es/index.html" in out.stdout


def test_spanish_landing_keeps_every_section_of_the_english_one():
    """Same sections, same order, so the menu anchors work in both."""
    ids = lambda page: re.findall(r'<section id="([^"]+)"', _read(page))
    assert ids("es/index.html") == ids("index.html")


def test_spanish_examples_carry_no_marker_lines():
    """Readers type and run these: their markers live in TRANSLATIONS.txt."""
    import glob
    for path in glob.glob(os.path.join(ROOT, "nano-bot-book", "es", "code", "**", "*.py"), recursive=True):
        assert "translated-from" not in _read(os.path.relpath(path, ROOT)), path


def test_spanish_book_pictures_exist():
    import glob
    for page in glob.glob(os.path.join(ROOT, "nano-bot-book", "es", "**", "*.md"), recursive=True):
        base = os.path.dirname(page)
        for ref in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", open(page, encoding="utf-8").read()):
            assert os.path.exists(os.path.normpath(os.path.join(base, ref))), f"{page} -> {ref}"


def test_spanish_book_links_resolve():
    import glob
    for page in glob.glob(os.path.join(ROOT, "nano-bot-book", "es", "**", "*.md"), recursive=True):
        base = os.path.dirname(page)
        for ref in re.findall(r"\]\(([^)]+)\)", open(page, encoding="utf-8").read()):
            if ref.startswith(("http", "#")):
                continue
            assert os.path.exists(os.path.normpath(os.path.join(base, ref.split("#")[0]))), f"{page} -> {ref}"


def test_book_nav_keeps_page_bodies_with_empty_bars():
    """An empty nav bar must not swallow the page down to the bottom bar."""
    import sys
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import book_nav
    page = "# T\n<!-- nav -->\n<!-- /nav -->\nmarker\nbody\n<!-- nav -->\n<!-- /nav -->\n"
    assert book_nav.NAV_BLOCK.sub("\n", page) == "# T\nmarker\nbody\n"
