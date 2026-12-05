# SendToDiscord

Right-click a video, **Send to > SendToDiscord**, and get a copy that fits Discord's upload limit.

Created by **logblast**.

Each video is re-encoded beside the original as `name_discord.mp4`, sized just under 19 MB, below the 20 MB that free accounts can upload. Resolution and frame rate drop only as far as the length of the video requires: a short clip stays 1080p at 60 fps, and a long one goes down to 720p, 480p or 360p instead of becoming a blur of pixels.

## Install

Download `SendToDiscord-<version>-x64.msi` from the [latest release](https://github.com/NotDjz/SendToDiscord/releases/latest) and open it.

- It installs for your account only, with no admin prompt, in `%LOCALAPPDATA%\Programs\SendToDiscord`.
- FFmpeg is included: there is nothing else to install.
- It adds **SendToDiscord** to your Send to menu. It adds no Start menu entry, no desktop shortcut and nothing that starts with Windows.
- The MSI is not code-signed, so Windows SmartScreen may warn the first time. Choose **More info > Run anyway**.

## Use

1. In File Explorer, select one or more videos.
2. Right-click, then **Send to > SendToDiscord**. On Windows 11, Send to is under **Show more options**.
3. A window shows the progress of each file, then `OK: name_discord.mp4 (size)`. Press a key to close it.

To use another limit (50 for Nitro Basic, 500 for Nitro), edit `TARGET_MB` at the top of `%LOCALAPPDATA%\Programs\SendToDiscord\SendToDiscord.bat`. An update puts the default back.

## Uninstall

Go to **Settings > Apps > Installed apps > SendToDiscord > Uninstall**. This removes the script, FFmpeg and the Send to entry. The `_discord.mp4` files it made are kept.

## Without the installer

`SendToDiscord.bat` is also attached to each release. It needs `ffmpeg` and `ffprobe`, either on your PATH or in the same folder as the script. To add it to the menu, press **Win + R**, type `shell:sendto`, and copy the script into the folder that opens.

## Limits

- A file whose name contains `!` is skipped with "Cannot read the duration", because of how cmd expands variables. Rename the file first.
- A file whose name contains `&` but no space is skipped too. Windows passes such a name without quotes, so the script only receives the part before the `&`. Nothing after the `&` is ever run.
- Very long videos cannot look good in 19 MB. Below a certain bitrate the script warns you and keeps the video watchable, and the file may then go over the limit.

## Build from source

You need PowerShell 7 and the .NET SDK, which WiX runs on.

```powershell
pwsh scripts\install-wix.ps1          # WiX 7.0.1 + UI extension, checked by SHA-512
pwsh build-msi.ps1 -Version 1.0.0     # downloads the pinned FFmpeg, writes dist\SendToDiscord-1.0.0-x64.msi
pwsh tests\compress.ps1               # end-to-end test of the script
pwsh tests\msi\lifecycle.ps1 -Old <older.msi> -New <newer.msi>   # installs, upgrades and uninstalls for your account
```

Releases are built by GitHub Actions from a `v*` tag, and each asset carries a provenance attestation: `gh attestation verify <file> -R NotDjz/SendToDiscord`.

## Credits and license

SendToDiscord was created by **logblast** and is released under the [MIT License](LICENSE).

The MSI includes [FFmpeg](https://ffmpeg.org) 9.1 (gyan.dev essentials build), unmodified, under GPL v3. Its source code is available at ffmpeg.org.

SendToDiscord is not affiliated with Discord.
