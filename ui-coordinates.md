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
