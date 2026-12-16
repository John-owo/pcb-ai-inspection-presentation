"""Scripted AOI flags + AI verdicts for the concept HMI demo (pure Python, shared by
Blender close-up renders, the monitor-screen textures and presentation/js/hmi-data.js).

Everything here is SCRIPTED for the classroom concept demo. No model produces these
verdicts; the deck labels the demo "Concept demo, simulated results".

Coordinates are board-local units (see pcb_layout.py): x in [-0.8, 0.8], y in [-0.5, 0.5].
verdict: "false"  = AI says false alarm -> cleared
         "defect" = AI confirms a defect -> inspector
         "unsure" = AI is not sure       -> inspector
"""
import pcb_layout as L

_bx, _by = L.defect_center()
_r4 = L.comp("R4")
_c22 = L.comp("C22")
_y1 = L.comp("Y1")
_q1 = L.comp("Q1")
_r22 = L.comp("R22")
_c1 = L.comp("C1")

BOARDS = {
    "01": dict(
        top="good",
        flags=[
            dict(id=1, ref="Y1", x=_y1["x"], y=_y1["y"], w=0.15, h=0.09,
                 aoi="Bright area on part", verdict="false",
                 ai="Reflection on the metal case", cls="False alarm"),
            dict(id=2, ref="Q1", x=_q1["x"], y=_q1["y"], w=0.09, h=0.08,
                 aoi="Lead edge not found", verdict="false",
                 ai="Shadow at the lead, joint is normal", cls="False alarm"),
        ],
    ),
    "02": dict(
        top="defect",
        flags=[
            dict(id=1, ref="R22", x=_r22["x"], y=_r22["y"], w=0.07, h=0.09,
                 aoi="Solder fillet outside limit", verdict="unsure",
                 ai="Fillet looks unusual, low certainty", cls="Not sure"),
            dict(id=2, ref="U1", x=_bx, y=_by - 0.006, w=0.09, h=0.075,
                 aoi="Possible short between pins", verdict="defect",
                 ai="Solder joins pins 9 to 11", cls="Solder bridge"),
            dict(id=3, ref="Y1", x=_y1["x"], y=_y1["y"], w=0.15, h=0.09,
                 aoi="Bright area on part", verdict="false",
                 ai="Reflection on the metal case", cls="False alarm"),
            dict(id=4, ref="R4", x=_r4["x"], y=_r4["y"], w=0.065, h=0.085,
                 aoi="Part not found", verdict="defect",
                 ai="Empty pads, the part is missing", cls="Missing part"),
            dict(id=5, ref="C22", x=_c22["x"] + 0.011, y=_c22["y"] + 0.009, w=0.085, h=0.07,
                 aoi="Part offset from pads", verdict="defect",
                 ai="Part turned off its pads", cls="Shifted part"),
            dict(id=6, ref="C1", x=_c1["x"], y=_c1["y"], w=0.13, h=0.13,
                 aoi="Top marking unreadable", verdict="false",
                 ai="Normal print variation", cls="False alarm"),
        ],
    ),
}

# The top-down "Tops" scene: boards at these y offsets, camera ortho scale 1.664 over
# a 1664 x 1040 frame (aspect 1.6), so image u = (x + 0.832) / 1.664, v = (0.52 - y) / 1.04.
TOP_Y = {"good": 0.0, "defect": 3.0}
VIEW_W, VIEW_H = 1.664, 1.04


def uv(x, y):
    return (x + VIEW_W / 2) / VIEW_W, (VIEW_H / 2 - y) / VIEW_H
