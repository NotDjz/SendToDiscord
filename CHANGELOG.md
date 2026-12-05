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
- A file name containing `&` or `)` stopped the script, and the part of the name after `&` ran as a command.
- When FFmpeg failed, an older `_discord.mp4` was reported as a success. The script now prints `FAILED`.
- Two videos sent at the same time no longer overwrite each other's encoding log.
