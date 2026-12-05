#Requires -Version 7
# Puts ffmpeg.exe and ffprobe.exe in build\ffmpeg\, for the tests and the MSI.
# FFmpeg ships inside the MSI, so it is pinned: this exact build, the zip checked by SHA-256 before anything is
# extracted, and each binary checked again, whether just extracted or already on disk. The zip's hash is the one
# GitHub computed for the release asset (the API's `digest`). Same pins as NotDjz/Big_download's download_ffmpeg.py.
# To upgrade, change $Version and the three hashes together; release.yml reads $Version for the notes.
$ErrorActionPreference = 'Stop'

$Version = '9.1'
$Url = "https://github.com/GyanD/codexffmpeg/releases/download/$Version/ffmpeg-$Version-essentials_build.zip"
$ZipSha256 = 'b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd'
$Binaries = @{
    'ffmpeg.exe'  = 'ed8f66cb877087a96f5bbb40a2944f0e764f2ad8870d5cb647360d912e62bc07'
    'ffprobe.exe' = 'df0199f606faa88e9ad192732a7c3987acfb647663534c297772e17730611a08'
}
$Dest = (New-Item -ItemType Directory -Force ([IO.Path]::GetFullPath("$PSScriptRoot\..\build\ffmpeg"))).FullName

function Test-Pinned([string]$Name) {
    $path = Join-Path $Dest $Name
    (Test-Path $path) -and (Get-FileHash $path -Algorithm SHA256).Hash -eq $Binaries[$Name]
}

if (@($Binaries.Keys | Where-Object { -not (Test-Pinned $_) }).Count -eq 0) {
    "FFmpeg $Version already in $Dest and verified."
    return
}

$zip = Join-Path ([IO.Path]::GetTempPath()) "ffmpeg-$Version-$([guid]::NewGuid()).zip"
try {
    "Downloading FFmpeg $Version (~105 MB)..."
    Invoke-WebRequest $Url -OutFile $zip -UseBasicParsing
    $actual = (Get-FileHash $zip -Algorithm SHA256).Hash
    if ($actual -ne $ZipSha256) { throw "FFmpeg zip SHA-256 is $actual, expected $ZipSha256. Refusing to use it." }

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $archive = [IO.Compression.ZipFile]::OpenRead($zip)
    try {
        foreach ($entry in $archive.Entries | Where-Object { $Binaries.ContainsKey($_.Name) }) {
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, (Join-Path $Dest $entry.Name), $true)
        }
    } finally { $archive.Dispose() }
} finally { Remove-Item $zip -ErrorAction SilentlyContinue }

foreach ($name in $Binaries.Keys) {
    if (-not (Test-Pinned $name)) {
        Remove-Item (Join-Path $Dest $name) -ErrorAction SilentlyContinue
        throw "$name is missing from the verified zip or does not match its pinned hash."
    }
}
"FFmpeg $Version verified in $Dest."
