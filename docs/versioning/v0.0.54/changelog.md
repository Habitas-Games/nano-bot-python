# v0.0.54 — Windows, too

- **`run.bat`**, the Windows twin of `run.sh`: type `run` in the
  nano-bot folder. The first time it creates the virtual environment and
  installs what the game needs; after that it starts straight away, and it
  rebuilds the environment if a Python upgrade breaks it. Options pass
  through, so `./run.sh --book …` is `run --book …` on Windows. If Python
  is missing it says where to get it.
- **The book works on Windows from start to finish.** Chapter 0 now starts
  the game with `run` instead of four commands and an `activate` you had
  to repeat in every new window, and says to tick *Add python.exe to PATH*
  when installing Python. The bench and tournament commands give their
  Windows form (`.venv\Scripts\python …`, which needs no activating), and
  copying the starter strategy shows `copy` next to `cp`.
- The README, landing page, Start here, the participant guide, Learn to
  program and the VS Code guide give the Windows command next to the
  Linux one.
- **VS Code tasks work on Windows** (they used the Linux path to Python).
- **Tests on Windows, automatically.** A GitHub Actions workflow
  (`.github/workflows/tests.yml`) runs on every push: it starts the game
  from scratch with `run.bat` on Windows (and `run.sh` on Linux), then the
  whole test suite, on Python 3.12 and 3.14.
- **Windows fixes found by the new workflow:**
  - The Academy and the match screen crashed on Windows when the game and
    your mission file were on different drives (say the game on D:, your
    files on C:): they tried to show the file's path relative to the game
    folder, which Windows can't do across drives. Paths now fall back to
    the full path, always written with "/".
  - Every map, replay, Academy file, book example and setting is now read
    and written as UTF-8. Before Python 3.15, Windows otherwise uses its
    old cp1252 encoding, so `run --book` on a book example with "·" in it
    could crash. A test now checks every file the game opens.
  - The book's page navigation is written with "/" links on every system.

### Windows line next to every book command
- Every `./run.sh` command in the book (README, chapters, appendices) now has its
  Windows twin right under it, marked `# Linux, macOS` / `# Windows`, so a reader who
  opens any page first never meets a Linux-only command.
- Every example file's header says `Windows: run --book …` under `Run it:`.
- Chapter 0's "Heads up" explains the two-line format; a test fails if a command
  appears without its Windows line.
