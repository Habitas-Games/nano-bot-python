# v0.0.50 — Program the Swarm, Part 3

- **Chapters 10–13 written** (Part 3, *A whole team*), on Academy maps 6–9:
  - **10 · Many bots at once:** list comprehensions, bot ids, and
    dictionaries, so that three collectors each keep their own job and
    their own node. A "one job for everybody" version shows why
    (100 AZN on turn 132 instead of 75).
  - **11 · Choosing from what's left:** a fresh list of free points every
    turn, checking before choosing, and `in`. A farthest-first NanoAI that
    chooses again every turn gets stuck stepping back and forth; remembering
    its choice in `self` fixes it.
  - **12 · Watch out!:** reading `map_info.hazards`, danger first, and
    the NanoAI as a lookout: collectors only see 2 cells, but what any bot
    sees, all your bots know.
  - **13 · Into the fog:** searching a fogged map with a zig-zag route
    built by `range` and `append`, remembering what you found, and why rows
    too far apart never find the rival.
- Each chapter has a picture drawn from the game, *Try it* changes measured
  in Appendix D, a bug hunt and a challenge with a tested answer.
- **Clearer crash hints for dictionaries:** a missing key that is a number
  (like a bot's id) now suggests `.get(key, default)`; a misspelt key names
  the right ones; a dot on a dictionary mentions hazards as well as enemies.
- Appendix B says who sees how far, and that your bots share what they see.
- The book's writer notes and image tool stay with the authors and are no
  longer part of the download.
- 56 example files in the book, all checked by `tests/test_book.py`.
