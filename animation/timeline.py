"""Shared timeline + scene constants (pure Python; imported by Blender scripts and the
2D compositor). All times are in seconds; frame = round(t * FPS) + 1 (Blender frames
start at 1). Edit timings here, then re-run render.py.
"""

FPS = 30
RES = (1920, 1080)

# Total video length. 3D frames are rendered up to T_3D_END; the final overview hold
# re-uses the last 3D frame as a dimmed background.
T_3D_END = 35.0
T_END = 38.0

# Phase boundaries (speaker cue lines in README)
PHASES = [
    # (start, end, number, caption)
    (0.0, 7.0, "01", "CONVEYOR IN"),
    (7.0, 15.0, "02", "CAMERA CAPTURE"),
    (15.0, 24.0, "03", "AI ANALYSIS"),
    (24.0, 35.0, "04", "PASS / HUMAN REVIEW"),
]
T_OVERVIEW = 35.0

# Scene constants (Blender units; 1 unit ~ 100 mm)
BELT_TOP = 0.90          # belt top surface height
BOARD_L = 1.6            # PCB length (x)
BOARD_W = 1.0            # PCB width (y)
BOARD_T = 0.016          # PCB thickness
X_STATION = 0.0          # camera axis x
X_DIVERTER = 3.4         # pusher / review tray centre x
Y_TRAY = -1.55           # review tray board rest position y
X_QA_GATE = 6.6          # existing QA gate centre x
X_NEXT_END = 8.4         # where the passed board stops ("next stage")

# Board motion keys: (time, x, y). Linear segments get eased in Blender (Bezier).
BOARD_A_KEYS = [  # good board
    (0.0, -4.2, 0.0),
    (6.5, 0.0, 0.0),     # arrives under camera
    (16.0, 0.0, 0.0),
    (18.0, 2.25, 0.0),   # leaves station, waits at outfeed buffer
    (24.0, 2.25, 0.0),
    (29.5, X_NEXT_END, 0.0),  # straight through diverter + QA gate to next stage
]
BOARD_B_KEYS = [  # board with solder bridge
    (0.0, -6.6, 0.0),
    (6.5, -2.4, 0.0),
    (16.5, -2.4, 0.0),
    (18.5, 0.0, 0.0),    # arrives under camera
    (27.0, 0.0, 0.0),
    (29.4, X_DIVERTER, 0.0),  # stops at diverter
    (29.9, X_DIVERTER, 0.0),
    (31.0, X_DIVERTER, Y_TRAY),  # pushed into manual-review tray
]
# Pusher paddle y-position keys: retracted y=0.0 offset, extended = Y_TRAY offset
PUSHER_KEYS = [(0.0, 0.0), (29.75, 0.0), (31.0, Y_TRAY), (31.5, Y_TRAY), (32.7, 0.0)]

# Ring light intensity (0..1) — soft ramps, no strobe.
RING_KEYS = [(0.0, 0.15), (8.6, 0.15), (9.6, 1.0), (11.4, 1.0), (12.6, 0.2),
             (18.4, 0.2), (19.0, 1.0), (20.2, 1.0), (21.2, 0.15), (35.0, 0.15)]
CAPTURE_A = (9.6, 11.4)
CAPTURE_B = (19.0, 20.2)

# Review tray amber strip glow 0..1
TRAY_GLOW_KEYS = [(0.0, 0.0), (30.8, 0.0), (31.6, 1.0), (35.0, 1.0)]

# Monitor screen content: 0 idle, 1 board A result, 2 board B result
SCREEN_KEYS = [(0.0, 0), (15.6, 1), (19.6, 2)]

# UI panel (2D) segments
UI_IN = 15.0
UI_A = (15.6, 19.6)   # board 01 analysed
UI_B = (19.6, 24.0)   # board 02 analysed
UI_OUT = 23.7

# Camera shots: (time, cam_location, target_location, lens_mm)
CAMERA_KEYS = [
    (0.0, (-7.4, -8.9, 5.5), (-1.6, 0.0, 0.85), 32),
    (6.0, (-6.6, -8.3, 5.1), (-0.9, 0.0, 0.9), 32),
    (8.6, (-1.95, -3.8, 2.3), (0.0, 0.1, 1.4), 35),
    (14.2, (-1.45, -3.1, 2.15), (0.05, 0.1, 1.36), 35),
    (15.4, (-3.55, -3.0, 2.15), (-1.45, 0.6, 1.62), 32),
    (23.6, (-3.4, -2.85, 2.1), (-1.4, 0.6, 1.6), 32),
    (26.0, (0.6, -9.4, 5.4), (4.5, -0.5, 0.85), 30),
    (35.0, (1.0, -9.1, 5.2), (4.6, -0.5, 0.85), 30),
]


def frame_of(t):
    return int(round(t * FPS)) + 1


def t_of(frame):
    return (frame - 1) / FPS
