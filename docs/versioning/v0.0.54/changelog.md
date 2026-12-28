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
