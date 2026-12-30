"""The letter, lying flat with its scored folds, and the same sheet folded and turned over on its cord.

The folded letter is a real concertina: a panel stays 35 mm wide all along. At the rim it leans, at the foot it stands on edge, pressed
against its neighbours, and one straight cord runs through all twelve holes.
Item fields: `part` sheet or fan; `open` panels of the fan that lie open. Sizes and print come from the two artwork files.
"""
import sys
from math import asin, atan2, cos, degrees, exp, radians, sin, sqrt
from pathlib import Path

import bpy

from mathutils import Vector

WIDE, HIGH, PANELS, HOLE, MARGIN = 420.0, 148.5, 12, 9.0, 10.0
PANEL, REACH, HILL = WIDE / PANELS, HIGH - HOLE, 15.0
PAPER, PRESSED = 0.28, 0.62                              # thickness of the sheet; how close the panels stand on the cord
STEP = degrees(2 * asin(sqrt(PANEL ** 2 - HILL ** 2) / 2 / REACH))                  # between two folds, so that the rim is 15 mm high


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
    edge = studio.material("letter edge", "#f6f2ea", rough=0.85)
    holes = [mesh.circle(MARGIN + (i + .5) * PANEL, MARGIN + HIGH - HOLE, 2.5, 32) for i in range(PANELS)]
    folds = [[(MARGIN + i * PANEL, MARGIN + .02), (MARGIN + i * PANEL, MARGIN + HIGH - .02)] for i in range(1, PANELS)]

    def place(x, y):
        k = (x - MARGIN) / PANEL
        rise = abs((k % 2) - 1)                          # a fold pressed in advance never lies quite flat again
        return (x - MARGIN - WIDE / 2, MARGIN + HIGH - y, 0.35 + 3.2 * rise)
    outline = [(MARGIN, MARGIN), (MARGIN + WIDE, MARGIN), (MARGIN + WIDE, MARGIN + HIGH), (MARGIN, MARGIN + HIGH)]
    mesh.plate("letter sheet", outline, place, front, back, PAPER, mesh.sheet_uv(art), holes=holes, lines=folds, edge=edge)


def folds(shown):
    """The thirteen fold lines as functions of r, the way from the cord to the rim: where each lies on the table, and how high.
    The panels that stay shut are folded to and fro on the last open one, a sheet apart."""
    low = 90 - shown * STEP / 2

    def flat(k, r):
        opening = 1 - exp(-(max(r, 0.0) / 13.0) ** 1.3)                              # the fold lines leave the cord side by side
        a = radians(90 + (low + STEP * k - 90) * opening)
        return Vector((r * cos(a) - (k - PANELS / 2) * PRESSED * (1 - opening), r * sin(a), 0))

    def spread(k, r):
        spot = flat(k, r)
        if k % 2:                                        # a hill: as high as a 35 mm panel must stand over this gap
            gaps = [(flat(n, r) - spot).length for n in (k - 1, k + 1) if 0 <= n <= shown]
            spot.z = sqrt(max(PANEL ** 2 - (sum(gaps) / len(gaps)) ** 2, 1.0))
        spot.z += .3 + 2.0 * (PANELS - shown) * PRESSED * (k / shown) ** 6            # the shut panels lie under the last open one
        return spot

    def at(k, r):
        return spread(k if k <= shown else shown - (k - shown) % 2, r)

    def under(r):                                        # straight out of the last open panel, away from the reader
        across, along = spread(shown, r) - spread(shown - 1, r), spread(shown, r + 1) - spread(shown, r - 1)
        out = across.cross(along).normalized()
        left = Vector((-1, 0, 0)) if r < 12 else Vector((-spread(shown, r).y, spread(shown, r).x, 0))
        return out if out.dot(left) > 0 else -out
    return at, under


def depth(turned):
    """How far below the last open face the printed face of the `turned`-th shut panel lies. Printed faces meet, then bare faces meet."""
    return ((turned + 1) // 2) * (2 * PAPER + .06) + (turned // 2) * .08


def folded_fan(mesh, o, item, plan):
    art, printed = paper(mesh, plan["brand"], "letter-back", "letter back")
    under, edge = studio.material("letter inside", "#f6f2ea", rough=0.85), studio.material("letter fan edge", "#f8f5ee", rough=0.8)
    shown = item.get("open", 9)
    at, under_it = folds(shown)
    for i in range(PANELS):
        left = MARGIN + WIDE - (i + 1) * PANEL           # seen from the back, panel 0 is at the right of the sheet
        right = left + PANEL

        def place(x, y, i=i, right=right):
            s, r = (right - x) / PANEL, MARGIN + HIGH - HOLE - y                     # 0 on the fold that opened first, 1 on the next
            spot, turned = at(i, r).lerp(at(i + 1, r), s), i - shown + 1
            if turned > 0:                               # a shut panel leaves its fold and lies a sheet apart from the one before
                last = depth(turned - 1)
                spot += under_it(r) * (last + (depth(turned) - last) * (1 - exp(-s * PANEL / .5)))
            return tuple(spot)
        ys = [MARGIN + HIGH - HOLE - r for r in (*range(-8, 60, 4), *range(60, 139, 7))]
        outline = [(left, MARGIN + HIGH), *[(left, y) for y in ys], (left, MARGIN), (right, MARGIN), *[(right, y) for y in ys[::-1]], (right, MARGIN + HIGH)]
        rows = [[(left + PANEL * k, y) for k in (0, .03, .2, .5, .8, 1)] for y in ys if abs(y - (MARGIN + HIGH - HOLE)) > 3]
        mesh.plate(f"panel {i}", outline, place, printed, under, PAPER, mesh.sheet_uv(art), lines=rows, edge=edge, smooth=20,
                   holes=[mesh.circle(left + PANEL / 2, MARGIN + HIGH - HOLE, 2.5, 32)])
    cord = studio.material("letter cord", "#1c232b", rough=0.75, grain=0.6, grain_mm=0.35)
    end, high = PANELS / 2 * PRESSED + 1.6, PANEL / 2 + .5
    o.cord("cord", [(-end, 0, high), (0, 0, high), (end, 0, high)], 1.7, cord)        # straight through the twelve holes
    for side in (-1, 1):
        x = side * (end + .6)
        for n, turn in enumerate((0, 60, 120)):          # a knot at each side, wider than the holes
            ring = [(x + side * 1.0 * sin(radians(a * 2 + turn)), 1.9 * cos(radians(a + turn)), high + 1.9 * sin(radians(a + turn))) for a in range(0, 361, 30)]
            o.cord(f"knot {side} {n}", ring, 1.7, cord)
    # both ends run on from the knots, down to the table, and meet in one loop to hold the letter by
    loop = [(-end - 1, -1, high), (-end - 7, -8, high * .75), (-end - 9, -18, 3.2), (-end - 6, -32, 1.0), (0, -43, .95), (end + 7, -35, 1.0),
            (end + 11, -20, 3.0), (end + 8, -9, high * .75), (end + 1, -1, high)]
    o.cord("loop", loop, 1.7, cord)
    shut = depth(PANELS - shown) + PAPER
    grip = at(shown, 128).lerp(at(shown - 1, 128), .5) + under_it(128) * shut / 2
    print(f"letter fan: open {shown * STEP:.1f} degrees; a peg at the rim of the shut panels: at {tuple(round(v, 1) for v in grip)}, "
          f"turn {degrees(atan2(-grip.y, -grip.x)):.1f}, grip {shut:.2f}")


def make(item, plan):
    mesh = load("mesh")
    o = mesh.load(Path(sys.modules["stage"].__file__).with_name("objects.py"))
    if item["part"] == "sheet":
        flat_sheet(mesh, plan)
    else:
        folded_fan(mesh, o, item, plan)
    for curve in bpy.data.curves:                          # a cord's cut end is closed, not a black hole
        curve.use_fill_caps = True
