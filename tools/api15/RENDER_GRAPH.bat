@echo off
REM Drag a graph .json onto this file to rebuild its HTML page.
python "%~dp0render_graph.py" "%~1"
pause
