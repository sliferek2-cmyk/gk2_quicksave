@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "GAME=D:\GOG Games\Graveyard Keeper 2"
set "SAVES=%USERPROFILE%\AppData\LocalLow\Lazy Bear Games\Graveyard Keeper 2"
set "BACKUPS=D:\GK2_Backups"
set "VERSION=1.013.6"

echo === GK2 - pelna kopia zapasowa ===
echo Zamknij gre i upewnij sie, ze GOG Galaxy nie aktualizuje gry.
pause
if not exist "%GAME%\GraveyardKeeper2_Data\Managed\Assembly-CSharp.dll" (
    echo BLAD: Nie znaleziono plikow gry.
    goto :fail
)
if not exist "%SAVES%\." (
    echo BLAD: Nie znaleziono folderu zapisow.
    goto :fail
)
tasklist /FI "IMAGENAME eq GraveyardKeeper2.exe" /NH 2>nul | findstr /I /C:"GraveyardKeeper2.exe" >nul
if not errorlevel 1 (
    echo BLAD: Gra jest nadal uruchomiona.
    goto :fail
)
set "STAMP="
for /f "delims=" %%I in ('powershell.exe -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm-ss-fff"') do set "STAMP=%%I"
if not defined STAMP goto :fail
set "DST=%BACKUPS%\GK2_%VERSION%_%STAMP%"
if exist "%DST%\." goto :fail
mkdir "%DST%" || goto :fail
set "LOG=%DST%\backup.log"
echo.
echo [1/2] Kopiowanie calej gry...
robocopy "%GAME%" "%DST%\Game" /E /COPY:DAT /DCOPY:DAT /XJ /R:1 /W:1 /MT:8 /NP /TEE /LOG+:"%LOG%"
if errorlevel 8 goto :fail
echo.
echo [2/2] Kopiowanie zapisow i ustawien...
robocopy "%SAVES%" "%DST%\Saves" /E /COPY:DAT /DCOPY:DAT /XJ /R:1 /W:1 /MT:8 /NP /TEE /LOG+:"%LOG%"
if errorlevel 8 goto :fail
>"%DST%\BACKUP_OK.txt" echo Robocopy zakonczyl kopiowanie bez bledow krytycznych.
if errorlevel 1 goto :fail
echo.
echo SUKCES: %DST%
echo Wersja w nazwie folderu jest ustawiona recznie: %VERSION%.
start "" explorer.exe "%DST%"
pause
exit /b 0

:fail
echo.
echo BLAD: Kopia nie zostala potwierdzona jako kompletna.
if defined DST echo Sprawdz folder: %DST%
pause
exit /b 1
