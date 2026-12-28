# Chapter 0 · Before you start
<!-- nav -->
[Contents](../README.md) · [1 · Your first order →](01-your-first-order.md)
<!-- /nav -->

*In this chapter you'll find out what a program is, get nano-bot running on
your computer, and learn how to use this book.*

---

## Somewhere inside a patient…

…a treatment is failing. The medicine that would fix it, called **AZN**, has
to be carried by hand, molecule by molecule, to tiny spots deep in the body.

Something has to carry it. That something is a swarm of robots smaller than
a blood cell: **nanobots**.

There's a catch. The bots are so small and so fast that nobody can steer
them. By the time you pressed a key, the whole mission would be over. So
instead of driving them, you write their instructions **before** they go in,
and then you let go.

Writing those instructions is called **programming**. That's what this book
is about.

---

## What is a program?

A *program* is a list of instructions for a computer, written down so
precisely that the computer can follow them with no help.

You already follow programs. A recipe is one:

```
1. Crack two eggs into a bowl.
2. Beat them with a fork.
3. If you like it salty, add a pinch of salt.
4. Cook until they stop being runny.
```

Look at what's in there:

- **Steps in order.** First crack, then beat.
- **A decision.** Step 3 only happens *if* something is true.
- **Repeating.** Step 4 means "check, cook a bit more, check again…" until it's done.

Every program in the world is made from those same few ideas. By the end of
this book you'll have used all of them, plus a few more, to run a whole
swarm.

There's one big difference between you and a computer. If a recipe says
"crack two eggs into a bowl", you won't put the shells in too. A computer
would, if that's what the instructions said. Computers do **exactly** what
they're told, nothing more and nothing less. That's what makes programming
a puzzle, and why it feels so good when your program works.

> **Big idea.** A computer never guesses what you meant. Most of programming
> is saying what you mean, clearly enough that a machine can't get it wrong.

---

## The language: Python

People write programs in *programming languages*. They're much simpler
than English, with a few words and very strict rules about punctuation.

This book uses **Python**. It's one of the most popular languages in the
world: scientists use it, game makers use it, and so do companies like
NASA, Google and Netflix. Everything you learn here works far beyond
nano-bot.

Here's a line of Python you'll write in the next chapter:

```python
nano_ai.move_to((16, 3))
```

It means "nano_ai, move to the spot at 16 across and 3 down". Don't worry
about the brackets yet. By the end of Chapter 1 you'll know exactly what
every symbol in it does.

---

## Getting nano-bot

You need a computer running Linux, macOS or Windows, with **Python 3.12 or
newer**. If you're not sure, ask a grown-up or a teacher to help with this
part. You only do it once.

**1. Get Python.** On macOS and Windows, download it from
[python.org](https://www.python.org/downloads/). On Windows, tick
**Add python.exe to PATH** on the installer's first screen. On Linux,
it's almost always there already.

**2. Download nano-bot.** Go to
[github.com/Habitas-Games/nano-bot-python](https://github.com/Habitas-Games/nano-bot-python),
press the green **Code** button, then **Download ZIP**. Unzip it somewhere
easy to find, like your home folder or Documents.
(If you know `git`, run `git clone` with that address instead.)

**3. Open a terminal in that folder.** A *terminal* is a window where you
type commands instead of clicking.

- **Linux:** right-click inside the folder → *Open in Terminal*.
- **macOS:** open the *Terminal* app, type `cd ` (with a space), drag the
  folder onto the window, and press Enter.
- **Windows:** open the folder, click the address bar, type `cmd`, press Enter.

**4. Start the game.**

On Linux or macOS type:

```bash
./run.sh
```

On Windows type:

```bat
run
```

The first time, it spends a minute or two setting itself up. Then the game
opens. After that it starts straight away.

> **Heads up.** Every command in this book comes in two lines: the one
> marked `# Linux, macOS` starts with `./run.sh`, the one marked `# Windows`
> starts with `run`. Type only the line for your computer, without the
> `#` part.
>
> (If your Windows terminal is *PowerShell*, the one VS Code opens, type
> `.\run` instead of `run`.)

When you see the main menu, you're ready.

---

## Opening the book's examples

Every example in this book is a real file in the folder
`nano-bot-book/code`. You open one in the game with one command.
Try this one now, from the nano-bot folder:

```bash
./run.sh --book nano-bot-book/code/ch01/talking_bot.py   # Linux, macOS
run --book nano-bot-book/code/ch01/talking_bot.py        # Windows
```

You'll see this screen:

![The book example screen, numbered](../images/app-tour.png)

1. **Your code.** The example file. You can change it right there.
2. **Run** (or **Ctrl+Enter**) plays the mission with your code.
3. The **mission card** lists the goals. The main goal gives you 1 star;
   each bonus goal gives one more.
4. The **arena**, a small part of the body seen from above. Your bots
   move here.
5. The **Toolbox** lists every command and fact you can use, with a short
   explanation. Click one to type it into your code.
6. **What your code did** shows, turn by turn, the order every bot got,
   and explains crashes in plain words.
7. The **play bar**: play, pause, step one turn, change the speed, and
   drag along the timeline to any turn.

Nothing moves yet. That's on purpose: your code only runs when **you**
say so. Press **Run**. The bot walks to the glowing
cell, says something, and you get three stars.

That's the whole loop of this book:

1. **Read** the code.
2. **Predict** what it will do.
3. **Run** it.
4. **Change** something and run it again.

The second step matters most. Before you press Run, say out loud (or
write down) what you think will happen. When you're right, you've
understood it. When you're wrong, you've just found the exact thing to
learn next. Either way you win.

---

## How to use this book

Each chapter teaches **one** idea and uses it straight away. You'll see
some boxes again and again:

> **Try it.** A small change to make right now. Predict first, then run.

> **Bug hunt.** A file with exactly one mistake in it. Run it, read the
> crash report, and fix it. Finding bugs is a real programmer's everyday job,
> and the best way to learn.

> **Challenge.** Something bigger to do on your own. There's an answer at
> the back of the book, but try for real before you peek.

> **Heads up.** A trap that catches almost everyone. Now it won't catch you.

At the end of each chapter, **What you learned** sums it up and **Words
to know** lists the new words.

Go at your own speed. Some chapters take twenty minutes, some take an
afternoon. If something doesn't make sense, run the example again, change
one small thing, and watch what happens. The game is patient. It will run
your code a thousand times without getting bored.

> **For grown-ups helping.** You don't need to know how to program to help.
> The most useful thing you can do is ask "what do you think will happen?"
> before each run, and "why do you think it did that?" after. Appendix E
> has more.

---

## What you learned

- A **program** is a list of exact instructions for a computer.
- Computers do exactly what they're told, never what you *meant*.
- This book uses **Python**, a real language used all over the world.
- `./run.sh --book <file>` (Windows: `run --book <file>`) opens an example; **Run** (Ctrl+Enter) plays it.
- Read → predict → run → change. Predicting is where the learning happens.

## Words to know

- **program**: a list of instructions a computer can follow on its own.
- **programming language**: a strict, simple language for writing programs. Python is one.
- **terminal**: a window where you type commands.
- **nanobot**: one of your tiny robots.
- **AZN**: the medicine your bots carry.

**Next:** [your first order. →](01-your-first-order.md)

---

<!-- nav -->
[Contents](../README.md) · [1 · Your first order →](01-your-first-order.md)
<!-- /nav -->
