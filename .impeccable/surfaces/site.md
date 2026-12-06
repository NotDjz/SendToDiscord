# Surface brief: presentation page (docs/index.html)

- **Scope:** the one-page site at https://notdjz.github.io/SendToDiscord/, served by GitHub Pages from `main:/docs`.
- **Mode:** Persuade.
- **Audience:** anyone with a video too big for Discord's upload limit, on Windows.
- **Job:** understand in seconds what the tool does, believe it keeps quality, and download it.
- **Action:** Download for Windows (the latest release page, which carries the MSI).
- **Proof:**
  - the real app window, rendered as the page;
  - a measured encode: *Big Buck Bunny*, a 2:04 extract, 1080p 60 fps, 44.4 MB → 18.1 MB at 720p 30 fps, same length, 129 s on the owner's PC;
  - matched frames;
  - real screenshots of the app in light and dark;
  - a demo that runs the app's own decision rule (`docs/plan.js`, kept equal to `encode.plan` by `tests/test_site.py`).
- **Constraints:**
  - Short, plain words, no hype, no bitrates up front.
  - Nothing of Discord's brand; "not affiliated with Discord" and "created by logblast" visible.
  - Strict CSP: no inline CSS or JS, nothing fetched from elsewhere.
- **Undecided:** nothing.

## Direction contract

THESIS: The page is the app. A visitor meets the SendToDiscord window at life size, and its drop zone does what the app's does: it takes a video and says what will happen to it. It refuses the category default, a headline over a screenshot over a row of feature cards.

OWN-WORLD:
- Night desk: a deep blue-black ground (#14161f) around one large window in sv-ttk dark (#1c1c1c surface, #2c2c2c separators).
- The sky accent #57c8ff only on the primary action, the glyph and the selected limit. Status green #6ccb5f on results. Dim text #a0a0a0.
- Schibsted Grotesk ExtraBold for the one headline inside the zone; Hanken Grotesk for everything else, at the app's quiet sizes.
- Window chrome drawn in CSS (title bar, radios, dashed zone, queue rows), with no fake caption buttons that pretend to work.

STORY:
1. The visitor reads "Drop a video. Get a copy that fits Discord." inside a drop zone.
2. They drop a real file, or drag "Try a length": the queue answers with what the app would pick at their limit.
3. They see a measured result row, open the before and after, and download.

FIRST VIEWPORT:
- At 1440×900, the window fills the screen inside a 34 px night margin.
- Title bar with the icon and "SendToDiscord". Under it, a size-limit radio row (working: it drives the demo).
- Then the dashed zone, centred and filling the height the window has left (about 60 % at 1440×900; it is the drop target, as the app's zone fills its empty window): glyph, 70 px headline, a one-line lede, then "Download for Windows" (accent) beside "Choose a video" (outline, keyboard access to the demo).
- Below the zone, two queue rows: the measured Big Buck Bunny result (OK · 18.1 MB) with a "Before and after" chip, and the "Try a length" row with its slider.
- Window footer: "SendToDiscord · created by logblast · not affiliated with Discord".
- Signature interaction: dropping a video anywhere on the window adds a row at the top of the queue, which settles into place in about 200 ms.

FORM: the app's own window as the page carrier, position 3 on the ordered list (dealt), seed:0ef2788d169b7ce4.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
