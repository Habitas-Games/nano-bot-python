# v0.0.53 — Turn the page

- **The book has page navigation.** Every chapter and appendix has a
  "← previous · Contents · next →" bar at the top and the bottom, and the
  "Next: …" line at the end of a chapter is now a link. Before, the only
  way on was back through the contents page. `tools/book_nav.py` writes
  the bars from the contents order, and the book tests fail if one is
  missing or out of date.
- **A new front page for the book**: what it is, who it's for (people new
  to code, programmers who want a fun challenge and can skip to Part 4,
  and teachers), and what's inside.
- **The book is on the landing page**: a "Program the Swarm" section with a
  screenshot and a path for each kind of reader, a "Book" link in the menu
  and footer, and a "The free book" button at the top.
