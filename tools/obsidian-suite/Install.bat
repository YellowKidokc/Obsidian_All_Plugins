@echo off
setlocal
where py >nul 2>nul
if errorlevel 1 (
  python -I -B "%~dp0install.py" %*
) else (
  py -3 -I -B "%~dp0install.py" %*
)
if errorlevel 1 echo Setup did not complete. Check Python 3.10+ and the vault path.
pause
