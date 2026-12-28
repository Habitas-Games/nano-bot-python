# Appendix F · Writing code in VS Code
<!-- nav -->
[← E · For teachers and parents](e-teachers-and-parents.md) · [Contents](../README.md) · [G · The whole game →](g-the-whole-game.md)
<!-- /nav -->

The game's own editor is all you need for this book. But sooner or later
you'll want a **real code editor**: the kind professional programmers use
every day. The most popular one is **Visual Studio Code**, VS Code for
short. It's free, and nano-bot comes ready for it.

What you get:

- **Autocomplete.** Type `nano_ai.` and a list pops up with everything a
  bot has and can do, each with a one-line explanation. You don't have to
  remember anything.
- **Help on hover.** Rest the mouse on any name to read what it is, with
  an example.
- **Mistakes underlined before you run.** Spell `"NanoNedle"` or
  `bot.positon` and you get a red squiggle straight away.
- **F5 to play.** Press one key and the game opens on your code.
- **Breakpoints.** Stop your program in the middle of a turn and look at
  every variable. (More below.)

---

## Setting it up (once)

1. **Install VS Code** from [code.visualstudio.com](https://code.visualstudio.com/).
2. **Install nano-bot** as in Chapter 0, and start it once with `./run.sh`
   (on Windows: `run`) so it finishes setting itself up.
3. In VS Code: **File → Open Folder…** and choose the whole
   `nano-bot-python` folder (the folder, not a single file).
4. VS Code asks whether to install the **recommended extensions**
   (Python, Pylance, Python Debugger). Say **yes**. If it doesn't ask,
   open the Extensions panel (the four squares on the left), type
   `@recommended`, and install them.
5. Open any file in `nano-bot-book/code/`. At the bottom right, VS Code
   shows which Python it's using. It should mention `.venv`. If it
   doesn't, press **Ctrl+Shift+P**, type **Python: Select Interpreter**,
   and pick the one with `.venv` in it.

**Check it works:** in a book example, put the mouse over `NanoStrategy`.
A box should pop up explaining what it is.

---

## Opening a book example

With a book example open in VS Code, press **F5** and choose
**Open this book example on its playground**. The game opens on the
example's map, exactly like `./run.sh --book …`.

Now you can edit in **either** place:

- Change the code in VS Code and **save** (Ctrl+S). The game notices and
  loads your saved version. Press **Run** in the game to play it.
- Or keep editing in the game, as before.

> **Heads up.** Don't change the same file in both places at once. If
> you've typed something in the game **and** saved a different version in
> VS Code, the game warns you, and pressing Run in the game saves its
> version over the other one.

---

## Autocomplete: never memorise again

Type `nano_ai.` (with the dot) and wait a moment:

```
   nano_ai.▌
           ┌──────────────────────────────────────────────┐
           │ ⬡ azn          AZN it carries                │
           │ ⬡ build        NanoAI only: build a bot…     │
           │ ⬡ collect_from stand ON a node, take AZN     │
           │ ⬡ hp           health left                   │
           │ ⬡ move_to      walk towards a cell…          │
           │ ⬡ position     where it stands, (x, y)       │
           │ …                                            │
           └──────────────────────────────────────────────┘
```

Use the arrow keys and Enter to pick one. It works for `map_info.` too,
and even inside strings: type `bot.build("` and VS Code lists the bots
you can build.

**One rule** keeps autocomplete working: spell the method line exactly
like this, with these names:

```python
    def what_to_do_next(self, map_info, my_bots):
```

That's how VS Code knows `my_bots` is a list of bots, and so knows what
`my_bots[0].` can do.

---

## Snippets: whole pieces of code from a few letters

Type one of these in a `.py` file and press **Tab**:

| Type | You get |
|---|---|
| `nbstrategy` | a whole new strategy file, ready to fill in |
| `nbai` | find your NanoAI |
| `nbeach` | a loop over your bots of one type |
| `nbnearest` | the closest AZN node or Habitas Point |
| `nbbuild` | build a bot if you can afford it |
| `nbmemo` | remember something between turns |
| `nbmark` | draw a note on the arena |

Press Tab again to jump to the next blank to fill in.

---

## Breakpoints: freeze time

This is a superpower. Click just **left of a line number** and a red dot
appears: a *breakpoint*. Now press **F5**. When your program reaches that
line, everything **freezes**, and VS Code shows you the value of every
variable at that moment, in the **Run and Debug** panel on the left.

```
   12 │        nano_ai = my_bots[0]
 ● 13 │        target = ROUTE[self.stop]        ← paused here
   14 │
          VARIABLES
            self.stop = 2
            ROUTE = [(4, 2), (17, 2), (10, 8)]
            nano_ai = <NanoAI #0 at (17, 2)>
```

Press **F10** to run one line and freeze again, or **F5** to carry on to
the next time it reaches the breakpoint (the next turn). It's like
**What your code did**, but you can stop **anywhere**, even halfway
through a loop.

Try it on the Chapter 5 bug hunt: put a breakpoint on
`target = ROUTE[self.stop]` and watch `self.stop` climb… 0, 1, 2, 3.

> **Tip.** To stop only on a certain turn, right-click the red dot,
> choose **Edit Breakpoint**, and type a condition, like
> `map_info.turn == 50`.

The game normally gives your code 50 milliseconds per turn. While you're
debugging, that limit is switched off, so freezing never costs you a turn.

---

## Other ways to run

**Terminal → Run Task…** has ready-made jobs for your own strategies (in
`strategies/`):

- *play my strategy in the game*
- *quick match (text only)*: one match, prints the score
- *bench against every example*: your strategy against every other one,
  on every map (see Appendix G)

The full guide for grown-up programmers is
[`docs/VSCODE.md`](../../docs/VSCODE.md).

---

<!-- nav -->
[← E · For teachers and parents](e-teachers-and-parents.md) · [Contents](../README.md) · [G · The whole game →](g-the-whole-game.md)
<!-- /nav -->
