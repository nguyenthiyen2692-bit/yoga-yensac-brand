"""The paper fan folded in space from its print artwork: part open with the rest in one flat pile, or shut inside its sleeve.

Item fields: `fan` open or shut; `leaf` the surface id; `opened` pleats that lie open; `low` the direction of the right guard.
Every fold line keeps 5 degrees to its neighbour on the paper, open or piled. Cloth, bamboo and rivet have no limits in the tool.
"""
import importlib.util
import json
import sys
from math import acos, cos, degrees, pi, radians, sin, sqrt
from pathlib import Path

import bpy
from mathutils import Vector

PIVOT, INNER, OUTER, PLEATS, TURN = (210.76, 220), 90, 200, 29, 5.0
OPEN_STEP, MID, MM = 4.6, 4.8, 0.01
RIB, GUARD = 0.8, 2.6


def fold_lines(opened, low):
    """For each of the 30 fold lines: direction on the table, rise, height at the pivot."""
    rise = degrees(acos(sqrt((cos(radians(TURN)) + 1) / (cos(radians(OPEN_STEP)) + 1))))
    top, lines = low + OPEN_STEP * opened, []
    for k in range(PLEATS + 1):
        if k <= opened:
            lines.append((low + OPEN_STEP * k, rise if k % 2 else -rise, MID))
        else:
            lines.append((top + (TURN if (k - opened) % 2 else 0), 0.0, 6.9 - 0.3 * (k - opened - 1)))
    return lines, top


def direction(line):
    a, up = radians(line[0]), radians(line[1])
    return Vector((cos(up) * cos(a), cos(up) * sin(a), sin(up)))


def check(lines):
    wrong = [k for k, (a, b) in enumerate(zip(lines, lines[1:])) if abs(degrees(direction(a).angle(direction(b))) - TURN) > 0.15]
    if wrong:
        raise SystemExit(f"the pleats {wrong} are stretched: two fold lines are not 5 degrees apart")


def leaf(plan, ident, lines, skin, back):
    page, rows = plan["art"][ident]["page"], 14
    points, sheet, faces = [], [], []
    for k, line in enumerate(lines):
        flat = radians(90 - PLEATS * TURN / 2 + TURN * k)
        for n in range(rows + 1):
            r = INNER + (OUTER - INNER) * n / rows
            p = direction(line) * r + Vector((0, 0, line[2]))
            points.append(tuple(v * MM for v in p))
            sheet.append(((PIVOT[0] + r * cos(flat) - page[0]) / page[2], 1 - (PIVOT[1] - r * sin(flat) - page[1]) / page[3]))
    for k in range(PLEATS):
        for n in range(rows):
            i = k * (rows + 1) + n
            faces.append((i, i + 1, i + rows + 2, i + rows + 1))
    mesh = bpy.data.meshes.new("leaf")
    mesh.from_pydata(points, [], faces)
    uv = mesh.uv_layers.new(name="art")
    for loop in mesh.loops:
        uv.data[loop.index].uv = sheet[loop.vertex_index]
    up = 0
    for face in mesh.polygons:                          # every printed face must look up; a face laid flat in the pile may turn over
        if face.normal.z < 0:
            face.flip()
        else:
            up += 1
    thing = bpy.data.objects.new("leaf", mesh)
    bpy.context.collection.objects.link(thing)
    mesh.materials.append(skin)
    mesh.materials.append(back)
    thick = thing.modifiers.new("paper", "SOLIDIFY")
    thick.thickness, thick.offset, thick.material_offset, thick.material_offset_rim = 0.22 * MM, -1, 1, 1


def skins(o):
    return {"bamboo": o.wood("bamboo", "#dcc08f", "#c39f68", 0.42), "guard": o.wood("guard", "#d3b27c", "#b48d56", 0.36),
            "brass": studio.material("rivet", "#d9d2c0", rough=0.3, Metallic=0.6), "cord": studio.material("cord", "#1c232b", rough=0.7, grain=0.5)}


def rivet(o, skin, low, high, x=0.0, y=0.0):
    for name, line in (("rivet", [(0.01, low - .4), (2.0, low - .4), (2.0, high + 0.6), (1.5, high + 1.1), (0.01, high + 1.3)]),
                       ("washer", [(1.8, high), (3.6, high), (3.6, high + 0.5), (1.8, high + 0.6)])):
        o.turned(name, [(r + 0, z) for r, z in line], skin["brass"], 48).matrix_world.translation = Vector((x * MM, y * MM, 0))


def ribbon(o, name, a, z_of, radii, widths, thick, skin):
    o.strip(name, [(r * cos(radians(a)), r * sin(radians(a)), z_of(r)) for r in radii], widths, thick, skin)


def open_fan(o, item, plan):
    if item["opened"] % 2 == 0:
        raise SystemExit("an even number of open pleats ends in a valley: the shut ones would float over the last open one")
    skin, ident = skins(o), item["leaf"]
    opened, low = item["opened"], item["low"]
    lines, top = fold_lines(opened, low)
    check(lines)
    print_ = studio.material("leaf print", image=plan["art"][ident]["file"], rough=0.8, grain=0.3, grain_mm=0.12)
    leaf(plan, ident, lines, print_, studio.material("leaf back", "#f4efe4", rough=0.85, grain=0.3, grain_mm=0.12))
    ease = lambda r: max(0.0, min(1.0, 1 - r / 88)) ** 1.5 if r > 0 else 1.0
    radii = [-6, 0, 20, 45, 70, 92, 104]
    for n, p in enumerate(range(2, opened + 1, 2)):
        stack, under = 11.5 - n * 0.85, MID - 2.4
        ribbon(o, f"rib {p}", low + OPEN_STEP * (p + .5), lambda r: under + (stack - under) * ease(r), radii,
               [4.6, 5.4, 4.4, 3.6, 3.4, 3.4, 3.2], RIB * 0.9, skin["bamboo"])
    for n in range(3):                                  # the ribs of the pleats that stayed shut lie on the far guard, under the pile
        ribbon(o, f"shut rib {n}", top + TURN / 2 + (n - 1) * 0.5, lambda r: GUARD + 0.22 + n * 0.27 + 1.7 * ease(r), radii,
               [4.6, 5.4, 4.4, 3.6, 3.4, 3.4, 3.2], 0.25, skin["bamboo"])
    guards = json.loads((Path(plan["brand"]) / "fan/guards.json").read_text(encoding="utf-8"))          # what the check of the seal reads too
    far, first = guards["far"], guards["near"]
    ribbon(o, "far guard", top + far["middle"], lambda r: GUARD / 2 + 0.05, far["at"], far["wide"], GUARD, skin["guard"])
    near = lambda r: MID + 2.0 + 7.4 * ease(r)
    ribbon(o, "near guard", low + first["middle"], near, first["at"], first["wide"], GUARD, skin["guard"])
    rivet(o, skin, 0.4, MID + 2.0 + 7.4 + GUARD / 2)
    o.cord("cord", [(0, -4, 13), (2, -10, 6), (7, -16, 1.0), (15, -17, 0.8), (19, -11, 0.8), (13, -6, 1.0), (5, -8, 3)], 1.2, skin["cord"])


def shut_fan(o, item, plan):
    """Rivet at y = 0, guards along +y, standing on its side as it lies in the sleeve. `rest` is the height of its underside."""
    skin, rest = skins(o), item.get("rest", 0.6)
    high = rest + 2 * GUARD + 13 * 1.05
    for n in range(13):
        z = rest + GUARD + (n + 0.5) * 1.05
        o.strip(f"blade {n}", [((n % 3 - 1) * .25, y, z) for y in (-5, 0, 60, 130)], [5, 6.4, 8.0, 14.0], 0.8, skin["bamboo"])
    for name, z in (("under", rest + GUARD / 2), ("over", high - GUARD / 2)):
        o.strip(name, [(0, y, z) for y in (-7, 0, 60, 130, 203)], [7.4, 8.8, 9.6, 12.8, 16.4], GUARD, skin["guard"])
    o.strip("leaf block", [(0, y, (rest + high) / 2) for y in (88, 199)], [12.0, 22.0], high - rest - 2 * GUARD,
            studio.material("shut leaf", plan["colours"].get(item.get("colour", "mist")), rough=0.85, grain=0.4))
    rivet(o, skin, rest, high)


def make(item, plan):
    spec = importlib.util.spec_from_file_location("objects", Path(sys.modules["stage"].__file__).with_name("objects.py"))
    o = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(o)
    {"open": open_fan, "shut": shut_fan}[item["fan"]](o, item, plan)
    for curve in bpy.data.curves:                          # a cord's cut end is closed, not a black hole
        curve.use_fill_caps = True
