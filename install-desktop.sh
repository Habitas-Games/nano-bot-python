#!/usr/bin/env bash
# install-desktop.sh — add nano-bot to the GNOME app grid (your user only).
#   ./install-desktop.sh            install / update (sets up .venv if needed)
#   ./install-desktop.sh --remove   remove it again
set -euo pipefail
HERE="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
ID=io.github.habitas_games.NanoBot
APPS="$HOME/.local/share/applications"
ICONS="$HOME/.local/share/icons/hicolor/scalable/apps"

if [ "${1:-}" = "--remove" ]; then
    rm -f "$APPS/$ID.desktop" "$ICONS/$ID.svg"
    update-desktop-database -q "$APPS" 2>/dev/null || true
    echo "Removed."
    exit 0
fi

if ! "$HERE/.venv/bin/python" -c "import pygame" >/dev/null 2>&1; then
    echo "Setting up the Python environment first…"
    rm -rf "$HERE/.venv"
    python3 -m venv "$HERE/.venv"
    "$HERE/.venv/bin/pip" install --upgrade pip -q
    "$HERE/.venv/bin/pip" install -r "$HERE/requirements.txt" -q
fi

mkdir -p "$APPS" "$ICONS"
cp "$HERE/assets/$ID.svg" "$ICONS/$ID.svg"
cat > "$APPS/$ID.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=nano-bot
GenericName=AI programming game
Comment=Program a nanobot swarm, send it into the body and outscore the rival
Exec="$HERE/run.sh"
Path=$HERE
Icon=$ID
Terminal=false
Categories=Game;StrategyGame;
Keywords=nanobot;programming;AI;contest;python;strategy;
StartupNotify=true
StartupWMClass=$ID
DESKTOP
gtk-update-icon-cache -q -t "$HOME/.local/share/icons/hicolor" 2>/dev/null || true
update-desktop-database -q "$APPS" 2>/dev/null || true
echo "Installed: look for “nano-bot” in your apps."
