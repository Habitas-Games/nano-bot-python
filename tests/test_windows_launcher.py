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


def test_every_text_file_is_read_and_written_as_utf8():
    """Before Python 3.15, Windows opens text files as cp1252 unless told
    otherwise, and the book, maps and Academy files contain "·", "→", "—".
    Every open()/read_text()/write_text() in the game and tools says UTF-8."""
    import ast
    import glob
    missing = []
    files = glob.glob(os.path.join(ROOT, "nanobot", "**", "*.py"), recursive=True)
    files += glob.glob(os.path.join(ROOT, "tools", "*.py")) + glob.glob(os.path.join(ROOT, "*.py"))
    for path in files:
        tree = ast.parse(open(path, encoding="utf-8").read())
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            is_builtin_open = isinstance(f, ast.Name) and name == "open"
            if not (is_builtin_open or name in ("read_text", "write_text")):
                continue
            modes = [a.value for a in node.args[1:2] if isinstance(a, ast.Constant)]
            if any("b" in str(m) for m in modes):
                continue
            if not any(k.arg == "encoding" for k in node.keywords):
                missing.append(f"{os.path.relpath(path, ROOT)}:{node.lineno}")
    assert not missing, missing
