# Product

<!-- impeccable:product-schema 1 -->

## Platform

windows-desktop (not one of web/ios/android/adaptive: a native Windows app, Python 3.13 + Tk with the sv-ttk theme)

## Stack

Python 3.13, tkinter + sv-ttk, Win32 through ctypes, FFmpeg 9.1 (bundled, pinned), packaged with PyInstaller (one exe) and a per-user WiX MSI. Chosen by the owner, like their app MacroClic.

## Users

Anyone who shares videos on Discord. The videos come from anywhere: phone footage, screen recordings, game clips, downloads. The user has a file that is too big for Discord's upload limit, and wants a copy that fits without learning FFmpeg.

## Product Purpose

SendToDiscord re-encodes a video so that it fits under Discord's upload limit, at the best quality that size allows. It writes `<name>_discord.mp4` beside the original. Success means the user drops a video, waits, and then uploads the result without thinking about bitrates.

## Positioning

The resolution and frame rate drop only as far as the video's length requires: a short clip stays 1080p at 60 fps, and a long one goes down step by step instead of turning into a blur of pixels. The encode is two-pass, so the file lands just under the limit. Everything runs locally, with no upload to any service.

## Operating Context

- Started from Explorer's **Send to** menu with one or more files, from the Start menu, or by dropping files on its window.
- Encodes run one after another in a queue. The upload to Discord itself happens outside the app.
- Size limits: 20 MB for free accounts, 50 MB for Nitro Basic and 500 MB for Nitro. The app targets 19, 48 and 480 MB to leave headroom.

## Capabilities and Constraints

- Quality comes before speed: two-pass x264 with preset slow. Do not trade it away for a faster default.
- The original file is never modified. A failed encode leaves no partial file and does not replace an older output.
- Installed per user, without admin. FFmpeg is included. Windows only.
- Not yet decided: cancelling a single queued item, a notification when done, choosing the output folder.

## Brand Commitments

- Name: **SendToDiscord**. Credits: **created by logblast**. They appear in the app window, the installer, Settings > Apps (publisher logblast), the README and the release notes.
- SendToDiscord is not affiliated with Discord: never use Discord's logo or brand assets.
- Existing assets: the icon and installer art in `installer/` (a play triangle squeezed by two chevrons, on deep slate `#1E212E` with sky blue `#63B3ED`).

## Evidence on Hand

No testimonials, user counts or benchmarks exist. Do not invent any.

## Product Principles

1. Drop and forget: no setting is needed to get a file that fits.
2. Quality first, within the limit.
3. Never touch the original, and never leave a broken file behind.
4. Say plainly what happened to each file (OK and size, skipped and why, failed).

## Accessibility & Inclusion

The UI text is in English. Standard Windows expectations apply: keyboard access to every action, readable contrast in both light and dark themes, and text that respects the system DPI.
