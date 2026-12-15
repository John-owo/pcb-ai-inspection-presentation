# Live demo runbook (Speaker C · slide 12) — 30–45 s

## Before class (once)
1. Double-click `output/deck/start_presentation.bat`. A PowerShell window opens ("presentation server") and the deck opens at `http://localhost:8765/index.html`. Keep that window open.
2. Go to slide 12 (`12` then `G`). The badge top-right must turn green: **Live AI inference in this browser** within a few seconds. Press `2`, `Enter` once as a warm-up, then `C`.
3. If the badge shows amber **Recorded output of the real model**, the browser could not start the AI engine (e.g. the deck was opened by double-clicking `index.html`, so it runs from `file://`). The demo still works, but it shows saved outputs of the same model — say "recorded" if asked.

## On stage
| Time | Say (script) | Do |
|---|---|---|
| 0:00 | "Now, let's take a look at a real demonstration." | Slide 12 appears; board 2 (defective) is pre-selected. |
| 0:04 | "Here, we have an image of a PCB." | (optional) press `2` |
| 0:08 | "Our AI model automatically detects defects and marks their locations on the image." | `Enter` → scan line → red boxes + **Review required** (board A: all 6 real defects found, plus 1 false box on a drilled hole) |
| 0:15 | "As you can see, we can easily identify where the problems are." | point at 1–2 boxes; optional `T` shows the dataset's own labels (dashed white) for comparison |
| 0:22 | (optional, no script line, only if time allows) | `1` + `Enter` → board A's defect-free template. **Our model still flags 4 drilled holes as pin-holes.** Do not call this board "no defect". If shown, it is an honest example of the false alarms D talks about next. |
| 0:30 | "Now that we know how the system works, let's move on to the benefits…" | `→` to slide 13 (D) |

Keys on slide 12: `1–4` choose board · `Enter` run · `C` clear · `T` toggle dataset labels · `→ / ←` leave the slide.

## What is real, what is not
- The model is a real YOLO detector trained by our group on the public **DeepPCB** dataset; the four images come from its **held-out test split** (never used in training). In LIVE mode every press of Enter runs real inference in the browser (ONNX Runtime Web, CPU).
- RECORDED mode shows real outputs of the same model, saved earlier by `demo/model/infer_onnx.py` — not hand-made boxes.
- DeepPCB contains **bare-board copper defects** (open, short, mousebite, spur, spurious copper, pin-hole) in binarised scans. It does **not** detect missing components, wrong positions or solder-joint defects, and it was never tested on factory images. Four images prove nothing about general accuracy.

## Fallbacks
1. Engine fails → automatic RECORDED mode (same screen, amber badge).
2. Browser or laptop problem → open `output/AI_Powered_PCB_Visual_Inspection_backup.pdf`, slide 12 shows a recorded result.
3. Return to the talk: `→` (or type `13` `G`).

## Real results of the four demo boards (conf 0.5, identical in live and recorded mode)
| Key | Board | Dataset labels | Model output |
|---|---|---|---|
| 1 | Board A, defect-free | 0 | 4 boxes, all false (drilled holes called pin-holes) |
| 2 | Board A, with defects | 6 | 7 boxes: all 6 defects found + 1 false pin-hole |
| 3 | Board B, defect-free | 0 | 10 boxes, all false (drilled holes) |
| 4 | Board B, with defects | 9 | 17 boxes: 7 of 9 found, 2 missed, 10 false pin-holes |

Recommended for the talk: board **2** only. Live in-browser time on the test PC was about 220–740 ms per image.
