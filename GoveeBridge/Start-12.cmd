@echo off
setlocal DisableDelayedExpansion
py -3 -V >nul 2>&1
if not errorlevel 1 (
    py -3 "%~dp0spots.py"
) else (
    python "%~dp0spots.py"
)
pause
