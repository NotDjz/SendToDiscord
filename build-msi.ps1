#Requires -Version 7
# Builds dist\SendToDiscord.exe with PyInstaller, then the per-user installer dist\SendToDiscord-<version>-x64.msi:
# the exe, the pinned FFmpeg, a Send to entry and a Start menu entry. Needs the locked dependencies
# (pip install --require-hashes -r requirements.txt) and WiX 7 with its UI extension (pwsh scripts\install-wix.ps1,
# checked by hash). The version is the latest tag unless given. $env:PYTHON picks the interpreter (default: python).
param([string]$Version)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (-not $Version) {
    $Version = (git describe --tags --abbrev=0) -replace '^v', ''
    while ($Version.Split('.').Count -lt 3) { $Version += '.0' }
}
if ($Version -notmatch '^\d+\.\d+\.\d+$') { throw "No version ($Version): pass -Version 1.2.3 or tag the commit v1.2.3" }
$python = if ($env:PYTHON) { $env:PYTHON } else { 'python' }

# Downloads FFmpeg only if build\ffmpeg is missing or does not match its pinned hashes.
./scripts/get-ffmpeg.ps1

# A failed build must not leave the previous exe to be packaged; a running one cannot be replaced.
$exe = 'dist\SendToDiscord.exe'
Remove-Item $exe -ErrorAction SilentlyContinue
if (Test-Path $exe) { throw "$exe is in use: close SendToDiscord first" }
# Absolute paths: PyInstaller resolves relative ones against the spec folder (build\).
$icon = "$PSScriptRoot\installer\sendtodiscord.ico"
& $python -m PyInstaller --noconfirm --onefile --windowed --name SendToDiscord --icon $icon `
    --add-data "$icon;." --collect-data sv_ttk --distpath dist --workpath build\pyinstaller --specpath build `
    sendtodiscord.py
if ($LASTEXITCODE -or -not (Test-Path $exe)) { throw "PyInstaller did not produce $exe" }

$msi = "dist\SendToDiscord-$Version-x64.msi"
wix build installer\sendtodiscord.wxs -arch x64 -ext WixToolset.UI.wixext -d Version=$Version -o $msi
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$msi
