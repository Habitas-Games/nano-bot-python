"""Previous / Contents / Next links on every page of the book.

The reading order is the order of the links in the "Read it" table of
nano-bot-book/README.md (chapters, then appendices). Each page gets a small bar at the top and
the bottom, and its "**Next:** … →" teaser becomes a link to the next
page. Run it again after adding, renaming or reordering a page:

    python tools/book_nav.py            # rewrite the bars
    python tools/book_nav.py --check    # fail if a bar is missing or stale

tests/test_book.py runs the check.

The Spanish translation (nano-bot-book/es/) gets the same bars from its own
README. Until every chapter is translated, its last page also links on to
the English chapter that comes next, marked "(en inglés)".
"""
from __future__ import annotations

import argparse
import os
import posixpath
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BOOK = os.path.join(ROOT, "nano-bot-book")
START, END = "<!-- nav -->", "<!-- /nav -->"
# One bar = the start line, any lines that are not a bar line, the end line.
# (Never ".*?" across lines: an empty block would then reach the page's other bar.)
NAV_BLOCK = re.compile(r"\n?<!-- nav -->\n(?:(?!<!-- /?nav -->)[^\n]*\n)*<!-- /nav -->\n?")
NEXT_LINE = re.compile(r"^(\*\*(?:Next|Siguiente)[^*]*:\*\*) (?:\[(.+?) →\]\([^)]*\)|(.+?) →)$", re.M)

# Each language: its folder inside the book, its contents heading, and words.
BOOKS = {
    "en": {"dir": "", "contents_heading": "## Read it", "contents": "Contents"},
    "es": {"dir": "es", "contents_heading": "## Léelo", "contents": "Índice",
           "in_english": "en inglés"},
}


def reading_order(lang: str = "en") -> list[str]:
    """Book pages, relative to the language's folder, in the order its README's contents table lists them."""
    cfg = BOOKS[lang]
    text = open(os.path.join(BOOK, cfg["dir"], "README.md"), encoding="utf-8").read()
    text = text[text.index(cfg["contents_heading"]):]   # the contents table, not the intro's links
    text = text[:text.index("\n## ", 1)] if "\n## " in text[1:] else text
    pages = []
    for link in re.findall(r"\]\(((?:chapters|appendices)/[^)#]+\.md)\)", text):
        if link not in pages:
            pages.append(link)
    return pages


def short_title(page: str) -> str:
    """'# Chapter 1 · Your first order' → '1 · Your first order';
    '# Appendix H · The starter strategy: a whole…' → 'H · The starter strategy'.
    `page` is relative to BOOK."""
    first = open(os.path.join(BOOK, page), encoding="utf-8").readline().lstrip("# ").strip()
    first = re.sub(r"^(Chapter|Appendix|Capítulo|Apéndice) ", "", first)
    return first.split(":")[0].strip()


def continues_in_english(lang: str, pages: list[str]) -> str | None:
    """For a translation that stops part-way: the English page after its last
    page (matched by the "05-" style prefix), relative to BOOK."""
    if lang == "en" or not pages:
        return None
    english = reading_order("en")
    prefix = posixpath.basename(pages[-1]).split("-")[0] + "-"
    folder = posixpath.dirname(pages[-1])
    for i, page in enumerate(english):
        if posixpath.dirname(page) == folder and posixpath.basename(page).startswith(prefix):
            return english[i + 1] if i + 1 < len(english) else None
    return None


def link(from_page: str, to_page: str) -> str:
    # Markdown links use "/" on every system (os.path would give "\\" on Windows).
    return posixpath.relpath("/" + to_page, "/" + posixpath.dirname(from_page))


def bar(pages: list[str], i: int, lang: str = "en") -> str:
    """Pages are relative to BOOK (Spanish ones start with 'es/')."""
    cfg = BOOKS[lang]
    page = pages[i]
    parts = []
    if i > 0:
        parts.append(f"[← {short_title(pages[i - 1])}]({link(page, pages[i - 1])})")
    parts.append(f"[{cfg['contents']}]({link(page, posixpath.join(cfg['dir'], 'README.md'))})")
    if i + 1 < len(pages):
        parts.append(f"[{short_title(pages[i + 1])} →]({link(page, pages[i + 1])})")
    else:
        after = continues_in_english(lang, [p[len(cfg["dir"]) + 1:] for p in pages])
        if after:
            parts.append(f"[{short_title(after)} ({cfg['in_english']}) →]({link(page, after)})")
    return f"{START}\n{' · '.join(parts)}\n{END}\n"


def with_nav(pages: list[str], i: int, text: str, lang: str = "en") -> str:
    text = NAV_BLOCK.sub("\n", text).strip("\n") + "\n"
    if i + 1 < len(pages):
        target = link(pages[i], pages[i + 1])
        text = NEXT_LINE.sub(lambda m: f"{m.group(1)} [{m.group(2) or m.group(3)} →]({target})", text)
    title, _, rest = text.partition("\n")
    nav = bar(pages, i, lang)
    return f"{title}\n{nav}{rest.rstrip()}\n\n---\n\n{nav}".replace("\n---\n\n---\n", "\n---\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="only report pages whose bars are stale")
    args = ap.parse_args()
    stale, total = [], 0
    for lang, cfg in BOOKS.items():
        if not os.path.exists(os.path.join(BOOK, cfg["dir"], "README.md")):
            continue
        pages = [posixpath.join(cfg["dir"], p) for p in reading_order(lang)]
        total += len(pages)
        for i, page in enumerate(pages):
            path = os.path.join(BOOK, page)
            old = open(path, encoding="utf-8").read()
            new = with_nav(pages, i, old, lang)
            if new != old:
                stale.append(page)
                if not args.check:
                    open(path, "w", encoding="utf-8").write(new)
    if args.check and stale:
        print("Book navigation is stale; run python tools/book_nav.py:\n  " + "\n  ".join(stale))
        return 1
    print(f"{total} pages{', updated ' + str(len(stale)) if stale and not args.check else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
