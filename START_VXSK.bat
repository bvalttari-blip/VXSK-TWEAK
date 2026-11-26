@echo off
title VXSK TWEAK EXTREME
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.11+ from python.org and enable Add Python to PATH.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating VXSK virtual environment...
  py -m venv .venv
)
call ".venv\Scripts\activate.bat"
echo Installing/checking requirements...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo Starting VXSK TWEAK...
python main.py
if errorlevel 1 (
  echo.
  echo VXSK TWEAK exited with an error. The window will stay open.
  pause
)
