"""The letter, lying flat with its scored folds, and the same sheet folded and turned over on its cord.

Item fields: `part` sheet or fan; `open` panels of the fan that lie open. Sizes and print come from the two artwork files.
"""
import sys
from math import asin, cos, degrees, pi, radians, sin, sqrt
from pathlib import Path

import bpy

from mathutils import Vector

WIDE, HIGH, PANELS, HOLE, MARGIN = 420.0, 148.5, 12, 9.0, 10.0
PANEL, REACH, LOW, HILL = WIDE / PANELS, HIGH - HOLE, 1.0, 10.5
CHORD_DEG = degrees(2 * asin(sqrt(PANEL ** 2 - (HILL - LOW) ** 2) / 2 / REACH))     # the panel keeps its true width at the rim


def load(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    made = importlib.util.module_from_spec(spec)
    made.studio = studio
    spec.loader.exec_module(made)
    return made


def paper(mesh, brand, file, name):
    art = mesh.raster(brand, f"letter/{file}-artwork.svg", 12)
    return art, studio.material(name, image=art[0], rough=0.8, grain=0.3, grain_mm=0.12)


def flat_sheet(mesh, plan):
    art, front = paper(mesh, plan["brand"], "letter", "letter front")
    back = studio.material("letter under", "#cfdfd8", rough=0.85)
    holes = [mesh.circle(MARGIN + (i + .5) * PANEL, MARGIN + HIGH - HOLE, 2.5) for i in range(PANELS)]
    folds = [[(MARGIN + i * PANEL, MARGIN + .02), (MARGIN + i * PANEL, MARGIN + HIGH - .02)] for i in range(1, PANELS)]

    def place(x, y):
        k = (x - MARGIN) / PANEL
        rise = abs((k % 2) - 1)                          # a fold pressed in advance never lies quite flat again
        return (x - MARGIN - WIDE / 2, MARGIN + HIGH - y, 0.35 + 3.2 * rise)
    outline = [(MARGIN, MARGIN), (MARGIN + WIDE, MARGIN), (MARGIN + WIDE, MARGIN + HIGH), (MARGIN, MARGIN + HIGH)]
    mesh.plate("letter sheet", outline, place, front, back, 0.25, mesh.sheet_uv(art), holes=holes, lines=folds)


def fan_lines(shown):
    """Direction and height at the rim of each fold line: open ones in a zigzag, the shut panels folded under the last one."""
    low = 90 - shown * CHORD_DEG / 2
    lines = [(low + CHORD_DEG * k, HILL if k % 2 else LOW) for k in range(shown + 1)]
    for n, k in enumerate(range(shown + 1, PANELS + 1)):
        a, z = lines[shown - 1 + n % 2]
        lines.append((a, max(.25, z - .45 * (n + 1))))
    return lines, low


def folded_fan(mesh, o, item, plan):
    art, printed = paper(mesh, plan["brand"], "letter-back", "letter back")
    under = studio.material("letter inside", "#c2d3cb", rough=0.85)
    shown = item.get("open", 9)
    lines, low = fan_lines(shown)
    rim = [Vector((REACH * cos(radians(a)), REACH * sin(radians(a)), z)) for a, z in lines]
    for i in range(PANELS):
        left = MARGIN + WIDE - (i + 1) * PANEL           # seen from the back, panel 0 is at the right of the sheet
        right = left + PANEL

        def place(x, y, i=i, left=left):
            s = (right_edge[i] - x) / PANEL              # 0 on the line that opened first, 1 on the next
            h = (MARGIN + HIGH - HOLE - y) / REACH       # 0 at the holes, 1 at the rim
            a, b = rim[i], rim[i + 1]
            p = a.lerp(b, s) * h
            stack = 0.5 + (PANELS - i) * 0.3
            p.z = p.z + stack * max(0.0, 1 - abs(h)) ** 1.5
            if abs(h) < 0.12:                            # the paper gathers round the cord but keeps a little width
                p += Vector(((0.5 - s) * 3.4 * (1 - abs(h) / 0.12), 0, 0))
            return tuple(p)
        right_edge = {i: right}
        outline = [(left, MARGIN), (right, MARGIN), (right, MARGIN + HIGH), (left, MARGIN + HIGH)]
        ys = [MARGIN + HIGH - HOLE - REACH * t for t in (-.05, 0, .05, .12, .25, .5, .75)]
        rows = [[(left + .02, y), (left + PANEL / 2, y), (right - .02, y)] for y in ys]
        mesh.plate(f"panel {i}", outline, place, printed, under, 0.22, mesh.sheet_uv(art), lines=rows)
    cord = studio.material("letter cord", "#1c232b", rough=0.7, grain=0.5, grain_mm=0.3)
    o.cord("knot", [(0, 0, 0.3), (0, 0, 7), (2.4, 0, 9)], 2.0, cord)
    o.turned("knot head", [(0.01, 7.0), (2.3, 7.6), (2.5, 9.0), (1.8, 10.2), (0.01, 10.6)], cord, 32)
    o.cord("loop", [(1, -1, 8.4), (6, -8, 3), (15, -18, 1.0), (24, -17, 0.9), (23, -9, 0.9), (13, -7, 1.6), (2, -1, 7.4)], 1.5, cord)


def make(item, plan):
    mesh = load("mesh")
    o = mesh.load(Path(sys.modules["stage"].__file__).with_name("objects.py"))
    if item["part"] == "sheet":
        flat_sheet(mesh, plan)
    else:
        folded_fan(mesh, o, item, plan)
    for curve in bpy.data.curves:                          # a cord's cut end is closed, not a black hole
        curve.use_fill_caps = True
