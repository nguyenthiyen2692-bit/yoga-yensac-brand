"""The cushion: two slabs stacked inside the loop with its red label, and the third pulled out in front.

A slab is a box cushion: a 45 mm wall all round, a domed top, a rounded foot and soft corners. The wall stays upright
where the words are, so they read whole. Fill, sag and dent are a picture's guess, not a sewer's.
"""
import sys
from math import cos, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

MM = 0.01
WIDE, DEEP, HIGH, BELT, BELT_AT, LABEL = 300.0, 220.0, 45.0, 38.0, 52.0, 27.0
CORNER, EDGE, FOOT, SHOULDER, LEAN = 40.0, 34.0, 14.0, 14.0, 11.0


def load(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    made = importlib.util.module_from_spec(spec)
    made.studio = studio
    spec.loader.exec_module(made)
    return made


def ring(inset):
    """The outline `inset` mm inside the wall, as (x, y) points, always the same number of them."""
    half_w, half_d = WIDE / 2 - inset, max(DEEP / 2 - inset, 0.3)
    r = max(min(CORNER - inset * 0.4, half_d), 0.2)
    out = []
    corners = ((half_w - r, -half_d + r, -pi / 2), (half_w - r, half_d - r, 0), (-half_w + r, half_d - r, pi / 2),
               (-half_w + r, -half_d + r, pi))
    for n, (cx, cy, start) in enumerate(corners):
        arc = [(cx + r * cos(start + pi / 2 * i / 10), cy + r * sin(start + pi / 2 * i / 10)) for i in range(11)]
        nx, ny, _ = corners[(n + 1) % 4]
        end, nxt = arc[-1], (nx + r * cos(start + pi / 2), ny + r * sin(start + pi / 2))
        count = 34 if n % 2 == 1 else 26
        if n == 3:
            count = 60
        out += arc + [(end[0] + (nxt[0] - end[0]) * i / count, end[1] + (nxt[1] - end[1]) * i / count) for i in range(1, count)]
    return [(x + WIDE / 2, y + DEEP / 2) for x, y in out]


def dent(x, loop):
    """How much of the dome is left at x: the loop presses a shallow groove."""
    if not loop:
        return 1.0
    d = abs(x - (BELT_AT + BELT / 2)) / (BELT / 2 + 16)
    return 1.0 - 0.6 * max(0.0, 1 - d * d) ** 1.5


def clear(x, near, far):
    """0 under the loop, rising smoothly to 1 between `near` and `far` mm from its centre line."""
    k = min(max((abs(x - BELT_AT - BELT / 2) - near) / (far - near), 0.0), 1.0)
    return k * k * (3 - 2 * k)


class Slab:
    def __init__(self, dome, bulge, sag, loop):
        self.dome, self.bulge, self.sag, self.loop = dome, bulge, sag, loop

    def top(self, x, y, inset):
        near = min(inset / EDGE, 1.0)
        rise = (1 - (1 - near) ** 2) ** .5
        u, v = min(max(2 * x / WIDE - 1, -1), 1), min(max(2 * y / DEEP - 1, -1), 1)
        hill = max(0.0, 1 - u * u) ** .6 * max(0.0, 1 - v * v) ** .6
        return FOOT + HIGH + rise * SHOULDER * dent(x, self.loop) + hill * self.dome * dent(x, self.loop)

    def spread(self, x, y):
        """How far the foot of the front wall settles forward, so the wall leans back and its words face up."""
        inward = x - min(max(x, CORNER), WIDE - CORNER), y - min(max(y, CORNER), DEEP - CORNER)
        length = (inward[0] ** 2 + inward[1] ** 2) ** .5
        front = max(0.0, -inward[1] / length) if length else float(y < DEEP / 2)
        return LEAN * front * (0.4 + 0.6 * clear(x, 19.0, 30.0) if self.loop else 1.0)

    def wall(self, x, y, z):
        """The wall point of outline (x, y) at height share z, swollen a little in the middle."""
        out = Vector((x - min(max(x, CORNER), WIDE - CORNER), y - min(max(y, CORNER), DEEP - CORNER), 0))
        out = out.normalized() if out.length else Vector((0, -1, 0))
        swell = self.bulge * sin(pi * z) * (0.35 + 0.65 * clear(x, 19.0, 30.0) if self.loop else 1.0)
        droop = self.sag * ((2 * x / WIDE - 1) ** 2) * z
        swell *= 1.0 - 0.7 * max(0.0, -out.y)
        return Vector((x, y - self.spread(x, y) * (1 - z), FOOT + HIGH * z - droop)) + out * swell


def lid(bm, layer, rim_verts, rim, origin, shape, inset):
    """The middle of the top face: evenly spread triangles inside the last ring, so no ridge shows."""
    spots = [Vector((p.x, p.y)) for p in rim]
    count = len(spots)
    edges = [(i, (i + 1) % count) for i in range(count)]
    step, pad = 6.0, inset + 4.0
    for i in range(int((WIDE - 2 * pad) / step) + 1):
        for j in range(int((DEEP - 2 * pad) / step) + 1):
            spots.append(Vector((pad + i * step, pad + j * step)))
    points, _, faces, sources, *_ = delaunay_2d_cdt(spots, edges, [], 1, 1e-4)
    made = []
    for p, source in zip(points, sources):
        first = min(source) if source else count
        if first < count:
            made.append((rim_verts[first], rim[first]))
        else:
            at = Vector((p.x, p.y, shape.top(p.x, p.y, max(inset, EDGE)) - shape.sag * (2 * p.x / WIDE - 1) ** 2))
            made.append((bm.verts.new((at + origin) * MM), at))
    for tri in faces:
        face = bm.faces.new([made[i][0] for i in tri])
        face.material_index = 1
        for loop, i in zip(face.loops, tri):
            loop[layer].uv = (made[i][1].x / WIDE, made[i][1].y / DEEP)


def along_seam():
    """How far along the wall strip each point of the outline lies, from the join in the middle of the back."""
    points = ring(0.0)
    run = [0.0]
    for a, b in zip(points, points[1:] + points[:1]):
        run.append(run[-1] + ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5)
    seam = 2 * (WIDE - 2 * CORNER + DEEP - 2 * CORNER) + 2 * pi * CORNER
    start = (WIDE - 2 * CORNER) / 2 + (DEEP - 2 * CORNER) + pi * CORNER + (WIDE - 2 * CORNER)      # the outline starts where the front ends
    return [(start + d * seam / run[-1]) % seam / seam for d in run[:-1]]


def build(name, origin, shape, skins):
    """skins = (plain, top, wall); top and wall carry art."""
    loops, kinds = [], []
    for inset in (50.0, 34.0, 24.0, 16.0, 10.0, 5.0, 2.0, 0.6):                        # the foot, rounding under
        near = min(inset / 26.0, 1.0)
        loops.append([Vector((x, y - shape.spread(x, y), FOOT - FOOT * (1 - (1 - near) ** 2) ** .5)) for x, y in ring(inset)])
        kinds.append("foot")
    for k in range(9):
        loops.append([shape.wall(x, y, k / 8) for x, y in ring(0.0)])
        kinds.append("wall")
    for inset in (0.8, 2.5, 5, 9, 14, 20, 27, 34, 41):
        sag = shape.sag
        loops.append([Vector((x, y, shape.top(x, y, inset) - sag * (2 * x / WIDE - 1) ** 2)) for x, y in ring(inset)])
        kinds.append("top")
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("art")
    verts = [[bm.verts.new((p + Vector(origin)) * MM) for p in loop] for loop in loops]
    count = len(verts[0])
    u = along_seam()
    for j in range(len(loops) - 1):
        for i in range(count):
            k = (i + 1) % count
            spots = [(j, i), (j, k), (j + 1, k), (j + 1, i)]
            face = bm.faces.new([verts[a][b] for a, b in spots])
            points = [loops[a][b] for a, b in spots]
            kind = "top" if kinds[j] == "top" or (kinds[j] == "wall" and kinds[j + 1] == "top") else kinds[j]
            if kind == "top":
                face.material_index = 1
                for loop, p in zip(face.loops, points):
                    loop[layer].uv = (p.x / WIDE, p.y / DEEP)
            elif kind == "wall" and kinds[j + 1] == "wall":
                face.material_index = 2
                at = [u[b] for _, b in spots]
                for loop, (a, _), share in zip(face.loops, spots, at):
                    loop[layer].uv = (share + 1 if max(at) - share > .5 else share, (a - kinds.index("wall")) / 8)
    bm.faces.new(verts[0][::-1])
    lid(bm, layer, verts[-1], loops[-1], Vector(origin), shape, 41.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for skin in skins:
        mesh.materials.append(skin)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(thing)


def weave(skin, pitch=2.2):
    """A fine two-way weave pressed into the cloth's surface."""
    tree = skin.node_tree
    nodes, link = tree.nodes, tree.links.new
    base = nodes["Principled BSDF"]
    where = nodes.new("ShaderNodeTexCoord")
    total = None
    for axis in ("X", "Y", "Z"):                           # threads each way, on the flat faces and on the walls
        wave = nodes.new("ShaderNodeTexWave")
        wave.bands_direction = axis
        wave.inputs["Scale"].default_value = 2 * pi / (20 * pitch * MM)
        wave.inputs["Distortion"].default_value = 2.5
        wave.inputs["Detail Scale"].default_value = 4.0
        link(where.outputs["Object"], wave.inputs["Vector"])
        if total is None:
            total = wave.outputs["Fac"]
        else:
            add = nodes.new("ShaderNodeMath")
            link(total, add.inputs[0])
            link(wave.outputs["Fac"], add.inputs[1])
            total = add.outputs[0]
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.3, 0.6 * MM
    link(total, bump.inputs["Height"])
    if base.inputs["Normal"].is_linked:
        link(base.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    link(bump.outputs["Normal"], base.inputs["Normal"])
    base.inputs["Sheen Weight"].default_value = 0.08
    return skin


def make(item, plan):
    mesh = load("mesh")
    o = mesh.load(Path(sys.modules["stage"].__file__).with_name("objects.py"))
    brand = plan["brand"]

    def cloth(name, file=None, colour="#b9cfc6"):
        if file:
            art = mesh.raster(brand, f"goi/{file}.svg", 8)
            skin = studio.material(name, image=art[0], rough=0.95, grain=0.6, grain_mm=0.8)
            skin.node_tree.nodes["Image Texture"].extension = "REPEAT" if file.startswith("strip") else "EXTEND"
        else:
            skin = studio.material(name, colour, rough=0.95, grain=0.6, grain_mm=0.8)
        return weave(skin)
    plain, top = cloth("cushion"), cloth("top print", "top")
    piping = cloth("piping", colour="#a3bdb2")
    stitch = studio.material("stitch", "#5f7c70", rough=0.8)
    upper_z = HIGH + 8.0
    slabs = (("lower", "strip-b", (0, 0, 0), Slab(6.0, 6.0, 0.0, True)), ("upper", "strip-a", (0, 0, upper_z), Slab(20.0, 5.0, 3.0, True)),
             ("pulled", "strip-c", (38, -DEEP - 75, 0), Slab(26.0, 4.5, 0.0, False)))
    for name, front, origin, shape in slabs:
        build(name, origin, shape, (plain, top, cloth(f"{name} wall", front)))
        for level in (0.0, 1.0):                           # piped seams where the wall meets the two faces
            line = [shape.wall(x, y, level) + Vector(origin) for x, y in ring(0.0)]
            o.cord(f"{name} piping {level}", [tuple(p) for p in line + line[:4]], 2.4, piping)
        side = [(x, y) for x, y in ring(0.0) if y > CORNER * 0.9]                    # a row of stitches round ends and back
        side.sort(key=lambda p: __import__("math").atan2(p[1] - CORNER, p[0] - WIDE / 2))
        for n in range(0, len(side) - 2, 3):
            a, b = (shape.wall(*side[n + k], 0.5) + Vector(origin) for k in (0, 2))
            o.cord(f"{name} stitch {n}", [tuple(a), tuple(b)], 1.1, stitch)
    upper = slabs[1][3]
    web = cloth("webbing", colour="#9fbab0")
    mid = BELT_AT + BELT / 2

    def over(x, y):
        inset = max(0.0, min(x, WIDE - x, y, DEEP - y))
        return upper_z + upper.top(x, y, inset) - upper.sag * (2 * x / WIDE - 1) ** 2 + 1.6
    lip = FOOT + HIGH
    ring_high, ring_low = lip + 3.0, FOOT + 14.0
    path = [(-7.0, ring_high), (-7.0, upper_z + FOOT + 4), (-5.0, upper_z + lip - 6), (-1.0, upper_z + lip + 3),
            *[(y, over(mid, y)) for y in [6 + (DEEP - 12) * i / 30 for i in range(31)]],
            (DEEP + 1, upper_z + lip + 3), (DEEP + 6, upper_z + lip - 8), (DEEP + 7, 10.0)]
    length = [0.0]
    for (a, b), (d, e) in zip(path, path[1:]):
        length.append(length[-1] + ((d - a) ** 2 + (e - b) ** 2) ** .5)

    def along(s, x):
        i = next((n for n in range(len(path) - 1) if length[n + 1] >= s), len(path) - 2)
        k = (s - length[i]) / max(length[i + 1] - length[i], 1e-6)
        y = path[i][0] + (path[i + 1][0] - path[i][0]) * k
        z = path[i][1] + (path[i + 1][1] - path[i][1]) * k
        if 6 <= y <= DEEP - 6 and z > upper_z:
            z = over(x, y)
        return (x, y, z)
    total = length[-1]
    crest = max((shape.top(150, 110, 110) + origin[2] * 0) for *_, shape in slabs)
    print(f"cushion model: crest {crest:.0f} mm, round the stack {total + 10 + DEEP + path[0][1]:.0f} mm")
    mesh.plate("loop", [(0, 0), (BELT, 0), (BELT, total), (0, total)], lambda x, s: along(s, BELT_AT + BELT - x), web, web, 2.0,
               lambda x, s: (x / BELT, s / total), lines=[[(x, .02), (x, total - .02)] for x in (9.5, 19, 28.5)],
               points=[(x, s) for x in (.02, 9.5, 19, 28.5, BELT - .02) for s in length[1:-1]])
    for dx in (3.5, BELT - 3.5):
        line = [along(total * i / 110, BELT_AT + dx) for i in range(111)]
        o.cord(f"loop stitch {dx}", [(x, y - (0.5 if y < 0 else 0), z + 0.4) for x, y, z in line], 0.8, stitch)
    # the lower end: up the front of the lower slab to the rings it is sewn round
    mesh.plate("foot end", [(0, 0), (BELT, 0), (BELT, ring_low), (0, ring_low)], lambda x, s: (BELT_AT + x, -8.0, ring_low + 4 - s),
               web, web, 2.0, lambda x, s: (0, 0))
    steel = studio.material("steel", "#aeb4b8", rough=0.25, Metallic=1.0)
    a, b = BELT_AT - 7, BELT_AT + BELT + 7
    for n, (top_z, low_z, y) in enumerate(((ring_high + 5, ring_low + 7, -10.0), (ring_high - 4, ring_low - 2, -13.0))):
        points = [(a + 6, y, top_z), (b - 6, y, top_z), (b, y, top_z - 3), (b + 1, y, (top_z + low_z) / 2), (b - 5, y, low_z + 3),
                  (mid, y, low_z), (a + 5, y, low_z + 3), (a - 1, y, (top_z + low_z) / 2), (a, y, top_z - 3), (a + 6, y, top_z), (b - 6, y, top_z)]
        o.cord(f"ring {n}", points, 4.6, steel)
    # the free end comes out between the two rings and hangs to one side of them
    mesh.plate("tail", [(0, 0), (30, 0), (30, 50), (0, 50)],
               lambda x, s: (mid - 15 + x - s * 0.62, -15.5 - min(s, 8) * 0.25, ring_low + 16 - s * 0.62),
               web, web, 2.0, lambda x, s: (0, 0), lines=[[(x, .02), (x, 49.98)] for x in (10, 20)])
    art = mesh.raster(brand, "mark/seal.svg", 40, ground="#b9cfc6")
    red = studio.material("label", image=art[0], rough=0.85, grain=0.8, grain_mm=0.3)
    cx, cy = mid - LABEL / 2, DEEP - 174 - LABEL / 2        # centre 174 from the back edge
    grid = (.02, 5.4, 10.8, 16.2, 21.6, LABEL - .02)
    mesh.plate("label", [(0, 0), (LABEL, 0), (LABEL, LABEL), (0, LABEL)], lambda x, v: (cx + x, cy + LABEL - v, over(cx + x, cy + LABEL - v) + 1.6),
               red, web, 1.2, lambda x, v: (x / LABEL, 1 - v / LABEL), lines=[[(x, .02), (x, LABEL - .02)] for x in grid[1:-1]],
               points=[(x, v) for x in grid for v in grid])
    for curve in bpy.data.curves:                          # a cord's cut end is closed, not a black hole
        curve.use_fill_caps = True
