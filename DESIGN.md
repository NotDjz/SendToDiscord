---
name: SendToDiscord
description: Drop a video, get a copy that fits Discord's upload limit. A native Windows desktop tool window (Tk + sv-ttk), plus a one-page presentation site (docs/) that renders that window at life size. Tokens prefixed web- belong to the site only.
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
  web-night: "#14161f"
  web-surface: "#1c1c1c"
  web-chrome: "#202020"
  web-line: "#2c2c2c"
  web-edge: "#3a3a3a"
  web-ink: "#fafafa"
  web-soft: "#c8c8c8"
  web-dim: "#a0a0a0"
  web-accent: "#57c8ff"
  web-on-accent: "#0b0c10"
  web-ok: "#6ccb5f"
  web-warn: "#f5b041"
  web-rule: "#6b6b6b"
typography:
  title:
    fontFamily: "Segoe UI Variable Display Semibold, Segoe UI, sans-serif"
    fontSize: "20px"
    fontWeight: 600
  body:
    fontFamily: "Segoe UI Variable Text, Segoe UI, sans-serif"
    fontSize: "14px"
    fontWeight: 400
  web-display:
    fontFamily: "Schibsted Grotesk, Segoe UI Variable Display, Segoe UI, sans-serif"
    fontSize: "clamp(2.4rem, 5.6vw, 4.6rem)"
    fontWeight: 800
    lineHeight: 1.02
    letterSpacing: "-0.02em"
  web-display-wide:
    fontFamily: "Schibsted Grotesk, Segoe UI Variable Display, Segoe UI, sans-serif"
    fontSize: "clamp(2.4rem, 4.9vw, 4.4rem)"
    fontWeight: 800
    lineHeight: 1.02
    letterSpacing: "-0.02em"
  web-headline:
    fontFamily: "Schibsted Grotesk, Segoe UI Variable Display, Segoe UI, sans-serif"
    fontSize: "clamp(1.9rem, 3.4vw, 2.75rem)"
    fontWeight: 800
    lineHeight: 1.08
    letterSpacing: "-0.02em"
  web-lead:
    fontFamily: "Hanken Grotesk, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 400
    lineHeight: 1.55
  web-body:
    fontFamily: "Hanken Grotesk, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.55
  web-label:
    fontFamily: "Hanken Grotesk, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "0.9rem"
    fontWeight: 400
    lineHeight: 1.55
  web-mono:
    fontFamily: "ui-monospace, Cascadia Mono, Consolas, monospace"
    fontSize: "0.92em"
    fontWeight: 400
rounded:
  web-window: "12px"
  web-zone: "10px"
  web-control: "8px"
spacing:
  xs: "2px"
  sm: "8px"
  md: "12px"
  lg: "14px"
  xl: "16px"
  window-x: "20px"
  web-gutter: "clamp(12px, 8.3vw, 120px)"
  web-inset: "calc(clamp(16px, 2.8vw, 40px) + 1px)"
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
  web-window:
    backgroundColor: "{colors.web-surface}"
    textColor: "{colors.web-ink}"
    rounded: "{rounded.web-window}"
  web-titlebar:
    backgroundColor: "{colors.web-chrome}"
    textColor: "{colors.web-dim}"
    typography: "{typography.web-label}"
    height: "40px"
    padding: "0 16px"
  web-button-primary:
    backgroundColor: "{colors.web-accent}"
    textColor: "{colors.web-on-accent}"
    rounded: "{rounded.web-control}"
    height: "48px"
    padding: "0 24px"
  web-button-primary-hover:
    backgroundColor: "#7dd5ff"
  web-button-secondary:
    textColor: "{colors.web-ink}"
    typography: "{typography.web-body}"
    rounded: "{rounded.web-control}"
    height: "48px"
    padding: "0 24px"
  web-button-small:
    textColor: "{colors.web-ink}"
    typography: "{typography.web-label}"
    rounded: "{rounded.web-control}"
    height: "38px"
    padding: "0 14px"
  web-drop-zone:
    textColor: "{colors.web-ink}"
    rounded: "{rounded.web-zone}"
  web-queue-row:
    textColor: "{colors.web-ink}"
    typography: "{typography.web-body}"
    padding: "10px 0"
  web-status:
    textColor: "{colors.web-dim}"
    typography: "{typography.web-label}"
  web-site-footer:
    textColor: "{colors.web-dim}"
    typography: "{typography.web-label}"
    padding: "22px 0 40px"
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

### Web page (docs/)

**Web surface: "The Window on the Night Desk"**

The presentation site (`docs/index.html`, `docs/style.css`, `docs/demo.js`) is the app's window at life size on a night desk: a deep blue-black ground around one large window in sv-ttk dark, with a CSS-drawn title bar (icon and name, no fake caption buttons), a working size-limit radio row, the dashed drop zone carrying the one headline, live queue rows, and the window footer. The drop zone and the "Try a length" row run the app's own decision rule in the browser. Below the window, plain sections on the night ground carry the proof (measured figures, matched frames, real screenshots) and a site footer.

The site is dark only by design (the night desk is the world); the app's light/dark pairing does not apply to it. It shares the app's accent, status colours and Dim, and adds its own typefaces, because a web page cannot rely on Segoe UI Variable being present. Tokens for the site are the `web-` entries in the frontmatter; in the CSS they are the `:root` custom properties of the same names without the prefix (`--night`, `--surface`, `--accent`, ...).

**Key Characteristics (web):**
- The window is the page carrier; the hero is the drop zone, not a headline over a screenshot.
- Accent on three things only: Download for Windows, the glyph, the selected size limit.
- Strict CSP: no inline style or script, fonts self-hosted, nothing fetched from elsewhere.
- Measured figures set in tabular numerals.
- Credits "created by logblast" and "not affiliated with Discord" in both the window footer and the site footer.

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

**The Per-Theme Pair Rule.** Every app-defined colour exists as a dark and a light value in the `COLORS` dict, chosen against that theme's sv-ttk surface and checked at 4.5:1 or better. Never add a colour for one theme only. (App only; the web page is dark only, see below.)

### Web page (docs/)

The app's dark palette set on a blue-black night, dark only.

- **Primary: Sky** (web-accent, `--accent`): the same value as the app's accent-dark. Fills Download for Windows, colours the glyph, fills the selected limit's radio ring, the focus ring, the text selection, the drag-over zone border (with a 6% accent wash) and the new-row settle tint. Body links default to it; the site-footer links override it.
- **On Accent** (web-on-accent, `--on-accent`): text on the accent fill (the primary button, selections).
- **Night** (web-night, `--night`): the desk: page background around the window and under every section below it.
- **Graphite** (web-surface, `--surface`): the window body, sv-ttk dark.
- **Chrome** (web-chrome, `--chrome`): the title bar.
- **Line** (web-line, `--line`): separators between queue rows, list lines, above the window footer.
- **Edge** (web-edge, `--edge`): the rule above the site footer, and the window's 1px border.
- **Rule** (web-rule, `--rule`): the drop zone's dashed outline and the secondary buttons' border, 3.1:1 on the surface (the WCAG floor for a control's outline).
- **Ink** (web-ink, `--ink`): headings, file names, button text, measured figures.
- **Soft** (web-soft, `--soft`): the lede, body paragraphs below the window, radio labels, code, and the site-footer links (underlined).
- **Dim** (web-dim, `--dim`): status lines, meta and hint lines, captions, title-bar text, both footers, the before/after arrow.
- **OK green** (web-ok, `--ok`) and **Amber** (web-warn, `--warn`): queue status outcomes, as in the app.

**The Three Accents Rule (web).** On the page, the accent fills only the primary action (Download for Windows), the glyph and the selected size limit, plus the system affordances that follow from them (focus ring, selection, drag-over). The before/after arrow is Dim; site-footer links are Soft with an underline; secondary buttons are outlined in neutral grey.

## Typography

**Display Font:** Segoe UI Variable Display Semibold (sv-ttk SunValleySubtitleFont)
**Body Font:** Segoe UI Variable Text (sv-ttk SunValleyBodyFont, the theme default)

**Character:** The Windows 11 system face, used exactly as the platform does; the app adds no typeface of its own.

### Hierarchy
- **Title** (600, 20px): the drop hint "Drop videos here" only, via the Hint.TLabel style.
- **Body** (400, 14px): everything else: radio labels, file names, status lines, buttons, footer.

### Named Rules
**The Named Font Rule.** Text uses sv-ttk's named fonts (SunValley*Font), never a literal family and size, so the startup DPI rescale reaches it. (App only.)

### Web page (docs/)

**Display Font:** Schibsted Grotesk ExtraBold 800, self-hosted woff2 (with Segoe UI Variable Display, Segoe UI, sans-serif)
**Body Font:** Hanken Grotesk variable 400-600, self-hosted woff2 (with Segoe UI Variable Text, Segoe UI, system-ui, sans-serif)
**Mono Font:** ui-monospace, Cascadia Mono, Consolas, monospace (system faces, not hosted)

**Character:** A heavy, tight grotesk for the few loud lines against a quiet, open grotesk at the app's modest sizes; together they read as the app's voice raised once.

- **Display** (web-display): the one h1 inside the drop zone, two lines, max 20ch, balanced.
- **Headline** (web-headline): section h2s below the window.
- **Display numbers** (Schibsted 800, clamp(2.2rem, 5vw, 3.4rem), line-height 1): the measured sizes in the proof section.
- **Lead** (web-lead): the one-line lede under the h1.
- **Body** (web-body): paragraphs, file names, button text (600).
- **Label** (web-label): status lines, radios, title bar, meta, captions, footers, small buttons (500).
- **Mono** (web-mono): file names in running text such as `name_discord.mp4`, in Soft.

The primary button is the one control set in the display face (Schibsted 800, 1.08rem, -0.01em).

**The Tabular Figures Rule (web).** Measured figures (sizes, durations, percentages in status lines) are set with `font-variant-numeric: tabular-nums`.

**The Self-Hosted Rule (web).** Every web font is a woff2 in `docs/fonts/`, split latin / latin-ext by `unicode-range`, `font-display: swap`. No font CDN: the CSP's `font-src 'self'` forbids it.

## Layout

A single column inside the window's outer padding (20px left and right, 16px top, 12px bottom). Window opens at 680 × 520 and cannot shrink below 560 × 420.

- **Row 0, size limit:** "Size limit" then three radio buttons (20 MB · Free, 50 MB · Nitro Basic, 500 MB · Nitro), left-aligned, 12px after the label and 14px between choices.
- **Row 1, drop zone:** 14px above and below. Fills all remaining height while the queue is empty; with the first file it stops expanding and keeps its 170px height. Its content block is stacked from the widgets' own requested heights and centred: 32px glyph, 8px gap, hint, sub-line, 12px gap, Browse.
- **Row 2, queue:** appears with the first file and takes the expanding weight. A scrolling list of rows, each separated by a thin sv-ttk separator; the scrollbar appears only when the rows overflow.
- **Row 3, footer:** 10px above, a separator, 8px gap, then the credits left-aligned.

Queue rows: 8px vertical padding, name on line one, status 2px below; the right column (160px progress bar while encoding, "Show in folder" when done) sits 16px from the text and spans both lines.

**The DPI Rule.** Every pixel value in the app goes through `App.px()`. A literal pixel count passed straight to Tk is a defect. (App only.)

### Web page (docs/)

The window sits inside the night margin: `web-gutter` left and right, clamp(12px, 2.4vw, 34px) on top, and it is at least the viewport height minus that margin twice, so at 1440 × 900 it fills the first screen. Inside, the pane is a flex column: limits row, then the zone (flex 1, 16px above, 8px below), then the queue, then the window footer. Below the window, sections align their text with the pane's inner edge (`web-inset`) and open with clamp(64px, 9vw, 112px) of night above; the site footer sits clamp(72px, 10vw, 120px) below, indented by gutter plus inset. Body copy below the window caps at 66ch.

At 760px and below: the frame and screenshot pairs stack to one column, the "Try a length" row wraps its slider to full width, the measured figures stack and the arrow is hidden.

## Elevation & Depth

Flat. No shadows and no raised panels: the drop zone and the queue are painted the same colour as the window. Structure comes from one dashed outline (the drop zone) and thin separators (between rows and above the footer). Depth effects on controls are sv-ttk's own sprites.

### Web page (docs/)

Flat inside the window, exactly like the app. The one shadow is the window's own lift off the night desk (`0 30px 80px -20px rgba(0,0,0,.6), 0 2px 6px rgba(0,0,0,.3)`), standing in for the OS window shadow. Nothing else on the page casts a shadow.

## Shapes

The drop zone is a square-cornered dashed rectangle (1px, dash 4 on 4, in Dim). Controls keep sv-ttk's Fluent sprite shapes (slightly rounded buttons, circular radio buttons, thin progress track); the app draws no other shapes.

The glyph is the brand mark redrawn in Tk: a filled play triangle (22 wide, 26 tall) between two open chevrons (8 deep, 18 tall, 3px stroke, round caps), all in the accent, 60px across.

### Web page (docs/)

Softer corners than the app, sized to a window seen at life size: the window at 12px with a 1px #333 border, the drop zone at 10px with a 2px dashed #6b6b6b outline, buttons at 8px, figures at 8px with a 1px border. Radios are drawn as 20px rings (2px #7a7a7a), the selected one a 6px accent ring. The glyph is the same mark as an inline SVG (64 × 28 viewBox, 3.5 stroke, round caps) in `currentColor`, clamp(52px, 5vw, 72px) wide.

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

### Web page (docs/)

The page's controls are the window's controls, redrawn in CSS with web sizes (48px touch targets).

- **Primary button (Download for Windows):** accent fill and border, On Accent text, Schibsted 800; hover lightens to #7dd5ff. One per page, in the drop zone.
- **Secondary button (Choose a video):** transparent, 1px #555 border, Ink text, Hanken 600; hover fills #2a2a2a with a #777 border. A `<label>` for a visually hidden file input; the input's focus draws the accent ring on the label.
- **Small button (Before and after):** the secondary style at 38px, Label size, weight 500, inside a queue row.
- **All buttons:** press nudges 1px down; transitions 180ms on `--ease`.
- **Focus:** a 2px accent outline, 3px offset, on every focusable element.
- **Size-limit radios:** native radios with `appearance: none`, drawn as rings; they drive the demo.
- **Drop zone (signature):** glyph, h1, lede, the two buttons, a Dim meta line and a Dim hint. Dragging a file over it turns the border accent with a faint accent wash (200ms).
- **Queue row (signature):** name (ellipsis) over a Label-size status in Dim, OK or Amber, a control on the right, a Line separator below. A dropped file adds a row at the top that settles in (one 220ms animation on `--ease`: up 8px with a faint accent tint). The "Try a length" row carries a range slider in the accent.
- **Window footer and site footer:** Dim Label text; the site footer's links are Soft and underlined.

**Demo behaviour.** `demo.js` writes every string with `textContent`, never as HTML. Its decision rule lives in `docs/plan.js`, which mirrors the app's `encode.plan`; `tests/test_site.py` keeps the two equal. A dropped file is read locally for its length and never leaves the browser.

**The One Settle Rule (web).** Motion is one settle animation (220ms, `--ease` = cubic-bezier(.16, 1, .3, 1)) on a new queue row, and 180-200ms transitions on hover, radio and drag-over states. All animation and transition is disabled under `prefers-reduced-motion: reduce`.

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

### Web page (docs/): Do:
- **Do** take every web colour, size and easing from the `:root` custom properties in `docs/style.css` (the `web-` tokens).
- **Do** keep the accent on Download for Windows, the glyph and the selected size limit; Dim for the before/after arrow, Soft underlined for site-footer links.
- **Do** keep all CSS in `style.css` and all JS in modules under `docs/`, fonts and images self-hosted, so the CSP (`default-src 'none'`, `'self'` only) holds.
- **Do** write demo text with `textContent`, and change `docs/plan.js` only together with `encode.plan` so `tests/test_site.py` stays green.
- **Do** set measured figures in tabular numerals.
- **Do** keep "created by logblast" and "not affiliated with Discord" in both the window footer and the site footer (brand commitment).
- **Do** keep motion to the one row settle and short state transitions, all off under `prefers-reduced-motion`.

### Web page (docs/): Don't:
- **Don't** add inline `style` attributes, inline `<script>`, or any third-party request (font CDN, analytics, embeds).
- **Don't** draw fake caption buttons (minimise, maximise, close) on the CSS title bar; nothing on the window pretends to work.
- **Don't** add a second accent-filled button to the page.
