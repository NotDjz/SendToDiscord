#Requires -Version 7
# The installer's whole life for the current user: install -Old (a released version), upgrade to -New, check what
# it put where and what Settings > Apps shows, compress a clip with the installed app alone (started like Send to
# starts it, with no FFmpeg on PATH), uninstall, and check that nothing is left. Per user, so no admin is involved.
# Exits 1 if any check fails.
#   pwsh tests\msi\lifecycle.ps1 -Old (pwsh tests\msi\get-release.ps1) -New dist\SendToDiscord-1.99.0-x64.msi
# Existing Send to and Start menu entries of the same name are backed up and put back. An installed SendToDiscord
# stops the test: it would be upgraded, then removed.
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
$exe = Join-Path $folder 'SendToDiscord.exe'
$links = @{
    'Send to'    = Join-Path ([Environment]::GetFolderPath('SendTo')) 'SendToDiscord.lnk'
    'Start menu' = Join-Path ([Environment]::GetFolderPath('Programs')) 'SendToDiscord.lnk'
}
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
function Get-Target([string]$Lnk) { (New-Object -ComObject WScript.Shell).CreateShortcut($Lnk).TargetPath }
# Only the installed app: a copy the user has open elsewhere is none of this test's business.
function Get-App { @(Get-Process SendToDiscord -ErrorAction SilentlyContinue | Where-Object Path -eq $exe) }

if ((Get-Entries).Count) { throw 'SendToDiscord is installed on this account: uninstall it before running this test.' }
$backups = @{}
foreach ($name in $links.Keys) {
    if (Test-Path $links[$name]) {
        $backups[$name] = Join-Path $Out "$name.lnk.bak"
        Move-Item $links[$name] $backups[$name] -Force
        "Backed up the existing $($links[$name])"
    }
}

$work = New-Item -ItemType Directory -Force (Join-Path $Out 'work')
try {
    "Install $(Split-Path $Old -Leaf)"
    Check ((Invoke-Msi '/i' $Old 'install.log') -eq 0) 'msiexec /i succeeded'
    $oldVersion = (Get-Entries)[0].DisplayVersion

    "Upgrade to $(Split-Path $New -Leaf)"
    Check ((Invoke-Msi '/i' $New 'upgrade.log') -eq 0) 'msiexec /i of the new version succeeded'
    $entries = Get-Entries
    Check ($entries.Count -eq 1) 'Settings > Apps lists it once: the old version was replaced, not installed beside'
    if ($entries.Count -eq 1) {
        Check ($entries[0].DisplayVersion -ne $oldVersion) "version $oldVersion -> $($entries[0].DisplayVersion)"
        Check ($entries[0].Publisher -eq 'logblast') "publisher: $($entries[0].Publisher)"
        Check ($entries[0].Comments -eq 'Created by logblast') "comment: $($entries[0].Comments)"
        $icon = Get-ProductIcon
        Check ($icon -and (Test-Path $icon)) "it has an icon ($icon)"
    }
    foreach ($f in 'SendToDiscord.exe', 'ffmpeg.exe', 'ffprobe.exe') {
        Check (Test-Path (Join-Path $folder $f)) "$f is in $folder"
    }
    Check (-not (Test-Path (Join-Path $folder 'SendToDiscord.bat'))) 'the old SendToDiscord.bat is gone'
    foreach ($name in $links.Keys) {
        $ok = (Test-Path $links[$name]) -and (Get-Target $links[$name]) -eq $exe
        Check $ok "the $name entry opens the app"
    }

    "Compress with the installed app, started as Send to starts it, no FFmpeg on PATH"
    $clip = New-Clip (Join-Path $work 'sample clip & co!.mp4') 3 'testsrc2=size=640x360:rate=30' '1M'
    $result = Join-Path $work 'sample clip & co!_discord.mp4'
    $saved = $env:PATH
    $env:PATH = $windowsOnly
    try {
        # Minimized: the window must not land on the screen of whoever runs this.
        Start-Process (Get-Target $links['Send to']) -ArgumentList "`"$clip`"" -WindowStyle Minimized | Out-Null
    } finally { $env:PATH = $saved }
    for ($i = 0; $i -lt 240 -and -not (Test-Path -LiteralPath $result); $i++) { Start-Sleep -Milliseconds 500 }
    Check (Test-Path -LiteralPath $result) 'the clip was compressed'
    Check (@(Get-ChildItem $work -Filter '*.part').Count -eq 0) 'no partial file is left'
    # The file is renamed into place just before the window hears the encode is done (it polls every 100 ms); closing
    # in between would rightly ask whether to stop the encode. Let it catch up first.
    Start-Sleep -Seconds 2
    Get-App | Where-Object MainWindowHandle -ne 0 | ForEach-Object { $_.CloseMainWindow() | Out-Null }
    for ($i = 0; $i -lt 40 -and (Get-App).Count; $i++) { Start-Sleep -Milliseconds 250 }
    Check ((Get-App).Count -eq 0) 'closing the window ends the app'

    "Uninstall"
    Check ((Invoke-Msi '/x' $New 'uninstall.log') -eq 0) 'msiexec /x succeeded'
    Check (-not (Test-Path $folder)) "$folder is gone"
    foreach ($name in $links.Keys) { Check (-not (Test-Path $links[$name])) "the $name entry is gone" }
    Check ((Get-Entries).Count -eq 0) 'Settings > Apps no longer lists it'
    Check (-not (Test-Path $ownKey)) "$ownKey is gone"
    Check (Test-Path -LiteralPath $result) 'the compressed clip it made is kept'
} finally {
    Get-App | Stop-Process -Force
    Remove-Item $work -Recurse -Force -ErrorAction SilentlyContinue
    foreach ($name in $backups.Keys) { Move-Item $backups[$name] $links[$name] -Force; "Restored $($links[$name])" }
}

"msiexec logs: $Out"
if ($failures.Count) { "`n$($failures.Count) check(s) failed"; exit 1 }
"`nAll checks passed"
