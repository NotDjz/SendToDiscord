#Requires -Version 7
# The installer's whole life for the current user: install -Old, check what it put where and what Settings > Apps
# shows, compress a clip with the installed copy alone (no FFmpeg on PATH), upgrade to -New, uninstall, and check
# that nothing is left. Per user, so no admin is involved. Exits 1 if any check fails.
#   pwsh tests\msi\lifecycle.ps1 -Old dist\SendToDiscord-0.0.1-x64.msi -New dist\SendToDiscord-0.0.2-x64.msi
# An existing Send to entry of the same name is backed up and put back. An installed SendToDiscord stops the test:
# it would be upgraded, then removed.
param(
    [Parameter(Mandatory)][string]$Old,
    [Parameter(Mandatory)][string]$New,
    [string]$Out = (Join-Path ([IO.Path]::GetTempPath()) 'sendtodiscord-lifecycle')
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\lib.ps1"

$Old = (Resolve-Path $Old).Path
$New = (Resolve-Path $New).Path
New-Item -ItemType Directory -Force $Out | Out-Null
$folder = Join-Path $env:LOCALAPPDATA 'Programs\SendToDiscord'
$sendTo = [Environment]::GetFolderPath('SendTo')
$lnk = Join-Path $sendTo 'SendToDiscord.lnk'
$ownKey = 'HKCU:\Software\NotDjz\SendToDiscord'

# What Settings > Apps shows for a per-user MSI: Windows Installer keeps it under the user's UserData, not in HKCU's
# Uninstall key. The icon is registered apart, in HKCU's Installer\Products.
$sid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
function Get-Entries {
    @(Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Installer\UserData\$sid\Products\*\InstallProperties" -ErrorAction SilentlyContinue |
        Where-Object DisplayName -eq 'SendToDiscord')
}
function Get-ProductIcon {
    (Get-ChildItem HKCU:\Software\Microsoft\Installer\Products -ErrorAction SilentlyContinue | Get-ItemProperty |
        Where-Object ProductName -eq 'SendToDiscord').ProductIcon
}

function Invoke-Msi([string]$Action, [string]$Msi, [string]$Log) {
    $p = Start-Process msiexec.exe -ArgumentList $Action, "`"$Msi`"", '/qn', '/l*v', "`"$(Join-Path $Out $Log)`"" -PassThru
    if (-not $p.WaitForExit(300000)) { $p.Kill(); throw "msiexec $Action $Msi did not finish in 5 minutes" }
    $p.ExitCode
}

if ((Get-Entries).Count) { throw 'SendToDiscord is installed on this account: uninstall it before running this test.' }
$backup = $null
if (Test-Path $lnk) {
    $backup = Join-Path $Out 'SendToDiscord.lnk.bak'
    Move-Item $lnk $backup -Force
    "Backed up the existing $lnk"
}

$work = New-Item -ItemType Directory -Force (Join-Path $Out 'work')
try {
    "Install $(Split-Path $Old -Leaf)"
    Check ((Invoke-Msi '/i' $Old 'install.log') -eq 0) 'msiexec /i succeeded'
    foreach ($f in 'SendToDiscord.bat', 'ffmpeg.exe', 'ffprobe.exe') {
        Check (Test-Path (Join-Path $folder $f)) "$f is in $folder"
    }
    Check (Test-Path $lnk) "the Send to entry exists ($lnk)"
    if (Test-Path $lnk) {
        $target = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk).TargetPath
        Check ($target -eq (Join-Path $folder 'SendToDiscord.bat')) "it points at the installed script ($target)"
    }
    $entries = Get-Entries
    Check ($entries.Count -eq 1) 'Settings > Apps lists it once'
    if ($entries.Count -eq 1) {
        Check ($entries[0].Publisher -eq 'logblast') "publisher: $($entries[0].Publisher)"
        Check ($entries[0].Comments -eq 'Created by logblast') "comment: $($entries[0].Comments)"
        $icon = Get-ProductIcon
        Check ($icon -and (Test-Path $icon)) "it has an icon ($icon)"
    }

    "Compress with the installed copy, no FFmpeg on PATH"
    $clip = Join-Path $work 'sample clip.mp4'
    New-Clip $clip 2 'testsrc2=size=640x360:rate=30' '1M'
    # Not $out: PowerShell names are case-blind, and $Out is the log folder.
    $printed = Invoke-SendTo (Join-Path $folder 'SendToDiscord.bat') @($clip) $windowsOnly
    Check (Test-Path (Join-Path $work 'sample clip_discord.mp4')) 'the clip was compressed'
    Check ([bool]($printed -match '^OK: sample clip_discord\.mp4')) 'it printed OK'

    "Upgrade to $(Split-Path $New -Leaf)"
    $oldVersion = (Get-Entries)[0].DisplayVersion
    Check ((Invoke-Msi '/i' $New 'upgrade.log') -eq 0) 'msiexec /i of the new version succeeded'
    $entries = Get-Entries
    Check ($entries.Count -eq 1) 'still listed once: the old version was replaced, not installed beside'
    if ($entries.Count -eq 1) { Check ($entries[0].DisplayVersion -ne $oldVersion) "version $oldVersion -> $($entries[0].DisplayVersion)" }
    Check ((Test-Path (Join-Path $folder 'SendToDiscord.bat')) -and (Test-Path $lnk)) 'the script and the Send to entry are there'

    "Uninstall"
    Check ((Invoke-Msi '/x' $New 'uninstall.log') -eq 0) 'msiexec /x succeeded'
    Check (-not (Test-Path $folder)) "$folder is gone"
    Check (-not (Test-Path $lnk)) 'the Send to entry is gone'
    Check ((Get-Entries).Count -eq 0) 'Settings > Apps no longer lists it'
    Check (-not (Test-Path $ownKey)) "$ownKey is gone"
    Check (Test-Path (Join-Path $work 'sample clip_discord.mp4')) 'the compressed clip it made is kept'
} finally {
    Remove-Item $work -Recurse -Force -ErrorAction SilentlyContinue
    if ($backup) { Move-Item $backup $lnk -Force; "Restored $lnk" }
}

"msiexec logs: $Out"
if ($failures.Count) { "`n$($failures.Count) check(s) failed"; exit 1 }
"`nAll checks passed"
