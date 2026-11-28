#!/usr/bin/env python3
"""
Parametric rectangular split escutcheon for a pipe coming up through a cabinet floor.

Default: 2" ABS DWV pipe (2.375" = 60.3 mm OD). All dimensions in mm.

The plate is split across the pipe centre into a FRONT and a BACK half so it can
be fitted around a pipe that is already installed. A raised collar with rounded
edges hugs the pipe. Through the plate the halves meet on a 45° scarf, so the seam
can't open into a see-through gap and both halves print right side up without
supports; through the collar the seam is vertical. The halves snap together:
each has a flexing arm on the underside that clicks into a pocket in the other
half. Each half also has two countersunk screw holes.

Coordinate frame (installed): X = plate width (along the split line),
Y = plate depth (front half at -Y), Z = up, Z=0 on the cabinet floor.

Run:   ./escutcheon.py    (see README "Setup" for the one-time .venv)
Writes to models/:
  escutcheon_front.stl / escutcheon_back.stl   - in print orientation (flat, collar up)
  escutcheon.step                               - both halves, installed position
"""

# Use the project's own .venv (see README "Setup") when the running python lacks the libraries.
import os, sys
_VENV_PY = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".venv", "bin", "python")
try:
    import cadquery  # noqa: F401
except ImportError:
    if os.path.exists(_VENV_PY) and os.path.realpath(sys.executable) != os.path.realpath(_VENV_PY):
        os.execv(_VENV_PY, [_VENV_PY, os.path.abspath(__file__), *sys.argv[1:]])
    sys.exit("cadquery is not installed. One-time setup, from pipe-escutcheon/:\n"
             "  python3 -m venv .venv && .venv/bin/pip install -r requirements.txt")

import math
import cadquery as cq

# ---------------- PARAMETERS (edit these) ----------------
PIPE_OD      = 60.3   # 2" ABS DWV = 2.375". Measure yours: paint/print can add a few tenths
BORE_CLEAR   = 1.0    # added to the bore diameter (0.5 mm all round) - covers ASA shrink and a slightly leaning pipe

PLATE_W      = 120.0  # along the split line
PLATE_D      = 100.0  # across the split line (front-to-back)
THICK        = 5.0    # plate thickness
TOP_CHAMFER  = 1.5    # 45° chamfer on the plate's top outer edge
CORNER_R     = 6.0    # plan-view corner radius (0 = sharp rectangle)

# raised collar (flange) hugging the pipe
COLLAR_H     = 10.0   # height above the plate's top face
COLLAR_WALL  = 3.0    # wall thickness (bore is the inside)
COLLAR_TOP_R = 1.4    # round-over on both top edges (< COLLAR_WALL/2; 1.5 = full bullnose)
COLLAR_BASE_R = 3.0   # concave cove where the collar meets the plate

# split: 45° scarf through the plate (seam can't be seen through, both halves
# print right side up without supports), vertical through the collar
SPLIT_GAP    = 0.2    # horizontal clearance across the seam

# snap lock: each half has one flexing arm that clicks into a pocket in the
# other half (arms on opposite sides of the pipe). Arms lie on the bed, hidden
# on the underside, and flex sideways (in X) as the halves are pushed together.
SNAP_X       = 47.0   # arm centre distance from the pipe axis, along the seam
ARM_W        = 3.0    # arm width (the bending direction)
ARM_H        = 2.5    # arm height (from the underside up)
ARM_L        = 14.0   # how far the arm reaches past the seam
BARB         = 0.8    # how far the barb sticks out sideways = arm deflection while snapping
BARB_RAMP    = 3.0    # lead-in ramp length at the arm tip
BARB_FLAT    = 1.0    # flat after the ramp, before the square catch face
SNAP_CLEAR   = 0.2    # clearance between arm and pocket

# #6 flat-head wood screw (3.5 mm shank, ~7.5 mm head, 82°). For #8: 4.5 / 8.8
SCREW_CLEAR  = 3.9    # through-hole
SCREW_HEAD   = 7.8    # countersink diameter at the top face
SCREW_ANGLE  = 82.0   # countersink included angle (US flat heads are 82°; metric are 90°)
SCREW_INSET_X = 12.0  # hole centre in from the short (side) edges
SCREW_INSET_Y = 12.0  # hole centre in from the long (front/back) edges
# ---------------------------------------------------------

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
BORE = PIPE_OD + BORE_CLEAR
R_IN = BORE / 2.0
R_OUT = R_IN + COLLAR_WALL
TOP = THICK + COLLAR_H


def circle_edges(shape, z, r, tol=0.05):
    """Circular edges lying at height z with radius r."""
    out = []
    for e in shape.Edges():
        if e.geomType() != "CIRCLE":
            continue
        c = e.Center()
        if abs(c.z - z) < tol and abs(e.radius() - r) < tol:
            out.append(e)
    return out


def blank():
    p = cq.Workplane("XY").rect(PLATE_W, PLATE_D).extrude(THICK)
    if CORNER_R > 0:
        p = p.edges("|Z").fillet(CORNER_R)
    if TOP_CHAMFER > 0:
        p = p.faces(">Z").edges().chamfer(TOP_CHAMFER)
    p = p.union(cq.Workplane("XY").circle(R_OUT).extrude(TOP))
    s = p.val()
    if COLLAR_BASE_R > 0:
        s = s.fillet(COLLAR_BASE_R, circle_edges(s, THICK, R_OUT))
    s = s.cut(cq.Solid.makeCylinder(R_IN, TOP + 2, cq.Vector(0, 0, -1)))
    if COLLAR_TOP_R > 0:
        s = s.fillet(COLLAR_TOP_R, circle_edges(s, TOP, R_OUT) + circle_edges(s, TOP, R_IN))
    return cq.Workplane().add(s)


def keep_region(side):
    """Front (side=-1) / back (+1) region. Seam: y = THICK/2 - z through the plate
    (45°), then vertical at y = -THICK/2 up through the collar."""
    B = PLATE_W
    d = side * SPLIT_GAP / 2.0
    h = THICK / 2.0
    pts = [(side * B, -1), (h + 1 + d, -1), (-h + d, THICK), (-h + d, TOP + 1), (side * B, TOP + 1)]
    return cq.Workplane("YZ").polyline(pts).close().extrude(B, both=True)


BLANK = blank()


def snap_arm(xc, direction, barb_side):
    """Arm leaving the seam at y = THICK/2 (where the scarf meets the underside),
    reaching ARM_L in +y (direction=+1) or -y (-1). The barb is on +x (barb_side=+1)
    or -x (-1). Returns (arm solid, pocket solid to cut from the mating half)."""
    y0 = THICK / 2.0
    tip = y0 + direction * ARM_L
    root = y0 - direction * (THICK / 2.0 + 1.0)        # buried in the owning half
    xo = xc + barb_side * ARM_W / 2.0                   # barb-side face of the arm
    xi = xc - barb_side * ARM_W / 2.0
    catch = tip - direction * (BARB_RAMP + BARB_FLAT)

    def prism(pts, z0, z1):
        return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))

    arm = prism([(xi, root), (xo, root), (xo, catch), (xo + barb_side * BARB, catch),
                 (xo + barb_side * BARB, tip - direction * BARB_RAMP), (xo, tip), (xi, tip)], 0, ARM_H)

    c = SNAP_CLEAR
    zt = ARM_H + c
    # channel the arm slides along (room on the far side for the arm to flex away from the barb)
    chan = prism([(xi - barb_side * (BARB + c), root), (xo + barb_side * c, root),
                  (xo + barb_side * c, tip + direction * c), (xi - barb_side * (BARB + c), tip + direction * c)], -1, zt)
    # pocket the barb clicks into (square catch face at `catch`)
    pocket = prism([(xo, catch - direction * c), (xo + barb_side * (BARB + c), catch - direction * c),
                    (xo + barb_side * (BARB + c), tip + direction * c), (xo, tip + direction * c)], -1, zt)
    return arm, chan.union(pocket)


# front half's arm on the -X side reaching back; back half's arm on +X reaching forward
FRONT_ARM, FRONT_ARM_POCKET = snap_arm(-SNAP_X, +1, +1)
BACK_ARM, BACK_ARM_POCKET = snap_arm(+SNAP_X, -1, -1)


def make_half(side):
    """side = -1 -> front half, +1 -> back half."""
    part = BLANK.intersect(keep_region(side))
    if side < 0:
        part = part.union(FRONT_ARM).cut(BACK_ARM_POCKET)
    else:
        part = part.union(BACK_ARM).cut(FRONT_ARM_POCKET)
    y = side * (PLATE_D / 2.0 - SCREW_INSET_Y)
    pts = [(-(PLATE_W / 2.0 - SCREW_INSET_X), y), ((PLATE_W / 2.0 - SCREW_INSET_X), y)]
    csk_depth = (SCREW_HEAD - SCREW_CLEAR) / 2.0 / math.tan(math.radians(SCREW_ANGLE / 2.0))
    s = part.val()
    for x, yy in pts:
        s = s.cut(cq.Solid.makeCylinder(SCREW_CLEAR / 2.0, THICK + 2, cq.Vector(x, yy, -1)))
        s = s.cut(cq.Solid.makeCone(SCREW_CLEAR / 2.0, SCREW_HEAD / 2.0 + 0.01,
                                    csk_depth + 0.01, cq.Vector(x, yy, THICK - csk_depth)))
    return cq.Workplane().add(s)


front = make_half(-1)
back = make_half(+1)
for name, p in (("front", front), ("back", back)):
    assert p.val().isValid(), f"{name} half is not a valid solid"

os.makedirs("models", exist_ok=True)
# both halves print as installed: flat on the bed, collar up. The back half's
# scarf face is a 45° overhang, which prints without supports.
cq.exporters.export(front, "models/escutcheon_front.stl", tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(back, "models/escutcheon_back.stl", tolerance=0.02, angularTolerance=0.1)
asm = cq.Assembly().add(front, name="front").add(back, name="back")
asm.export("models/escutcheon.step")
print(f"bore {BORE:.1f} mm, plate {PLATE_W:.0f} x {PLATE_D:.0f} x {THICK:.1f} mm, collar {COLLAR_H:.0f} mm -> models/")
