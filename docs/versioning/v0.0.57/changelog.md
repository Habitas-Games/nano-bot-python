# v0.0.57 — El libro en español: capítulos 6 a 9

- **Program the Swarm in Spanish, chapters 6–9** (the rest of Part 2):
  *Construir cosas*, *Ciclos*, *Crea tus propios comandos* and
  *¿Qué estoy haciendo?*. The Spanish book now runs from chapter 0 to 9 in
  Spanish; chapter 9 leads on to the English chapter 10.
- **16 more Spanish examples** (12 chapter examples and the answers to the
  four challenges), with the same lines as their English twins. The Spanish
  toolkit is `distancia`, `mas_cercano`, `buscar`, `casilla_libre_junto_a`
  and `plantar_aguja`; the collector's jobs are `"recolectando"` and
  `"entregando"`.
- **Spanish pictures for chapters 3, 6, 7 and 9**: the movement route, the
  cells you can build from, every point marked with its distance, and the
  collector's two jobs, with Spanish labels and Spanish bot speech.
- The Spanish website, *Empieza aquí* and the English book's README now say
  chapters 0 to 9 are translated.

## Fixed
- `tools/book_nav.py`: a page whose nav bars were still empty lost
  everything between its top and bottom bar when the bars were filled in. An
  empty bar is now just an empty bar (with a test).
