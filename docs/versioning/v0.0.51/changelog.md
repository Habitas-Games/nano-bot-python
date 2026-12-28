# v0.0.51 — Program the Swarm, complete

- **Chapters 14–19 written** (Part 4, *The real match*). The book is now
  whole, from a first order to a full strategy:
  - **14 · The other team:** raiders, focus fire, priorities in order, and
    why where the NanoAI stands matters more than which raider you shoot
    (measured).
  - **15 · Your first full strategy:** a plan in plain words, your own
    methods, building one piece at a time, and knobs. It beats the example
    strategy on Marrow Junction by 66%.
  - **16 · Bugs are clues:** a strategy that runs without errors and loses,
    solved like a detective with `say`, `mark`, `print` and *What your code
    did*. The culprit: collectors chasing nodes with 1 AZN in them.
  - **17 · Is it better? Prove it.:** the test bench, changing one thing at
    a time, and real numbers showing that one match can mislead and a good
    guess can be wrong.
  - **18 · The living body:** doses and regrowth, sums about the future,
    choosing from where a bot is now, and a plan that fits the map.
  - **19 · Where next?:** a class of your own, reading other people's code,
    and what to learn next.
- **Appendix A** (Python cheat sheet), **Appendix C** (every word, A to Z,
  with its chapter) and **Appendix E** (for teachers and parents: sessions,
  sticking points, pair programming, a class tournament). Appendix D now
  answers every chapter, with measured results.
- **A book playground on Starved Marrow** for Chapter 18: a real match
  against the example strategy, opened with `Playground: book_starved_marrow`.
  It isn't listed in the Academy; book mode shows "BOOK PLAYGROUND".
- A misspelt `map_info.dose_every` or `regrow_every` now gets a "did you
  mean" hint.
- 80 example files in the book, all checked by `tests/test_book.py`.
