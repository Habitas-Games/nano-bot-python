# v0.0.62 — Todo el sitio en español

- **The participant guide and *Learn to program* in Spanish**
  (`docs/es/participant_guide.html`, `docs/es/learn_to_program.html`). The
  code in them runs as it is, with Spanish comments; every game button and key
  is named in English with its meaning. **The whole website, the docs and the
  book are now in Spanish.**
- The Spanish menu, footer and website open the Spanish guide and *Aprende a
  programar*; the language switch on the English pages goes to their twins.
- The Spanish guide follows today's rules where the English text lags: AZN
  nodes grow back, every bot sees at least 2 cells, and a pure economy beats
  `example_combat` 2 times in 24 (20 in 24 with the reactive defence), as
  measured in the tutorial. It also lists `dose_every`, `regrow_every` and
  `max_quantity` in the API tables.
- The banner on Spanish pages now only says the game itself is in English.
- `tools/translations.py` tracks the two hand-written Spanish pages; the
  Spanish site tests cover all nine Spanish pages.
