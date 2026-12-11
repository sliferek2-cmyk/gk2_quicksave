@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "GK2_SCRIPT=%~f0"
echo === GK2 - pelna kopia zapasowa ZIP ===
echo Zamknij gre oraz GOG Galaxy przed rozpoczeciem.
pause
powershell.exe -NoLogo -NoProfile -Command "$ErrorActionPreference='Stop'; $s=[IO.File]::ReadAllText($env:GK2_SCRIPT); $m=[regex]::Match($s,'(?m)^# GK2_POWERSHELL\r?$'); if(-not $m.Success){throw 'Missing script marker'}; & ([scriptblock]::Create($s.Substring($m.Index+$m.Length)))"
set "GK2_RESULT=%ERRORLEVEL%"
echo.
if not "%GK2_RESULT%"=="0" echo BLAD: Backup nie zostal potwierdzony.
pause
exit /b %GK2_RESULT%
# GK2_POWERSHELL
$ErrorActionPreference = 'Stop'
$game = 'D:\GOG Games\Graveyard Keeper 2'
$saves = Join-Path $env:USERPROFILE 'AppData\LocalLow\Lazy Bear Games\Graveyard Keeper 2'
$backups = 'D:\GK2_Backups'
$version = '1.013.6' # Manual label: change when backing up a different version.
$partial = $null
$completed = $false

function Assert-Closed {
    if (Get-Process -Name 'GraveyardKeeper2','GalaxyClient' -ErrorAction SilentlyContinue) {
        throw 'Zamknij Graveyard Keeper 2 i GOG Galaxy (takze w zasobniku systemowym).'
    }
}

function Get-BackupItems([string]$path, [string]$entry) {
    $item = Get-Item -LiteralPath $path -Force -ErrorAction Stop
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
        throw "Punkt dowiazania nie jest obslugiwany: $path"
    }
    if ($item.PSIsContainer) {
        [pscustomobject]@{ Path=$item.FullName; Entry=($entry+'/'); Directory=$true; Length=[long]0; Modified=$item.LastWriteTimeUtc; LocalTime=$item.LastWriteTime }
        foreach ($child in (Get-ChildItem -LiteralPath $item.FullName -Force -ErrorAction Stop)) {
            Get-BackupItems -path $child.FullName -entry ($entry+'/'+$child.Name)
        }
    } else {
        [pscustomobject]@{ Path=$item.FullName; Entry=$entry; Directory=$false; Length=[long]$item.Length; Modified=$item.LastWriteTimeUtc; LocalTime=$item.LastWriteTime }
    }
}

function Get-Snapshot {
    Get-BackupItems -path $game -entry 'Game'
    Get-BackupItems -path $saves -entry 'Saves'
}

try {
    Assert-Closed
    if (-not (Test-Path -LiteralPath (Join-Path $game 'GraveyardKeeper2_Data\Managed\Assembly-CSharp.dll') -PathType Leaf)) {
        throw "Nie znaleziono plikow gry: $game"
    }
    if (-not (Test-Path -LiteralPath $saves -PathType Container)) {
        throw "Nie znaleziono folderu zapisow: $saves"
    }
    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [void][IO.Directory]::CreateDirectory($backups)
    $stamp = Get-Date -Format 'yyyy-MM-dd_HH-mm-ss-fff'
    $final = Join-Path $backups "GK2_${version}_${stamp}.zip"
    $partial = "$final.$([guid]::NewGuid().ToString('N')).partial"
    if (Test-Path -LiteralPath $final) { throw 'Archiwum docelowe juz istnieje.' }

    Write-Host '[1/3] Sprawdzanie plikow gry i zapisow...' -ForegroundColor Cyan
    $items = @(Get-Snapshot)
    $files = @($items | Where-Object { -not $_.Directory })
    $sourceBytes = [long](($files | Measure-Object -Property Length -Sum).Sum)
    $drive = [IO.DriveInfo]::new([IO.Path]::GetPathRoot($backups))
    Write-Host ('Pliki: {0}; rozmiar zrodlowy: {1:N2} GiB; wolne miejsce: {2:N2} GiB' -f $files.Count, ($sourceBytes / 1GB), ($drive.AvailableFreeSpace / 1GB))
    if ($drive.AvailableFreeSpace -lt $sourceBytes) {
        Write-Warning 'Wolne miejsce jest mniejsze niz rozmiar zrodlowy. ZIP moze sie zmiescic, ale nie ma gwarancji.'
    }

    Write-Host '[2/3] Tworzenie ZIP - kompresja Optimal...' -ForegroundColor Cyan
    $zip = [IO.Compression.ZipFile]::Open($partial, [IO.Compression.ZipArchiveMode]::Create)
    try {
        $i = 0
        foreach ($item in $items) {
            $entry = $zip.CreateEntry($item.Entry, [IO.Compression.CompressionLevel]::Optimal)
            # Set timestamps before opening the entry for writing.
            if ($item.LocalTime.Year -ge 1980 -and $item.LocalTime.Year -le 2107) {
                $entry.LastWriteTime = [DateTimeOffset]$item.LocalTime
            }
            if (-not $item.Directory) {
                $source = [IO.File]::Open($item.Path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
                try {
                    $target = $entry.Open()
                    try { $source.CopyTo($target, 1048576) }
                    finally { $target.Dispose() }
                } finally { $source.Dispose() }
            }
            $i++
            if (($i % 50) -eq 0 -or $i -eq $items.Count) {
                Write-Progress -Activity 'Kompresowanie plikow' -Status "$i / $($items.Count)" -PercentComplete (100.0*$i/$items.Count)
            }
        }
    } finally { $zip.Dispose() }
    Write-Progress -Activity 'Kompresowanie plikow' -Completed

    Assert-Closed
    Write-Host '[3/3] Weryfikacja ZIP - SHA-256 kazdego pliku...' -ForegroundColor Cyan
    $zip = [IO.Compression.ZipFile]::OpenRead($partial)
    try {
        if ($zip.Entries.Count -ne $items.Count) { throw 'Nieprawidlowa liczba wpisow w ZIP.' }
        $i = 0
        foreach ($item in $items) {
            $entry = $zip.GetEntry($item.Entry)
            if ($null -eq $entry -or $entry.Length -ne $item.Length) {
                throw "Brak wpisu lub niezgodny rozmiar w ZIP: $($item.Entry)"
            }
            if (-not $item.Directory) {
                $originalHash = (Get-FileHash -LiteralPath $item.Path -Algorithm SHA256).Hash
                $stream = $entry.Open()
                try { $archiveHash = (Get-FileHash -InputStream $stream -Algorithm SHA256).Hash }
                finally { $stream.Dispose() }
                if ($originalHash -ne $archiveHash) { throw "Niezgodny SHA-256: $($item.Entry)" }
            }
            $i++
            if (($i % 50) -eq 0 -or $i -eq $items.Count) {
                Write-Progress -Activity 'Sprawdzanie archiwum ZIP' -Status "$i / $($items.Count)" -PercentComplete (100.0*$i/$items.Count)
            }
        }
    } finally { $zip.Dispose() }
    Write-Progress -Activity 'Sprawdzanie archiwum ZIP' -Completed

    # Detect files added, removed or modified while the backup was running.
    $after = @(Get-Snapshot)
    $beforeMap = @{}
    foreach ($item in $items) { $beforeMap[$item.Entry] = $item }
    if ($after.Count -ne $items.Count) { throw 'Zmienila sie liczba plikow zrodlowych podczas backupu.' }
    foreach ($item in $after) {
        if (-not $beforeMap.ContainsKey($item.Entry)) { throw "Nowy plik: $($item.Entry)" }
        $old = $beforeMap[$item.Entry]
        if ($old.Directory -ne $item.Directory -or $old.Length -ne $item.Length -or $old.Modified -ne $item.Modified) {
            throw "Plik zrodlowy zmienil sie podczas backupu: $($item.Entry)"
        }
    }
    Assert-Closed
    [IO.File]::Move($partial, $final)
    $completed = $true
    $zipBytes = (Get-Item -LiteralPath $final).Length
    Write-Host ''
    Write-Host 'SUKCES: ZIP zostal utworzony i zweryfikowany.' -ForegroundColor Green
    Write-Host $final
    Write-Host ('Rozmiar ZIP: {0:N2} GiB (z {1:N2} GiB)' -f ($zipBytes/1GB), ($sourceBytes/1GB))
    if ($sourceBytes -gt 0) { Write-Host ('Oszczednosc miejsca: {0:N1}%' -f (100.0*(1-$zipBytes/$sourceBytes))) }
    Write-Host "Wersja w nazwie jest etykieta ustawiona recznie: $version"
    try { Start-Process explorer.exe -ArgumentList ('/select,"' + $final + '"') } catch { Write-Warning 'Nie udalo sie otworzyc Eksploratora.' }
} catch {
    Write-Host ('BLAD: ' + $_.Exception.Message) -ForegroundColor Red
    exit 1
} finally {
    if (-not $completed -and $partial -and (Test-Path -LiteralPath $partial)) {
        try { Remove-Item -LiteralPath $partial -Force -ErrorAction Stop }
        catch { Write-Warning "Nie usunieto niekompletnego archiwum: $partial" }
    }
}
exit 0
