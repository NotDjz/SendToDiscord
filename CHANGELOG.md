# Changelog

All notable changes to this project are documented here. Versions follow [Semantic Versioning](https://semver.org).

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
