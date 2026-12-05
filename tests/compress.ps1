#Requires -Version 7
# End-to-end test of SendToDiscord.bat, run the way Explorer's Send to runs it: cmd, file paths as arguments.
# Needs build\ffmpeg (pwsh scripts\get-ffmpeg.ps1). Exits 1 if any check fails.
#   pwsh tests\compress.ps1                  the repo's script
#   pwsh tests\compress.ps1 -Bat <path>      another copy (the installed one, from tests\msi\lifecycle.ps1)
param([string]$Bat = "$PSScriptRoot\..\SendToDiscord.bat")
$ErrorActionPreference = 'Stop'

$Bat = (Resolve-Path $Bat).Path
$ffdir = [IO.Path]::GetFullPath("$PSScriptRoot\..\build\ffmpeg")
$ffmpeg = Join-Path $ffdir 'ffmpeg.exe'
$ffprobe = Join-Path $ffdir 'ffprobe.exe'
if (-not (Test-Path $ffmpeg)) { throw "No $ffmpeg`: run pwsh scripts\get-ffmpeg.ps1 first" }
$targetMb = [int]((Select-String -Path $Bat -Pattern '^set "TARGET_MB=(\d+)"').Matches[0].Groups[1].Value)

$work = Join-Path ([IO.Path]::GetTempPath()) "sendtodiscord-test-$([guid]::NewGuid())"
New-Item -ItemType Directory $work | Out-Null
$failures = [Collections.Generic.List[string]]::new()
function Check([bool]$ok, [string]$what) {
    if ($ok) { "  ok    $what" } else { "  FAIL  $what"; $failures.Add($what) }
}

function New-Clip([string]$Path, [int]$Seconds, [string]$Video, [string]$Bitrate) {
    & $ffmpeg -v error -y -f lavfi -i $Video -f lavfi -i "sine=frequency=440:sample_rate=48000" -t $Seconds `
        -c:v libx264 -preset ultrafast -b:v $Bitrate -c:a aac -shortest $Path
    if ($LASTEXITCODE) { throw "ffmpeg could not make $Path" }
}

function Get-Duration([string]$Path) {
    [double](& $ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 $Path)
}

# Runs the script on the given files with the given PATH; returns the lines it printed. nul answers its final pause.
# ProcessStartInfo, not `cmd /c ...` from PowerShell, which re-quotes the arguments: cmd must get the exact line
# Explorer gives it, each path in its own quotes.
function Invoke-SendTo([string]$Script, [string[]]$Files, [string]$PathVar) {
    $line = (@($Script) + $Files | ForEach-Object { "`"$_`"" }) -join ' '
    $psi = [Diagnostics.ProcessStartInfo]::new("$env:SystemRoot\System32\cmd.exe")
    # /s: cmd strips only the outer pair of quotes, so every path keeps its own.
    $psi.Arguments = "/d /s /c `"$line < nul`""
    $psi.Environment['PATH'] = $PathVar
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardOutputEncoding = [Text.Encoding]::UTF8
    $psi.UseShellExecute = $false
    $p = [Diagnostics.Process]::Start($psi)
    $p.StandardError.ReadToEndAsync() | Out-Null # FFmpeg's progress: drained so it cannot fill the pipe and block
    $out = $p.StandardOutput.ReadToEnd()
    $p.WaitForExit()
    $out -split "`r?`n"
}

$windowsOnly = "$env:SystemRoot\System32;$env:SystemRoot"
try {
    # 1. A clip far above the target, its name full of what cmd parses (& ( ) and an accent), and a short second clip
    #    in the same call: Send to with several files selected.
    "Large clip with a hostile name, and a second clip"
    $big = Join-Path $work 'clip & echo INJECTED (1) é.mp4'
    $small = Join-Path $work 'short.mp4'
    New-Clip $big 20 'testsrc2=size=1280x720:rate=30,noise=alls=60:allf=t' '16M'
    New-Clip $small 2 'testsrc2=size=640x360:rate=30' '1M'
    Check ((Get-Item $big).Length -gt $targetMb * 1MB) "the input is above $targetMb MiB"

    $out = Invoke-SendTo $Bat @($big, $small) "$ffdir;$windowsOnly"
    $bigOut = Join-Path $work 'clip & echo INJECTED (1) é_discord.mp4'
    $smallOut = Join-Path $work 'short_discord.mp4'
    Check (Test-Path -LiteralPath $bigOut) 'the large clip was compressed'
    if (Test-Path -LiteralPath $bigOut) {
        $size = (Get-Item -LiteralPath $bigOut).Length
        Check ($size -le $targetMb * 1MB) "it fits in $targetMb MiB ($([math]::Round($size / 1MB, 2)) MiB)"
        Check ([math]::Abs((Get-Duration $bigOut) - (Get-Duration $big)) -lt 0.5) 'its duration is kept'
        $streams = & $ffprobe -v error -show_entries stream=codec_type -of csv=p=0 $bigOut
        Check ($streams -contains 'audio' -and $streams -contains 'video') 'it keeps video and audio'
    }
    Check (Test-Path -LiteralPath $smallOut) 'the second clip was compressed'
    Check ([bool]($out -match '^OK: clip & echo INJECTED \(1\) é_discord\.mp4 \(\d+ KB\)$')) 'the OK line names the large clip'
    Check ([bool]($out -match '^OK: short_discord\.mp4 \(\d+ KB\)$')) 'the OK line names the second clip'
    Check (-not ($out -match '^INJECTED')) 'no part of a file name runs as a command'
    Check ([bool]($out -match 'created by logblast')) 'the banner credits logblast'

    # 2. The installed layout: ffmpeg beside the script and not on PATH.
    "FFmpeg beside the script only"
    $app = New-Item -ItemType Directory (Join-Path $work 'app')
    Copy-Item $Bat, $ffmpeg, $ffprobe $app
    $clip = Join-Path $work 'beside.mp4'
    New-Clip $clip 2 'testsrc2=size=640x360:rate=30' '1M'
    $out = Invoke-SendTo (Join-Path $app (Split-Path $Bat -Leaf)) @($clip) $windowsOnly
    Check (Test-Path -LiteralPath (Join-Path $work 'beside_discord.mp4')) 'it runs with the ffmpeg next to it'

    # 3. FFmpeg fails (audio only: there is no video to encode) while an older _discord.mp4 is there: the old file
    #    must not be reported as this run's result.
    "FFmpeg fails, an older output exists"
    $voice = Join-Path $work 'voice.m4a'
    & $ffmpeg -v error -y -f lavfi -i "sine=frequency=440:sample_rate=48000" -t 2 -c:a aac $voice
    Copy-Item $clip (Join-Path $work 'voice_discord.mp4')
    $out = Invoke-SendTo $Bat @($voice) "$ffdir;$windowsOnly"
    Check ([bool]($out -match '^FAILED: voice\.m4a')) 'it reports the failure'
    Check (-not ($out -match 'voice_discord')) 'it does not report the older file as a success'
} finally {
    Remove-Item $work -Recurse -Force -ErrorAction SilentlyContinue
}

if ($failures.Count) { "`n$($failures.Count) check(s) failed"; exit 1 }
"`nAll checks passed"
