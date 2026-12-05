#Requires -Version 7
# End-to-end test of SendToDiscord.bat, run the way Explorer's Send to runs it: cmd, file paths as arguments.
# Needs build\ffmpeg (pwsh scripts\get-ffmpeg.ps1). Exits 1 if any check fails: pwsh tests\compress.ps1
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\lib.ps1"

$Bat = (Resolve-Path "$PSScriptRoot\..\SendToDiscord.bat").Path
$targetMb = [int]((Select-String -Path $Bat -Pattern '^set "TARGET_MB=(\d+)"').Matches[0].Groups[1].Value)

$work = Join-Path ([IO.Path]::GetTempPath()) "sendtodiscord-test-$([guid]::NewGuid())"
New-Item -ItemType Directory $work | Out-Null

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

    # 2. The installed layout: ffmpeg beside the script and not on PATH. A ! in the install folder and in %TEMP%
    #    (a user profile such as C:\Users\Jo!e): delayed expansion must not eat it.
    "FFmpeg beside the script only, ! in its folder and in TEMP"
    $app = New-Item -ItemType Directory (Join-Path $work 'app ! dir')
    $temp = New-Item -ItemType Directory (Join-Path $work 'tmp ! dir')
    Copy-Item $Bat, $ffmpeg, $ffprobe $app
    $clip = Join-Path $work 'beside.mp4'
    New-Clip $clip 2 'testsrc2=size=640x360:rate=30' '1M'
    $out = Invoke-SendTo (Join-Path $app (Split-Path $Bat -Leaf)) @($clip) $windowsOnly -Temp $temp
    Check (Test-Path -LiteralPath (Join-Path $work 'beside_discord.mp4')) 'it runs with the ffmpeg next to it'
    Check (@(Get-ChildItem -LiteralPath $temp).Count -eq 0) 'it leaves nothing in TEMP'

    # 3. FFmpeg fails (audio only: there is no video to encode) while an older _discord.mp4 is there: the old file
    #    must be neither reported as this run's result nor replaced.
    "FFmpeg fails, an older output exists"
    $voice = Join-Path $work 'voice.m4a'
    & $ffmpeg -v error -y -f lavfi -i "sine=frequency=440:sample_rate=48000" -t 2 -c:a aac $voice
    $older = Join-Path $work 'voice_discord.mp4'
    Copy-Item $clip $older
    $out = Invoke-SendTo $Bat @($voice) "$ffdir;$windowsOnly"
    Check ([bool]($out -match '^FAILED: voice\.m4a')) 'it reports the failure'
    Check (-not ($out -match 'voice_discord')) 'it does not report the older file as a success'
    Check ((Get-FileHash $older).Hash -eq (Get-FileHash $clip).Hash) 'the older file is left as it was'
    Check (@(Get-ChildItem $work -Filter '*.part*').Count -eq 0) 'no partial file is left'

    # 4. A file ffprobe cannot time (a raw H.264 stream: duration N/A), then a normal one.
    "Duration N/A, then a normal clip"
    $raw = Join-Path $work 'raw.h264'
    & $ffmpeg -v error -y -f lavfi -i 'testsrc2=size=640x360:rate=30' -t 2 -c:v libx264 -preset ultrafast -f h264 $raw
    $out = Invoke-SendTo $Bat @($raw, $clip) "$ffdir;$windowsOnly"
    Check ([bool]($out -match '^Cannot read the duration')) 'the raw stream is skipped'
    Check ([bool]($out -match '^OK: beside_discord\.mp4')) 'the next file is still compressed'

    # 5. An ffmpeg planted beside the video, in the folder the script starts in: cmd looks there before PATH.
    "Planted ffmpeg in the starting folder"
    $dl = New-Item -ItemType Directory (Join-Path $work 'downloads')
    foreach ($n in 'ffmpeg.cmd', 'ffprobe.cmd') { Set-Content (Join-Path $dl $n) "@echo planted> `"%~dp0planted.txt`"" }
    Copy-Item $clip (Join-Path $dl 'video.mp4')
    $out = Invoke-SendTo $Bat @((Join-Path $dl 'video.mp4')) "$ffdir;$windowsOnly" -WorkDir $dl
    Check (-not (Test-Path (Join-Path $dl 'planted.txt'))) 'the planted ffmpeg does not run'
    Check ([bool]($out -match '^OK: video_discord\.mp4')) 'the real one compresses the video'

    # 6. A name with & and no space: Explorer passes it unquoted, so cmd splits the line before the script starts and
    #    runs what follows the & once the script returns to it.
    "& in a name without spaces"
    $bare = Join-Path $work 'clip&echo,INJECTED&.mp4'
    Copy-Item $clip $bare
    $out = Invoke-SendTo $Bat @($bare) "$ffdir;$windowsOnly"
    Check (-not ($out -match '^INJECTED')) 'what follows the & never runs'
} finally {
    Remove-Item $work -Recurse -Force -ErrorAction SilentlyContinue
}

if ($failures.Count) { "`n$($failures.Count) check(s) failed"; exit 1 }
"`nAll checks passed"
