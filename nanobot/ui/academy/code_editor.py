"""A small Python code editor drawn with pygame (v0.0.44).

Academy missions are written here, next to the arena, so nobody has to
leave the game, find the file, or pick an editor. It edits a normal .py
file: anything else (VS Code, vim) still works on the same file.

Keys: arrows / Home / End / PgUp / PgDn (with Shift to select, Ctrl to jump
words), Tab / Shift+Tab indent, Enter keeps the indentation (and adds a
level after a colon), Ctrl+A / C / X / V, Ctrl+Z / Ctrl+Shift+Z or Ctrl+Y,
Ctrl+/ comments lines, Ctrl+S saves, Ctrl+Enter runs, Esc leaves the editor.
"""

from __future__ import annotations

import keyword
import os
import re
import time

import pygame

from nanobot.ui import theme as T

INDENT = "    "
FONT_SIZE = 14

COL_TEXT = (226, 228, 238)
COL_KEYWORD = (255, 122, 168)
COL_STRING = (172, 226, 128)
COL_COMMENT = (120, 124, 150)
COL_NUMBER = (255, 190, 110)
COL_BUILTIN = (120, 200, 255)
COL_SELF = (200, 160, 255)
COL_API = (110, 230, 210)

BUILTINS = {"print", "len", "range", "min", "max", "abs", "sum", "sorted", "list", "dict", "set", "tuple",
            "int", "str", "float", "bool", "enumerate", "zip", "any", "all", "round", "isinstance", "super",
            "None", "True", "False"}
API_WORDS = {"move_to", "collect_from", "transfer_to", "defend", "build", "stop", "say", "mark", "line",
             "position", "azn", "hp", "type", "is_alive", "my_bots", "map_info", "azn_nodes",
             "habitas_points", "azn_bank", "visible_enemies", "get_cell", "turn"}

_TOKEN = re.compile(r"""
    (?P<comment>\#.*)
  | (?P<string>[rbfu]{0,2}("[^"\\]*(?:\\.[^"\\]*)*"?|'[^'\\]*(?:\\.[^'\\]*)*'?))
  | (?P<number>\b\d+(?:\.\d+)?\b)
  | (?P<word>[A-Za-z_][A-Za-z_0-9]*)
""", re.VERBOSE)


def _clipboard_put(text: str) -> None:
    try:
        pygame.scrap.put_text(text)
    except Exception:
        pass
    CodeEditor._clip = text


def _clipboard_get() -> str:
    try:
        t = pygame.scrap.get_text()
        if t:
            return t.replace("\r\n", "\n").replace("\r", "\n")
    except Exception:
        pass
    return CodeEditor._clip


class CodeEditor:
    _clip = ""  # fallback clipboard when the system one isn't available

    def __init__(self, rect):
        self.rect = pygame.Rect(rect)
        self.lines: list[str] = [""]
        self.path: str | None = None
        self.row = self.col = 0
        self.anchor: tuple[int, int] | None = None  # selection start; None = no selection
        self.top = 0          # first visible line
        self.left_px = 0      # horizontal scroll
        self.focused = False
        self.dirty = False
        self.error_line: int | None = None   # 1-based
        self.on_run = None    # callback() for Ctrl+Enter
        self.on_save = None   # callback() after a save
        self._undo: list[tuple] = []
        self._redo: list[tuple] = []
        self._last_kind = ""
        self._last_t = 0.0
        self._drag = False
        self._last_click = (0.0, (-1, -1))
        self._blink = time.monotonic()
        self._goal_col = None
        self._mtime = 0.0

    # ------------------------------------------------------------- file

    def load(self, path: str) -> None:
        self.path = path
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            self._mtime = os.path.getmtime(path)
        except OSError:
            text = ""
        self.set_text(text)
        self.dirty = False

    def set_text(self, text: str) -> None:
        self.lines = text.replace("\r\n", "\n").replace("\t", INDENT).split("\n") or [""]
        self.row = min(self.row, len(self.lines) - 1)
        self.col = min(self.col, len(self.lines[self.row]))
        self.anchor = None
        self._undo.clear()
        self._redo.clear()
        self._keep_visible()

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    def save(self) -> str | None:
        """Write the file. Returns an error message or None."""
        if self.path is None:
            return "No file to save to."
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                f.write(self.text if self.text.endswith("\n") else self.text + "\n")
            self._mtime = os.path.getmtime(self.path)
        except OSError as e:
            return f"Couldn't save: {e}"
        self.dirty = False
        if self.on_save:
            self.on_save()
        return None

    def changed_on_disk(self) -> bool:
        """True when another program saved the file since we loaded it."""
        try:
            return self.path is not None and os.path.getmtime(self.path) > self._mtime + 1e-6
        except OSError:
            return False

    # ------------------------------------------------------------- geometry

    def _font(self):
        return T.font(FONT_SIZE, False, True)

    @property
    def line_h(self) -> int:
        return self._font().get_linesize() + 3

    @property
    def char_w(self) -> int:
        return self._font().size("M")[0]

    def _gutter(self) -> int:
        return 14 + self.char_w * max(2, len(str(len(self.lines)))) + 12

    def _visible_rows(self) -> int:
        return max(1, (self.rect.height - 12) // self.line_h)

    def _text_x(self) -> int:
        return self.rect.x + self._gutter()

    def _pos_at(self, p) -> tuple[int, int]:
        r = self.top + max(0, (p[1] - self.rect.y - 6) // self.line_h)
        r = max(0, min(len(self.lines) - 1, r))
        c = round((p[0] - self._text_x() + self.left_px) / self.char_w)
        return r, max(0, min(len(self.lines[r]), c))

    def _keep_visible(self) -> None:
        vis = self._visible_rows()
        if self.row < self.top:
            self.top = self.row
        elif self.row >= self.top + vis:
            self.top = self.row - vis + 1
        self.top = max(0, min(self.top, max(0, len(self.lines) - 1)))
        width = self.rect.right - self._text_x() - 12
        x = self.col * self.char_w
        if x - self.left_px > width:
            self.left_px = x - width + self.char_w * 4
        elif x < self.left_px:
            self.left_px = max(0, x - self.char_w * 4)

    def show_line(self, line: int) -> None:
        """Scroll so a 1-based line sits a third of the way down."""
        r = max(0, min(len(self.lines) - 1, line - 1))
        self.top = max(0, r - self._visible_rows() // 3)

    # ------------------------------------------------------------- selection

    def _sel(self):
        if self.anchor is None or self.anchor == (self.row, self.col):
            return None
        a, b = self.anchor, (self.row, self.col)
        return (a, b) if a <= b else (b, a)

    def selected_text(self) -> str:
        s = self._sel()
        if s is None:
            return ""
        (r1, c1), (r2, c2) = s
        if r1 == r2:
            return self.lines[r1][c1:c2]
        return "\n".join([self.lines[r1][c1:]] + self.lines[r1 + 1:r2] + [self.lines[r2][:c2]])

    def _delete_selection(self) -> bool:
        s = self._sel()
        if s is None:
            return False
        (r1, c1), (r2, c2) = s
        self.lines[r1:r2 + 1] = [self.lines[r1][:c1] + self.lines[r2][c2:]]
        self.row, self.col = r1, c1
        self.anchor = None
        return True

    # ------------------------------------------------------------- editing

    def _snapshot(self):
        return (list(self.lines), self.row, self.col)

    def _push_undo(self, kind: str) -> None:
        now = time.monotonic()
        if not (kind == self._last_kind and kind in ("type", "delete") and now - self._last_t < 1.0):
            self._undo.append(self._snapshot())
            if len(self._undo) > 300:
                self._undo.pop(0)
        self._redo.clear()
        self._last_kind, self._last_t = kind, now
        self.dirty = True
        self.error_line = None

    def undo(self) -> None:
        if self._undo:
            self._redo.append(self._snapshot())
            self.lines, self.row, self.col = self._undo.pop()
            self.anchor = None
            self._last_kind = ""
            self.dirty = True
            self._keep_visible()

    def redo(self) -> None:
        if self._redo:
            self._undo.append(self._snapshot())
            self.lines, self.row, self.col = self._redo.pop()
            self.anchor = None
            self._last_kind = ""
            self.dirty = True
            self._keep_visible()

    def insert(self, text: str, kind: str = "paste") -> None:
        """Insert text at the cursor (replacing any selection). Multi-line
        text keeps the current line's indentation on its later lines."""
        self._push_undo(kind)
        self._delete_selection()
        text = text.replace("\r\n", "\n").replace("\t", INDENT)
        line = self.lines[self.row]
        before, after = line[:self.col], line[self.col:]
        parts = text.split("\n")
        if len(parts) == 1:
            self.lines[self.row] = before + text + after
            self.col += len(text)
        else:
            indent = re.match(r" *", line).group(0) if kind == "snippet" else ""
            new = [before + parts[0]] + [indent + p for p in parts[1:]]
            self.col = len(new[-1])
            new[-1] += after
            self.lines[self.row:self.row + 1] = new
            self.row += len(parts) - 1
        self._keep_visible()

    def _newline(self) -> None:
        self._push_undo("newline")
        self._delete_selection()
        line = self.lines[self.row]
        before, after = line[:self.col], line[self.col:]
        indent = re.match(r" *", line).group(0)
        if before.rstrip().endswith(":"):
            indent += INDENT
        self.lines[self.row] = before.rstrip() if before.strip() else before
        self.lines.insert(self.row + 1, indent + after.lstrip())
        self.row += 1
        self.col = len(indent)
        self._keep_visible()

    def _backspace(self) -> None:
        if self._sel():
            self._push_undo("cut")
            self._delete_selection()
            return
        if self.col == 0 and self.row == 0:
            return
        self._push_undo("delete")
        line = self.lines[self.row]
        if self.col == 0:
            prev = self.lines[self.row - 1]
            self.lines[self.row - 1:self.row + 1] = [prev + line]
            self.row -= 1
            self.col = len(prev)
        elif line[:self.col].strip() == "":
            n = (self.col - 1) % len(INDENT) + 1
            self.lines[self.row] = line[:self.col - n] + line[self.col:]
            self.col -= n
        else:
            self.lines[self.row] = line[:self.col - 1] + line[self.col:]
            self.col -= 1
        self._keep_visible()

    def _delete(self) -> None:
        if self._sel():
            self._push_undo("cut")
            self._delete_selection()
            return
        line = self.lines[self.row]
        if self.col < len(line):
            self._push_undo("delete")
            self.lines[self.row] = line[:self.col] + line[self.col + 1:]
        elif self.row < len(self.lines) - 1:
            self._push_undo("delete")
            self.lines[self.row:self.row + 2] = [line + self.lines[self.row + 1]]

    def _selected_rows(self) -> range:
        s = self._sel()
        if s is None:
            return range(self.row, self.row + 1)
        (r1, _), (r2, c2) = s
        if c2 == 0 and r2 > r1:
            r2 -= 1
        return range(r1, r2 + 1)

    def _indent(self, dedent: bool) -> None:
        if not dedent and self._sel() is None:
            self.insert(" " * (len(INDENT) - self.col % len(INDENT)), "type")
            return
        self._push_undo("indent")
        for r in self._selected_rows():
            ln = self.lines[r]
            if dedent:
                n = len(ln) - len(ln.lstrip(" "))
                cut = min(n, len(INDENT))
                self.lines[r] = ln[cut:]
                if r == self.row:
                    self.col = max(0, self.col - cut)
                if self.anchor and r == self.anchor[0]:
                    self.anchor = (r, max(0, self.anchor[1] - cut))
            else:
                self.lines[r] = INDENT + ln
                if r == self.row:
                    self.col += len(INDENT)
                if self.anchor and r == self.anchor[0]:
                    self.anchor = (r, self.anchor[1] + len(INDENT))

    def _toggle_comment(self) -> None:
        rows = [r for r in self._selected_rows() if self.lines[r].strip()]
        if not rows:
            return
        self._push_undo("comment")
        uncomment = all(self.lines[r].lstrip().startswith("#") for r in rows)
        pad = min(len(self.lines[r]) - len(self.lines[r].lstrip()) for r in rows)
        for r in rows:
            ln = self.lines[r]
            if uncomment:
                i = ln.index("#")
                cut = 2 if ln[i + 1:i + 2] == " " else 1
                self.lines[r] = ln[:i] + ln[i + cut:]
                if r == self.row:
                    self.col = max(0, self.col - cut)
            else:
                self.lines[r] = ln[:pad] + "# " + ln[pad:]
                if r == self.row:
                    self.col += 2
        self.col = min(self.col, len(self.lines[self.row]))

    # ------------------------------------------------------------- movement

    def _move(self, row: int, col: int, select: bool, keep_goal: bool = False) -> None:
        if select and self.anchor is None:
            self.anchor = (self.row, self.col)
        elif not select:
            self.anchor = None
        self.row = max(0, min(len(self.lines) - 1, row))
        self.col = max(0, min(len(self.lines[self.row]), col))
        if not keep_goal:
            self._goal_col = None
        self._keep_visible()

    def _word_left(self) -> tuple[int, int]:
        r, c = self.row, self.col
        if c == 0:
            return (r - 1, len(self.lines[r - 1])) if r > 0 else (0, 0)
        ln = self.lines[r]
        while c > 0 and not (ln[c - 1].isalnum() or ln[c - 1] == "_"):
            c -= 1
        while c > 0 and (ln[c - 1].isalnum() or ln[c - 1] == "_"):
            c -= 1
        return r, c

    def _word_right(self) -> tuple[int, int]:
        r, c = self.row, self.col
        ln = self.lines[r]
        if c >= len(ln):
            return (r + 1, 0) if r < len(self.lines) - 1 else (r, c)
        while c < len(ln) and not (ln[c].isalnum() or ln[c] == "_"):
            c += 1
        while c < len(ln) and (ln[c].isalnum() or ln[c] == "_"):
            c += 1
        return r, c

    def _vertical(self, delta: int, select: bool) -> None:
        if self._goal_col is None:
            self._goal_col = self.col
        self._move(self.row + delta, self._goal_col, select, keep_goal=True)

    def _select_word(self) -> None:
        ln = self.lines[self.row]
        a = b = self.col
        while a > 0 and (ln[a - 1].isalnum() or ln[a - 1] == "_"):
            a -= 1
        while b < len(ln) and (ln[b].isalnum() or ln[b] == "_"):
            b += 1
        self.anchor = (self.row, a)
        self.col = b

    # ------------------------------------------------------------- events

    def focus(self) -> None:
        if not self.focused:
            self.focused = True
            self._old_repeat = pygame.key.get_repeat()
            pygame.key.set_repeat(380, 32)
            try:
                pygame.key.start_text_input()
            except Exception:
                pass
        self._blink = time.monotonic()

    def blur(self) -> None:
        if self.focused:
            self.focused = False
            pygame.key.set_repeat(*getattr(self, "_old_repeat", (0, 0)))

    def handle_event(self, event) -> bool:
        """True when the editor used the event."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self.rect.collidepoint(event.pos):
                self.blur()
                return False
            self.focus()
            pos = self._pos_at(event.pos)
            now = time.monotonic()
            shift = pygame.key.get_mods() & pygame.KMOD_SHIFT
            self._move(pos[0], pos[1], bool(shift))
            if now - self._last_click[0] < 0.35 and self._last_click[1] == pos:
                self._select_word()
            self._last_click = (now, pos)
            self._drag = True
            return True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self._drag:
            self._drag = False
            return True
        if event.type == pygame.MOUSEMOTION and self._drag:
            if self.anchor is None:
                self.anchor = (self.row, self.col)
            r, c = self._pos_at(event.pos)
            self.row, self.col = r, c
            self._keep_visible()
            return True
        if event.type == pygame.MOUSEWHEEL:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                if getattr(event, "x", 0):
                    self.left_px = max(0, self.left_px - event.x * self.char_w * 4)
                self.top = max(0, min(len(self.lines) - 1, self.top - event.y * 3))
                return True
            return False
        if not self.focused:
            return False
        if event.type == pygame.TEXTINPUT:
            if event.text and event.text.isprintable():
                self.insert(event.text, "type")
                self._blink = time.monotonic()
            return True
        if event.type != pygame.KEYDOWN:
            return False

        k, mods = event.key, event.mod
        ctrl = bool(mods & (pygame.KMOD_CTRL | pygame.KMOD_META))
        shift = bool(mods & pygame.KMOD_SHIFT)
        self._blink = time.monotonic()
        vis = self._visible_rows()
        if k == pygame.K_ESCAPE:
            if self._sel():
                self.anchor = None
            else:
                self.blur()
            return True
        if k in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if ctrl:
                if self.on_run:
                    self.on_run()
            else:
                self._newline()
            return True
        if ctrl:
            if k == pygame.K_a:
                self.anchor = (0, 0)
                self.row = len(self.lines) - 1
                self.col = len(self.lines[-1])
            elif k == pygame.K_c:
                if self._sel():
                    _clipboard_put(self.selected_text())
            elif k == pygame.K_x:
                if self._sel():
                    _clipboard_put(self.selected_text())
                    self._push_undo("cut")
                    self._delete_selection()
            elif k == pygame.K_v:
                t = _clipboard_get()
                if t:
                    self.insert(t, "paste")
            elif k == pygame.K_z:
                self.redo() if shift else self.undo()
            elif k == pygame.K_y:
                self.redo()
            elif k == pygame.K_s:
                self.save()
            elif k in (pygame.K_SLASH, pygame.K_KP_DIVIDE):
                self._toggle_comment()
            elif k == pygame.K_LEFT:
                self._move(*self._word_left(), shift)
            elif k == pygame.K_RIGHT:
                self._move(*self._word_right(), shift)
            elif k == pygame.K_HOME:
                self._move(0, 0, shift)
            elif k == pygame.K_END:
                self._move(len(self.lines) - 1, len(self.lines[-1]), shift)
            elif k == pygame.K_d:
                self._duplicate_line()
            return True
        if k == pygame.K_BACKSPACE:
            self._backspace()
        elif k == pygame.K_DELETE:
            self._delete()
        elif k == pygame.K_TAB:
            self._indent(dedent=shift)
        elif k == pygame.K_LEFT:
            if self._sel() and not shift:
                (r, c), _ = self._sel()
                self._move(r, c, False)
            elif self.col == 0 and self.row > 0:
                self._move(self.row - 1, len(self.lines[self.row - 1]), shift)
            else:
                self._move(self.row, self.col - 1, shift)
        elif k == pygame.K_RIGHT:
            if self._sel() and not shift:
                _, (r, c) = self._sel()
                self._move(r, c, False)
            elif self.col >= len(self.lines[self.row]) and self.row < len(self.lines) - 1:
                self._move(self.row + 1, 0, shift)
            else:
                self._move(self.row, self.col + 1, shift)
        elif k == pygame.K_UP:
            self._vertical(-1, shift)
        elif k == pygame.K_DOWN:
            self._vertical(1, shift)
        elif k == pygame.K_PAGEUP:
            self._vertical(-vis, shift)
        elif k == pygame.K_PAGEDOWN:
            self._vertical(vis, shift)
        elif k == pygame.K_HOME:
            ln = self.lines[self.row]
            first = len(ln) - len(ln.lstrip(" "))
            self._move(self.row, 0 if self.col == first else first, shift)
        elif k == pygame.K_END:
            self._move(self.row, len(self.lines[self.row]), shift)
        # Printable keys arrive as TEXTINPUT; swallow their KEYDOWN so the
        # match screen's single-letter shortcuts don't fire while typing.
        return True

    def _duplicate_line(self) -> None:
        self._push_undo("dup")
        self.lines.insert(self.row + 1, self.lines[self.row])
        self.row += 1

    # ------------------------------------------------------------- drawing

    def _highlight(self, line: str, in_doc: bool) -> tuple[list[tuple[str, tuple]], bool]:
        """Coloured pieces of one line, and whether a triple-quoted string
        is still open after it."""
        pieces = []
        i = 0
        if in_doc:
            end = line.find('"""')
            if end < 0:
                return [(line, COL_STRING)], True
            pieces.append((line[:end + 3], COL_STRING))
            i = end + 3
        while i < len(line):
            j = line.find('"""', i)
            seg_end = j if j >= 0 else len(line)
            # Tokenise up to the next docstring opener.
            pos = i
            for m in _TOKEN.finditer(line, i, seg_end):
                if m.start() > pos:
                    pieces.append((line[pos:m.start()], COL_TEXT))
                kind, tok = m.lastgroup, m.group(0)
                if kind == "comment":
                    pieces.append((line[m.start():], COL_COMMENT))
                    return pieces, False
                col = {"string": COL_STRING, "number": COL_NUMBER}.get(kind, COL_TEXT)
                if kind == "word":
                    if keyword.iskeyword(tok) and tok not in ("None", "True", "False"):
                        col = COL_KEYWORD
                    elif tok == "self":
                        col = COL_SELF
                    elif tok in BUILTINS:
                        col = COL_BUILTIN
                    elif tok in API_WORDS:
                        col = COL_API
                pieces.append((tok, col))
                pos = m.end()
            if seg_end > pos:
                pieces.append((line[pos:seg_end], COL_TEXT))
            if j < 0:
                break
            close = line.find('"""', j + 3)
            if close < 0:
                pieces.append((line[j:], COL_STRING))
                return pieces, True
            pieces.append((line[j:close + 3], COL_STRING))
            i = close + 3
        return pieces, False

    def draw(self, surface) -> None:
        r = self.rect
        pygame.draw.rect(surface, (16, 15, 24), r)
        font = self._font()
        lh, cw = self.line_h, self.char_w
        gut = self._gutter()
        pygame.draw.rect(surface, (21, 20, 31), (r.x, r.y, gut - 6, r.height))
        clip = surface.get_clip()
        surface.set_clip(r)

        # Docstring state for the lines above the view.
        in_doc = False
        for ln in self.lines[:self.top]:
            in_doc = self._highlight(ln, in_doc)[1]

        sel = self._sel()
        tx = r.x + gut - self.left_px
        y = r.y + 6
        for i in range(self.top, min(len(self.lines), self.top + self._visible_rows() + 1)):
            ln = self.lines[i]
            row_rect = pygame.Rect(r.x, y - 1, r.width, lh)
            if self.error_line == i + 1:
                surface.fill((70, 26, 38), row_rect)
                pygame.draw.rect(surface, T.DANGER, (r.x, y - 1, 3, lh))
            elif i == self.row and self.focused:
                surface.fill((28, 27, 42), row_rect)
            if sel:
                (r1, c1), (r2, c2) = sel
                if r1 <= i <= r2:
                    a = c1 if i == r1 else 0
                    b = c2 if i == r2 else len(ln) + 1
                    surface.fill((52, 70, 120), (tx + a * cw, y - 1, max(cw // 2, (b - a) * cw), lh))
            num_col = T.TEXT if i == self.row else T.TEXT_FAINT
            if self.error_line == i + 1:
                num_col = T.DANGER
            T.text(surface, str(i + 1), (r.x + gut - 14, y + 1), size=FONT_SIZE - 2, color=num_col,
                   anchor="topright", mono=True)
            pieces, in_doc = self._highlight(ln, in_doc)
            surface.set_clip(pygame.Rect(r.x + gut - 4, r.y, r.width - gut + 4, r.height).clip(r))
            x = tx
            for s, col in pieces:
                if s:
                    surface.blit(font.render(s, True, col), (x, y))
                    x += cw * len(s)
            surface.set_clip(r)
            y += lh

        if self.focused and (time.monotonic() - self._blink) % 1.0 < 0.6 and self.top <= self.row:
            cy = r.y + 6 + (self.row - self.top) * lh
            cx = tx + self.col * cw
            if cx >= r.x + gut - 2:
                pygame.draw.rect(surface, T.ACCENT, (cx, cy - 1, 2, lh))
        surface.set_clip(clip)
        if self.focused:
            pygame.draw.rect(surface, T.mix(T.PANEL, T.ACCENT, 0.5), r, 1)
