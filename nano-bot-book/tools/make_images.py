"""Make the book's pictures from the real game.

    .venv/bin/python nano-bot-book/tools/make_images.py

Every picture is drawn by the game itself (the same screens a reader sees),
then labelled: coordinates, turn numbers, arrows. Run it again after the game
changes and the pictures follow. Nothing here touches your academy/ files,
your Academy progress, your settings or your replays.
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

BOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BOOK)
OUT = os.path.join(BOOK, "images")
sys.path.insert(0, ROOT)
os.chdir(ROOT)

SCRATCH = tempfile.mkdtemp(prefix="nanobot-book-")
from nanobot.core import user_prefs  # noqa: E402

user_prefs.PREFS_PATH = os.path.join(SCRATCH, "prefs.json")
from nanobot.academy import missions  # noqa: E402

missions.WORK_DIR = os.path.join(SCRATCH, "academy")
import nanobot.ui.playback.playback_viewer as pv  # noqa: E402

pv.REPLAYS_DIR = os.path.join(SCRATCH, "replays")

import pygame  # noqa: E402

import main  # noqa: E402
from nanobot.ui import theme as T  # noqa: E402

CYAN = (64, 214, 255)
AMBER = (255, 170, 60)
WHITE = (240, 240, 245)
YELLOW = (255, 214, 90)
INK = (16, 14, 22)

pygame.display.set_mode((1280, 800))
APP = main.App()
BIG = (2600, 1500)          # an off-screen window, so the arena is drawn large
_SURF = {}


def code(rel: str) -> str:
    return os.path.join(BOOK, "code", rel)


# ------------------------------------------------------------------ the game

def open_example(rel: str, size=BIG):
    """A book example in book mode. size=BIG gives a large arena for crops;
    APP's own 1280x800 screen shows the whole window as a reader sees it."""
    if size is None:
        APP.open_book_example(missions.book_mission(code(rel)))
        v = APP.playback
    else:
        v = pv.PlaybackViewer(size, mission=missions.book_mission(code(rel)))
    pump(v, 30)
    return v


def pump(v, n: int):
    for _ in range(n):
        v.update(1 / 60)
        time.sleep(0.003)


def run(v):
    """Press Run and wait for the match to finish computing."""
    v.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=pygame.KMOD_CTRL,
                                      unicode="\r", scancode=0))
    t0 = time.time()
    while (v._preview or v.mission_tracker is None) and time.time() - t0 < 60:
        pump(v, 10)
    pump(v, 10)
    v._set_playing(False)
    v._result_dismissed = True


def frame_at(v, turn: int):
    """Show the arena at this turn (frames[0] is turn 1)."""
    v._set_playing(False)
    v._jump_to(max(0, min(turn, len(v.log.frames)) - 1))
    v._result_dismissed = True
    pump(v, 2)


def screen(v) -> pygame.Surface:
    size = tuple(v.screen_size)
    if size == APP.screen.get_size():
        surf = APP.screen
    else:
        surf = _SURF.setdefault(size, pygame.Surface(size))
    v.draw(surf)
    if surf is not APP.screen:       # crops show the arena only, not the side panels
        c = v.canvas_rect
        for r in (pygame.Rect(0, 0, c.x, size[1]), pygame.Rect(c.right, 0, size[0] - c.right, size[1]),
                  pygame.Rect(0, 0, size[0], c.y), pygame.Rect(0, c.bottom, size[0], size[1] - c.bottom)):
            surf.fill(INK, r)
    return surf


def cell_center(v, cell):
    ox, oy = v._origin()
    cs = v._cs()
    return (ox + cell[0] * cs + cs / 2, oy + cell[1] * cs + cs / 2)


def map_rect(v, pad: int = 46) -> pygame.Rect:
    ox, oy = v._origin()
    cs = v._cs()
    r = pygame.Rect(int(ox), int(oy), int(v.map.width * cs), int(v.map.height * cs))
    return r.inflate(pad * 2, pad * 2).clip(pygame.Rect((0, 0), v.screen_size))


def bots_at(v, turn: int, owner: int = 0):
    frame = v.log.frames[min(turn, len(v.log.frames)) - 1]
    return [b for b in frame["bots"] if b["owner"] == owner and b["alive"]]


def save(surf: pygame.Surface, rect: pygame.Rect | None, name: str):
    os.makedirs(OUT, exist_ok=True)
    img = surf.subsurface(rect).copy() if rect else surf.copy()
    pygame.image.save(img, os.path.join(OUT, name))
    print("  ", name, img.get_size())


# ------------------------------------------------------------------ drawing

def label(surf, text, pos, size=15, color=WHITE, anchor="center", box=True):
    font = T.font(size, bold=True)
    img = font.render(text, True, color)
    r = img.get_rect(**{anchor: (int(pos[0]), int(pos[1]))})
    if box:
        bg = r.inflate(12, 6)
        pygame.draw.rect(surf, INK, bg, border_radius=6)
        pygame.draw.rect(surf, color, bg, width=1, border_radius=6)
    surf.blit(img, r)
    return r


def badge(surf, n, pos, color=YELLOW):
    pygame.draw.circle(surf, INK, pos, 17)
    pygame.draw.circle(surf, color, pos, 17, width=3)
    img = T.font(18, bold=True).render(str(n), True, color)
    surf.blit(img, img.get_rect(center=pos))


def arrow(surf, a, b, color=YELLOW, width=4):
    pygame.draw.line(surf, color, a, b, width)
    import math
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for d in (2.6, -2.6):
        tip = (b[0] + 16 * math.cos(ang + d), b[1] + 16 * math.sin(ang + d))
        pygame.draw.line(surf, color, b, tip, width)


def big(v, k=0.32) -> int:
    """A font size that reads well at this zoom."""
    return max(14, int(v._cs() * k))


def gridlines(surf, v):
    """Faint squared-paper lines over every cell."""
    cs = v._cs()
    ox, oy = v._origin()
    line = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    for x in range(v.map.width + 1):
        pygame.draw.line(line, (255, 255, 255, 60), (ox + x * cs, oy), (ox + x * cs, oy + v.map.height * cs), 1)
    for y in range(v.map.height + 1):
        pygame.draw.line(line, (255, 255, 255, 60), (ox, oy + y * cs), (ox + v.map.width * cs, oy + y * cs), 1)
    surf.blit(line, (0, 0))


def coords(surf, v, every: int = 1):
    """x numbers along the top of the map, y numbers down the left."""
    cs = v._cs()
    ox, oy = v._origin()
    size = big(v)
    for x in range(0, v.map.width, every):
        label(surf, str(x), (ox + x * cs + cs / 2, oy - cs * 0.4), size=size, color=CYAN, box=False)
    for y in range(0, v.map.height, every):
        label(surf, str(y), (ox - cs * 0.4, oy + y * cs + cs / 2), size=size, color=AMBER, box=False)
    label(surf, "x", (ox + v.map.width * cs + cs * 0.3, oy - cs * 0.4), size=size, color=CYAN, box=False)
    label(surf, "y", (ox - cs * 0.4, oy + v.map.height * cs + cs * 0.4), size=size, color=AMBER, box=False)


def hstack(images, gap=16, bg=INK):
    w = sum(i.get_width() for i in images) + gap * (len(images) - 1)
    h = max(i.get_height() for i in images)
    out = pygame.Surface((w, h))
    out.fill(bg)
    x = 0
    for i in images:
        out.blit(i, (x, 0))
        x += i.get_width() + gap
    return out


# ------------------------------------------------------------------ pictures

def app_tour():
    """Chapter 0: the screen a book example opens on, numbered."""
    v = open_example("ch01/talking_bot.py", size=None)
    s = screen(v)
    badge(s, 1, (440, 300))                                   # your code
    badge(s, 2, (372, 122))                                   # Run
    badge(s, 3, (890, 92))                                    # mission card
    badge(s, 4, (v.canvas_rect.centerx, map_rect(v, 0).bottom + 40))  # arena
    badge(s, 5, (1110, 82))                                   # toolbox
    badge(s, 6, (440, 527))                                   # what your code did
    badge(s, 7, (520, 768))                                   # play bar and timeline
    save(s, None, "app-tour.png")


def grid_hello():
    """Chapter 1: Hello, bot with its coordinates."""
    v = open_example("ch01/first_order.py")
    s = screen(v)              # before Run: the bot is where it starts
    gridlines(s, v)
    coords(s, v)
    a = cell_center(v, (2, 3))
    g = cell_center(v, (16, 3))
    cs = v._cs()
    label(s, "NanoAI (2, 3)", (a[0], a[1] + cs * 1.1), size=big(v), color=CYAN)
    label(s, "goal (16, 3)", (g[0], g[1] + cs * 1.1), size=big(v), color=YELLOW)
    label(s, "bone: nothing can walk here", (v._origin()[0] + cs * 7, v._origin()[1] + cs * 7.5),
          size=big(v), color=WHITE)
    save(s, map_rect(v, int(cs)), "ch01-grid.png")


def crash_report():
    """Chapter 1: the bug hunt's red line and crash report."""
    v = open_example("ch01/bug_hunt.py", size=None)
    run(v)
    frame_at(v, 2)
    s = screen(v)
    save(s, pygame.Rect(0, 62, v.canvas_rect.x, 640), "ch01-crash-report.png")


def turns_filmstrip():
    """Chapter 3: the same code, asked again every turn."""
    v = open_example("ch03/every_turn.py")
    run(v)
    shots = []
    for turn in (1, 5, 10):
        frame_at(v, turn)
        s = screen(v)
        r = map_rect(v, 10)
        r = pygame.Rect(r.x, r.y, r.width * 2 // 3, r.height)
        img = s.subsurface(r).copy()
        label(img, f"turn {turn}", (img.get_width() // 2, 40), size=big(v, 0.45), color=YELLOW)
        shots.append(img)
    save(hstack(shots), None, "ch03-every-turn.png")


def movement():
    """Chapter 3: how a bot moves: one step a turn, around bone, no diagonals."""
    v = open_example("ch05/route.py")
    run(v)
    last = 0
    for i, f in enumerate(v.log.frames):
        if [b for b in f["bots"] if b["owner"] == 0][0]["pos"] == [10, 8]:
            last = i + 1
            break
    frame_at(v, last)
    s = screen(v)
    trail = [tuple([b for b in f["bots"] if b["owner"] == 0][0]["pos"]) for f in v.log.frames[:last]]
    pts = [cell_center(v, c) for c in trail]
    for a, b in zip(pts, pts[1:]):
        pygame.draw.line(s, YELLOW, a, b, 3)
    seen = set()
    for turn, c in enumerate(trail, start=1):
        if c in seen:
            continue
        seen.add(c)
        p = cell_center(v, c)
        pygame.draw.circle(s, YELLOW, (int(p[0]), int(p[1])), 4)
        if turn == 1 or turn % 10 == 0 or turn == len(trail):
            label(s, str(turn), (p[0], p[1] - v._cs() * 0.5), size=big(v, 0.28), color=YELLOW)
    save(s, map_rect(v), "ch03-movement.png")


def build_next_to():
    """Chapter 6: build from one step away. Steps to the point on each cell."""
    v = open_example("ch06/plant.py")
    run(v)
    frame_at(v, 1)
    s = screen(v)
    point = (15, 4)
    cs = v._cs()
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            c = (point[0] + dx, point[1] + dy)
            d = abs(dx) + abs(dy)
            if d > 3 or not (0 < c[0] < v.map.width - 1 and 0 < c[1] < v.map.height - 1):
                continue
            p = cell_center(v, c)
            col = (90, 230, 120) if d == 1 else (WHITE if d else YELLOW)
            if d == 1:
                rect = pygame.Rect(0, 0, cs - 4, cs - 4)
                rect.center = (int(p[0]), int(p[1]))
                pygame.draw.rect(s, col, rect, width=3, border_radius=4)
            if d:
                label(s, str(d), p, size=big(v, 0.36), color=col, box=False)
    p = cell_center(v, point)
    label(s, "build from a green cell: 1 step away", (p[0], p[1] - cs * 3.9), size=big(v, 0.3),
          color=(90, 230, 120))
    a = cell_center(v, (2, 4))
    label(s, "NanoAI", (a[0], a[1] + cs * 1.0), size=big(v, 0.3), color=CYAN)
    label(s, "Habitas Point", (p[0], p[1] + cs * 4.0), size=big(v, 0.3), color=YELLOW)
    save(s, map_rect(v), "ch06-build-next-to.png")


def distances():
    """Chapter 7: the loop marks every point with its distance."""
    v = open_example("ch07/mark_them_all.py")
    run(v)
    frame_at(v, 1)
    s = screen(v)
    here = bots_at(v, 1)[0]["pos"]
    cs = v._cs()
    for c in v.map.habitas_points:          # (x, y) of every point
        d = abs(c[0] - here[0]) + abs(c[1] - here[1])
        p = cell_center(v, c)
        label(s, f"{d} steps", (p[0], p[1] + cs * 0.95), size=big(v, 0.3), color=YELLOW)
    save(s, map_rect(v), "ch07-mark-them-all.png")


def carry_loop():
    """Chapter 9: the collector's two jobs."""
    v = open_example("ch09/carry.py")
    run(v)
    node, point = (15, 5), (8, 3)
    turn = 80
    for i, f in enumerate(v.log.frames):         # the collector halfway home with a full load
        col = [b for b in f["bots"] if b["owner"] == 0 and b["type"] == "NanoCollector"]
        if i > 60 and col and col[0]["azn"] == 20 and col[0]["pos"][0] == 12:
            turn = i + 1
            break
    frame_at(v, turn)
    s = screen(v)
    cs = v._cs()
    size = big(v, 0.28)
    n, p = cell_center(v, node), cell_center(v, point)
    for b in bots_at(v, turn):
        c = cell_center(v, b["pos"])
        name = {"NanoAI": "NanoAI", "NanoCollector": f"collector ({b['azn']} AZN)"}.get(b["type"])
        if name:
            label(s, name, (c[0], c[1] - cs * 0.9), size=size, color=CYAN)
    label(s, "needle (NanoAI parked on it)", (p[0], p[1] + cs * 0.95), size=size, color=YELLOW)
    label(s, "AZN node", (n[0], n[1] + cs * 0.95), size=size, color=YELLOW)
    y1, y2 = p[1] - cs * 2.0, n[1] + cs * 2.0
    arrow(s, (p[0], y1), (n[0], y1), color=CYAN)
    arrow(s, (n[0], y2), (p[0], y2), color=AMBER)
    label(s, "collecting: go to the node, collect until full (20)", ((n[0] + p[0]) / 2, y1 - cs * 0.45),
          size=size, color=CYAN)
    label(s, "delivering: go to the needle, transfer until empty", ((n[0] + p[0]) / 2, y2 + cs * 0.45),
          size=size, color=AMBER)
    save(s, map_rect(v, int(cs * 0.5)), "ch09-two-jobs.png")


def copy_game_art():
    shutil.copy(os.path.join(ROOT, "assets", "roster.png"), os.path.join(OUT, "bots-roster.png"))
    for name in ("match", "tournament"):
        shutil.copy(os.path.join(ROOT, "assets", "screens", f"{name}.jpg"), os.path.join(OUT, f"app-{name}.jpg"))
    print("   game art copied")


PICTURES = [app_tour, grid_hello, crash_report, turns_filmstrip, movement, build_next_to,
            distances, carry_loop]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    for make in PICTURES:
        if not only or make.__name__ in only:
            print(make.__name__)
            make()
    if not only:
        copy_game_art()
    shutil.rmtree(SCRATCH, ignore_errors=True)
