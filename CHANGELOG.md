# Changelog

All notable changes to this project are documented here. Versions follow [Semantic Versioning](https://semver.org).

## [2.1.0] - 2026-12-05

### Added
- A Cancel button on each video that is waiting or being encoded. A waiting video is never started. An encode in progress stops, and no partial file is left behind. An older `_discord.mp4` is left as it was.

### Fixed
- The window tests could hand their test files to an installed SendToDiscord left open while they ran. Each test window now has a title of its own.

## [2.0.0] - 2026-12-05

### Added
- A window: drop videos anywhere on it, or click Browse. Each video gets a row with its progress, then its new size and a Show in folder button, or the reason it was skipped or failed.
- A size limit to choose: 20 MB (Free), 50 MB (Nitro Basic) or 500 MB (Nitro). Your choice is remembered.
- A Start menu entry.
- Videos sent while the window is open join its queue, instead of starting a second encode at the same time.

### Changed
- SendToDiscord is now an app, `SendToDiscord.exe`, which replaces `SendToDiscord.bat`. Send to opens the app with the selected videos. Installing this version over 1.0.0 replaces it.
- The release attaches `SendToDiscord.exe` instead of the script, for use without the installer.

### Fixed
- Videos whose names contain `!`, or `&` without a space, are now compressed. Before, they were skipped.

## [1.0.0] - 2026-12-05

### Added
- Windows installer (MSI). It installs for your account, without admin, with FFmpeg 9.1 included, and adds SendToDiscord to the Send to menu. Settings > Apps lists logblast as the publisher.
- Credits: created by logblast.

### Changed
- Messages are in English.
- The script uses the FFmpeg in its own folder first, and the one on PATH otherwise.

### Fixed
- A file name containing `&` or `)` stopped the script, and the part of the name after `&` ran as a command. This includes a name with no space, such as `clip&calc&.mp4`, which Windows passes without quotes.
- When FFmpeg failed, an older `_discord.mp4` was reported as a success. The script now prints `FAILED`.
- Two videos sent at the same time no longer overwrite each other's encoding log.
- An `ffmpeg.exe` placed in the folder of a video no longer runs instead of the real one.
- A file whose duration cannot be read (a raw stream) is skipped instead of stopping the script.
- A failed encode no longer leaves a half-written `_discord.mp4`, and no longer replaces an older one.
- The script works when the Windows user name contains `!`.
- Changing `AUDIO_KBPS` at the top of the script now takes effect.
