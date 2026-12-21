@echo off
setlocal DisableDelayedExpansion
py -3 -V >nul 2>&1
if not errorlevel 1 (
    py -3 "%~dp0fast.py"
) else (
    python "%~dp0fast.py"
)
pause
