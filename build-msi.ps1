#Requires -Version 7
# Builds the per-user installer dist\SendToDiscord-<version>-x64.msi: SendToDiscord.bat, the pinned FFmpeg and a
# Send to entry. Needs WiX 7 with its UI extension (pwsh scripts\install-wix.ps1, checked by hash). The version is
# the latest tag unless given.
param([string]$Version)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (-not $Version) {
    $Version = (git describe --tags --abbrev=0) -replace '^v', ''
    while ($Version.Split('.').Count -lt 3) { $Version += '.0' }
}
if ($Version -notmatch '^\d+\.\d+\.\d+$') { throw "No version ($Version): pass -Version 1.2.3 or tag the commit v1.2.3" }

# Downloads FFmpeg only if build\ffmpeg is missing or does not match its pinned hashes.
./scripts/get-ffmpeg.ps1

New-Item -ItemType Directory -Force dist | Out-Null
$msi = "dist\SendToDiscord-$Version-x64.msi"
wix build installer\sendtodiscord.wxs -arch x64 -ext WixToolset.UI.wixext -d Version=$Version -o $msi
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$msi
