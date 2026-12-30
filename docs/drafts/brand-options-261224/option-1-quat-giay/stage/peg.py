"""The 50 x 14 mm wooden peg, all red, with the seal printed in pale ink on its upper handle.

Item fields: `at` is the jaw tip, `turn` where the jaw points, `grip` the thickness of what the jaws pinch, `base` the height at which its
middle lies before it is pinched, `pitch` how far the handles stand up, `roll` for a sheet that slopes sideways, `width` how far to each
side a sheet gives way. A peg is thicker than paper: it rests on the table with its lower leg, and what it holds is lifted to its jaws.
Give `z` only for a peg that stands clear of the table. No part of a peg may lie below the table: the maker stops.
The studio has no limit for wood, spring or paint: a peg maker must confirm size, opening and finish.
"""
import json
import subprocess
import tempfile
from math import asin, cos, exp, pi, radians, sin, tan
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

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
    over = half + 7.65

    def coil(at, out, start, end):
        turn = (end - start) % (2 * pi) + 2 * pi                # one full turn and on to where the other arm leaves
        return [(cx + r * cos(start + turn * n / 96), at + out * 1.3 * sin(pi * n / 96), z + r * sin(start + turn * n / 96))
                for n in range(97)]

    def bar(way):
        return [(-16.0, -side, z + way * (half + 6.9)), (-15.4, -side + 1.6, z + way * over), (-15.0, 0.0, z + way * over),
                (-15.4, side - 1.6, z + way * over), (-16.0, side, z + way * (half + 6.9))]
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


def painted(name, colour, end=False):
    """Wood under a thin coat of satin paint. The grain still shows as faint ridges along the leg; a cut end drinks more paint, so it is
    darker and its rings show."""
    skin = studio.material(name, colour, rough=0.62 if end else 0.5, coat=0.0 if end else 0.05)
    tree = skin.node_tree
    nodes, link, base = tree.nodes, tree.links.new, tree.nodes["Principled BSDF"]
    where, move = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeMapping")
    link(where.outputs["Object"], move.inputs["Vector"])
    if end:
        lines = nodes.new("ShaderNodeTexWave")
        lines.wave_type, lines.rings_direction = "RINGS", "X"
        move.inputs["Location"].default_value = (0, 3 * MM, 14 * MM)
        lines.inputs["Scale"].default_value = 2 * pi / (20 * 1.5 * MM)
        lines.inputs["Distortion"].default_value, lines.inputs["Detail"].default_value = 1.6, 3
        dark, light, deep = 0.42, 0.86, 0.10
    else:
        lines = nodes.new("ShaderNodeTexNoise")
        move.inputs["Scale"].default_value = (1 / (26 * MM), 1 / (0.95 * MM), 1 / (0.95 * MM))
        lines.inputs["Scale"].default_value, lines.inputs["Detail"].default_value = 1.0, 5
        dark, light, deep = 0.83, 1.03, 0.06
    link(move.outputs[0], lines.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = (0.3, 0.75) if end else (0.36, 0.60)
    full = studio.linear(colour)
    for spot, share in zip(ramp.color_ramp.elements, (dark, light)):
        spot.color = (*(min(1, v * share) for v in full[:3]), 1)
    link(lines.outputs["Fac"], ramp.inputs[0])
    link(ramp.outputs[0], base.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.55, deep * MM
    link(lines.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], base.inputs["Normal"])
    return skin


def lowest(things):
    """The lowest place of these objects: corners of a mesh, or the middle of a wire less its thickness."""
    out = []
    for thing in things:
        if thing.type == "MESH":
            out += [(thing.matrix_world @ v.co).z / MM for v in thing.data.vertices]
        else:
            out += [(thing.matrix_world @ Vector(p.co[:3])).z / MM - thing.data.bevel_depth / MM for l in thing.data.splines for p in l.points]
    return min(out)


def give_way(others, item, high):
    """Lift what the jaws hold by `high` mm: along the jaws it has their slope, and it settles back to the table further in."""
    ax, ay = item["at"][:2]
    a = radians(item.get("turn", 0))
    slope, wide = max(tan(radians(item.get("pitch", 0))), .02), item.get("width", 45.0)

    def up(place):
        dx, dy = place.x / MM - ax, place.y / MM - ay
        into, side = dx * cos(a) + dy * sin(a), -dx * sin(a) + dy * cos(a)
        if into < -60:
            return 0.0
        flat = max(0.0, abs(side) - WIDE / 2)
        return high * min(exp(-into * slope / high), 1.6) * exp(-(flat / wide) ** 2)
    for thing in others:
        back = thing.matrix_world.inverted()
        dots = thing.data.vertices if thing.type == "MESH" else [p for l in thing.data.splines for p in l.points] if thing.type == "CURVE" else []
        for dot in dots:
            place = thing.matrix_world @ Vector(dot.co[:3])
            place.z += up(place) * MM
            now = back @ place
            dot.co = now if thing.type == "MESH" else (*now, 1)
        if thing.type == "MESH":
            thing.data.update()


def make(item, plan):
    others = list(bpy.data.objects)
    half, pitch, roll = item.get("grip", 1.0) / 2, item.get("pitch", 0.0), item.get("roll", 0.0)
    red, end = painted("peg red", plan["colours"]["seal"]), painted("peg end", plan["colours"]["seal"], True)
    steel = studio.material("spring", "#b8bec2", rough=0.3, Metallic=1.0)
    made = json.loads((Path(plan["brand"]) / "peg/peg.json").read_text(encoding="utf-8"))          # the making drawing
    hinge, turned = made["spring"]["from_tip"], asin(half / made["spring"]["from_tip"])         # the legs turn round the middle of the spring

    def leg_at(u, v):
        return -hinge + (u + hinge) * cos(turned) - v * sin(turned), v * cos(turned) + (u + hinge) * sin(turned)
    upper = [leg_at(u, v) for u, v in made["leg"]]
    if min(v for u, v in upper[:9]) < -.05:
        raise SystemExit(f"a peg cannot open to {2 * half:.1f} mm: its handles meet first")
    for name, way in (("upper leg", 1), ("lower leg", -1)):
        side = [(u, way * v) for u, v in upper]
        leg = prism(name, side if way < 0 else side[::-1], red, 0.0)
        leg.data.materials.append(end)
        for face in leg.data.polygons:
            if abs(face.normal.x) > .9 or abs(face.normal.y) > .9:             # sawn across the grain, and the two sawn sides
                face.material_index = 1 if abs(face.normal.x) > .9 else 0
    wire("spring", spring((hinge - 15) * sin(turned), 0.0), 0.9, steel)
    for curve in bpy.data.curves:                          # a cord's cut end is closed, not a black hole
        curve.use_fill_caps = True
    ink = studio.material("peg seal", image=stamp(plan["brand"]), rough=0.55)
    nodes = ink.node_tree.nodes
    ink.node_tree.links.new(nodes["Image Texture"].outputs["Alpha"], nodes["Principled BSDF"].inputs["Alpha"])
    mid, size = -made["seal_from_tip"], made["stamp"]
    (u1, v1), (u2, v2) = made["leg"][9:11]                   # the outside of the handle, which carries the seal
    ends = [leg_at(u, v1 + (v2 - v1) * (u - u1) / (u2 - u1) + .06) for u in (mid - size / 2, mid + size / 2)]
    face = link("seal", [(*ends[0], -1), (*ends[1], -1), (*ends[1], 1), (*ends[0], 1)], [(0, 1, 2, 3)], ink)
    for vert in face.data.vertices:
        u, v, way = vert.co / MM
        vert.co = Vector((u, way * size / 2, v)) * MM
    layer = face.data.uv_layers.new(name="art")
    turn = item.get("seal_turn", 0)
    spots = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for loop in face.data.loops:
        layer.data[loop.index].uv = spots[(loop.vertex_index + turn // 90) % 4]
    mine = [t for t in bpy.data.objects if t not in others]
    lean = Matrix.Rotation(radians(pitch), 4, "Y") @ Matrix.Rotation(radians(roll), 4, "X")       # the handles rise, the jaw tip stays
    for thing in mine:
        thing.matrix_world = lean
    bpy.context.view_layer.update()
    rests = 0.12 - lowest(mine)                             # height of the jaws when the peg lies on the table
    z = item.get("z", rests)
    if z < rests - 0.13:
        raise SystemExit(f"a peg at {item['at']} cuts {rests - z:.1f} mm into the table; its jaws must stand at {rests:.1f} mm or higher")
    for thing in mine:
        thing.matrix_world = Matrix.Translation((0, 0, z * MM)) @ lean
    base = item.get("base")
    print(f"peg at {item['at']}: jaws at {z:.1f} mm" + (f", what it holds is lifted {z - base:.1f} mm" if base is not None else ""))
    if base is not None and z - base > 0.05:
        give_way(others, item, z - base)


from pathlib import Path as _P  # noqa: E402
import importlib.util as _u  # noqa: E402
import sys as _s  # noqa: E402

_spec = _u.spec_from_file_location("objects", _P(_s.modules["stage"].__file__).with_name("objects.py"))
objects = _u.module_from_spec(_spec)
_spec.loader.exec_module(objects)
