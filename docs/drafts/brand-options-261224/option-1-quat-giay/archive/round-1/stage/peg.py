"""The 50 x 14 mm wooden peg, all red, with the seal printed in pale ink on its upper handle.

Item fields: `z` middle of what the jaws pinch, `grip` thickness of what they pinch. `at` is the jaw tip, `turn` where the jaw points.
The studio has no limit for wood, spring or paint: a peg maker must confirm size, opening and finish.
"""
import json
import subprocess
import tempfile
from math import cos, pi, sin
from pathlib import Path

import bpy

MM = 0.01
WIDE = 14.0


def stamp(brand):
    """The one-colour stamp file of the peg maker, inked pale, with nothing around it."""
    text = (Path(brand) / "peg/peg-stamp.svg").read_text(encoding="utf-8").replace('fill="#000000"', 'fill="#f3e7d6"')
    folder = Path(tempfile.mkdtemp())
    (folder / "seal.svg").write_text(text, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", "512", "-h", "512", str(folder / "seal.svg"), "-o", str(folder / "seal.png")], check=True)
    return str(folder / "seal.png")


def link(name, points, faces, skin, bevel=0.0):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v * MM for v in p) for p in points], [], faces)
    mesh.materials.append(skin)
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(thing)
    if bevel:
        soft = thing.modifiers.new("edge", "BEVEL")
        soft.width, soft.segments, soft.limit_method = bevel * MM, 3, "ANGLE"
    return thing


def prism(name, side, skin, lift):
    """A leg: its side outline in (along, up), pulled across the width of the peg."""
    n = len(side)
    points = [(u, y, v + lift) for y in (-WIDE / 2, WIDE / 2) for u, v in side]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return link(name, points, faces, skin, 0.7)


def spring(half, z):
    """One closed wire: a coil on each side of the peg and a bar from coil to coil over each leg."""
    side, cx, r = WIDE / 2 + .35, -21.0, 3.2
    over = half + 5.6

    def coil(at, out, start, end):
        turn = (end - start) % (2 * pi) + 2 * pi                # one full turn and on to where the other arm leaves
        return [(cx + r * cos(start + turn * n / 96), at + out * 1.3 * sin(pi * n / 96), z + r * sin(start + turn * n / 96))
                for n in range(97)]

    def bar(way):
        return [(-16.0, -side, z + way * (half + 5.0)), (-15.4, -side + 1.6, z + way * over), (-15.0, 0.0, z + way * over),
                (-15.4, side - 1.6, z + way * over), (-16.0, side, z + way * (half + 5.0))]
    up, down = pi * 0.62, -pi * 0.62                            # where the arms meet the coil
    first = coil(side, 1, up, down)                             # near coil: in from the upper arm, out to the lower
    second = coil(-side, -1, down, up)                          # far coil: the other way round
    return first + bar(-1)[::-1] + second + bar(1)


def wire(name, points, thick, skin):
    """A smooth round wire through the points, closed on itself: corners cut three times, so no joint shows."""
    for _ in range(3):
        cut = []
        for a, b in zip(points, points[1:] + points[:1]):
            cut.append(tuple(p * .75 + q * .25 for p, q in zip(a, b)))
            cut.append(tuple(p * .25 + q * .75 for p, q in zip(a, b)))
        points = cut
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", thick / 2 * MM, 10
    line = curve.splines.new("POLY")
    line.points.add(len(points) - 1)
    for dot, p in zip(line.points, points):
        dot.co = (*(v * MM for v in p), 1)
    line.use_cyclic_u, line.use_smooth = True, True
    curve.materials.append(skin)
    thing = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(thing)
    return thing


def make(item, plan):
    z, half = item.get("z", 5.0), item.get("grip", 1.0) / 2
    red = studio.material("peg red", plan["colours"]["seal"], rough=0.42, coat=0.12, grain=0.5, grain_mm=0.5)
    wood = studio.material("peg wood", "#c8a06a", rough=0.55, grain=0.6, grain_mm=0.35)
    steel = studio.material("spring", "#b8bec2", rough=0.3, Metallic=1.0)
    made = json.loads((Path(plan["brand"]) / "peg/peg.json").read_text(encoding="utf-8"))          # the making drawing
    upper = [(u, half + v) for u, v in made["leg"]]
    for name, way in (("upper leg", 1), ("lower leg", -1)):
        side = [(u, way * v) for u, v in upper]
        prism(name, side if way < 0 else side[::-1], red, z)
    wire("spring", spring(half, z), 0.9, steel)
    for curve in bpy.data.curves:                          # a cord's cut end is closed, not a black hole
        curve.use_fill_caps = True
    ink = studio.material("peg seal", image=stamp(plan["brand"]), rough=0.45)
    nodes = ink.node_tree.nodes
    ink.node_tree.links.new(nodes["Image Texture"].outputs["Alpha"], nodes["Principled BSDF"].inputs["Alpha"])
    mid, size, high = -37.0, 10.0, z + half + 6.62
    face = link("seal", [(mid - size / 2, -size / 2, high), (mid + size / 2, -size / 2, high),
                         (mid + size / 2, size / 2, high), (mid - size / 2, size / 2, high)], [(0, 1, 2, 3)], ink)
    layer = face.data.uv_layers.new(name="art")
    turn = item.get("seal_turn", 0)
    spots = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for loop in face.data.loops:
        layer.data[loop.index].uv = spots[(loop.vertex_index + turn // 90) % 4]


from pathlib import Path as _P  # noqa: E402
import importlib.util as _u  # noqa: E402
import sys as _s  # noqa: E402

_spec = _u.spec_from_file_location("objects", _P(_s.modules["stage"].__file__).with_name("objects.py"))
objects = _u.module_from_spec(_spec)
_spec.loader.exec_module(objects)
