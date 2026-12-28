"""Previous / Contents / Next links on every page of the book.

The reading order is the order of the links in the "Read it" table of
nano-bot-book/README.md (chapters, then appendices). Each page gets a small bar at the top and
the bottom, and its "**Next:** … →" teaser becomes a link to the next
page. Run it again after adding, renaming or reordering a page:

    python tools/book_nav.py            # rewrite the bars
    python tools/book_nav.py --check    # fail if a bar is missing or stale

tests/test_book.py runs the check.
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
NAV_BLOCK = re.compile(r"\n?<!-- nav -->\n.*?\n<!-- /nav -->\n?", re.S)
NEXT_LINE = re.compile(r"^(\*\*Next[^*]*:\*\*) (?:\[(.+?) →\]\([^)]*\)|(.+?) →)$", re.M)


def reading_order() -> list[str]:
    """Book pages, relative to BOOK, in the order README.md's "Read it" table lists them."""
    text = open(os.path.join(BOOK, "README.md"), encoding="utf-8").read()
    text = text[text.index("## Read it"):]          # the contents table, not the intro's links
    text = text[:text.index("\n## ", 1)] if "\n## " in text[1:] else text
    pages = []
    for link in re.findall(r"\]\(((?:chapters|appendices)/[^)#]+\.md)\)", text):
        if link not in pages:
            pages.append(link)
    return pages


def short_title(page: str) -> str:
    """'# Chapter 1 · Your first order' → '1 · Your first order';
    '# Appendix H · The starter strategy: a whole…' → 'H · The starter strategy'."""
    first = open(os.path.join(BOOK, page), encoding="utf-8").readline().lstrip("# ").strip()
    first = re.sub(r"^(Chapter|Appendix) ", "", first)
    return first.split(":")[0].strip()


def link(from_page: str, to_page: str) -> str:
    # Markdown links use "/" on every system (os.path would give "\\" on Windows).
    return posixpath.relpath("/" + to_page, "/" + posixpath.dirname(from_page))


def bar(pages: list[str], i: int) -> str:
    page = pages[i]
    parts = []
    if i > 0:
        parts.append(f"[← {short_title(pages[i - 1])}]({link(page, pages[i - 1])})")
    parts.append(f"[Contents]({link(page, 'README.md')})")
    if i + 1 < len(pages):
        parts.append(f"[{short_title(pages[i + 1])} →]({link(page, pages[i + 1])})")
    return f"{START}\n{' · '.join(parts)}\n{END}\n"


def with_nav(pages: list[str], i: int, text: str) -> str:
    text = NAV_BLOCK.sub("\n", text).strip("\n") + "\n"
    if i + 1 < len(pages):
        target = link(pages[i], pages[i + 1])
        text = NEXT_LINE.sub(lambda m: f"{m.group(1)} [{m.group(2) or m.group(3)} →]({target})", text)
    title, _, rest = text.partition("\n")
    return f"{title}\n{bar(pages, i)}{rest.rstrip()}\n\n---\n\n{bar(pages, i)}".replace("\n---\n\n---\n", "\n---\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="only report pages whose bars are stale")
    args = ap.parse_args()
    pages = reading_order()
    stale = []
    for i, page in enumerate(pages):
        path = os.path.join(BOOK, page)
        old = open(path, encoding="utf-8").read()
        new = with_nav(pages, i, old)
        if new != old:
            stale.append(page)
            if not args.check:
                open(path, "w", encoding="utf-8").write(new)
    if args.check and stale:
        print("Book navigation is stale; run python tools/book_nav.py:\n  " + "\n  ".join(stale))
        return 1
    print(f"{len(pages)} pages{', updated ' + str(len(stale)) if stale and not args.check else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
