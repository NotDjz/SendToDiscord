---
name: SendToDiscord
description: Drop a video, get a copy that fits Discord's upload limit. A native Windows desktop tool window (Tk + sv-ttk), not web.
colors:
  accent-dark: "#57c8ff"
  accent-light: "#005fb8"
  surface-dark: "#1c1c1c"
  surface-light: "#fafafa"
  ink-dark: "#fafafa"
  ink-light: "#1c1c1c"
  dim-dark: "#a0a0a0"
  dim-light: "#5c5c5c"
  ok-dark: "#6ccb5f"
  ok-light: "#0f7b0f"
  warn-dark: "#f5b041"
  warn-light: "#9d5d00"
  error-dark: "#ff99a4"
  error-light: "#c42b1c"
  brand-slate: "#1e212e"
  brand-sky: "#63b3ed"
typography:
  title:
    fontFamily: "Segoe UI Variable Display Semibold, Segoe UI, sans-serif"
    fontSize: "20px"
    fontWeight: 600
  body:
    fontFamily: "Segoe UI Variable Text, Segoe UI, sans-serif"
    fontSize: "14px"
    fontWeight: 400
spacing:
  xs: "2px"
  sm: "8px"
  md: "12px"
  lg: "14px"
  xl: "16px"
  window-x: "20px"
components:
  button-primary:
    backgroundColor: "{colors.accent-light}"
    textColor: "{colors.surface-light}"
    typography: "{typography.body}"
    padding: "2px 8px 3px 8px"
  button-primary-dark:
    backgroundColor: "{colors.accent-dark}"
    textColor: "#000000"
    typography: "{typography.body}"
    padding: "2px 8px 3px 8px"
  button-secondary:
    typography: "{typography.body}"
    padding: "2px 8px 3px 8px"
  drop-zone:
    backgroundColor: "{colors.surface-light}"
    textColor: "{colors.ink-light}"
    height: "170px"
  queue-row:
    textColor: "{colors.ink-light}"
    typography: "{typography.body}"
    padding: "8px 0"
  status-dim:
    textColor: "{colors.dim-light}"
    typography: "{typography.body}"
---

# Design System: SendToDiscord

## Overview

**Creative North Star: "The Self-Teaching Drop Target"**

SendToDiscord is a single native Windows tool window, not a settings dialog. Its whole first screen is one dashed drop zone that explains itself (glyph, "Drop videos here", one dim line naming the output, one Browse button), and once the first file arrives the zone shrinks to a strip and the queue takes the room. The world is Windows' own: sv-ttk's Sun Valley theme, following the system light or dark setting (including the title bar), Segoe UI Variable through sv-ttk's named fonts, and one accent. Nothing is themed beyond what sv-ttk ships; the app's identity lives in the drawn glyph and in plain, honest status text.

Density is calm: one size-limit choice, one drop target, rows that say what happened to each file. It refuses the settings-heavy encoder dialog: no bitrate, codec or resolution controls on screen.

All values in this file are at 96 DPI (100%). The app is per-monitor DPI aware: every pixel size goes through `App.px()` (scale = `winfo_fpixels("1i") / 96`), and sv-ttk's pixel-sized SunValley fonts are rescaled once at startup.

**Key Characteristics:**
- Native Windows 11 look via sv-ttk, light or dark from the system setting; no custom theme.
- One accent, on two things only: the Browse button and the drawn glyph.
- A drop zone that fills the window until the first file, then shrinks to 170px.
- Two-line queue rows: file name, then a coloured status line.
- Credits "SendToDiscord · created by logblast" always visible in the footer.

## Colors

Neutral Sun Valley surfaces with a single blue accent and three restrained status colours, each defined per theme and each at least 4.5:1 on its theme's surface.

### Primary
- **Sun Valley Sky** (accent-dark) / **Sun Valley Cobalt** (accent-light): sv-ttk's own accent. Fills the Browse button (Accent.TButton) and the drop-zone glyph. Nowhere else in the app chrome (sv-ttk also uses it for the selected radio button and progress bar, which is the theme's own behaviour, not an app choice).

### Neutral
- **Graphite** (surface-dark) / **Paper** (surface-light): sv-ttk window background; the drop-zone and queue canvases are painted with the same value looked up from the TFrame style, so they never show as separate panels.
- **Ink** (ink-dark / ink-light): sv-ttk foreground; file names, the size-limit label, the drop hint, and the running status line.
- **Dim** (dim-dark / dim-light): secondary text (output-name explanation, "Waiting", "Cancelled", footer credits) and the drop zone's dashed outline. 6.5:1 and 6.4:1 on their surfaces.

### Status
- **OK green** (ok-dark / ok-light): "OK · 0.8 MB" after a successful encode.
- **Amber** (warn-dark / warn-light): "Skipped: …" and OK results flagged "long for this limit, low quality".
- **Failure red** (error-dark / error-light): "Failed: …", and the drop zone's sub-line when FFmpeg is missing.

### Brand (installer and icon only)
- **Deep Slate** (brand-slate) and **Installer Sky** (brand-sky): the icon and the MSI dialog and banner art. Not used in the app window, which takes its colours from sv-ttk.

### Named Rules
**The One Accent Rule.** The accent marks the single primary action (Browse) and the glyph. A second accent-filled button on the same screen is a defect; secondary actions ("Show in folder") use the plain TButton.

**The Per-Theme Pair Rule.** Every app-defined colour exists as a dark and a light value in the `COLORS` dict, chosen against that theme's sv-ttk surface and checked at 4.5:1 or better. Never add a colour for one theme only.

## Typography

**Display Font:** Segoe UI Variable Display Semibold (sv-ttk SunValleySubtitleFont)
**Body Font:** Segoe UI Variable Text (sv-ttk SunValleyBodyFont, the theme default)

**Character:** The Windows 11 system face, used exactly as the platform does; the app adds no typeface of its own.

### Hierarchy
- **Title** (600, 20px): the drop hint "Drop videos here" only, via the Hint.TLabel style.
- **Body** (400, 14px): everything else: radio labels, file names, status lines, buttons, footer.

### Named Rules
**The Named Font Rule.** Text uses sv-ttk's named fonts (SunValley*Font), never a literal family and size, so the startup DPI rescale reaches it.

## Layout

A single column inside the window's outer padding (20px left and right, 16px top, 12px bottom). Window opens at 680 × 520 and cannot shrink below 560 × 420.

- **Row 0, size limit:** "Size limit" then three radio buttons (20 MB · Free, 50 MB · Nitro Basic, 500 MB · Nitro), left-aligned, 12px after the label and 14px between choices.
- **Row 1, drop zone:** 14px above and below. Fills all remaining height while the queue is empty; with the first file it stops expanding and keeps its 170px height. Its content block is stacked from the widgets' own requested heights and centred: 32px glyph, 8px gap, hint, sub-line, 12px gap, Browse.
- **Row 2, queue:** appears with the first file and takes the expanding weight. A scrolling list of rows, each separated by a thin sv-ttk separator; the scrollbar appears only when the rows overflow.
- **Row 3, footer:** 10px above, a separator, 8px gap, then the credits left-aligned.

Queue rows: 8px vertical padding, name on line one, status 2px below; the right column (160px progress bar while encoding, "Show in folder" when done) sits 16px from the text and spans both lines.

**The DPI Rule.** Every pixel value in the app goes through `App.px()`. A literal pixel count passed straight to Tk is a defect.

## Elevation & Depth

Flat. No shadows and no raised panels: the drop zone and the queue are painted the same colour as the window. Structure comes from one dashed outline (the drop zone) and thin separators (between rows and above the footer). Depth effects on controls are sv-ttk's own sprites.

## Shapes

The drop zone is a square-cornered dashed rectangle (1px, dash 4 on 4, in Dim). Controls keep sv-ttk's Fluent sprite shapes (slightly rounded buttons, circular radio buttons, thin progress track); the app draws no other shapes.

The glyph is the brand mark redrawn in Tk: a filled play triangle (22 wide, 26 tall) between two open chevrons (8 deep, 18 tall, 3px stroke, round caps), all in the accent, 60px across.

## Components

### Buttons
- **Primary (Browse…):** sv-ttk Accent.TButton: accent fill; text white in light, black in dark; padding 2px 8px 3px. One per screen, inside the drop zone. Disabled when FFmpeg is missing.
- **Secondary (Show in folder):** sv-ttk plain TButton, shown on a row once its encode succeeds. Opens Explorer with the output selected.
- **Hover / Focus / Pressed:** sv-ttk's sprite states; the app adds none.

### Radio buttons (size limit)
sv-ttk TRadiobutton in a horizontal row. The choice is saved to `%APPDATA%\SendToDiscord\config.json` on change.

### Drop Zone (signature)
A Tk canvas, redrawn on every resize: dashed Dim outline, accent glyph, Title hint, Dim sub-line ("Each one is re-encoded beside the original as name_discord.mp4"), Browse. Accepts files dropped from Explorer anywhere on the window.

### Queue Row (signature)
Two lines of Body text. Line one: the file name, elided from the middle at 64 characters so the start and extension stay readable. Line two, the status, coloured by outcome: Dim "Waiting", Ink "Encoding · 63% · pass 2 of 2" with the progress bar, OK green "OK · size", Amber "Skipped: reason" or "OK · size · long for this limit, low quality", Red "Failed: reason", Dim "Cancelled".

## Do's and Don'ts

### Do:
- **Do** take colours from sv-ttk or the per-theme `COLORS` dict, in both a dark and a light value, each at least 4.5:1 on its surface.
- **Do** route every pixel size through `App.px()` and every font through an sv-ttk named font.
- **Do** keep the accent on the single primary action and the glyph.
- **Do** write status lines as "Outcome · detail" with the middle dot separator, in sentence case.
- **Do** keep the credits "SendToDiscord · created by logblast" visible in the window footer (brand commitment).

### Don't:
- **Don't** use Discord's logo, wordmark, "blurple" or any Discord brand asset; SendToDiscord is not affiliated with Discord (brand commitment). Discord's name appears only in plain text.
- **Don't** add encoder settings (bitrate, codec, resolution) to the window; the size limit is the only choice.
- **Don't** theme controls beyond sv-ttk or paint panels in a colour different from the window background.
- **Don't** use the installer's slate and sky inside the app window; the window follows the system theme.
