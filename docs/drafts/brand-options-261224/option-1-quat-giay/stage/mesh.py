"""Printed flat stock for the makers: a piece cut to its outline, holes and all, bent into place, wearing its artwork file.

Loaded by a maker with `load(studio, "mesh")`. Sizes are millimetres.
"""
import importlib.util
import subprocess
import tempfile
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

MM = 0.01


def load(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, path)
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


def raster(brand, file, dots=10, ground="#fbf8f2", crop=None):
    """The artwork file as pixels, on the board colour. Returns (picture, x, y, wide, high) in page millimetres."""
    text = (Path(brand) / file).read_text(encoding="utf-8")
    x, y, wide, high = [float(v) for v in text.split('viewBox="')[1].split('"')[0].split()]
    if crop:
        x, y, wide, high = crop
        start = text.index('viewBox="') + 9
        text = text[:start] + " ".join(f"{v:g}" for v in crop) + text[text.index('"', start):]
        head, rest = text.split(">", 1)
        head = " ".join(p for p in head.split(" ") if not p.startswith(("width=", "height=")))
        text = f'{head} width="{wide:g}" height="{high:g}">{rest}'
    folder = Path(tempfile.mkdtemp())
    (folder / "page.svg").write_text(text, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(round(wide * dots)), "-h", str(round(high * dots)), "-b", ground,
                    str(folder / "page.svg"), "-o", str(folder / "page.png")], check=True)
    return str(folder / "page.png"), x, y, wide, high


def sheet_uv(art):
    _, x, y, wide, high = art
    return lambda px, py: ((px - x) / wide, 1 - (py - y) / high)


def dense(ring, step=5.0):
    """The same closed outline with a point at least every `step` mm, so that a long straight edge can bend."""
    out = []
    for (ax, ay), (bx, by) in zip(ring, list(ring[1:]) + [ring[0]]):
        n = max(1, int(((bx - ax) ** 2 + (by - ay) ** 2) ** .5 / step))
        out += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
    return out


def plate(name, outline, place, front, back, thick, uv, back_uv=None, holes=(), lines=(), points=(), edge=None, smooth=None):
    """A piece of stock. `outline`, `holes` and `lines` are in sheet millimetres; `place(x, y)` puts a point of the printed
    face in space. The back face lies `thick` behind it, along the face. `front` and `back` are materials. `smooth`: bends of fewer degrees than
    this are shaded as one curved face."""
    spots, edges = [], []
    for ring in (outline, *holes):
        start = len(spots)
        spots += [Vector(p) for p in ring]
        edges += [(start + i, start + (i + 1) % len(ring)) for i in range(len(ring))]
    for line in lines:
        start = len(spots)
        spots += [Vector(p) for p in line]
        edges += [(start + i, start + i + 1) for i in range(len(line) - 1)]
    spots += [Vector(p) for p in points]
    flat, _, faces, *_ = delaunay_2d_cdt(spots, edges, [], 0, 1e-5)

    def within(p, ring):
        x, y, inside = p[0], p[1], False
        for (ax, ay), (bx, by) in zip(ring, list(ring[1:]) + [ring[0]]):
            if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
                inside = not inside
        return inside
    kept = []
    for face in faces:
        middle = sum((flat[i] for i in face), Vector((0, 0))) / len(face)
        if within(middle, outline) and not any(within(middle, h) for h in holes):
            kept.append(face)
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("art")
    top = [Vector(place(p.x, p.y)) for p in flat]
    normals = [Vector((0, 0, 0)) for _ in flat]
    turned = []
    for face in kept:
        a, b, c = (flat[i] for i in face[:3])
        order = list(face) if (b - a).cross(c - a) < 0 else list(face)[::-1]      # sheet y runs down, space y runs away
        turned.append(order)
        n = (top[order[1]] - top[order[0]]).cross(top[order[2]] - top[order[0]]).normalized()
        for i in order:
            normals[i] += n
    front_v = [bm.verts.new(p * MM) for p in top]
    back_v = [bm.verts.new((p - n.normalized() * thick) * MM) if n.length else bm.verts.new(p * MM) for p, n in zip(top, normals)]
    sides = {}
    for order in turned:
        made = bm.faces.new([front_v[i] for i in order])
        for loop, i in zip(made.loops, order):
            loop[layer].uv = uv(flat[i].x, flat[i].y)
        under = bm.faces.new([back_v[i] for i in reversed(order)])
        under.material_index = 1
        for loop, i in zip(under.loops, order[::-1]):
            loop[layer].uv = (back_uv or uv)(flat[i].x, flat[i].y)
        for i, j in zip(order, order[1:] + order[:1]):
            sides[(i, j)] = (i, j)
    for i, j in list(sides):
        if (j, i) not in sides:
            bm.faces.new([front_v[j], front_v[i], back_v[i], back_v[j]]).material_index = 2
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.set_sharp_from_angle(angle=smooth * 3.14159265 / 180)
    for skin in (front, back, edge or back):
        mesh.materials.append(skin)
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(thing)
    return thing


def circle(x, y, r, n=20):
    from math import cos, pi, sin
    return [(x + r * cos(2 * pi * k / n), y + r * sin(2 * pi * k / n)) for k in range(n)]
