# Part C runbook (Speaker C · John · slides 9–12) — about 2:30 (estimate 2:34 at 125 words/min)

Part C shows the solution as an **AI double-check that assists the AOI we already have**: the AI
looks again at every AOI alarm, clears false alarms, and sends real defects or unclear areas to a
person. The inspectors and the final QA gate stay. Nothing in Part C needs the network or a server:
open `index.html` directly (file://) or use `start_presentation.bat`, both work the same.

## Before class
1. Open the deck, press `F` for full screen, type `9` `G`.
2. Step once through slides 9–12 (→ only). The 3D clips should move; if a clip does not play, the
   slide jumps straight to the still of the next stop, which is fine for the talk.
3. Type `9` `G` again to reset, or start from slide 1.

## On stage
| Slide | Say (script) | Press |
|---|---|---|
| 9 Our solution | "To solve these problems, we don't replace our AOI. We add an AI double-check right after it. The AI learns from pictures of our own boards." | `→` once: the two routes appear |
|  | "When the AOI flags a board, the AI looks at the same picture again. False alarms go back to the line. Real defects, or anything the AI isn't sure about, go to a person." | `→` to the line |
| 10 3D walkthrough | "Let me show you how it works on the line." | `→`: boards move into the AOI station (about 7 s) |
|  | "Every board goes through the AOI station, and the camera takes a picture." | `→`: the station screen, board 01 |
|  | "Then the AI checks every AOI alarm. This board had two alarms, and both are false alarms. So it goes straight back to the line." | `→`: board 02 |
|  | "The next board is different. Let's look at the screen." | `→`: the screen zooms out of the monitor |
| 11 Inspection screen | "This is a concept of the review screen. The results are simulated, not a live AI. The AOI flagged six areas on this board." | `→`: the AI checks the alarms one by one (about 3 s) |
|  | "The AI checks them one by one. Two are false alarms, like this reflection on a metal part, so they're cleared." (point at alarm 3) | `→`: evidence pictures |
|  | "Three are real defects: a missing part, a shifted part, and a solder bridge. And for one area, the AI isn't sure." | `→`: board routed to an inspector |
|  | "So the inspector checks four areas instead of six, with the pictures ready. Every decision is saved, so we can measure the pilot." | `→` |
| 12 Back on the line | (the camera pulls back by itself) "Back on the line, the first board moves on. The second board goes to the review area, where a person makes the final call. And our QA gate at the end of the line stays on during the pilot." |  |
|  | "Now that we know how the system works, let's move on to the benefits it can bring to our company." | `→` to D |

## Keys
- 3D walkthrough (slides 10 and 12): `→` plays to the next stop; `→` again while it plays skips to that
  stop; `←` jumps back one stop at once.
- Inspection screen (slide 11): `→` next step. For questions: `1`–`6` zoom to that alarm (or click it),
  `0` or **Fit** shows the whole board, click **Board 01** in the queue to show the board that went
  straight back to the line. `→` always continues the planned steps.

## What is real, what is not
- The 3D line, the boards and the close-ups are renders of one Blender scene (`animation/`). Board 02
  carries the three defects that the screen shows: missing part R4, shifted part C22, solder bridge on
  U1 pins 9–11. Board 01 has none.
- The AOI alarms and AI results are **scripted** (`animation/demo_flags.py`). No AI model runs in the
  talk. The screen says "Concept demo · simulated results" in its title bar and "No AI model is running
  here" in its status bar. Say "simulated" if anyone asks.
- Counts on the screen (2 boards, 8 alarms, 4 cleared, 4 areas to a person) belong to this scripted
  example only. They are not a forecast; D's Siemens figures are the only real-world numbers in the talk.

## If someone asks "did you train a real model?"
Yes, earlier: a YOLO detector trained on the public DeepPCB dataset (bare-board copper defects, not
assembled boards). It is kept outside the talk in `demo/model/` and `presentation/yolo_demo_legacy.html`
(live inference needs `start_presentation.bat`; from file:// it shows the model's recorded outputs).
It cannot detect missing parts, shifted parts or solder bridges, which is why the talk uses the concept screen.

## Fallbacks
1. A clip does not play → the slide shows the still of each stop instead; keep pressing `→`.
2. Browser or laptop problem → `output/AI_Powered_PCB_Visual_Inspection_backup.pdf`: it shows each slide
   in the presented blueprint-line look; slide 10 stops at "AI double-checks", slide 11 shows the screen's final state.
