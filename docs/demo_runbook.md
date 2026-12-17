# Part C runbook (Speaker C · John · slides 9–12) — about 2 minutes (word-count estimate 1:53)

Part C shows the solution as an **AI double-check that assists the AOI we already have**: the AI
looks again at every AOI alarm, clears false alarms, and sends real defects or unclear areas to a
person. The inspectors and the final QA gate stay. Nothing in Part C needs the network or a server:
open `index.html` directly (file://) or use `start_presentation.bat`, both work the same.

Slides 10–12 are blueprint cards like the rest of the deck (since 2026-12-17). On slide 10 each `→`
moves the 3D camera inside the frame (about 3 s), but the words beside it change at once, so keep
talking while the camera moves. Slide 12 pulls back by itself when it opens (about 4 s).

## Before class
1. Open the deck, press `F` for full screen, type `9` `G`.
2. Step once through slides 9–12 (→ only): 0 presses on 9, 4 on 10, 1 on 11, 0 on 12.
3. Type `9` `G` again to reset, or start from slide 1.

## On stage
| Slide | Say (script) | Press |
|---|---|---|
| 9 Our solution | "To solve these problems, we propose adding AI to our existing AOI system. When AOI finds a possible defect, AI checks it again. This can help reduce false alarms and save time." | `→` to slide 10 |
| 10 How it works on the line | "Now, let me show you how our system works." (boards arriving) | `→` 1: the camera moves to the AOI camera |
|  | "First, a camera takes a picture of the PCB." | `→` 2: the camera moves to the station screen |
|  | "Then, AI checks the alarms from AOI." | `→` 3: board 01 result (no camera move) |
|  | "The first PCB has two alarms, but both are false alarms. So, it can move to the next stage." | `→` 4: board 02 on the screen |
|  | "Now, let's take a closer look at the second PCB." | `→` to slide 11 |
| 11 The AI checks each AOI alarm | "This is a simulation of our AI inspection system. As you can see, AOI has found six possible defects." | `→` once: every AI result appears |
|  | "After the AI check, two are false alarms, three are real defects, and one needs further inspection. So, workers only need to check four areas instead of six. This helps reduce unnecessary manual work." | `→` to slide 12 |
| 12 Where each board goes | (the camera pulls back by itself; start talking) "The first PCB moves to the next stage. The second PCB is sent to a worker for further inspection. We still need workers to make the final decision." |  |
|  | "Now that we know how the system works, let's move on to its benefits." | `→` to D |

## Keys
- Slides 10 and 12: `→` moves the camera to the next stop; `→` again during a move jumps to its end;
  `←` goes back one stop at once. If the video cannot play, the stills cross-fade instead.
- Slide 11: `→` shows all AI results at once; `←` hides them again.

## What is real, what is not
- The 3D line, the boards and the close-ups are renders of one Blender scene (`animation/`). Board 02
  carries the three defects that the screen shows: missing part R4, shifted part C22, solder bridge on
  U1 pins 9–11. Board 01 has none.
- The AOI alarms and AI results are **scripted** (`animation/demo_flags.py`). No AI model runs in the
  talk. Slide 11 says "Concept demo · simulated results" above the headline and "No AI model is running
  here" at the top right. Say "simulated" if anyone asks.
- Counts on slide 11 (6 alarms, 2 cleared, 4 areas to a person) belong to this scripted
  example only. They are not a forecast; D's Siemens figures are the only real-world numbers in the talk.

## If someone asks "did you train a real model?"
Yes, earlier: a YOLO detector trained on the public DeepPCB dataset (bare-board copper defects, not
assembled boards). It is kept outside the talk in `demo/model/` and `presentation/yolo_demo_legacy.html`
(live inference needs `start_presentation.bat`; from file:// it shows the model's recorded outputs).
It cannot detect missing parts, shifted parts or solder bridges, which is why the talk uses the concept screen.

## Fallbacks
1. A camera move does not play → the slide shows the still of the next stop instead; keep pressing `→`.
2. Browser or laptop problem → `output/AI_Powered_PCB_Visual_Inspection_backup.pdf`: it shows each slide
   in the presented blueprint-line look; slide 10 stops at "AI double-checks", slide 11 shows the screen's final state.
