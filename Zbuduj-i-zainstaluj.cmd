@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
echo GK2 QuickSave v2 - instalacja lokalna
set "PYTHONOPTIMIZE="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)" >nul 2>&1
if not errorlevel 1 goto pylauncher
python -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)" >nul 2>&1
if not errorlevel 1 goto pythonlauncher
echo BLAD: Wymagany jest Python 3.8 lub nowszy.
set "RESULT=1"
goto finish
:pylauncher
py -3 "%~dp0install.py" --mode quicksave %*
set "RESULT=%ERRORLEVEL%"
goto finish
:pythonlauncher
python "%~dp0install.py" --mode quicksave %*
set "RESULT=%ERRORLEVEL%"
:finish
pause
exit /b %RESULT%
