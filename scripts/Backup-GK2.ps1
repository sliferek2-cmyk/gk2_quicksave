# Close the game before running this script.
$ErrorActionPreference = 'Stop'
$src = Join-Path $env:USERPROFILE 'AppData\LocalLow\Lazy Bear Games\Graveyard Keeper 2'
if (-not (Test-Path -LiteralPath $src -PathType Container)) { throw 'Save folder not found.' }
$desktop = [Environment]::GetFolderPath('Desktop')
$dst = Join-Path $desktop ('GK2_Backup_' + (Get-Date -Format 'yyyy-MM-dd_HH-mm-ss-fff'))
if (Test-Path -LiteralPath $dst) { throw 'Backup destination already exists.' }
Copy-Item -LiteralPath $src -Destination $dst -Recurse -Force -ErrorAction Stop
Write-Host "Kopia zapasowa utworzona: $dst" -ForegroundColor Green
