#!/usr/bin/env python3
"""nano-bot-python entry point. Launches the pygame main menu, which can
switch to the map editor, the replay/playback viewer, or the tournament
screen. Run: python main.py

Straight into a match (used by the VS Code kit, v0.0.46):
  python main.py --play strategies/my_strategy.py [--vs strategies/example_strategy.py]
                 [--map maps/marrow_junction.json] [--seed 1]
opens the match screen with Live on: save the file and the match plays again."""

from __future__ import annotations

import os
import sys

# Tell the desktop which app this window belongs to, so GNOME shows the
# nano-bot icon in the dock (matches StartupWMClass in install-desktop.sh).
APP_ID = "io.github.habitas_games.NanoBot"
os.environ.setdefault("SDL_VIDEO_X11_WMCLASS", APP_ID)
os.environ.setdefault("SDL_VIDEO_WAYLAND_WMCLASS", APP_ID)

import pygame

from nanobot.ui.main_menu import MainMenu
from nanobot.ui.map_editor.map_editor import MapEditorScreen
from nanobot.ui.playback.playback_viewer import PlaybackViewer
from nanobot.ui.tournament.tournament_ui import TournamentScreen
from nanobot.ui.academy.academy_screen import AcademyScreen
from nanobot.academy.missions import MISSIONS

WINDOW_SIZE = (1280, 800)
# Below this, verified by screenshot: the menu's Quit button clips off the
# bottom edge and the playback HUD's event ticker collides with the Bot
# Inspector panel. Resizes get clamped back up to this instead.
MIN_WINDOW_SIZE = (1024, 640)
FPS = 60


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("nano-bot")
        icon = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", APP_ID + ".svg")
        if os.path.exists(icon):
            try:
                pygame.display.set_icon(pygame.image.load(icon))
            except pygame.error:
                pass  # no SVG support in this SDL_image build; the dock icon still comes from the .desktop file
        self.screen = pygame.display.set_mode(WINDOW_SIZE, pygame.RESIZABLE)
        # Holding an arrow key should keep stepping frames in the playback
        # viewer (and keep erasing in the editor's filename box) — without
        # this, pygame sends exactly one KEYDOWN per physical press.
        pygame.key.set_repeat(280, 35)
        self.clock = pygame.time.Clock()
        self.running = True

        self.menu = MainMenu(WINDOW_SIZE)
        self.menu.on_open_editor = self._open_editor
        self.menu.on_open_playback = self._open_playback
        self.menu.on_open_tournament = self._open_tournament
        self.menu.on_open_academy = self._open_academy
        self.menu.on_quit = self._quit

        self.editor: MapEditorScreen | None = None
        self.playback: PlaybackViewer | None = None
        self.tournament: TournamentScreen | None = None
        self.academy: AcademyScreen | None = None

        self.current = self.menu

    def _open_editor(self) -> None:
        if self.editor is None:
            self.editor = MapEditorScreen(self.screen.get_size())
            self.editor.on_back_to_menu = self._back_to_menu
            self.editor.on_play_map = self._play_map
        self.current = self.editor

    def _play_map(self, map_path: str) -> None:
        """The editor's "Test play": open the New match card with this map
        already chosen."""
        self._open_playback(None)
        self.playback._apply_choice("map", map_path)
        self.playback._open_setup()

    def play_strategy(self, strategy: str, opponent: str, map_path: str, seed: int | None = None) -> None:
        """Open a match on this strategy with Live on (main.py --play)."""
        root = os.path.dirname(os.path.abspath(__file__))
        paths = [p if os.path.isabs(p) else os.path.join(root, p) for p in (strategy, opponent, map_path)]
        self._open_playback(None)
        pv = self.playback
        pv.selected_p0, pv.selected_p1, pv.selected_map = paths
        if seed is not None:
            pv.match_seed, pv.seed_locked = seed, True
        pv.overlay = None
        pv.live = True
        pv._restart_match()

    def _watch_tournament_match(self, replay_path: str) -> None:
        """A result clicked on the tournament screen: play its replay, and
        let the match screen's Menu button lead back to the tournament."""
        self._open_playback(replay_path)
        self.playback.on_back_to_menu = self._open_tournament

    def _open_playback(self, replay_path: str | None) -> None:
        self.playback = PlaybackViewer(self.screen.get_size(), replay_path)
        self.playback.on_back_to_menu = self._back_to_menu
        self.current = self.playback

    def _open_tournament(self) -> None:
        if self.tournament is None:
            self.tournament = TournamentScreen(self.screen.get_size())
            self.tournament.on_back = self._back_to_menu
            self.tournament.on_watch = self._watch_tournament_match
        self.current = self.tournament

    def _open_academy(self) -> None:
        if self.academy is None:
            self.academy = AcademyScreen(self.screen.get_size())
            self.academy.on_back = self._back_to_menu
            self.academy.on_start = self._start_mission
        self.academy.refresh()
        self.current = self.academy

    def _start_mission(self, mission) -> None:
        self.playback = PlaybackViewer(self.screen.get_size(), mission=mission)
        self.playback.on_back_to_menu = self._open_academy
        i = MISSIONS.index(mission)
        if i + 1 < len(MISSIONS):
            nxt = MISSIONS[i + 1]
            self.playback.on_next_mission = lambda: self._start_mission(nxt)
        self.current = self.playback

    def open_book_example(self, mission) -> None:
        """main.py --book: a book example on its playground. Back leads to
        the main menu; there is no next mission (the book says what's next)."""
        self.playback = PlaybackViewer(self.screen.get_size(), mission=mission)
        self.playback.on_back_to_menu = self._back_to_menu
        self.current = self.playback

    def _back_to_menu(self) -> None:
        self.current = self.menu

    def _quit(self) -> None:
        self.running = False

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.VIDEORESIZE:
                    size = (max(event.w, MIN_WINDOW_SIZE[0]), max(event.h, MIN_WINDOW_SIZE[1]))
                    if size != (event.w, event.h):
                        self.screen = pygame.display.set_mode(size, pygame.RESIZABLE)
                    self.menu.resize(size)
                    if self.editor:
                        self.editor.resize(size)
                    if self.playback:
                        self.playback.resize(size)
                    if self.tournament:
                        self.tournament.resize(size)
                    if self.academy:
                        self.academy.resize(size)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and self.current is not self.menu:
                    # If the current screen has an open modal (e.g. the map
                    # editor's save/load dialogs) or an open FilePickerModal
                    # (the playback viewer's map/strategy pickers), let it
                    # handle Escape itself first — its own modal-cancel logic
                    # should dismiss the modal, not jump straight past it to
                    # the main menu. Only screens with nothing open treat
                    # Escape as "go back". Checked via getattr/duck-typing
                    # since MapEditorScreen uses a bare self.modal dict and
                    # PlaybackViewer uses a self.picker FilePickerModal —
                    # different shapes, same "is something open" question.
                    has_modal = (getattr(self.current, "modal", None) is not None
                                 or getattr(self.current, "wants_escape", False))
                    has_picker = any(
                        getattr(getattr(self.current, name, None), "is_open", False)
                        for name in ("picker", "browser"))
                    back = getattr(self.current, "escape_back", None)
                    if has_modal or has_picker:
                        self.current.handle_event(event)
                    elif callable(back):
                        back()
                    else:
                        self.current = self.menu
                else:
                    self.current.handle_event(event)

            if hasattr(self.current, "update"):
                self.current.update(dt)

            self.current.draw(self.screen)
            pygame.display.flip()

        pygame.quit()


def _parse_args(argv: list[str]):
    import argparse
    ap = argparse.ArgumentParser(description="nano-bot")
    ap.add_argument("--play", metavar="STRATEGY", help="open a match with this strategy as Cyan, Live on")
    ap.add_argument("--vs", metavar="STRATEGY", default="strategies/example_strategy.py",
                    help="the opponent (default: the example strategy)")
    ap.add_argument("--map", default="maps/marrow_junction.json", help="the map (default: Marrow Junction)")
    ap.add_argument("--seed", type=int, default=None, help="keep this seed for every rerun")
    ap.add_argument("--book", metavar="EXAMPLE",
                    help="open a nano-bot-book example on its Academy playground")
    return ap.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args(sys.argv[1:])
    app = App()
    if args.book:
        from nanobot.academy.missions import book_mission
        try:
            app.open_book_example(book_mission(args.book))
        except ValueError as e:
            sys.exit(str(e))
    elif args.play:
        app.play_strategy(args.play, args.vs, args.map, args.seed)
    app.run()
    sys.exit(0)
