# Start after the game is running and your save is loaded. Stop with Ctrl+C.
param([string]$GameDir = 'D:\GOG Games\Graveyard Keeper 2')
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:USERPROFILE 'AppData\LocalLow\Lazy Bear Games\Graveyard Keeper 2'
$log = Join-Path $root 'Player.log'
$dll = Join-Path $GameDir 'GraveyardKeeper2_Data\Managed\Assembly-CSharp.dll'
$desktop = [Environment]::GetFolderPath('Desktop')
$report = Join-Path $desktop ('GK2_Diagnostyka_F5_' + (Get-Date -Format 'yyyy-MM-dd_HH-mm-ss') + '.txt')
$expected = @('778A97B34DEC230876A3BAB1F66108C30621EF32B50A7BB70E76E44653A4241F', '7F8170CEEE77CA3750AAE1532A989F696742ECCCB16491090DFFB3F52099DFA4')
function Report([string]$message) {
    $line = ('{0:yyyy-MM-dd HH:mm:ss.fff} {1}' -f (Get-Date), $message)
    Add-Content -LiteralPath $report -Value $line -Encoding UTF8
    Write-Host $line
}
function Snapshot {
    $result = @{}
    Get-ChildItem -LiteralPath $root -File -Recurse -ErrorAction SilentlyContinue |
        Where-Object { $_.Extension -ne '.log' } | ForEach-Object {
            $rel = $_.FullName.Substring($root.Length).TrimStart('\')
            $result[$rel] = ('{0:o} | {1} B' -f $_.LastWriteTimeUtc, $_.Length)
        }
    return $result
}
if (-not (Test-Path -LiteralPath $log -PathType Leaf)) {
    Write-Warning 'Brak Player.log. Uruchom gre, wczytaj zapis i sprobuj ponownie.'
    return
}
Report 'MONITOR GK2 QuickSave v2 - read only'
if (Test-Path -LiteralPath $dll -PathType Leaf) {
    $actual = (Get-FileHash -LiteralPath $dll -Algorithm SHA256).Hash
    Report ('DLL SHA256: ' + $actual)
    if ($expected -contains $actual) { Report 'DLL MATCH: QuickSave v2' }
    else { Report 'DLL MISMATCH: expected QuickSave v2. Check installation.' }
} else { Report 'DLL NOT FOUND at expected path' }
$prev = Snapshot
Report ('BASELINE: ' + $prev.Count + ' files (excluding .log)')
$pattern = '\[GK2 QuickSave v2\]|Save slotData|Serialized save length|Save Error|Error during save|InvalidProgramException|MissingMethodException|MethodAccessException|TypeLoadException|BadImageFormatException|NullReferenceException|InvalidOperationException'
$fs = $null
$sr = $null
try {
    $share = [System.IO.FileShare]::ReadWrite -bor [System.IO.FileShare]::Delete
    $fs = [System.IO.File]::Open($log, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, $share)
    $sr = [System.IO.StreamReader]::new($fs, [System.Text.Encoding]::UTF8, $true, 4096, $false)
    Report 'Reading matching entries already in Player.log, then following new entries.'
    while ($true) {
        if ($fs.Length -lt $fs.Position) {
            Report 'LOG TRUNCATED: restart the monitor after starting the game again.'
            break
        }
        while ($null -ne ($line = $sr.ReadLine())) {
            if ($line -match $pattern) { Report ('LOG: ' + $line) }
        }
        $now = Snapshot
        foreach ($name in $now.Keys) {
            if (-not $prev.ContainsKey($name)) { Report ('FILE CREATED: ' + $name + ' | ' + $now[$name]) }
            elseif ($now[$name] -ne $prev[$name]) { Report ('FILE CHANGED: ' + $name + ' | ' + $now[$name]) }
        }
        foreach ($name in $prev.Keys) {
            if (-not $now.ContainsKey($name)) { Report ('FILE REMOVED: ' + $name) }
        }
        $prev = $now
        Start-Sleep -Milliseconds 1000
    }
} finally {
    if ($null -ne $sr) { $sr.Dispose() }
    elseif ($null -ne $fs) { $fs.Dispose() }
}
