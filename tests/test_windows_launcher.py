"""run.bat is the Windows twin of run.sh. It can't run here, so check
what can be checked: Windows line endings (cmd's goto/labels misbehave
without them), the same setup steps, and arguments passed through."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def test_run_bat_has_windows_line_endings():
    raw = open(os.path.join(ROOT, "run.bat"), "rb").read()
    assert raw.count(b"\n") == raw.count(b"\r\n") > 10


def test_run_bat_sets_up_and_passes_arguments_like_run_sh():
    bat = open(os.path.join(ROOT, "run.bat"), encoding="utf-8").read()
    assert "-r requirements.txt" in bat and "-m venv .venv" in bat
    assert 'import pygame' in bat                      # rebuilds a broken .venv, like run.sh
    assert '".venv\\Scripts\\python.exe" main.py %*' in bat
    labels = {line[1:].strip() for line in bat.splitlines() if line.startswith(":")}
    targets = {w.split()[1] for w in bat.replace("||", "\n").splitlines() for w in [w.strip()] if w.startswith("goto ")}
    targets |= {part.split("goto ")[1].split()[0] for part in bat.splitlines() if "goto " in part}
    assert targets <= labels, targets - labels
