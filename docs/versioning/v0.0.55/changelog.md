# v0.0.55 — En español

The first step of a Spanish version (standard Latin American Spanish, *tú*).
The game's names (Habitas Points, AZN, NanoAI, the map names) and the Python
commands stay in English, as they appear on screen.

- **Spanish landing page** at `es/index.html` (`/es/` on the website): every
  section of the English one, translated. Where it points to a page that isn't
  translated yet (the briefing, the tutorial, the guide, the book) it says
  "(en inglés)".
- **«Empieza aquí»**, the Spanish *Start here* (`docs/es/START_HERE.md`,
  built to `docs/es/start_here.html` like every other doc page).
- **Language switch in the menu of every page.** English pages show
  *🌐 Español*, Spanish pages *🌐 English*; it opens the same page in the other
  language when it exists, or that language's home. The Spanish pages have
  their own Spanish menu and footer, and a note saying which pages are
  translated so far.
- **Translations know what they were translated from.** Each Spanish file
  names its English source and a fingerprint of it.
  `python tools/translations.py` lists every translation as `ok` or `stale`
  (the English changed since), and `--stamp FILE` records that a translation
  has caught up.
- The landing page's styles moved to `assets/landing.css`, shared by both
  languages so they can't drift apart. On phones, the menu takes fewer rows.
- New tests (`tests/test_spanish.py`): Spanish pages say `lang="es"`, every
  link and image on them exists, they share one menu, every page can switch
  language to its twin, the Spanish landing has the same sections as the
  English one, and every translation names its source.
- **One Python version everywhere: 3.10 or newer.** The book said 3.12 while
  the README and website said 3.10. The code needs nothing newer than 3.10, and
  the automatic tests now run on Python 3.10 as well as 3.12 and 3.14, on
  Windows and Linux, so the claim is checked on every push.
