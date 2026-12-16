# QA report — 2026-12-15

Tested deliverable: `output/deck/` (clean copy built by `tools/build_output.py`), in Microsoft Edge 159 through Playwright, 1920 × 1080.
Machine: Windows 11, i5-12600K, no internet needed at presentation time.

## Automated functional tests — `tools/test_deck.py output/deck` → **26 / 26 passed**
Full log: `docs/test_results.json`.

| Area | Checks |
|---|---|
| Opened from `file://` | loads 24 slides; → / ← / builds; "15 G" jump; End; overview grid; notes hidden from audience; presenter window shows notes and follows navigation |
| Video (slide 10) | loads (1920×1080, 38 s, H.264); Enter plays; Enter pauses; R restarts; reaches end state; → after end goes to slide 11 |
| Demo from `file://` | falls back to **Recorded output of the real model** (amber badge), 7 detections shown |
| `http://localhost` via `serve.ps1` | AI engine starts in LIVE mode; live in-browser inference on all 4 boards matches the Python reference exactly (4 / 7 / 10 / 17 detections, same classes, box IoU > 0.9, score Δ < 0.03), ~220–740 ms per image; video streams and seeks (HTTP range requests) |
| Errors | no JS errors and no missing files on file:// or localhost |

Bugs found and fixed during testing: single-threaded server blocked by the video stream (now concurrent, 4 MB range chunks); favicon 404; demo picker hint overlapping buttons; slide 6 status chip stretched over the image; card class collision (`.rule`) on slide 11; several headline wraps and label overlaps.

## Visual review
All 24 slides were rendered (`output/stills/`, `output/contact_sheet.jpg`) and inspected after each design change (v1, v2, Barlow typeface, slides 13/14/19 rebuild). Checked: text ≥ 24 px except captions/footer (17–18 px), no clipping or overlaps, images not stretched (object-fit cover, crops chosen per image), reticles on the actual defect positions, contrast on photos.

## Not tested / limits
- Real classroom projector, real fullscreen key press (F) and a physical presenter clicker were not tested (headless browser). Fullscreen uses the standard Fullscreen API; F11 is the fallback.
- Chrome and Firefox were not tested; only Edge (Chromium). Chrome should behave the same.
- `start_presentation.bat` was tested through `serve.ps1` directly, not by double-click in Explorer.
- Live inference speed on a different (weaker) laptop is unknown; recorded mode is the fallback.
- The presenter window needs pop-ups allowed.
- The animation's in-video labels still use the machine-UI style (mono caps, Inter) by design; colours were updated to the stack-light palette.

## Known content limits (need the speakers' decisions)
See `docs/claim_review.md`. Most important:
1. B: "two hours", "80% accuracy", "false-call rates exceeding 30%" have no matching source; not shown on slides.
2. C: resolved 2026-12-16. Part C no longer presents model results; the defect types appear in a concept screen labelled as simulated (see the section below).
3. D: Siemens figures are vendor-reported; slide 15 photo is © Siemens (class use only). Slides 13, 14 and 19 now use our own renders instead of D's photos; D should approve. Origins of D's remaining images (slides 17, 18, 20) are unknown.
4. Timing: 8:42 estimated at 125 wpm (7:53–9:45 range) — fits 10:00 without cutting any script.

## Long-page mode (replaced the earlier production-line and motion experiments)
- Smooth key scrolling and free wheel scrolling checked in real Edge (mid-scroll frames; active section follows the nearest section; no JS errors).
- Full functional suite after the change: 26 / 26 passed. PDF export still renders plain full-size slides.
- Real-time walkthrough with keys and wheel: `output/web_preview.mp4`.

## Scroll-film mode (current default)
- 360 journey frames rendered (EEVEE, 1600×900) and checked as a key-frame contact sheet and in a recorded walkthrough; content stays readable over the film (dark scrim + frosted panels).
- Full functional suite on the final build: 26 / 26 passed. PDF export still plain full-size slides.
- Recorded walkthrough with wheel scrolling and key presses: `output/film_preview.mp4`.
- Adds 37 MB of frames to the deck folder (total deck ≈ 88 MB). Frames load in the background; until a frame has loaded the nearest loaded one is shown.

## Blueprint production line (current default, 2026-12-16)
- All seven stops captured in real Edge (start, travelling, each station card, end): `output/line_stills/`.
- Rapid key stress test (14 forward, 6 back at 40–50 ms): one active slide, card visible, no JS errors.
- Full functional suite on the final build: 26 / 26 passed. PDF export still plain full-size slides.
- Walkthrough recording: `output/line_preview.mp4`.
- The retired 3D scroll-film frames are no longer copied into the deck (deck back to ~50 MB).

## 2026-12-16 fixes
- **Double flash on page change (owner report):** within a station the old sheet faded out, then the new sheet replayed the whole out-and-in animation from the start, so content vanished twice. Now one slide-out (160 ms) and one slide-in (260 ms). Measured in Edge by sampling the visible opacity every frame: 1 dip per same-station change and 1 per station change.
- **Cards restyled as blueprint drawing sheets** (owner: "有點醜"); all 24 pages re-captured and checked; empty right halves on slides 4 and 21 now carry the station / defect renders; the Overkill box and the closing question no longer touch the sheet edge.
- **3D model** improved with the owner's `blender-3d` skill: see `animation/README.md` (model changes 2026-12-16).

## Part C redesign (2026-12-16)
Owner's brief: a business proposal, not an ML project. Show the solution (AI assists the existing AOI: fewer false alarms, less manual re-checking, inspectors and QA gate stay), let the speaker control the 3D pace, replace the DeepPCB demo with a concept inspection screen on the same PCB as the 3D line, rewrite C's script (~2:30).
- **Automated suite:** `tools/test_deck.py output/deck` → **31 / 31 passed** (`docs/test_results.json`). New checks: walkthrough loads; → plays a clip and holds at the next stop; → during a clip skips to the stop; ← jumps back; with the video removed the stops still advance on stills; the screen is labelled as a simulated concept; AI review gives 2 false alarms / 3 defects / 1 not sure; 4 evidence close-ups; board routed to an inspector; keys 4 / 0 zoom; routing view plays on entry and ends with 3 labels; → continues to D; walkthrough over localhost; the legacy YOLO page still matches the Python outputs on all 4 boards.
- **Stress:** back from D into slide 12 shows the final stop without replaying; back through 11 → 10 lands on the last stop; 14 fast → presses through Part C and on into D, and → / ← jitter on slide 10: no stuck clip, no JS errors.
- **Visual review:** every state of slides 9–12 captured in line mode, classic mode and the PDF (`output/stills/slide_09–12.png`). Fixed during review: headline missing a space, labels clipped at the left edge (board 02, review tray), station dots over the screen's status bar, close-ups too wide to see the defect, a nested `<section>` that hid slide 11's notes from `tools/timing.py`.
- **Timing:** C 2:34 at 125 wpm (2:20–2:52); whole talk 9:03.
- **Re-render:** all 1,051 frames re-rendered for the new board 02 and monitor screens (9.7 min). `walk.mp4` 21 MB.
- **Not tested:** classroom projector legibility of the screen's smaller text (17–19 px list details); Chrome/Firefox.

## Team feedback round (2026-12-16)

- **Slide 3 (A):** the sentence about current methods became a small block, "Current methods in most factories", with Manual inspection and Traditional AOI side by side. No image: there is no manual-inspection picture, and the teammate asked not to force one. A's script is unchanged.
- **Slide 22 (A):** steps 2 and 3 merged into "Trial on one line, then decide"; headline is now "Our next step: a one-line trial". A's script is unchanged and still matches.
- **Text too small:** the line-mode card grew from 80 % to 88 % of the slide (the dashed tether was dropped since the card now covers the station), and small text was raised deck-wide (captions 17→21 px, tags and lamps 24→28 px, slide 22 table and steps, the scale drawing labels, D's list labels, Part C callouts and the inspection screen's 16–19 px details by 2–3 px).
- **Checks:** `tools/test_deck.py` 31/31; every changed slide captured in line mode and print mode. Two collisions found and fixed: the AI box subtitle on slide 9, and the walkthrough caption over the step bar on slide 10.

## Part D from PR #1, restyled (2026-12-16)

- **Source:** D's PR #1 (`fb19747`) rewrote slides 13–20 and D's script (150 s, `docs/PCB-D-Benefits-150s.txt`). The PR as submitted is kept unchanged on the branch `part-d-original-pr1`.
- **Restyle only:** the PR showed slides 13–20 full screen in their own dark photo style, outside the blueprint line. They are now paper cards on the drawing sheet like the rest of the deck: deck tag, 84 px headline, framed photos on the right, rules between rows, deck colour variables (white pages with the yellow marker in classic and PDF mode). Text, images, notes, reveal timing and D's per-slide times are D's, unchanged. Two crops: the Siemens photo drops the white side bars in the source JPEG, and the camera photo keeps the lens in the narrower frame.
- **Timing:** `tools/timing.py` now keeps D's own per-slide times instead of overwriting them with word-count estimates. D 2:30 (planned), whole talk 9:36.
- **Checks:** `tools/test_deck.py` 31/31; slides 13–20 captured in line mode (after the reveals finish) and print mode; no overflow. Slide 13's six alerts match the Board 02 data in `js/hmi-data.js` (alerts 3 and 6 are the false alarms).
