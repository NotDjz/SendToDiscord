#Requires -Version 7
# Downloads a released MSI to upgrade from in tests\msi\lifecycle.ps1, checked against the SHA-256 published in its
# release notes before use, and prints its path. Add a line here to test upgrades from another release.
param([string]$Version = '1.0.0', [string]$Out = [IO.Path]::GetTempPath())
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'  # the progress bar slows Invoke-WebRequest down many times over

$pins = @{
    '1.0.0' = 'B3036C2B1BF2000767C75472291BECBE8F169CE1E8DD20046D733D702B4DF953'
}
if (-not $pins.ContainsKey($Version)) { throw "No pinned SHA-256 for $Version" }
$name = "SendToDiscord-$Version-x64.msi"
$path = Join-Path $Out $name
Invoke-WebRequest "https://github.com/NotDjz/SendToDiscord/releases/download/v$Version/$name" -OutFile $path -UseBasicParsing
$actual = (Get-FileHash $path -Algorithm SHA256).Hash
if ($actual -ne $pins[$Version]) {
    Remove-Item $path -Force
    throw "$name has SHA-256 $actual, not the published $($pins[$Version]). Refusing to use it."
}
$path
