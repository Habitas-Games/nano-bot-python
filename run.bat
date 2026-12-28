@echo off
rem Launches nano-bot on Windows: the same as run.sh on Linux and macOS.
rem Sets up the virtual environment on first run (and rebuilds it if it
rem stops working, e.g. after a Python upgrade), then starts the game.
rem From a Command Prompt in this folder:
rem     run
rem     run --book nano-bot-book/code/ch01/first_order.py
rem In PowerShell, type .\run instead of run.

setlocal
cd /d "%~dp0"

".venv\Scripts\python.exe" -c "import pygame" >nul 2>&1
if not errorlevel 1 goto start

echo Setting up the virtual environment (first run or after a Python upgrade)...
if exist .venv rmdir /s /q .venv

set "PY="
where py >nul 2>&1 && set "PY=py -3"
if not defined PY where python >nul 2>&1 && set "PY=python"
if not defined PY (
    echo Python was not found. Install it from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" in the installer, then run this again.
    exit /b 1
)

%PY% -m venv .venv || goto failed
".venv\Scripts\python.exe" -m pip install --upgrade pip -q || goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt -q || goto failed

:start
".venv\Scripts\python.exe" main.py %*
exit /b %errorlevel%

:failed
echo Setting up failed. Check the messages above, then run this again.
exit /b 1
