# Shared by the tests: the pinned FFmpeg, clip making, a check counter, and a Send to run as Explorer does it.
# Dot-source it. $PSScriptRoot is this file's folder, tests\, even when dot-sourced.
$ffdir = [IO.Path]::GetFullPath("$PSScriptRoot\..\build\ffmpeg")
$ffmpeg = Join-Path $ffdir 'ffmpeg.exe'
$ffprobe = Join-Path $ffdir 'ffprobe.exe'
if (-not (Test-Path $ffmpeg)) { throw "No $ffmpeg`: run pwsh scripts\get-ffmpeg.ps1 first" }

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

# Runs the script on the given files with the given PATH (and optionally the folder it starts in and %TEMP%);
# returns the lines it printed. nul answers its final pause.
# ProcessStartInfo, not `cmd /c ...` from PowerShell, which re-quotes the arguments: cmd must get the exact line
# Explorer gives it. Explorer quotes the script, but a file path only if it holds a space, so a name such as
# clip&calc&.mp4 reaches cmd bare.
function Invoke-SendTo([string]$Script, [string[]]$Files, [string]$PathVar, [string]$WorkDir, [string]$Temp) {
    $line = (@("`"$Script`"") + ($Files | ForEach-Object { if ($_ -match ' ') { "`"$_`"" } else { $_ } })) -join ' '
    $psi = [Diagnostics.ProcessStartInfo]::new("$env:SystemRoot\System32\cmd.exe")
    # /s: cmd strips only the outer pair of quotes, so every path keeps its own.
    $psi.Arguments = "/d /s /c `"$line < nul`""
    $psi.Environment['PATH'] = $PathVar
    # Explorer does not set it, and some shells do: with it, cmd skips the starting folder when it looks up a command.
    $psi.Environment.Remove('NoDefaultCurrentDirectoryInExePath') | Out-Null
    if ($WorkDir) { $psi.WorkingDirectory = $WorkDir }
    if ($Temp) { $psi.Environment['TEMP'] = $Temp; $psi.Environment['TMP'] = $Temp }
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
