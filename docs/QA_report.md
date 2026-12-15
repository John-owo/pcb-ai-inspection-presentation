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
2. C: script says the model finds missing/misplaced components and solder defects; the real demo model finds bare-board copper defects only, and gives false alarms on defect-free boards (MODEL_CARD §4c, §8).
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
