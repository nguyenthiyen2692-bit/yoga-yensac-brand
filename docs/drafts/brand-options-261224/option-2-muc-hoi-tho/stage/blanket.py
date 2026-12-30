"""Folded linen blanket (300 x 220 x 48 mm) + woven tag + coiled 2.44 m cotton yoga strap & steel D-rings maker."""
from __future__ import annotations

import subprocess
import sys
from math import cos, pi, sin
from pathlib import Path

import bpy

_STAGE_DIR = str(Path(__file__).resolve().parent)
if _STAGE_DIR not in sys.path:
    sys.path.insert(0, _STAGE_DIR)
from mesh import rounded_box


def _svg_png(svg_rel: str, wide_px: int, out_name: str, brand_root: Path) -> str:
    tmp = Path("/tmp/opt2-renders")
    tmp.mkdir(parents=True, exist_ok=True)
    out = tmp / out_name
    if not out.is_file():
        subprocess.run(["rsvg-convert", "-w", str(wide_px), str(brand_root / svg_rel), "-o", str(out)], check=True)
    return str(out)


def _d_ring(name: str, origin_xy: tuple[float, float], r_normal: tuple[float, float], tail_dir: tuple[float, float], offset_mm: float, skin):
    """Hollow brushed-steel D-ring swept from a 10-sided tube along a closed 24-point D-loop, baked in local world mm."""
    from mathutils import Vector

    mm = studio.MM
    n_plane = Vector((r_normal[0], r_normal[1], 0.0)).normalized()
    t_vec = Vector((tail_dir[0], tail_dir[1], 0.0)).normalized()
    base = Vector((origin_xy[0], origin_xy[1], 0.0)) + n_plane * offset_mm

    z_bot, z_top = 2.2, 36.8
    z_mid = 0.5 * (z_bot + z_top)
    rad = 0.5 * (z_top - z_bot)  # 17.3 mm D arch radius, resting cleanly above z=0 table

    # 24-point closed D-loop in (d_u along tail_dir, z): 6 straight bar points + 18 semicircle arch points
    loop_uz = [(0.0, z_bot + (z_top - z_bot) * k / 6.0) for k in range(6)]
    for k in range(18):
        theta = 0.5 * pi - pi * (k / 18.0)
        loop_uz.append((rad * cos(theta), z_mid + rad * sin(theta)))

    loop_pts = [base + t_vec * u + Vector((0.0, 0.0, z)) for u, z in loop_uz]
    n_loop = len(loop_pts)
    n_sides = 10
    tube_r = 2.0

    verts = []
    faces = []
    for i in range(n_loop):
        p_prev = loop_pts[(i - 1) % n_loop]
        p_next = loop_pts[(i + 1) % n_loop]
        tang = (p_next - p_prev).normalized()
        inplane = tang.cross(n_plane).normalized()
        center = loop_pts[i]
        for j in range(n_sides):
            phi = 2.0 * pi * j / n_sides
            pt = center + (inplane * cos(phi) + n_plane * sin(phi)) * tube_r
            verts.append((pt.x * mm, pt.y * mm, pt.z * mm))

    for i in range(n_loop):
        ni = (i + 1) % n_loop
        for j in range(n_sides):
            nj = (j + 1) % n_sides
            faces.append((i * n_sides + j, ni * n_sides + j, ni * n_sides + nj, i * n_sides + nj))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.materials.append(skin)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def _strap_coil(name: str, center_xy: tuple[float, float], r_outer: float, strap_w: float, art_png: str):
    mm = studio.MM
    turns = 3.25
    steps = 180
    ang0 = -0.35 * pi
    points, faces, uvs = [], [], []
    for i in range(steps + 1):
        t = i / steps
        ang = ang0 + t * turns * 2.0 * pi
        r = r_outer * (0.48 + 0.52 * (1.0 - t))
        cx, cy = center_xy[0] + r * cos(ang), center_xy[1] + r * sin(ang)
        points.append((cx * mm, cy * mm, 0.5 * mm))
        points.append((cx * mm, cy * mm, strap_w * mm))
        uvs.append((t * 3.0, 0.0))
        uvs.append((t * 3.0, 1.0))
    for i in range(steps):
        a, b = 2 * i, 2 * i + 2
        faces.append((a, b, b + 1, a + 1))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    uv = mesh.uv_layers.new(name="art")
    for loop in mesh.loops:
        uv.data[loop.index].uv = uvs[loop.vertex_index]

    skin = studio.material("strap-cloth", image=art_png, rough=0.88, coat=0.0, grain=0.0)
    nt = skin.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes["Principled BSDF"]
    tc = nodes.new("ShaderNodeTexCoord")
    wv = nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 240.0
    wv.inputs["Distortion"].default_value = 1.5
    wv.inputs["Detail"].default_value = 4.0
    ns = nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 300.0
    ns.inputs["Detail"].default_value = 6.0
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs[0].default_value = 0.5
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.001
    links.new(tc.outputs["Object"], wv.inputs["Vector"])
    links.new(tc.outputs["Object"], ns.inputs["Vector"])
    links.new(wv.outputs["Factor"], mix.inputs[2])
    links.new(ns.outputs["Fac"], mix.inputs[3])
    links.new(mix.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mesh.materials.append(skin)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    solid = obj.modifiers.new("thick", "SOLIDIFY")
    solid.thickness = 2.2 * mm
    solid.offset = 0.0

    # Two genuine hollow brushed-steel D-rings upright side-by-side at outer strap end (baked in local world space)
    steel = studio.material("d-ring-steel", colour="#7a828a", rough=0.30, Metallic=0.90)
    tail_xy = (center_xy[0] + r_outer * cos(ang0), center_xy[1] + r_outer * sin(ang0))
    r_normal = (cos(ang0), sin(ang0))
    tail_dir = (sin(ang0), -cos(ang0))
    _d_ring(f"{name}-dring-0", tail_xy, r_normal, tail_dir, 0.0, steel)
    _d_ring(f"{name}-dring-1", tail_xy, r_normal, tail_dir, 4.8, steel)
    return obj


def _woven_tag(name: str, loc: tuple[float, float, float], png_path: str):
    mm = studio.MM
    w_mm, h_mm = 82.0, 19.0
    lx, ly, lz = loc
    pts = [
        ((lx - w_mm * 0.5) * mm, (ly - h_mm * 0.5) * mm, lz * mm),
        ((lx + w_mm * 0.5) * mm, (ly - h_mm * 0.5) * mm, lz * mm),
        ((lx + w_mm * 0.5) * mm, (ly + h_mm * 0.5) * mm, lz * mm),
        ((lx - w_mm * 0.5) * mm, (ly + h_mm * 0.5) * mm, lz * mm),
    ]
    uv_pts = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts, [], [(0, 1, 2, 3)])
    uv = mesh.uv_layers.new(name="art")
    for loop in mesh.loops:
        uv.data[loop.index].uv = uv_pts[loop.vertex_index]
    skin = studio.material("woven-tag", image=png_path, rough=0.82, coat=0.0, grain=0.25, grain_mm=0.3)
    mesh.materials.append(skin)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    solid = obj.modifiers.new("tag-thick", "SOLIDIFY")
    solid.thickness = 0.6 * mm
    solid.offset = 1.0
    return obj


def _linen_material():
    skin = studio.material("linen-stone", rough=0.92, coat=0.0, grain=0.0)
    nt = skin.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes["Principled BSDF"]

    tc = nodes.new("ShaderNodeTexCoord")
    wx = nodes.new("ShaderNodeTexWave")
    wx.wave_type = "BANDS"
    wx.bands_direction = "X"
    wx.inputs["Scale"].default_value = 260.0
    wx.inputs["Distortion"].default_value = 2.2
    wx.inputs["Detail"].default_value = 4.0

    wy = nodes.new("ShaderNodeTexWave")
    wy.wave_type = "BANDS"
    wy.bands_direction = "Y"
    wy.inputs["Scale"].default_value = 260.0
    wy.inputs["Distortion"].default_value = 2.2
    wy.inputs["Detail"].default_value = 4.0

    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs[0].default_value = 0.5

    ramp = nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.20
    cr.elements[0].color = studio.linear("#c5baa7")
    cr.elements[1].position = 0.88
    cr.elements[1].color = studio.linear("#ebe4d6")
    e_mid = cr.elements.new(0.55)
    e_mid.color = studio.linear("#ddd4c5")

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.75
    bump.inputs["Distance"].default_value = 0.0012

    links.new(tc.outputs["Object"], wx.inputs["Vector"])
    links.new(tc.outputs["Object"], wy.inputs["Vector"])
    links.new(wx.outputs["Factor"], mix.inputs[2])
    links.new(wy.outputs["Factor"], mix.inputs[3])
    links.new(mix.outputs[0], ramp.inputs["Factor"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(mix.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return skin


def _drape_top(obj, loc_z: float, sz: float, mm: float):
    """Apply subtle soft fabric fold drape across top faces while keeping underside flush."""
    for v in obj.data.vertices:
        vx_mm = v.co.x / mm
        vy_mm = v.co.y / mm
        vz_mm = v.co.z / mm
        w = max(0.0, min(1.0, (vz_mm - (loc_z + sz * 0.42)) / (sz * 0.58)))
        if w > 0.0:
            ripple = 0.85 * sin(vx_mm / 38.0) * cos(vy_mm / 32.0) + 0.55 * cos(vy_mm / 55.0)
            v.co.z += (ripple * w) * mm
    obj.data.update()


def make(item: dict, plan: dict):
    mm = studio.MM
    brand_root = Path(plan["brand"])
    linen = _linen_material()
    mode = item.get("part", "both")

    root_obj = None
    if mode in ("blanket", "both"):
        root_obj = rounded_box("linen-fold-1", 296.0, 218.0, 16.5, 7.4, linen, (0.0, 0.0, 0.0), segs=5, mm=mm)
        l2 = rounded_box("linen-fold-2", 292.0, 214.0, 16.5, 7.4, linen, (1.5, -1.0, 15.8), segs=5, mm=mm)
        l3 = rounded_box("linen-fold-3", 286.0, 210.0, 16.5, 7.4, linen, (-1.0, 1.5, 31.6), segs=5, mm=mm)
        _drape_top(l2, 15.8, 16.5, mm)
        _drape_top(l3, 31.6, 16.5, mm)
        tag_ripple = 0.85 * sin(80.0 / 38.0) * cos(-76.0 / 32.0) + 0.55 * cos(-76.0 / 55.0)
        tag_png = _svg_png("tag/woven-tag.svg", 1024, "tex-woven-tag.png", brand_root)
        _woven_tag("blanket-tag", (80.0, -76.0, 48.1 + max(0.0, tag_ripple) + 0.35), tag_png)

    if mode in ("strap", "both"):
        strap_png = _svg_png("blanket/strap-art.svg", 2400, "tex-strap-art.png", brand_root)
        cx, cy = item.get("strap_at", (205.0, -15.0))
        coil = _strap_coil("cotton-strap", (cx, cy), 46.0, 38.0, strap_png)
        if root_obj is None:
            root_obj = coil
    return root_obj
