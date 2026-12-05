# Shared by the PowerShell tests (tests\msi\lifecycle.ps1): the pinned FFmpeg, clip making and a check counter.
# Dot-source it. $PSScriptRoot is this file's folder, tests\, even when dot-sourced.
$ffdir = [IO.Path]::GetFullPath("$PSScriptRoot\..\build\ffmpeg")
$ffmpeg = Join-Path $ffdir 'ffmpeg.exe'
if (-not (Test-Path $ffmpeg)) { throw "No $ffmpeg`: run pwsh scripts\get-ffmpeg.ps1 first" }

$failures = [Collections.Generic.List[string]]::new()
function Check([bool]$ok, [string]$what) {
    if ($ok) { "  ok    $what" } else { "  FAIL  $what"; $failures.Add($what) }
}

function New-Clip([string]$Path, [int]$Seconds, [string]$Video, [string]$Bitrate) {
    & $ffmpeg -v error -y -f lavfi -i $Video -f lavfi -i "sine=frequency=440:sample_rate=48000" -t $Seconds `
        -c:v libx264 -preset ultrafast -b:v $Bitrate -c:a aac -shortest $Path
    if ($LASTEXITCODE) { throw "ffmpeg could not make $Path" }
    $Path
}

# PATH with Windows only: nothing that could hold an FFmpeg.
$windowsOnly = "$env:SystemRoot\System32;$env:SystemRoot"
