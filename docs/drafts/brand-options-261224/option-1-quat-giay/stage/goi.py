"""The cushion: box cushions stacked so that their walls carry one brush stroke, held by a loop with its woven name.

Item fields: `layers` from the foot up, such as "CBA" or "CB"; `loop` false leaves the loop off.
A slab is a 45 mm wall all round, a domed top, a rounded foot and soft corners. The loop is pulled tight: `Squeeze` bends the whole stack
under it, seams and stitches too, and the strap then lies on the bent cloth. Fill, sag and dent are a picture's guess, not a sewer's.
"""
import sys
from math import atan2, cos, dist, exp, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import convex_hull_2d, delaunay_2d_cdt

MM = 0.01
WIDE, DEEP, HIGH, BELT = 300.0, 220.0, 45.0, 38.0
CORNER, EDGE, FOOT, SHOULDER = 40.0, 34.0, 14.0, 14.0
STEP = HIGH + 8.0                                        # from one layer to the next: the soft edges sink into each other
DENT, LIP, GIVE, PUFF = 8.0, 9.0, 4.0, 1.6                 # mm: groove, more of it at the edge, the wide sag, the cloth pushed up beside it
MIDDLE = DEEP / 2                                        # the loop runs the long way, over the middle of both end walls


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
        count = 34 if n % 2 == 1 else 48
        if n == 3:
            count = 60
        out += arc + [(end[0] + (nxt[0] - end[0]) * i / count, end[1] + (nxt[1] - end[1]) * i / count) for i in range(1, count)]
    return [(x + WIDE / 2, y + DEEP / 2) for x, y in out]


def pressed(y, reach):
    """1 under the loop, falling smoothly to 0 `reach` mm from its edge."""
    d = max(0.0, abs(y - MIDDLE) - BELT / 2) / reach
    return max(0.0, 1 - d * d) ** 1.5


def soft(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


class Squeeze:
    """What the tight loop does to a filled stack: a groove along the top, deepest where the strap turns over the edge, the end walls drawn
    in, the top layer a little lower over a wide strip, and the cloth beside the strap pushed up."""

    def __init__(self, base, height):
        self.base, self.height = base, height              # foot of the top layer, top of the stack

    def __call__(self, p):
        x, y, z = p
        end = abs(2 * x / WIDE - 1)
        share = soft((z - self.base) / (self.height - self.base))
        down = (DENT + LIP * end ** 6) * pressed(y, 30) + GIVE * (.4 + .6 * end * end) * pressed(y, 90)
        beside = PUFF * exp(-((abs(y - MIDDLE) - BELT / 2 - 34) / 15) ** 2) * (1 - end ** 6)
        inward = (4.0 + 5.0 * (z / self.height) ** 2) * pressed(y, 26) * soft(1 - min(x, WIDE - x) / 60)
        return Vector((x + (inward if x < WIDE / 2 else -inward), y, z - (down - beside) * share))


class Slab:
    def __init__(self, dome, bulge, sag, loop):
        self.dome, self.bulge, self.sag, self.loop = dome, bulge, sag, loop

    def top(self, x, y, inset):
        near = min(inset / EDGE, 1.0)
        rise = (1 - (1 - near) ** 2) ** .5
        u, v = min(max(2 * x / WIDE - 1, -1), 1), min(max(2 * y / DEEP - 1, -1), 1)
        hill = max(0.0, 1 - u * u) ** .6 * max(0.0, 1 - v * v) ** .6
        return FOOT + HIGH + rise * SHOULDER + hill * self.dome - self.sag * u * u

    def wall(self, x, y, z):
        """The wall point of outline (x, y) at height share z, swollen a little in the middle."""
        out = Vector((x - min(max(x, CORNER), WIDE - CORNER), y - min(max(y, CORNER), DEEP - CORNER), 0))
        out = out.normalized() if out.length else Vector((0, -1, 0))
        swell = self.bulge * sin(pi * z) * (1.0 - 0.75 * pressed(y, 20) * abs(out.x) if self.loop else 1.0)
        return Vector((x, y, FOOT + HIGH * z - self.sag * ((2 * x / WIDE - 1) ** 2) * z)) + out * swell


def lid(bm, layer, rim_verts, rim, place, shape, inset):
    """The middle of the top face: evenly spread triangles inside the last ring, so no ridge shows."""
    spots = [Vector((p.x, p.y)) for p in rim]
    count = len(spots)
    edges = [(i, (i + 1) % count) for i in range(count)]
    step, pad, y = 5.0, inset + 4.0, inset + 4.0
    while y <= DEEP - pad:                                 # closer together in and beside the groove
        spots += [Vector((pad + i * step, y)) for i in range(int((WIDE - 2 * pad) / step) + 1)]
        y += 2.5 if abs(y - MIDDLE) < BELT / 2 + 40 else 5.0
    points, _, faces, sources, *_ = delaunay_2d_cdt(spots, edges, [], 1, 1e-4)
    made = []
    for p, source in zip(points, sources):
        first = min(source) if source else count
        if first < count:
            made.append((rim_verts[first], rim[first]))
        else:
            at = Vector((p.x, p.y, shape.top(p.x, p.y, max(inset, EDGE))))
            made.append((bm.verts.new(place(at) * MM), at))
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


def build(name, place, shape, skins):
    """`place` puts a point of the slab in the stack. skins = (plain, top, wall); the wall carries the print."""
    loops, kinds = [], []
    for inset in (50.0, 34.0, 24.0, 16.0, 10.0, 5.0, 2.0, 0.6):                        # the foot, rounding under
        near = min(inset / 26.0, 1.0)
        loops.append([Vector((x, y, FOOT - FOOT * (1 - (1 - near) ** 2) ** .5)) for x, y in ring(inset)])
        kinds.append("foot")
    for k in range(9):
        loops.append([shape.wall(x, y, k / 8) for x, y in ring(0.0)])
        kinds.append("wall")
    for inset in (0.8, 2.5, 5, 9, 14, 20, 27, 34, 41):
        loops.append([Vector((x, y, shape.top(x, y, inset))) for x, y in ring(inset)])
        kinds.append("top")
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("art")
    verts = [[bm.verts.new(place(p) * MM) for p in loop] for loop in loops]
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
    lid(bm, layer, verts[-1], loops[-1], place, shape, 41.0)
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
    brand, layers, held = plan["brand"], item.get("layers", "CBA"), item.get("loop", True)

    def cloth(name, file=None, colour="#b9cfc6"):
        if file:
            art = mesh.raster(brand, f"goi/{file}.svg", 10)
            skin = studio.material(name, image=art[0], rough=0.95, grain=0.6, grain_mm=0.8)
            skin.node_tree.nodes["Image Texture"].extension = "REPEAT"
        else:
            skin = studio.material(name, colour, rough=0.95, grain=0.6, grain_mm=0.8)
        return weave(skin)
    plain, piping, stitch = cloth("cushion"), cloth("piping", colour="#b1c8be"), studio.material("stitch", "#a9c1b7", rough=0.8)
    shapes = [Slab(22.0 if n == len(layers) - 1 and held else 28.0 if n == len(layers) - 1 else 5.0, 6.5, 2.0 if n == len(layers) - 1 else 0.0, held)
              for n in range(len(layers))]
    base = (len(layers) - 1) * STEP
    tight = Squeeze(base, base + shapes[-1].top(WIDE / 2, MIDDLE, 60)) if held else Vector
    places = [lambda p, up=Vector((0, 0, n * STEP)): tight(p + up) for n in range(len(layers))]
    for letter, shape, place in zip(layers, shapes, places):
        name = f"layer {letter} {item.get('at')}"
        build(name, place, shape, (plain, plain, cloth(f"{name} wall", f"strip-{letter.lower()}")))
        for level in (0.0, 1.0):                           # piped seams where the wall meets the two faces
            line = [place(shape.wall(x, y, level)) for x, y in ring(0.0)]
            o.cord(f"{name} piping {level}", [tuple(p) for p in line + line[:4]], 2.4, piping)
        side = [(x, y) for x, y in ring(0.0) if y > CORNER * 0.9 and (x > WIDE / 2 or y > MIDDLE + BELT / 2 + 6)]     # not over words or ink
        side.sort(key=lambda p: atan2(p[1] - CORNER, p[0] - WIDE / 2))
        for k in range(0, len(side) - 2, 3):
            a, b = (place(shape.wall(*side[k + j], 0.5)) for j in (0, 2))
            o.cord(f"{name} stitch {k}", [tuple(a), tuple(b)], 1.1, stitch)
    crown = max(places[-1](Vector((x, y, shapes[-1].top(x, y, 60)))).z for x in range(60, 241, 5) for y in range(45, 176, 5))
    print(f"cushion {layers}: the highest point stands {crown:.0f} mm over the table; one layer on its own {shapes[-1].top(WIDE / 2, MIDDLE, 60):.0f} mm")
    if held:
        loop(mesh, o, brand, cloth("webbing", colour="#a9c2b8"), stitch, shapes, places)
    for curve in bpy.data.curves:                          # a cord's cut end is closed, not a black hole
        curve.use_fill_caps = True


def strap_line(shapes, places):
    """The way of the strap in its own upright plane: the tightest line round the bent stack, from under one end to under the other."""
    spots = []
    for shape, place in zip(shapes, places):
        spots += [place(shape.wall(x, MIDDLE, k / 12)) for x in (0.0, WIDE) for k in range(13)]
        spots += [place(Vector((x, MIDDLE, shape.top(x, MIDDLE, min(x, WIDE - x))))) for x in [WIDE * k / 150 for k in range(151)]]
    spots = [Vector((p.x, p.z)) for p in spots] + [Vector(p) for p in ((26, 0), (WIDE - 26, 0), (12, 2), (WIDE - 12, 2))]
    way = [tuple(spots[i]) for i in convex_hull_2d(spots)][::-1]                       # with the clock, seen from the front
    first = way.index((26.0, 0.0))
    way = [(40.0, 0.0), *way[first:], *way[:first], (WIDE - 40.0, 0.0)]
    length = [0.0]
    for a, b in zip(way, way[1:]):
        length.append(length[-1] + dist(a, b))
    even, count = [], round(length[-1] / 5)
    for n in range(count + 1):                             # a point every 5 mm, pushed out by half the strap and the nap of the cloth
        s, i = length[-1] * n / count, 0
        while i < len(way) - 2 and length[i + 1] < s:
            i += 1
        k = (s - length[i]) / (length[i + 1] - length[i])
        even.append((way[i][0] + (way[i + 1][0] - way[i][0]) * k, way[i][1] + (way[i + 1][1] - way[i][1]) * k))
    for _ in range(3):
        even = [even[0], *[tuple(a / 4 + b / 2 + c / 4 for a, b, c in zip(*three)) for three in zip(even, even[1:], even[2:])], even[-1]]
    out = []
    for n, p in enumerate(even):
        a, b = even[max(n - 1, 0)], even[min(n + 1, len(even) - 1)]
        long = dist(a, b)
        out.append((p[0] - (b[1] - a[1]) / long * 1.9, max(p[1] + (b[0] - a[0]) / long * 1.9, 1.1)))
    return out


def loop(mesh, o, brand, web, stitch, shapes, places):
    """The webbing once round the stack, its two rings on the left end wall, and the woven name on top."""
    path = strap_line(shapes, places)
    length = [0.0]
    for a, b in zip(path, path[1:]):
        length.append(length[-1] + dist(a, b))
    total = length[-1]
    print(f"cushion loop: once round the stack {total + WIDE - 80:.0f} mm")
    crown = [p for p in path if p[1] > max(q[1] for q in path) - 30]

    def over(x):
        a, b = next(((a, b) for a, b in zip(crown, crown[1:]) if a[0] <= x <= b[0]), crown[-2:])
        return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])

    def end_wall(z):
        """How far left of the wall line the strap runs at this height."""
        return -min(path[:len(path) // 3], key=lambda p: abs(p[1] - z) + (0 if p[0] < 8 else 99))[0]

    def along(s, y):
        i = next((n for n in range(len(path) - 1) if length[n + 1] >= s), len(path) - 2)
        k = (s - length[i]) / max(length[i + 1] - length[i], 1e-6)
        return path[i][0] + (path[i + 1][0] - path[i][0]) * k, y, path[i][1] + (path[i + 1][1] - path[i][1]) * k
    near = MIDDLE - BELT / 2
    mesh.plate("loop", [(0, 0), (total, 0), (total, BELT), (0, BELT)], lambda s, v: along(s, near + BELT - v), web, web, 2.0,
               lambda s, v: (s / total, v / BELT), lines=[[(s, .02), (s, BELT - .02)] for s in length[1:-1]], smooth=30)
    for dy in (3.2, BELT - 3.2):
        o.cord(f"loop stitch {dy}", [(x, y, z + .3) if 6 < x < WIDE - 6 else (x + (-.3 if x < 6 else .3), y, z)
                                     for x, y, z in (along(total * i / 160, near + dy) for i in range(161))], 0.8, stitch)
    steel, low = studio.material("steel", "#aeb4b8", rough=0.25, Metallic=1.0), FOOT + 26.0
    out = end_wall(low)

    def ringed(name, middle, out, turn):
        half, high = BELT / 2 + 4.5, 13.0
        points = [(-half + 6, high), (half - 6, high), (half, high - 4), (half + .5, 0), (half - 5, -high + 3), (0, -high), (-half + 5, -high + 3),
                  (-half - .5, 0), (-half, high - 4), (-half + 6, high), (half - 6, high)]
        o.cord(name, [(-out - z * turn, MIDDLE - a, middle + z) for a, z in points], 4.2, steel)
    ringed("ring 1", low + 3, out + 4.7, .10)
    ringed("ring 2", low - 3, out + 8.9, .10)
    mesh.plate("tail", [(0, 0), (BELT - 1, 0), (BELT - 1, 36), (0, 36)],          # the free end comes out between the rings and lies down over them
               lambda v, s: (-out - 11.9 - 1.6 * sin(pi * min(s / 36, 1)), MIDDLE + BELT / 2 - .5 - v, low + 11 - s), web, web, 2.0,
               lambda v, s: (0, 0), lines=[[(.02, s), (BELT - 1.02, s)] for s in (4, 8, 13, 18, 24, 29, 34)], smooth=30)
    art = mesh.raster(brand, "tag/woven-tag.svg", 40)
    named = weave(studio.material("tag", image=art[0], rough=0.8), 0.7)
    wide, high = art[3], art[4]
    left, top = (WIDE - wide) / 2, MIDDLE + high / 2
    mesh.plate("tag", [(0, 0), (wide, 0), (wide, high), (0, high)], lambda x, v: (left + x, top - v, over(left + x) + .9), named, web, 0.7,
               mesh.sheet_uv(art), lines=[[(wide * k / 16, .02), (wide * k / 16, high - .02)] for k in range(1, 16)], smooth=30)
    for x in (1.6, wide - 1.6):                            # sewn down at its two ends
        for k in range(7):
            v = 1.2 + k * (high - 3.4) / 6
            o.cord(f"tag stitch {x} {k}", [(left + x, top - v, over(left + x) + 1.1), (left + x, top - v - 1.5, over(left + x) + 1.1)], 0.45, stitch)
