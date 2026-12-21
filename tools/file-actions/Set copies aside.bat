@echo off
setlocal
where py >nul 2>nul
if errorlevel 1 (
  python -I -B "%~dp0shell.py" quarantine "%~1"
) else (
  py -3 -I -B "%~dp0shell.py" quarantine "%~1"
)
if errorlevel 1 (
  echo Requires Python 3.10 or newer with Tk.
  pause
)
