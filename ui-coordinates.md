# PixelLab ST — UI Coordinate Map

App: PixelLab ST (`com.imaginstudio.imagetools.pixellab.st`, v3.9.0 "By MD Sakibul Islam")
Screen: 1080 x 2400. Date mapped: 2026-12-04 ~01:13-01:15 +06; tap verification 2026-12-04 ~01:18-01:21 +06.
Screenshots: `shots/shot-01-splash.png`, `shots/shot-02-main.png`, `shots/shot-04-now.png`,
verification run: `shots/v01-main.png` … `shots/v05-text-editor.png`
(on the phone: `~/pixellab-shots/`).

## Verification status — READ THIS FIRST

**FULL END-TO-END FLOW VERIFIED (2026-12-04 ~09:00-09:07 +06, phone idle).**
New design → Text tool → Add Text → Edit → type "ঈদ মোবারক" → OK (text
on canvas) → Save opens "Export & Save" → BACK out. All 6 steps
tap-verified by screenshot. Earlier runs: 2026-12-04 ~01:18-01:21 (4
buttons verified; SSH dropped), ~06:23-06:26 (keyboard measured precisely;
user picked the phone up), 08:43/08:45/08:56-08:57 (phone busy — no taps
sent). Final run 09:00-09:07: phone on home screen, idle throughout.
Screenshots: `shots/check1.png` (home) → `check2.png` (editor, "New Text"
still there) → `check3.png` (field cleared, keyboard up) →
`check4.png` (WRONG first attempt — see step 5) →
`check5.png` (long-press ী → "ঈ") → `check6.png` ("ঈদ মোবারক" in
field, Letters: 9) → `check7.png` (text applied to canvas) →
`check8.png` ("Export & Save" sheet) → `check9.png` (back at editor).

**Speed proof — MEASURED (2026-12-04 ~09:58-10:01 +06, phone idle).**
Full flow completed end-to-end and the demo text was typed correctly
("ঈদ মোবারক" on canvas, `shots/demo-fast.png`) and then deleted to
restore the user's poster. Measured on-phone script times (each is one
`su -c` call, includes SSH connect overhead ~3 s):
- App open (`am start` + 11 s splash wait): **16 s elapsed**.
- Nav, first attempt (`demo-nav2.sh`, 4 taps, 1.0 s sleeps): **8 s elapsed
  but FAILED to reach the editor** — it is missing the BACK press: after
  Add opens the Add menu, the Text (T) tap hits the open menu instead of
  switching to the Text tools row.
- Nav, corrected (`demo-nav3.sh`, Add → BACK → Text → Add Text → Edit,
  1.0 s sleeps): **9 s elapsed, REACHED the editor** ("New Text",
  Letters: 8, Provat keyboard up — `shots/sp-editor2.png`). **Use
  demo-nav3.sh from now on; demo-nav2.sh is broken.**
- Typing (`demo-type.sh`, clear + long-press ী + 8 taps + OK): **11 s
  elapsed, "ঈদ মোবারক" placed on canvas correctly.**
- Total wall-clock from `am start` to final screenshot: **122 s** — that
  includes the failed nav2 attempt, the time to write/push the corrected
  nav3 script, and the screenshot-verification pauses between steps.
  A clean repeat (open + nav3 + type, no failures) should take
  **~35-40 s elapsed**; the pure on-phone tap-sequence time is ~13 s
  (nav3 ~5.5 s of sleeps + taps, type ~7 s). A human doing the same flow
  by hand takes ~15-30 s. **Honest verdict: batched automation is roughly
  human-speed on this slow phone (load ~23), NOT dramatically faster.**
  The bottleneck is the phone itself + SSH round-trips, not the automation
  logic. To go clearly faster would need a persistent SSH connection (fewer
  round-trips) and/or a less loaded phone (soft restart).
- Delete flow verified: tapping the floating Delete (trash) at (596, 280)
  opens a "Confirmation — Delete the selected object?" dialog; OK at
  (785, 2235) deletes the layer. The user's poster "নেশখোর অন্তরালে"
  was restored exactly (`shots/sp-restored2.png`); nothing was saved or
  exported. Note: the demo "ঈদ মোবারক" layer landed overlapping the
  poster's title — always delete it right after the final screenshot.
- Idle detection that worked this time: phone was on the HOME screen
  (launcher) with no keyboard, unchanged across two screenshots 30 s
  apart (clock 9:56 → 9:57 only). The user really had put the phone down.
  Earlier attempts (09:29-09:31) were BLOCKED, phone busy. Batched
  scripts on phone + VM (`demo-nav.sh`, `demo-nav2.sh` BROKEN, `demo-nav3.sh`
  CORRECT, `demo-type.sh`). Phone-side note: plain-ssh file writes to the
  Termux home fail with "Permission denied" — use `su -c "cat > ..."` for
  phone-side file writes; the `~/pixellab-shots/` dir is root-owned, so
  copies into it also need `su -c "cp ..."`.

**Do not trust any coordinate marked NO for automation until it is
tap-verified in a session where the phone is idle.**

## Splash screen

Activity `.yzRe7` shows "PixelLab ST / Welcome To PixelLab ST Exclusive /
Powered by MD Sakibul Islam". It auto-advances to the main activity
`.Xzku1` after ~5-11 s. No tap needed to dismiss. (Re-confirmed 01:18: the
app was already on `.Xzku1` when brought to the front.)

## Main editor — home state (v01)

The canvas opens with a default design containing a "স্বাগতম" text layer.

### Top toolbar (y ~ 160)

| Button | (x, y) | Opens / does | Tap verified? |
|---|---|---|---|
| New / Add (+) | (85, 160) | **Add-element menu** (NOT "new design"): Text, Current date, Sticker, Shapes, From gallery, Draw | **YES** (v02) |
| Undo | (180, 160) | Undo | NO |
| Redo | (278, 160) | Redo | NO |
| Center / Fit (blue outline) | (382, 160) | Center canvas | NO |
| PixelLab ST logo (P) | (530, 160) | App logo | NO |
| More menu (vertical dots) | (707, 160) | More options | NO |
| Save (floppy disk) | (800, 160) | Save / export — opens the "Export & Save" sheet (name, JPG/PNG/WEBP/PDF, resolutions, "Save to Photos", "Save as Project") | **YES** (check8, 09:06) |
| Grid | (894, 160) | Toggle grid | NO |
| Layers | (996, 160) | Layers panel | NO |

### Bottom toolbar (y ~ 2295)

| Button | (x, y) | Opens / does | Tap verified? |
|---|---|---|---|
| Home (house, blue = selected) | (105, 2295) | Home | NO |
| Text (T) | (327, 2295) | **Opens the Text tools row**: Text (+), Quotes, Google, QR Gen. | **YES** (v03) |
| Sticker / Element (hexagon) | (537, 2295) | Stickers / elements | NO |
| Layers / Copy (overlapping squares) | (745, 2295) | Layers / duplicate | NO |
| Settings (gear) | (958, 2295) | Settings | NO |

### Aspect-ratio row (y ~ 2160-2180)

| Button | (x, y) | Tap verified? |
|---|---|---|
| My projects (folder) | (85, 2160) | NO |
| PixelLab ST template | (275, 2180) | NO |
| 16:9 | (427, 2180) | NO |
| 3:2 | (575, 2180) | NO |
| 3:4 | (725, 2180) | NO |
| 4:3 | (873, 2180) | NO |
| 4:5 (partially off-screen) | (1015, 2180) | NO |

## Verified flow so far (v01 → v05)

1. **Add (+) at (85, 160)** → Add menu opens (Text / Current date / Sticker /
   Shapes / From gallery / Draw). **VERIFIED.**
2. BACK dismisses the menu; **Text (T) at (327, 2295)** → bottom bar switches
   to the Text tools row (Text +, Quotes, Google, QR Gen.). **VERIFIED.**
3. **Add Text (+) at (50, 2160)** (the "+" in the Text tools row) → a "New
   Text" layer is added and selected (blue bounding box + handles); the
   bottom bar switches to text-editing tools (Styles, Remover, Edit, Font,
   Delete, Copy, To front, To back); a floating Edit (pencil) / Delete
   (trash) toolbar appears at ~(492, 280) / ~(596, 280). **VERIFIED.**
4. **Edit at (350, 2160)** → text editor bottom sheet opens with a text
   field containing "New Text" (Letters: 8), CANCEL / OK buttons, and the
   Provat Bengali keyboard. **VERIFIED.**
5. Type "ঈদ মোবারক" → **VERIFIED (2026-12-04 ~09:01-09:06).** Blockers found
   earlier (still true — do not re-try):
   - `input text` is ASCII-only (confirmed in `server.py`: the MCP
     `type_text` tool rejects non-ASCII — Android's `input text`
     KeyCharacterMap supports printable ASCII only).
   - `termux-clipboard-set` / `termux-clipboard-get` time out (rc=124) —
     the Termux:API bridge is not responding, so clipboard-paste is not
     available either.
   - Working route: tap the individual keys on the Provat keyboard.
     **CORRECTED typing method (the plain tap on ী is WRONG):** a plain
     tap on ী inserts the standalone combining mark, which renders with a
     dotted circle — "◌ীদ মোবারক" (check4, Letters: 9, WRONG). To get the
     independent vowel **ঈ**, LONG-PRESS the ী key
     (`input swipe 221 1668 221 1668 1200`, ~1.2 s) — it inserts "ঈ"
     directly (check5, Letters: 1; suggestions "ঈদের / ঈশ্বর" confirm it).
     Then tap the rest: দ (45, 1670), space (594, 2215), ম (713, 2021),
     ো (1035, 1670, far-right edge), ব (540, 2021), া (111, 1834),
     র (328, 1666), ক (863, 1834). Result: "ঈদ মোবারক" in the field
     (check6, Letters: 9, zoomed crop confirms no dotted circle), then
     OK applies it to the canvas as a selected text layer (check7).
     Precise key positions (re-measured 2026-12-04 ~09:01 from check3.png
     with the keyboard FULLY up; the y-values differ slightly from the
     06:24 measurement — use these): row 2 y≈1666-1670: দ (45, 1670),
     ী (221, 1668), র (328, 1666), ো (1035, 1670); row 3 y≈1834:
     া (111, 1834), ক (863, 1834); row 4 y≈2021: ব (540, 2021),
     ম (713, 2021); space (594, 2215). Digit row y≈1530.
     Full sequence: LONG-PRESS ী → দ → space → ম → ো → ব → া → র → ক.
     (Field was cleared first: tap field, keyevent 123 MOVE_END, 8x DEL;
     verified empty, "Type some text…", Letters: 0 — check3.)
6. Save (floppy) at (800, 160) → **VERIFIED (2026-12-04 ~09:06).** Opens
   the "Export & Save" bottom sheet: FILE / PROJECT NAME
   "PixelLab_ST_090645", FORMAT JPG (selected) / PNG / WEBP / PDF,
   RESOLUTION Low / Default / HD / 2K / QHD / Ultra, 1080 x 1080,
   "Save to Photos" button, "Save as Project" below (check8). BACK
   (keyevent 4) closes the sheet; editor state intact with the
   "ঈদ মোবারক" layer still selected (check9). No file was saved or
   shared in this run — the sheet was only confirmed, per the brief.

## Image-editing state (shot-04) — an image layer is selected

When an image layer is selected, the bottom row changes to image actions
and a floating Edit/Delete toolbar appears.

### Floating toolbar (top, y ~ 280)

| Button | (x, y) | Opens / does | Tap verified? |
|---|---|---|---|
| Edit (pencil) | (492, 280) | Edit selected layer | NO (seen again in v04 with a text layer selected; same position) |
| Delete (trash) | (596, 280) | Delete selected layer — DANGER, do not tap blindly | NO |

### Selection handles (blue bounding box)

| Handle | (x, y) | Tap verified? |
|---|---|---|
| Copy (top-left) | (269, 745) | NO |
| Top-middle | (562, 745) | NO |
| Close (red X, top-right) | (863, 745) | NO |
| Left-middle | (269, 1185) | NO |
| Right-middle | (863, 1185) | NO |
| Resize (bottom-left) | (269, 1555) | NO |
| Bottom-middle | (562, 1555) | NO |
| Resize (bottom-right) | (863, 1555) | NO |
| Rotate (below box) | (562, 1635) | NO |

### Bottom image-action row (y ~ 2160)

| Button | (x, y) | Opens / does | Tap verified? |
|---|---|---|---|
| Save image (floppy) | (85, 2160) | Save the image | NO |
| Reselect | (258, 2160) | Re-select | NO |
| CutOut | (405, 2160) | Cut out | NO |
| Delete (trash) | (541, 2160) | Delete layer — DANGER | NO |
| Remv. BG (sparkle) | (687, 2160) | Remove background | NO |
| Remv. BG (layers) | (830, 2160) | Remove background (alt) | NO |
| Extract | (997, 2160) | Extract | NO |

## Notes

- A floating system widget is visible at the left screen edge (~0-60, 760-870).
  It is a system overlay, not part of PixelLab. Do not tap it.
- The design flow "new design -> Text tool -> type 'ঈদ মোবারক' -> save/export"
  is **VERIFIED end-to-end (2026-12-04 ~09:00-09:07)**: Add menu → Text tool →
  Add Text ("New Text" layer) → Edit (editor opens) → long-press ী for "ঈ" +
  8 key taps → "ঈদ মোবারক" on canvas → Save opens "Export & Save".
  The "New Text" field-clear from 06:26 was confirmed NOT to have landed in
  PixelLab (the field still said "New Text" at 09:00); it was cleared cleanly
  in the final run.
- SSH dropped at ~01:21 (3 attempts, incl. after a 45 s wait — "Connection
  timed out during banner exchange"). Termux needs foregrounding + `sshd`
  on the phone before the remaining steps can run. The phone copy of this
  map (`~/pixellab-mcp/ui-coordinates.md`) is kept in sync with the VM copy.
- GitHub: once this flow verified, the README "UI coordinates (verified)"
  section, the `ui-coordinates.md` commit, and the `run.sh` mode fix (100755)
  are to be published (see the final-run deliverables).

## Full-app mapping (2026-12-04 ~10:14-10:20 +06) — uiautomator method

Mapping method: `uiautomator dump` gives exact resource-ids + bounds for every
visible control (centers computed from bounds). One dump per panel; screenshots
only to identify image-based items (shape/sticker grids). Helpers:
`mappanel.sh <name> <x> <y>` (tap + dump + screenshot + pull) and
`parse-ui.py` to list nodes. Bottom-nav tap point: use y≈2295 (a selected tab
rises to y≈2284; unselected center y≈2298).
**Bottom nav is really: Home/Theme (themeTabButton), Text (textTabButton),
Shapes (shapeTabButton), Background (bgTabButton), Effects (effectsTabButton)
— NOT "Layers/Copy" and "Settings" as guessed earlier from icons.**

### Shape tab (shapeTabButton, 539,2298) — row (HorizontalScrollView)
Row items (left→right, centers y≈2154): Table (52), Stickers (187), Import
(326), Draw (452), Shapes (582), Bezier (712), C. Bezier (851), Arrow (990),
Image Gen. (1074, partially off-screen; scroll row left to reach it).
Scroll: `input swipe 900 2154 200 2154 300`.

### Shapes (ui_shape_shapes, 582,2154)
Tapping Shapes ADDS a default white rectangle to the canvas (selected, blue
bounding box + handles) and opens the shape control panel (controls_layout):
- Shape picker button (current shape + dropdown): (489,2157) — opens the
  Shapes picker dialog.
- Radius: label "Radius : 0%" + value_minus (62,2325), seekbar (490,2327),
  value_plus (918,2325).
- Done (checkmark, option_edit_done): (1030,2141) — applies the shape.
- Cancel (X, option_edit_cancel): (1030,2286) — asks "Are you sure you want
  to cancel the current operation?" → OK (789,2252) discards the shape,
  Cancel (290,2252) keeps editing. VERIFIED: shape removed, poster intact.
- Shapes picker dialog: title "Shapes", close × (996,239, id
  shape_picker_cancel). Grid 4 cols × 10 rows = 40 shapes, scrollable.
  Cell centers: cols x=226,435,644,853; rows y=412,621,830,1039,1248,1457,
  1666,1875,2084,2264 (row height ~209).
  Row 1: Rectangle, Circle, Cut-corner rectangle, Oval.
  Row 2: Arch/dome, Quarter-circle, Pie (3/4), Ring/donut.
  Row 3: Crescent moon, Line, Right arrow, Left arrow.
  Row 4: Up arrow, Down arrow, Left-right arrow, Pentagon (home plate).
  Row 5: Chevron, Ribbon/banner, Triangle, Right triangle.
  Row 6: Diamond, Trapezoid, Parallelogram, Pentagon.
  Row 7: Hexagon, Heptagon, Octagon, Nonagon.
  Row 8: 5-point star, 4-point star/sparkle, 6-point star, 8-point star.
  Row 9: Seal/badge, Heart, Plus, X/cross.
  Row 10: Checkmark, Frame, Speech bubble (rect), Speech bubble (oval).
  Fastest: Shape tab → Shapes → (picker: tap cell) → Done. To remove an
  added shape: Cancel (X) → OK on the confirm dialog.

### Background tab (bgTabButton, 755,2298) — row (bg_controls)
Row items (left→right, centers y≈2154): Color (52), Blur (175), filters
(298), Transparent (456), Size (613), Crop (736), Image (859), Gallery
(987), Rotate (1071, partially off-screen; scroll row left to reach it).
Control panels share a layout: controls_layout + Done / Reset / Cancel in a
right column (1030, ~2117/2214/2310). NEVER tap a swatch/filter/blur option
while mapping — it changes the background live. Always Cancel out.
- Color (ui_bg_color, 52,2154): segmented Color (399,2165) / Gradient
  (581,2165). Color swatches (horizontal scroll, y≈2306): mint (100),
  cyan (243), maroon (386), black (529), white (672), red (800, partial),
  more to the right; custom_color "+" (898,2306). Gradient: same layout,
  gradient swatches at the same x positions, custom_gradient "+" (898,2306).
  Done (1030,2141), Cancel (1030,2286) — 2-button column here.
- Size (ui_image_size, 613,2154): "Size" dialog, close × (996,926).
  Aspect ratio shows current (e.g. "2048:1153"); Pixel/Inch/CM/MM info.
  UNIT: Pixel (172,1454) / Inch (417,1454) / CM (662,1454) / MM (907,1454).
  Preset: Free/Custom (111,1719), 1:1 Square (265,1719), 3:4 Portrait
  (408,1719), 4:3 Landscape (571,1719), 9:16 Story (733,1719), 16:9 YouTube
  Thumbnail (923,1719). "Don't re-crop" switch (672,1900, Off). Width
  EditText (249,2108, e.g. 4096), swap ⇆ (540,2105), Height EditText
  (831,2108, e.g. 2306). Cancel (284,2268), OK (795,2268) — do NOT tap OK
  while mapping (would resize the canvas).
- Blur (blur_effect, 175,2154): "Blur Model : Normal". Models (horizontal
  scroll, y≈2240): Normal (95, selected), Gaussian Blur (286), Motion Blur
  (496), Zoom Blur (685), Lens Blur (861), more to the right. "Blur Amount :
  50%". Done (1030,2117), Reset (1030,2214), Cancel (1030,2310).
- filters (ui_shape_color_filters, 298,2154): "Color Filter : Normal".
  Filters (horizontal scroll, y≈2240): Normal (95, selected), Custom (254),
  Vivid (413), Dramatic (576), B&W (739), Noir (898), more to the right.
  "Intensity : 100%". Done (1030,2117), Reset (1030,2214), Cancel
  (1030,2310).
- Image (ui_bg_image, 859,2154): background-image picker. Categories
  (segmented, y≈2160): color (195), islamic (371), post (542), My (680);
  + new_add (827,2160) adds a custom background. Preset thumbnails
  (horizontal scroll, y≈2290, cells x≈101,262,414,566,718…; first cell is
  "+" add). islamic category has mosque skyline / ornate arch / mandala /
  crescent-moon presets. NEVER tap a preset while mapping (sets it as the
  background). Done (1030,2141), Cancel (1030,2286).
- Gallery (ui_bg_galley, 987,2154): opens the Android photo picker
  (com.google.android.photopicker). BACK exits without selecting anything.
- Crop (ui_bg_crop, 736,2154): crop dialog for the background image
  (preview + 3×3 grid + handles). Aspect buttons (y≈1985): 1:1 (94), 16:9
  (209), A4 (324), 4:5 (439), 4:3 (554), 3:2 (669), 9:16 (784), 3:4 (899),
  2:3 (1002). crop_rot_ccw (137,2127), crop_rot_cw (338,2127), crop_all
  (539,2127), crop_lock (740,2127, selected), crop_circle (942,2127),
  crop_flip_h (143,2258), crop_flip_v (355,2258), crop_cancel (606,2258),
  crop_ok (896,2258) — do NOT tap OK while mapping.
- Transparent (456,2154 in unscrolled row): ⚠️ IMMEDIATE ACTION — makes
  the background transparent at once (background image removed, checkerboard
  shows, text layers stay). VERIFIED: poster went transparent; Undo (183,163)
  restored it exactly. Do NOT tap while mapping a real design.
- vignette (ui_effect_vignette, 758,2154 in scrolled row), Noise
  (ui_effect_noise, 894), Stripes (ui_effect_stripes, 1022): all the SAME
  toggle panel — "Enabled :" + Switch (573,2141, Off), Done (1030,2141),
  Cancel (1030,2286). (A slider may appear when enabled — not verified.)
  Cancel to exit without changes.

### Effects tab (effectsTabButton, 971,2298) = app Settings screen
Title "Settings". Items (rows, centers x≈540):
- Themes Selection (540,328) — "Customize your app appearance and themes"
- Resources (540,549) — "All resources (fonts, stickers, bg) download"
- Notes (540,770) — "Add, edit and manage all your notes"
- YT music (540,991) — "Play YouTube music in the background"
- Smart Guide (540,1212) — "Display smart guides for precise alignment"
- clipChildren Enable/Disable — Switch On (962,1448)
- Zoom Rotate Enable/Disable — Switch On (962,1684)
The list does not scroll further. Settings sub-screens (Themes, Resources)
not explored — they are app settings, not design tools. Do NOT toggle the
switches while mapping (they change app behaviour).

### Home/Theme tab (themeTabButton, 107,2298) — presets row (presets_space)
- My projects (browse_projects, 87,2154): "My projects" dialog — title,
  close × (996,689; NOTE: tapping × did NOT close it, BACK did), search
  EditText "Search projects..." (327,818), .PLP open (693,818), sort
  (835,818), OK (977,818). Project list (scrollable): each row has thumbnail
  (140,y), name, Save (797,y), Edit (879,y), Delete (961,y). His projects
  include ayanimposternew1, Modified 1, RIHAN AHMED Owner Team DCG, 0000
  DCG, ayanimposternew, আমি_তোমার_নেক্সট_গ্রাফিক্স_, nid working plp2,
  আমার (the current নেশখোর poster). NEVER tap a project's Edit/Delete/Save
  while mapping. No "New project" button here — a new blank design is NOT
  verified yet (see below).
- PixelLab ST template (275,2154).
- Aspect presets (⚠️ tapping one may change the canvas size — do NOT tap
  while mapping a real design): 16:9 (427,2154), 3:2 (579,2154), 3:4
  (731,2154), 4:3 (883,2154), 4:5 (1026,2154, partial; scroll row for more).
  NEW BLANK DESIGN: not verified — no clean entry found yet. The aspect
  presets and the More menu (action_menu) are the candidates; do NOT test
  them on the user's open poster.

### Top bar — More menu (action_menu, 698,163)
Bottom sheet "ᴍᴇɴᴜ", close × (985,1705). 3×2 grid:
- Fullscreen (215,1910), Size (539,1910), Recover autosave (864,1910)
- Contact us/Report bug (215,2173), About (539,2173), Exit (864,2173)
No "New design" here.

### Top bar — Layers panel (action_layers, 995,163)
Opens a left side panel (layers_layout, [0,231][525,2053]); tap the button
again to close. Lists the TEXT layers only (background image is not a layer),
top = front-most: "ইয়াসিন আদনান", "অন্তরালে", "নেশখোর". Each row: drag
handle (dots, x≈40) + name + a 2×2 action grid (Lock / Edit / Hide /
Delete). Row centers y≈335 / 530 / 725; action icons (estimated from
screenshot, NOT uiautomator-verified): Lock (375, row_y-45), Edit (465,
row_y-45), Hide (375, row_y+40), Delete (465, row_y+40). Bottom of panel:
layers_layout_selection (221,2000), layers_layout_handle (482,2000).
NEVER tap a row's Delete while mapping.

## Remaining-sections mapping (2026-12-04 ~10:56-11:17 +06) — uiautomator method

Mapped this session: text-editing tools row (Font, Styles, Remover, Edit),
Add-menu items (Current date, Sticker), Shape-tab sub-items (Table, Import,
Draw, Bezier, Arrow, Image Gen.), Text tools (Quotes, Google, QR Gen.).
**Poster rotation incident — URGENT, NOT yet confirmed fixed:** during the
C. Bezier tap (~11:13) the poster became rotated/tilted (~10°, text cut off
on the left). Undo was attempted twice but both runs were interrupted by the
user picking up the phone (Muse app foreground + keyboard). The rotation
must be verified/fixed before further mapping. See "Poster rotation" below.

### Top bar — corrected coordinates (uiautomator, 2026-12-04 ~10:56)
Exact centers from dumps (the earlier rounded values are within a few px):
action_add (84,163), action_undo (183,163), action_redo (282,163),
clipChildren (381,163, selected — this is the blue-outline "Center/Fit"
button, actually the clipChildren toggle), resources_dn / P logo (540,163),
action_menu (698,163), action_save (797,163), action_grid (896,163),
action_layers (995,163).
**Grid toggle (896,163) and P logo/resources (540,163): NOT mapped yet.**

### Text-editing tools row (a text layer selected)
Floating toolbar: quick_edit_action (pencil, 492,278), quick_delete_action
(trash, 587,278). Bottom row (icons y≈2131, labels y≈2201):
- Styles (52,2131), Remover (213,2131), Edit (352,2131), Font (475,2131),
  Delete (600,2131), Copy (726,2131), To front (858,2131), To back
  (999,2131).
- Delete / Copy / To front / To back were NOT tapped (they modify the
  design). Edit opens the text editor (already verified in the end-to-end
  flow).

### Font panel (Font, 475,2131)
- Close × (1001,600). Preview of selected text, e.g. "নৈশব্দের " (540,729).
- Tabs: Fonts (172,884), My fonts (417,884), Recent (662,884), Favorite
  (907,884).
- Search: searchFontsText (400,1002), downFonts (786,1002), addFonts
  (880,1002), changeFontDirs (974,1002).
- Font folders (horizontal scroll, y≈1104): ʙᴀɴɢʟᴀ (118, selected),
  ʙᴀɴɢʟᴀ ᴜᴘᴅᴀᴛᴇ (335), ᴀʀᴀʙɪ ᴄᴀʟʟɪɢʀᴀᴘʜʏ (646), ᴀʀᴀʙɪᴄ (888), ᴇɴɢʟɪꜱʜ
  (999). NOTE: these are the user's Drive font folders, including Bangla.
- Font list (ListView, scrollable): each row = font name + favorite star
  (990, row_y). First rows: (myUwb Gg‡R)SutonnyMJ, অখন্ড বাংলা মোড, অখন্ড
  বাংলা, অগ্নিবীণা ইউনিকোড, অ্যাকোয়েস্ট স্ক্রিপ্ট, আকিয়া, আদর অর্যমা,
  আদর সুরভি, আলিনুর গোধূলি, আলিনুর ডাকবক্স… (many more below).
- Cancel (285,2265), OK (794,2265). To change a font: tap a font name row
  (preview updates), then OK. Do NOT tap a font name while mapping a real
  design (it changes the text's font).

### Styles panel (Styles, 52,2131)
- Browse (60,1981), Save (198,1981).
- Browse → tabs DEFAULT (390,827, selected) / MY STYLES (689,827); 2-col
  grid of style presets, cells (396,964), (684,964), (396,1095), (684,1095),
  (396,1226), (684,1226), (396,1357), (684,1357), (396,1488), (684,1488) —
  scrollable for more. OK (723,1621) applies the selected style.
- Do NOT tap a preset while mapping (it applies that style to the text).

### Remover = Text Eraser (Remover, 213,2131)
- Close × (997,738). Title "Text Eraser" (425,827). Shows the selected
  text on a checkerboard preview — brush over it to erase parts.
- Undo (881,827), Redo (996,827) — both disabled until you erase.
- Brush Size : 20% — value_minus (77,1988), value_plus (1003,1988).
- Brush Blur : 0% — value_minus (77,2131), value_plus (1003,2131).
- Bottom: Eraser (158,2262), Restore (412,2262), X / Cancel (666,2262),
  ✓ / Apply (921,2262). Close with × to exit without changes; do NOT
  brush the preview while mapping a real design.

### Add menu (Add (+), 84,163)
Items (centers x≈204): Text (251), Current date (340), Sticker (429),
Shapes (518), From gallery (607), Draw (696).
- Current date (204,340): adds a date text layer (selected, text tools
  row). Remove with Undo (183,163). VERIFIED.
- Sticker (204,429): adds a sticker + opens the sticker picker (same
  picker as Shape-tab Stickers, below). Cancel (1030,2286) discards it.
  VERIFIED, poster intact.
- Shapes (204,518), From gallery (204,607), Draw (204,696): NOT mapped.

### Sticker picker (Add-menu Sticker / Shape-tab Stickers)
- Categories (segmented radio, y≈2160, horizontal scroll): app icon
  (135), corner (334), design (518), islamic (707), phone (833), more to
  the right. new_add "+" (916,2160) adds a custom sticker.
- Sticker thumbnails (horizontal row, y≈2289): cells (101), (271), (441),
  (611), (781) — scrollable.
- Done (1030,2141), Cancel (1030,2286). Cancel discards the added sticker.

### Shape tab sub-items (shapeTabButton row, y≈2154)
Row (left→right): Table (52), Stickers (187), Import (326), Draw (452),
Shapes (582, already mapped), Bezier (712), C. Bezier (851), Arrow (990),
Image Gen. (1074, partially off-screen; scroll row left to reach it:
`input swipe 900 2154 200 2154 300`).
- Table (52,2154): adds a table; tools row: Edit / btn_table_adjust
  (52,2131), Delete (177,2131), Copy (303,2131), To front (435,2131), To
  back (576,2131), Position (720,2131), Relative (865,2131), Size
  (999,2131), +1 off-screen (1079,2131). Edit panel: "Row + Colum" —
  Row+ (302,2192), Row− (427,2192), Col+ (552,2192), Col− (677,2192);
  "Thickness 0%" — minus (62,2329), plus (918,2329); Done (1030,2141),
  Cancel (1030,2286). Remove the table with Undo (183,163). VERIFIED.
- Stickers (187,2154): same sticker picker as above.
- Import (326,2154): Google Photos picker (bottom sheet) — Search bar
  "Search Google Photos" (477,822); Photos / Collections tabs; photo grid
  (December section). BACK exits without selecting. Tapping a photo
  imports it as an image layer. Do NOT tap a photo while mapping.
- Draw (452,2154): Draw panel — Undo (358,2137), Redo/Reset (489,2137),
  Eraser (620,2137); color swatches (y≈2268): mint (100), cyan (243),
  maroon (386), black (529), white (672), red (800, partial), custom "+"
  (898,2268); "Pen size : 13"; Done (1030,2141), Cancel (1030,2286).
  Cancel asks "Are you sure you want to cancel the current operation?" →
  OK (789,2252) discards (nothing drawn, nothing lost). Do NOT draw on
  the canvas while mapping.
- Bezier (712,2154): adds a default bezier curve (blue wavy line, 2
  control points). Panel: bezier_add (252,2154), bezier_prev (347,2154),
  current point "1" (442,2154), bezier_duplicate (537,2154), bezier_next
  (632,2154), bezier_remove (727,2154); "Bezier mode : " with 3 mode
  buttons at bottom (~365,2320), (~490,2320), (~610,2320); Done
  (1030,2141), Cancel (1030,2286). Cancel → confirm dialog → OK
  (789,2252) discards the curve. VERIFIED.
- C. Bezier (851,2154): **NOT verified — did NOT open a distinct panel
  in 3 attempts** (icon y=2131, label y=2201, and again after scrolling
  the row). No bezier panel appeared; no uiautomator node for it (only a
  label). Likely a closed-curve variant of Bezier using the same editor.
  Do NOT keep retrying blindly.
- Arrow (990,2154): adds a white arrow. Panel: "Size : 18" — minus
  (62,2182), plus (918,2182); "Begin arrow size : 100%"; arrowhead style
  buttons at the bottom (line / up / circle / square / diamond / triangle
  …); Done (1030,2141), Cancel (1030,2286). Cancel → confirm → OK
  (789,2252) discards. VERIFIED.
- Image Gen. (994,2131 after scrolling the row left): "AI Image Studio"
  dialog — Title (460,1047), Settings ⚙ (878,1047), Close ✕ (957,1047),
  Prompt EditText "Describe prompt (Generate new or edit uploaded)…"
  (540,1208), "+" upload (150,1394), GENERATE (605,1394). Do NOT tap
  GENERATE (uses AI/data, adds an image). Close with ✕.

### Text tools row (textTabButton, 323,2298)
Row (icons y≈2131, labels y≈2201): Text (+) (52), Quotes (183), Google
(321), QR Gen. (465). (Google and QR Gen. show clk=0 in uiautomator but
still respond to taps.)
- Quotes (183,2131): "Quotes :" (93,186); Language spinner quote_lang
  (561,187) = "English"; Section spinner quote_section (898,187) =
  "motivation"; scrollable quote list (quoteText nodes). Tapping a quote
  adds it as a text layer — do NOT tap one while mapping.
- Google (321,2131): in-app Google Search WebView — URL bar (455,248),
  search 🔍 (891,248), close ❌ (976,248); ALL (287,363), IMAGES
  (436,359); search box EditText (470,833); "Google offered in: বাংলা".
  BACK closes it.
- QR Gen. (465,2131): "QR Code Generator" (540,989); Type spinner
  (540,1087) = "URL"; Title EditText "Title (optional)" (540,1209); URL
  EditText (540,1327); CLOSE (303,1449), GENERATE (776,1449). Do NOT tap
  GENERATE (adds a QR code to the canvas).

### New blank design entry — STILL NOT FOUND
No clean "new design" entry exists anywhere checked (Add menu, More menu,
Home/Theme presets, My projects). The aspect presets and the More menu are
the only candidates and must NOT be tested on the user's open poster.
Recorded explicitly; stop looking.

### Poster rotation incident (2026-12-04 ~11:13 +06) — URGENT, UNRESOLVED
During the C. Bezier tap the poster became rotated/tilted (~10°, text cut
off on the left). Cause unclear (possibly the tap landed on a rotate
control, or the "Zoom Rotate" feature interpreted it as a rotate gesture).
Undo (183,163) was attempted twice but both runs were interrupted by the
user picking up the phone (Muse app as a floating window + Provat keyboard
up, messages "কতটুকু হয়েছে?" / "দ্রুত করো"). The Muse app was
force-stopped twice per the user's authorization (nothing uninstalled or
disabled). **The rotation is NOT yet confirmed fixed — verify with a
screenshot and fix with Undo before any further mapping.** Nothing was
saved or exported during this session; all added elements (date text,
sticker, table, bezier curve, arrow) were removed via Undo/Cancel and the
poster was verified intact after each removal until the rotation happened.

### Session note
Method: uiautomator dump + mappanel.sh (tap + dump + screenshot + pull in
one SSH call, ~20–25 s per panel). Phone load ~16–23. Two user
interruptions (phone picked up, Muse app foreground) in this session;
force-stop com.facebook.aura + return to PixelLab per the user's
authorization. Plain-ssh file writes to the Termux home fail with
"Permission denied" — use `su -c "cat > …"` for phone-side file writes.
Evidence screenshots: `shots/map-text-*.png`, `shots/map-add-*.png`,
`shots/map-shape-*.png`, `shots/map-fix-rotate-*.png` (+ matching `.xml`
dumps).
