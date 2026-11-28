#!/usr/bin/env python3
"""Render renders/escutcheon_preview.png: installed (with pipe) and exploded views.
Run after escutcheon.py.   python3 tools/render.py"""

# Use the project's own .venv (see README "Setup") when the running python lacks the libraries.
import os, sys
_VENV_PY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".venv", "bin", "python")
try:
    import trimesh  # noqa: F401
except ImportError:
    if os.path.exists(_VENV_PY) and os.path.realpath(sys.executable) != os.path.realpath(_VENV_PY):
        os.execv(_VENV_PY, [_VENV_PY, os.path.abspath(__file__), *sys.argv[1:]])
    sys.exit("trimesh is not installed. One-time setup, from pipe-escutcheon/:\n"
             "  python3 -m venv .venv && .venv/bin/pip install -r requirements.txt")

import os, sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
src = open("escutcheon.py").read()
P = {}
for line in src.splitlines():
    s = line.split("#")[0].strip()
    if "=" in s and s.split("=")[0].strip().isupper():
        k, v = s.split("=", 1)
        try: P[k.strip()] = float(eval(v, {}, P))
        except Exception: pass
T, OD = P["THICK"], P["PIPE_OD"]

front = trimesh.load("models/escutcheon_front.stl")
back = trimesh.load("models/escutcheon_back.stl")
          # back in installed position
pipe = trimesh.creation.cylinder(radius=OD / 2, height=60, sections=160)
pipe.apply_translation((0, 0, 30.5))

LIGHT = np.array([-0.4, -0.6, 0.7])  # underside panel uses abs() shading below; LIGHT /= np.linalg.norm(LIGHT)

def faces(mesh, rgb, offset=(0, 0, 0)):
    tri = mesh.vertices[mesh.faces] + np.array(offset)
    shade = 0.45 + 0.55 * np.abs(mesh.face_normals @ LIGHT)
    return tri, np.clip(np.outer(shade, rgb), 0, 1)


def draw(ax, parts):
    """One collection for everything so matplotlib depth-sorts across parts."""
    tri = np.concatenate([p[0] for p in parts]); col = np.concatenate([p[1] for p in parts])
    ax.add_collection3d(Poly3DCollection(tri, facecolors=col, edgecolors=col, linewidths=0.2))

fig = plt.figure(figsize=(20, 6.5), dpi=150)
views = (("Installed around the pipe", 0, 32, True),
         ("Exploded: 45° scarf seam", 22, 32, True),
         ("Underside: snap arms and pockets", 22, -38, False))
for i, (title, gap, elev, with_pipe) in enumerate(views):
    ax = fig.add_subplot(1, 3, i + 1, projection="3d")
    parts = [faces(front, (0.78, 0.80, 0.84), (0, -gap, 0)),
             faces(back, (0.55, 0.68, 0.82), (0, gap, 0))]
    if with_pipe:
        parts.insert(0, faces(pipe, (0.16, 0.16, 0.17)))
    draw(ax, parts)
    ax.set_xlim(-65, 65); ax.set_ylim(-65, 65); ax.set_zlim(-5, 55)
    ax.set_box_aspect((130, 130, 60)); ax.view_init(elev=elev, azim=-58)
    ax.set_axis_off(); ax.set_title(title, fontsize=12)
fig.suptitle(f'Split escutcheon for {OD:.1f} mm (2" ABS) pipe  -  '
             f'{P["PLATE_W"]:.0f} x {P["PLATE_D"]:.0f} x {T:.0f} mm, {P["COLLAR_H"]:.0f} mm collar, bore {OD + P["BORE_CLEAR"]:.1f} mm, snap lock + 4 x #6 countersunk',
             fontsize=11, y=1.03)
fig.tight_layout()
os.makedirs("renders", exist_ok=True)
fig.savefig("renders/escutcheon_preview.png", bbox_inches="tight")
print("-> renders/escutcheon_preview.png")
