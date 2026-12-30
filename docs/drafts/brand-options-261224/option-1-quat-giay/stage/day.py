"""The strap folded in seven runs on the table, its rings at the top end. One ribbon of woven cotton about 2 mm thick:
at each fold it turns over on a round bend (inner radius 4 mm), so the other face comes up. Weave, thickness and how it
settles are a picture's guess, not a weaver's.
"""
import sys
from math import cos, pi, sin, sqrt
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

MM = 0.01
LONG, WIDE, STEP, RUNS, THICK = 2440.0, 38.0, 62.0, 7, 2.0
RUN = LONG / RUNS
ACROSS = sqrt(RUN ** 2 - STEP ** 2)
BEND = 4.0 + THICK / 2                       # radius of the middle of the cloth in a fold
HALF = pi * BEND / 2                         # length of strap in each quarter turn
TAG_AT = 2312.0                              # where the woven name starts, from the drawing
TWILL, THREAD = 2.8, 1.3                     # mm between the diagonal ribs, and between cross threads


def load(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    made = importlib.util.module_from_spec(spec)
    made.studio = studio
    spec.loader.exec_module(made)
    return made


def smooth(k):
    k = min(max(k, 0.0), 1.0)
    return k * k * (3 - 2 * k)


def middle(i, a):
    """The middle of the cloth in run i at length a from its start: (distance across, height)."""
    before, after = i > 0, i < RUNS - 1
    low, high = THICK / 2, THICK / 2 + 2 * BEND
    over = THICK * 1.5 + 0.15                                   # resting on the run below
    if before and a < HALF:                                     # coming out of the fold behind, on top
        return BEND * (1 - cos(a / BEND)), low + BEND + BEND * sin(a / BEND)
    if after and RUN - a < HALF:                                # going into the fold ahead, from the table
        t = (RUN - a) / BEND
        return ACROSS - BEND * (1 - cos(t)), low + BEND - BEND * sin(t)
    first, last = (HALF, BEND) if before else (0.0, 0.0), (RUN - HALF, ACROSS - BEND) if after else (RUN, ACROSS)
    x = first[1] + (a - first[0]) / (last[0] - first[0]) * (last[1] - first[1])
    z = low
    if before:
        z = high + (over - high) * smooth((a - HALF) / 40.0)
        z += (low - over) * smooth((a / RUN - 0.34) / 0.12)
    return x, z


def spot(s, u, lift=0.0):
    """A point of the strap, s along and u from the top edge; `lift` mm off the face that is up in the first run."""
    i = min(RUNS - 1, int(s / RUN))
    a = s - i * RUN
    way = 1 if i % 2 == 0 else -1
    here = middle(i, a)
    before, ahead = middle(i, max(a - .3, 0.0)), middle(i, min(a + .3, RUN))
    tx, tz = way * (ahead[0] - before[0]), ahead[1] - before[1]
    long = sqrt(tx * tx + tz * tz) or 1.0
    x = way * (here[0] - ACROSS / 2)
    y = i * STEP + a / RUN * STEP + (WIDE / 2 - u) * RUN / ACROSS - (RUNS * STEP) / 2
    off = THICK / 2 + lift                                      # the first face, which a fold turns over
    return x - tz / long * off, y, here[1] + tx / long * off


def stations():
    """Lengths along one run: close together in the folds, further apart on the flat."""
    ends = [HALF * n / 16 for n in range(17)]
    flat = [HALF + (RUN - 2 * HALF) * n / 130 for n in range(1, 130)]
    return ends + flat + [RUN - d for d in ends[::-1]]


def weave(skin):
    """Twill ribs and cross threads, in millimetres of the strap, pressed into the face and its colour."""
    tree = skin.node_tree
    nodes, link = tree.nodes, tree.links.new
    base = nodes["Principled BSDF"]

    def math(op, a, b=None):
        node = nodes.new("ShaderNodeMath")
        node.operation = op
        for n, value in enumerate((a, b)):
            if value is None:
                continue
            if isinstance(value, (int, float)):
                node.inputs[n].default_value = value
            else:
                link(value, node.inputs[n])
        return node.outputs[0]
    where = nodes.new("ShaderNodeUVMap")
    where.uv_map = "mm"
    split = nodes.new("ShaderNodeSeparateXYZ")
    link(where.outputs["UV"], split.inputs[0])
    s, u = split.outputs["X"], split.outputs["Y"]
    wave = lambda value, pitch: math("SINE", math("MULTIPLY", value, 2 * pi / pitch))
    rib = math("ABSOLUTE", wave(math("ADD", s, u), 2 * TWILL))
    thread = math("MULTIPLY", wave(s, THREAD * 2), wave(u, THREAD * 2))
    height = math("ADD", rib, math("MULTIPLY", thread, 0.45))
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.8, 0.45 * MM
    link(height, bump.inputs["Height"])
    link(bump.outputs["Normal"], base.inputs["Normal"])
    tint = nodes.new("ShaderNodeHueSaturation")                 # the dips read a little darker than the ribs
    link(math("ADD", 0.82, math("MULTIPLY", rib, 0.24)), tint.inputs["Value"])
    colour = base.inputs["Base Color"]
    if colour.is_linked:
        link(colour.links[0].from_socket, tint.inputs["Color"])
    else:
        tint.inputs["Color"].default_value = colour.default_value
    link(tint.outputs["Color"], colour)
    return skin


def run_mesh(i, skins):
    """Run i with its two folds: the two printed faces and the two woven edges."""
    s0 = i * RUN
    across = [WIDE * n / 8 for n in range(9)]
    along = stations()
    bm = bmesh.new()
    art, mm = bm.loops.layers.uv.new("art"), bm.loops.layers.uv.new("mm")
    top, under = [], []
    for a in along:
        s = min(s0 + a, (i + 1) * RUN - 1e-6)
        top.append([bm.verts.new(Vector(spot(s, u)) * MM) for u in across])
        under.append([bm.verts.new(Vector(spot(s, u, -THICK)) * MM) for u in across])

    def face(points, kind, maps):
        made = bm.faces.new(points)
        made.material_index, made.smooth = kind, True
        for loop, (a, u, back) in zip(made.loops, maps):
            loop[art].uv = (a / RUN, u / WIDE if back else 1 - u / WIDE)
            loop[mm].uv = (s0 + a, u)
    for j in range(len(along) - 1):
        a, b = along[j], along[j + 1]
        for k in range(8):
            p, q = across[k], across[k + 1]
            face([top[j][k], top[j + 1][k], top[j + 1][k + 1], top[j][k + 1]], 0, [(a, p, 0), (b, p, 0), (b, q, 0), (a, q, 0)])
            face([under[j][k + 1], under[j + 1][k + 1], under[j + 1][k], under[j][k]], 1, [(a, q, 1), (b, q, 1), (b, p, 1), (a, p, 1)])
        for k, order in ((0, (1, -1)), (8, (-1, 1))):
            ring = [top[j][k], under[j][k], under[j + 1][k], top[j + 1][k]]
            face(ring[::order[1]], 2, [(a, across[k], 0), (a, across[k], 0), (b, across[k], 0), (b, across[k], 0)][::order[1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"run {i}")
    bm.to_mesh(mesh)
    bm.free()
    for skin in skins:
        mesh.materials.append(skin)
    thing = bpy.data.objects.new(f"run {i}", mesh)
    bpy.context.collection.objects.link(thing)


def make(item, plan):
    mesh = load("mesh")
    o = mesh.load(Path(sys.modules["stage"].__file__).with_name("objects.py"))
    brand = plan["brand"]
    for i in range(RUNS):
        crop = (i * RUN, 0.0, RUN, WIDE)
        faces = []
        for side in ("front", "back"):
            art = mesh.raster(brand, f"strap/strap-{side}.svg", 11, crop=crop)
            faces.append(weave(studio.material(f"strap {side} {i}", image=art[0], rough=0.78)))
        edge = weave(studio.material(f"strap edge {i}", "#a9c0b5", rough=0.8))
        run_mesh(i, (*faces, edge))
    steel = studio.material("steel", "#a7afb4", rough=0.28, Metallic=1.0)
    end = spot(LONG - 1e-6, WIDE / 2)
    for n, back in enumerate((0.0, 7.0)):                  # two D rings; the strap's folded end holds their straight bar
        x, y, z = end[0] - back, end[1], 3.2 + n * 2.8
        pts = [(x - 2, y - 23, z), (x - 2, y, z), (x - 2, y + 23, z), (x + 8, y + 25, z), (x + 19, y + 17, z), (x + 23, y, z),
               (x + 19, y - 17, z), (x + 8, y - 25, z), (x - 2, y - 23, z), (x - 2, y, z)]
        o.cord(f"ring {n}", pts, 3.4, steel)
    wrap = weave(studio.material("wrap", "#b3c9be", rough=0.8))
    mesh.plate("end fold", [(0, 0), (12, 0), (12, WIDE), (0, WIDE)],
               lambda x, y: (end[0] - 10 + x, end[1] + WIDE / 2 - y, THICK + 0.2 + (6.6 * sin(min(x / 12, 1) * pi / 2)) * smooth((x - 3) / 7)),
               wrap, wrap, 1.2, lambda x, y: (0, 0), lines=[[(x, .02), (x, WIDE - .02)] for x in (2, 4, 5, 6, 7, 8, 9, 10, 11)])
    art = mesh.raster(brand, "tag/woven-tag.svg", 40)          # the woven name, on the face that is up in the last run
    named, own = studio.material("tag", image=art[0], rough=0.8, grain=0.4, grain_mm=0.35), studio.material("own thread", "#a9c1b7", rough=0.8)
    wide, high = art[3], art[4]
    mesh.plate("tag", [(0, 0), (wide, 0), (wide, high), (0, high)], lambda x, v: spot(TAG_AT + x, (WIDE - high) / 2 + v, .8), named, own, 0.7,
               mesh.sheet_uv(art), lines=[[(wide * k / 8, .02), (wide * k / 8, high - .02)] for k in range(1, 8)])
    for x in (1.6, wide - 1.6):                                # sewn down at its two ends
        for k in range(7):
            v = (WIDE - high) / 2 + 1.2 + k * (high - 3.4) / 6
            o.cord(f"tag stitch {x} {k}", [spot(TAG_AT + x, v, 1.0), spot(TAG_AT + x, v + 1.5, 1.0)], 0.45, own)
    thread = studio.material("thread", "#a9c1b7", rough=0.7)
    a, b = 2403.0, 2427.0
    corners = [(a, 5), (b, 5), (b, WIDE - 5), (a, WIDE - 5)]
    edges = [(corners[n], corners[(n + 1) % 4]) for n in range(4)] + [(corners[0], corners[2]), (corners[1], corners[3])]
    for n, ((s1, u1), (s2, u2)) in enumerate(edges):       # the stitched box: a row of short stitches along each line
        count = max(2, round(((s2 - s1) ** 2 + (u2 - u1) ** 2) ** .5 / 3.4))
        for m in range(count):
            ends = [spot(s1 + (s2 - s1) * t, u1 + (u2 - u1) * t, 0.35) for t in ((m + .1) / count, (m + .8) / count)]
            o.cord(f"stitch {n} {m}", ends, 1.0, thread)
    for curve in bpy.data.curves:                          # a cord's cut end is closed, not a black hole
        curve.use_fill_caps = True
