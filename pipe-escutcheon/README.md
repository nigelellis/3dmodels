# Split pipe escutcheon — 2" ABS through a cabinet floor

Rectangular trim plate that fits around a pipe that is already installed. It is
split across the pipe into a front and a back half, and a 10 mm raised collar
with rounded edges hugs the pipe. Through the plate the halves meet on a 45°
angled (scarf) seam, so the seam can't be seen through and both halves print
right side up without supports. The halves snap together: each has a flexing
arm on its underside that clicks into a pocket in the other half (one arm on
each side of the pipe). Each half also screws down with two countersunk #6
wood screws.

![preview](renders/escutcheon_preview.png)

## Version log

| Rev | Date | Changes |
|---|---|---|
| 1 | 2026-11-27 | First version: 120 × 100 × 5 mm plate, 61.3 mm bore, 10 mm collar (rounded top, cove at base), 45° scarf split, underside snap lock, 4 × #6 countersunk holes |

## Defaults (edit at the top of `escutcheon.py`)

| Parameter | Value | Notes |
|---|---|---|
| `PIPE_OD` | 60.3 mm | 2" ABS DWV = 2.375". **Not yet measured** — check with calipers |
| `BORE_CLEAR` | 1.0 mm | bore = 61.3 mm (0.5 mm all round) |
| `PLATE_W` × `PLATE_D` × `THICK` | 120 × 100 × 5 mm | must cover the hole cut in the cabinet floor |
| `CORNER_R` | 6 mm | plan-view corner radius |
| `TOP_CHAMFER` | 1.5 mm | 45° chamfer on the plate's top outer edge |
| `COLLAR_H` / `COLLAR_WALL` | 10 / 3 mm | collar height above the plate, wall thickness (top is 15 mm off the floor) |
| `COLLAR_TOP_R` / `COLLAR_BASE_R` | 1.4 / 3 mm | round-over on both top edges, cove where the collar meets the plate |
| `SPLIT_GAP` | 0.2 mm | clearance across the seam |
| `SNAP_X` | 47 mm | snap arms sit this far either side of the pipe, along the seam |
| `ARM_W` × `ARM_H` × `ARM_L` | 3 × 2.5 × 14 mm | flexing arm (bends sideways, ~1.8 % strain at full deflection) |
| `BARB` / `SNAP_CLEAR` | 0.8 / 0.2 mm | barb height (= deflection while snapping), arm-to-pocket clearance |
| Screws | #6 flat head | 3.9 mm hole, 7.8 mm × 82° countersink, 12 mm in from each edge |

## Setup (once)

CadQuery isn't in the Mac's system Python, so the project uses its own virtualenv
(`.venv/`, git-ignored). The scripts switch to it automatically.

```
cd pipe-escutcheon
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

If pip can't find a CadQuery wheel for your Python version, make the venv with
an older Python instead, e.g. `python3.12 -m venv .venv`.

## Build

```
./escutcheon.py            # models/escutcheon_front.stl, escutcheon_back.stl, escutcheon.step
./tools/render.py          # renders/escutcheon_preview.png
```

## Printing

- Both STLs are in print orientation: flat on the bed, collar up.
- No supports: the back half's angled seam face is a 45° overhang, the snap
  arms lie flat on the bed, and the pockets are short bridges. 0.2 mm layers, 4 perimeters, 25 % infill is plenty.
- Black ASA or PETG to match the black ABS.

## Fitting

Slide the halves together around the pipe until both arms click. The catch
faces are square, so once snapped the halves don't pull apart. To separate them,
push each arm sideways from underneath (into the gap beside it) while pulling.
Then screw down.
