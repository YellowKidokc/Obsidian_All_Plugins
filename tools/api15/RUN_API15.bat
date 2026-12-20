@echo off
REM Drag a paper .md onto this file. Output lands in the paper's 02_API folder.
python "%~dp0api15_run.py" "%~1"
pause
