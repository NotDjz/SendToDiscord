# SendToDiscord

Drop a video on SendToDiscord and get a copy that fits Discord's upload limit.

Created by **logblast**. Website, with a demo you can try in your browser: https://notdjz.github.io/SendToDiscord/

Each video is re-encoded beside the original as `name_discord.mp4`, just under the size limit you pick: 20 MB for free accounts, 50 MB for Nitro Basic or 500 MB for Nitro. Resolution and frame rate drop only as far as the video's length requires. A short clip stays 1080p at 60 fps, and a long one goes down to 720p, 480p or 360p instead of becoming a blur of pixels. The encode runs in two passes, so the file lands just under the limit. Everything happens on your PC, with no upload anywhere.

## Install

Download `SendToDiscord-<version>-x64.msi` from the [latest release](https://github.com/NotDjz/SendToDiscord/releases/latest) and open it.

- It installs for your account only, with no admin prompt, in `%LOCALAPPDATA%\Programs\SendToDiscord`.
- FFmpeg is included: there is nothing else to install.
- It adds **SendToDiscord** to the Start menu and to the Send to menu.
- An earlier version is replaced.
- The MSI is not code-signed, so Windows SmartScreen may warn the first time. Choose **More info > Run anyway**.

## Use

- **From the window:** open SendToDiscord from the Start menu, then drop videos anywhere on its window, or click **Browse…**.
- **From Explorer:** select videos, right-click, then **Send to > SendToDiscord**. On Windows 11, Send to is under **Show more options**. If the window is already open, the videos join its queue.

The videos are compressed one after another, each with its progress. **Cancel** stops a video, whether it is waiting or being encoded. When one is done, its row shows the new size and **Show in folder**. A file that cannot be read as a video is skipped, and the row says why.

The size limit you pick at the top of the window is remembered.

## Uninstall

Go to **Settings > Apps > Installed apps > SendToDiscord > Uninstall**. This removes the app, FFmpeg, and the Start menu and Send to entries. The `_discord.mp4` files it made are kept, and so is your size limit setting (`%APPDATA%\SendToDiscord`).

## Without the installer

`SendToDiscord.exe` is also attached to each release. It needs `ffmpeg.exe` and `ffprobe.exe` in the same folder or on your PATH.

## Limits

Very long videos cannot look good within the limit. When the bitrate gets too low, the row warns that the quality will be low, and the file may then go slightly over the limit.

## Build from source

You need Python 3.13, PowerShell 7, and the .NET SDK (for WiX).

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install --require-hashes -r requirements.txt -r requirements-dev.txt
pwsh scripts\get-ffmpeg.ps1                  # the pinned FFmpeg, checked by SHA-256, into build\ffmpeg
.venv\Scripts\python sendtodiscord.py        # run the app from the sources
.venv\Scripts\python -m unittest             # unit tests, encodes with the real FFmpeg, and the window
pwsh scripts\install-wix.ps1                 # WiX 7.0.1 + UI extension, checked by SHA-512
$env:PYTHON = ".venv\Scripts\python"; pwsh build-msi.ps1 -Version 2.0.0   # dist\SendToDiscord.exe and the MSI
```

Releases are built by GitHub Actions from a `v*` tag, and each asset carries a provenance attestation: `gh attestation verify <file> -R NotDjz/SendToDiscord`.

## Credits and license

SendToDiscord was created by **logblast** and is released under the [MIT License](LICENSE).

The MSI includes [FFmpeg](https://ffmpeg.org) 9.1 (gyan.dev essentials build), unmodified, under GPL v3. Its source code is available at ffmpeg.org. The window uses the [Sun Valley ttk theme](https://github.com/rdbende/Sun-Valley-ttk-theme) (MIT).

SendToDiscord is not affiliated with Discord.
