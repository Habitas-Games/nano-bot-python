# Appendix E · For teachers and parents
<!-- nav -->
[← D · Answers](d-answers.md) · [Contents](../README.md) · [F · Writing code in VS Code →](f-vs-code.md)
<!-- /nav -->

This appendix is for the adult in the room. You don't need to know how to
program to use this book with a learner. You need to be curious alongside
them, and to resist giving answers too fast.

## What the book is

Twenty chapters that teach Python from nothing, about one idea each.
Every idea is used straight away on a small map in nano-bot's Academy,
where the learner's code drives a swarm of tiny robots. Every chapter
ends with a **bug hunt** (a file with exactly one mistake) and a
**challenge**, with answers in Appendix D.

| Part | Chapters | What learners can do at the end |
|---|---|---|
| 1 · Hello, swarm | 0–4 | Give orders, use variables and maths, understand that code runs every turn, make decisions with `if` |
| 2 · Thinking ahead | 5–9 | Use lists and loops, write functions, keep state between turns |
| 3 · A whole team | 10–13 | Manage many bots with dictionaries, react to a changing world, search |
| 4 · The real match | 14–19 | Write, debug, measure and improve a full strategy; write a class |

**Ages.** Written for about 10 and up. Younger children do well with an
adult reading alongside; older teenagers and adults can go faster. The
book never talks down, so adult beginners are welcome too.

## Getting ready

- **One computer per learner, or per pair.** Pairs work very well (see
  below). nano-bot runs on Windows, macOS and Linux; Chapter 0 has the
  install steps. Try it yourself the day before.
- **Every example opens with one command**, written at the top of its
  file and in the chapter: `./run.sh --book nano-bot-book/code/ch01/first_order.py`.
  It opens on its map with the goals showing. Book examples never change
  a learner's own Academy files or progress, so nothing can be "broken".
- **VS Code is optional.** The game has its own editor. Appendix F sets up
  VS Code for older learners who want autocomplete.

## A session

Most chapters fit one session of 45 to 60 minutes. Chapters 9, 15, 16
and 17 are bigger: plan two sessions for each.

1. **Story beat (2 min).** Read the opening together. What's the mission?
2. **The idea (10 min).** Read the big idea. Ask the learner to explain it
   back in their own words, or to a toy, a sibling, or you.
3. **Run, then predict (20 min).** Run the example. For every *Try it*,
   **ask for a prediction before they press Run**. Write it down. This is
   the single most useful habit in the book.
4. **Bug hunt (10 min).** Let them struggle a little. The crash report's
   hint usually points straight at the problem.
5. **Challenge (the rest, or homework).** It's fine not to finish.
6. **Recap (3 min).** Read *What you learned* aloud. Which one surprised
   you?

## What to look for

**Good signs** (praise these out loud):

- They predict before they run, and say "oh, I was wrong because…".
- They read the crash report before changing anything.
- They change **one** thing at a time.
- They add a `say` or a `print` to find out what's happening.
- They explain an idea using their own words, not the book's.

**Common sticking points**, and what helps:

| Where | What happens | What helps |
|---|---|---|
| Ch 1 | `move_to(16, 3)` instead of `move_to((16, 3))` | "A position is **one** thing: a pair in its own brackets." |
| Ch 3 | Expecting code to run once, top to bottom | Step one turn at a time with **→** and watch the same code run again. |
| Ch 4 | `=` (store) and `==` (ask) | Read them aloud: "becomes" and "is it equal to?" |
| Ch 5 | Lists start at 0 | Count the items on fingers starting from 0. |
| Ch 7 | `return` or decisions inside the loop by mistake | Point at the indentation: "Is this line inside the loop, or after it?" |
| Ch 9 | Why remember a state? | Act it out: one person is the collector, halfway, holding 10 AZN. Which way now? |
| Ch 10 | Dictionaries | A real dictionary: look up a word, find its meaning. |
| Ch 16 | Changing things at random | "What did you expect? What happened? What clue would tell you why?" |
| Ch 17 | "It won, so it's better" | "Once? Against whom? Let's ask the bench." |

**Don't** fix their code for them. Ask a question instead: *"What does
the crash report say?"*, *"What did you think that line would do?"*,
*"Can you make the bot say what it's thinking?"*

## Working in pairs

Pair programming is how many professional programmers work. One learner
is the **driver** (hands on the keyboard), the other the **navigator**
(reads the book, spots typos, asks "why?"). Swap every bug hunt, or every
15 minutes. It halves the frustration and doubles the talking, which is
where the learning happens.

## Checking progress

- **Stars.** Every example and mission shows its stars. The tests that
  come with the book check that every example earns exactly the stars
  the chapter promises, so if a learner's copy earns fewer, something
  changed.
- **Bug hunts** show whether a learner can read an error. Ask them to
  explain the fix, not just make it.
- **Challenges** show whether they can use an idea on their own.
- **Chapter 15** is a good end-of-course project: a full strategy that
  wins a real match.

## A class tournament

The best ending to a course is a tournament. Every learner (or pair)
puts their strategy file in the `strategies/` folder, and the game plays
everyone against everyone. Appendix G explains how, in the game and for
a class. Some tips:

- Give a deadline a week ahead, and a "practice bench" day before it
  (Chapter 17), so everyone can test against the examples first.
- Show the final on a projector, and watch two or three matches together.
  Ask the winners to explain one idea from their code.
- Celebrate more than the winner: the cleverest idea, the best comeback,
  the best-explained code, the funniest bubbles.

## Questions to talk about

- Chapter 3: *Your code runs again and again. Where else do things work
  in turns?* (Board games, traffic lights, a heartbeat.)
- Chapter 9: *What other things remember what they were doing?* (A
  washing machine, a video game enemy, you in the middle of a sentence.)
- Chapter 12: *Why can't a collector see the cell that's about to hit
  it? What do real teams do about that?*
- Chapter 17: *When have you believed something after seeing it only
  once? How could you test it properly?*
- Chapter 18: *What in your life grows back slowly if you use it up?*
- Chapter 19: *What would you build next, if you could build anything?*

---

<!-- nav -->
[← D · Answers](d-answers.md) · [Contents](../README.md) · [F · Writing code in VS Code →](f-vs-code.md)
<!-- /nav -->
