#!/usr/bin/env bash
# Launches nano-bot. Sets up the virtualenv on first run — and rebuilds it
# if it stops working (e.g. after a system Python upgrade) — then starts
# the pygame app. Run from anywhere:
#   ./run.sh

set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

if ! .venv/bin/python -c "import pygame" >/dev/null 2>&1; then
    echo "Setting up the virtual environment (first run or after a Python upgrade)..."
    rm -rf .venv
    python3 -m venv .venv
    .venv/bin/pip install --upgrade pip -q
    .venv/bin/pip install -r requirements.txt -q
fi

exec .venv/bin/python main.py "$@"
