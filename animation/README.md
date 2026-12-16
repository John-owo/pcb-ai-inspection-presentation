# C · Workflow animation — AI-Powered PCB Visual Inspection

**Concept animation of a proposed pilot workflow.** It is a procedural Blender scene, not
footage of a real machine. The inspection interface is an illustrative UI overlay. It shows
no confidence scores, accuracy figures or other measured performance, and it does not imply
that a classroom demo controls a production line.

## Deliverables

| File | What |
|---|---|
| `output/pcb_workflow.mp4` | Main video: 1920×1080, H.264 High, yuv420p, 30 fps CFR, CRF 18, faststart, **no audio track**, 38.0 s |
| `output/pcb_workflow_720p.mp4` | Lighter fallback: 1280×720, same timing |
| `output/poster.jpg` / `output/final_frame.jpg` | First frame (use as `<video poster>`) / last frame (4-step overview) |
| `output/storyboard.jpg` | 8 key frames with timecodes, the offline fallback if the video will not play |
| `pcb_inspection.blend` | Generated scene (open in Blender 4.0 to inspect) |
| `../assets/renders/*` | Hero stills, top-down board images and defect close-ups from the same scene (no text) |

## Timeline ↔ speaker cues (C)

| Time | Caption | On screen | Speaker cue |
|---|---|---|---|
| 0:00–0:07 | `01 CONVEYOR IN` | Isometric wide shot. Board 01 (good) and board 02 ride the infeed conveyor into the inspection station | "First, the PCB enters the inspection system through a conveyor belt." |
| 0:07–0:15 | `02 CAMERA CAPTURE` | Camera moves in. Board 01 stops under the industrial camera and the ring light brightens softly (9.6–11.4 s, no strobe). A reticle marks the image capture | "Next, an industrial camera takes a picture of the PCB." |
| 0:15–0:24 | `03 AI ANALYSIS` | The inspection-interface panel opens out of the station monitor. **Board 01** (15.6–19.6 s): captured top-down image, thin scan sweep, then `NO DEFECT FOUND` → route to next stage. **Board 02** (19.6–24 s, captured at 19.0–20.2 s): scan, then an amber reticle on the solder bridge, a magnified *candidate region* and `REVIEW REQUIRED` → manual review, where a human makes the final call | "Then, our AI model analyzes the image and checks for defects." |
| 0:24–0:35 | `04 PASS / HUMAN REVIEW` | Board 01 goes straight through the diverter and the **existing QA gate** to `NEXT STAGE` (24–29.5 s). Board 02 stops at the diverter and the pusher moves it into the amber `MANUAL REVIEW` tray (29.4–31 s). From 30.6 s a label reads "Existing quality gates stay active (pilot)" | "Finally, if no defects are detected, the PCB moves to the next stage. Otherwise, it is sent to a separate area for further inspection." |
| 0:35–0:38 | — | Final hold: 4-step overview (01 Conveyor in · 02 Camera capture · 03 AI analysis · 04 Pass / Human review) with the pilot note | (pause / transition to "AI Defect Detection") |

If C speaks faster or slower, either pause the video on the overview or change the timings
in `timeline.py` and re-render (see below).

## How it is built

```
timeline.py          all timings (phases, board motion keys, ring light, camera keys, UI windows)
pcb_layout.py        procedural PCB: components, pads, traces, the defect (solder bridge on U1)
gen_textures.py      Pillow: PCB artwork textures (traces/pads/silkscreen) + monitor screen textures
scene_build.py       bpy: builds the whole scene -> pcb_inspection.blend
render_blender.py    bpy tasks: tops | anchors | frames | test | stills | closeups
render_stills_cfg.py camera set-ups for hero stills and defect close-ups
composite.py         Pillow overlays (captions, UI panel, labels, overview) + ffmpeg encode
ui_common.py         design-token colours, fonts (Inter / Inter Tight / JetBrains Mono), reticle
render.py / render.ps1   one-command pipeline
```

Pipeline steps:
1. PCB textures are generated.
2. The scene is built.
3. Orthographic top-downs of both boards are rendered. These same images appear in the UI
   panel and on the 3D monitor, so the "captured image" matches the 3D boards.
4. Projected 2D anchor positions are exported for every frame (`anchors.json`).
5. EEVEE renders frames 1–1051 to `frames/`.
6. `composite.py` draws the overlays per frame and pipes the frames to ffmpeg (libx264).

Captions, chips and labels use the tokens in `docs/design-tokens.md`: navy #07111C,
teal = AI/pass, amber = review, JetBrains Mono uppercase labels, reticle brackets, and
text ≥ 28 px at 1080p.

## Re-render

```powershell
# full pipeline (frames are reused if present; use -Clean after any 3D change)
powershell -ExecutionPolicy Bypass -File animation\render.ps1 -Clean
# overlays/text only (3D frames unchanged)
powershell -ExecutionPolicy Bypass -File animation\render.ps1 -EncodeOnly
# stills only
powershell -ExecutionPolicy Bypass -File animation\render.ps1 -StillsOnly
# preview individual composited frames
python animation\composite.py --preview 3 10.4 22.6 31.8 37.4
```

Requirements: Blender 4.0.2 at its default install path (or set `BLENDER`), and Python 3
with Pillow, numpy and `imageio-ffmpeg`, which provides the ffmpeg binary.

Measured runtime (i5-12600K, RX 9070 XT, EEVEE 48 samples, 2 parallel Blender jobs):

| Step | Time |
|---|---|
| Textures, scene build and top-downs | about 30 s |
| 1,051 EEVEE frames (1080p), 2 jobs | about 10 min (about 1.75 frames/s combined) |
| Composite (Pillow) and 1080p + 720p encodes | about 5.5–6.5 min |
| Hero stills and close-ups | about 1–3 min |
| **Full `-Clean` run** | **about 18–20 min** |

Outputs: `pcb_workflow.mp4` is about 14.4 MB (about 3.0 Mb/s) and `pcb_workflow_720p.mp4`
is about 5.3 MB. Both are 1,140 frames, 38.00 s, with the moov atom first (faststart) and no
audio stream.

Common edits:
- **Timing:** `timeline.py`. Move phase or camera keys, then re-render with `-Clean`.
  Overlay-only timings (`UI_*`, label windows in `composite.py`) need only `-EncodeOnly`.
- **Caption or label wording:** `timeline.PHASES` and `composite.py`, then `-EncodeOnly`.
- **Defect location or type:** `pcb_layout.DEFECT`. The bridge mesh is in `scene_build.solder_bridge_mesh`.
- **Colours or materials:** the `mat(...)` calls at the top of `scene_build.py`.

## Hero stills and close-ups (`assets/renders/`, no overlays, no text)

| File | Size | Notes |
|---|---|---|
| `hero_macro_defect.jpg` | 2400×1350 | Macro of board 02 under the ring light. The solder bridge is the focal point and the left ~40% is dark. Defect centre pixel in `renders_meta.json` |
| `hero_station.jpg` | 2400×1350 | Station with board 01 under the camera and ring light; negative space on the left |
| `closing_wide.jpg` | 2400×1350 | Calm wide shot of the line; line on the right, dark space on the left |
| `board_good_top.png` / `board_defect_top.png` | 1664×1040 RGBA | Orthographic top-downs; board = central 1600×1000 px, transparent margin |
| `defect_missing_component.jpg` | 1200×1200 | Empty pad pair (R4 missing), centred, 20° tilt |
| `defect_shifted_component.jpg` | 1200×1200 | Capacitor C22 rotated and offset off its pads |
| `defect_solder_bridge.jpg` | 1200×1200 | Solder bridge between two adjacent QFP leads (U1) |
| `ok_reference_closeup.jpg` | 1200×1200 | Same region as the missing-component shot, with R4 present |

The close-ups use a separate defect-variant board of the same design. The animation's
board 02 has a three-lead bridge on U1.

## Honesty notes

- This is a concept animation of a *proposed pilot* workflow. It is not real machine
  footage, and the station, camera, diverter and QA gate are generic illustrations.
- The UI panel is labelled "ILLUSTRATIVE UI". It shows only a qualitative result per board
  (`NO DEFECT FOUND` / `REVIEW REQUIRED`) and the route. It contains no percentages, scores,
  speeds or savings.
- A flagged board goes to **human review**, and the human makes the final call. The
  existing QA gate stays in the line during the pilot, and the video says so on screen.
- The analysis text says the model "looks for visible defects". A visible-light camera
  cannot establish every hidden solder defect.
- Fonts: Inter, Inter Tight and JetBrains Mono (SIL OFL 1.1), from google/fonts, in
  `assets/fonts/ttf/` with their licence files.

## Known limitations

- The belt texture does not scroll. Motion is shown by the boards, and board 01 waits at the
  outfeed buffer from 18 to 24 s while board 02 is analysed. That is a conceptual buffer stop,
  not a modelled machine sequence.
- The pusher and review tray are simplified. The board slides across a flush tray with no
  physics.
- The 3D monitor shows the captured image (result-neutral) from 15.6 s. In the frames
  rendered for 24–35 s, the far-away monitor still carries a tiny, unreadable `REVIEW` chip
  from an earlier screen texture. A `-Clean` re-render removes it.
- EEVEE screen-space reflections only reflect what is on screen, and there is no motion blur.
- Component sizes and QFP leads are slightly exaggerated so they read in class. At full-board
  scale the solder bridge is small, so the UI adds a magnified *candidate region* inset.
- Stills show tiny silkscreen reference designators (U1, C1 …) as board markings. There is no
  overlay text.
- Overlay compositing is single-threaded Pillow and is the slowest non-3D step (about 5–6 min).


## Model changes 2026-12-16 (with the owner's blender-3d skill)
The skill (github.com/John-owo/blender-3d-skill) says box-and-cylinder machines do not need cage + subdivision modelling, so its other rules were applied: check against real AOI machines, preview a still before the full render, soften hard CG edges, and keep AgX colour.
- The station is no longer an open box: smoked acrylic viewing window in a graphite frame with a pull handle (`M_GLASS`, EEVEE **hashed** transparency; blended transparency smeared the hood through SSR, see QA), two soft glare streaks so the pane reads as glass.
- Rounder shell: roof, valance, walls and base cabinet get wider bevels with more segments (kept below half the panel thickness; wider bevels broke the shading).
- Added side ventilation louvres, four levelling feet and an emergency-stop button on the cabinet front.
- Timings, camera keys, overlays and board motion are unchanged, so the speaker cues still match.
- Before/after still: `hero_station.jpg` (previous version kept outside the repo).

## Part C staged walkthrough and inspection screen (2026-12-16)
The deck no longer plays `pcb_workflow.mp4` from start to end. Part C (slides 10–12) uses the same
3D scene in two new ways:
- **Staged walkthrough.** `encode_walk.py` encodes the raw Blender frames (`frames/`, no 2D overlays)
  into `presentation/media/walk/walk.mp4` and saves one still per stop (`HOLDS`: 0.0, 10.6, 17.6,
  22.6, 35.0 s) plus the projected anchor points of each stop (`presentation/js/walk-data.js`). The
  deck plays one segment per click and holds; labels are HTML drawn on top, positioned from the anchors.
- **Board 02 carries the assembly defects the talk names:** missing R4, shifted and turned C22, and the
  solder bridge on U1 pins 9–11 (`BOARD02_DEFECTS` in `scene_build.py`, also on the `TopDefect` board).
- **One shared list of AOI alarms and AI results:** `demo_flags.py` (scripted, not model output). It
  drives the station monitor textures (`gen_textures.py screens`, which now look like the inspection
  screen), the orthographic close-ups (`render_blender.py demo` → `demo_raw/`) and the deck's screen data
  (`build_demo_assets.py` → `presentation/media/hmi/`, `presentation/js/hmi-data.js`).

Full run for the deck: `python render.py --clean --no-stills --no-composite --jobs 2` (measured
9.7 min: scene + tops 0.6, 3D frames 8.7, encode 0.3). Changing only `demo_flags.py` text: run
`python build_demo_assets.py`; box sizes also need `render_blender.py demo` (about 20 s) and, for the
monitor, the frames 16–35 s.
`--no-composite` skips the legacy overlay video; the files in `output/` are from the earlier version.
