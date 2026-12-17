@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo The project virtual environment is missing. See README.md for setup.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" scripts\start_workspace.py
if errorlevel 1 pause
