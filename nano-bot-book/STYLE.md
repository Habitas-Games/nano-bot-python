# How this book is written

Rules for anyone writing or editing a chapter.

## The reader

About 10 years old and up, and new to programming. They read well but have
never seen code. Some are adults who feel they "aren't technical". Write so
that both feel the book is for them: never babyish, never showing off.

## Voice

- Talk to the reader as **you**. Short sentences. One idea per paragraph.
- Explain the idea in everyday words **first**, then give its name.
  ("You can give a value a name so you can use it again. That's a
  *variable*.")
- New words in *italics* the first time, then in **Words to know** at the end.
- Be honest about difficulty: "This one is tricky; everyone gets it wrong the
  first time." Never "simply", "just", "obviously" or "easy".
- Mistakes are normal and useful. Crashes are clues, not failures.
- Keep the story light: one or two sentences of the body and the mission per
  section, never a wall of lore.

## Code

- Every example is a real file in `code/chNN/` that the tests run. Never put
  code in a chapter that isn't in a file, except one-line snippets.
- Each file's docstring has, on their own lines:
  `Playground: <mission id>`, `Stars: <n>`, and
  `Run it:  ./run.sh --book nano-bot-book/code/chNN/<file>.py`.
- Only use Python the reader has met. A chapter may *preview* one thing
  ("you'll meet this properly in Chapter 7") but not lean on it.
- Short files. A beginner example fits on one screen.
- Names say what they mean: `nano_ai`, `goal`, `times_asked`. No `x1`, `tmp`.
- Comments explain *why* in plain words, aligned at the right when short.
- Bug hunts contain **exactly one** mistake, and the crash report's hint must
  point at it.

## Each chapter

1. Title and a one-line promise ("In this chapter you'll…").
2. A story beat.
3. The big idea, with a picture in words or a small diagram.
4. Code to run, then **Try it** changes (ask for a prediction before running).
5. A **Bug hunt**.
6. A **Challenge** (answer in Appendix D).
7. **What you learned** (3–6 bullets) and **Words to know**.

Boxes are written as block quotes with a bold label, so they survive any
format (screen, PDF, print):

> **Try it.** …
>
> **Bug hunt.** …
>
> **Challenge.** …
>
> **Big idea.** …
>
> **Heads up.** a common trap

## Facts

Everything about the game must match `docs/STRATEGY_API.md` and the Academy
missions. If the game changes, the tests in `tests/test_book.py` will say
which examples broke.
