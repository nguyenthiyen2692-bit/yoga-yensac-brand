"""Clean analytic rounded-cuboid mesh generator (`mesh.py`) — flat faces with C1 spherical-bevel corners."""
from __future__ import annotations

import math

import bpy


def rounded_box(name: str, sx: float, sy: float, sz: float, r: float, skin, loc=(0.0, 0.0, 0.0), segs: int = 4, mm: float = 0.01):
    """Build a watertight rounded cuboid centered at (loc_x, loc_y, loc_z + sz/2) in mm with zero bevel artifacts."""
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    r = min(r, hx * 0.45, hy * 0.45, hz * 0.45)
    ix, iy, iz = hx - r, hy - r, hz - r

    def axis_coords(inner_half: float) -> list[float]:
        # Sample rounded left arc [-inner-r .. -inner], flat segment, rounded right arc [+inner .. +inner+r]
        left = [-inner_half - r * math.cos(0.5 * math.pi * k / segs) for k in range(segs + 1)]
        right = [inner_half + r * math.sin(0.5 * math.pi * k / segs) for k in range(segs + 1)]
        # Deduplicate inner boundary
        return left[:-1] + [0.0] + right[1:] if inner_half > 1e-4 else left + right[1:]

    # Better: build outer surface by subdividing a 6-face grid into quads and projecting onto rounded SDF
    n = 2 * segs + 3  # ensure middle planar spans + smooth corner strips
    # Custom grid coordinates in normalized [-1, +1] concentrated near corners:
    u_corner = [-1.0 + (0.28 * k / segs) for k in range(segs)]
    u_mid = [-0.55, 0.0, 0.55]
    u_corner_hi = [1.0 - 0.28 * (segs - 1 - k) / segs for k in range(segs)]
    ts = u_corner + u_mid + u_corner_hi

    verts_map: dict[tuple[float, float, float], int] = {}
    pts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, int, int, int]] = []

    def project(nx: float, ny: float, nz: float) -> int:
        key = (round(nx, 6), round(ny, 6), round(nz, 6))
        if key in verts_map:
            return verts_map[key]
        px, py, pz = nx * hx, ny * hy, nz * hz
        cx = max(-ix, min(ix, px))
        cy = max(-iy, min(iy, py))
        cz = max(-iz, min(iz, pz))
        dx, dy, dz = px - cx, py - cy, pz - cz
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        if dist > 1e-7:
            vx = cx + r * dx / dist
            vy = cy + r * dy / dist
            vz = cz + r * dz / dist
        else:
            vx, vy, vz = px, py, pz
        idx = len(pts)
        pts.append(((vx + loc[0]) * mm, (vy + loc[1]) * mm, (vz + loc[2] + sz * 0.5) * mm))
        verts_map[key] = idx
        return idx

    m = len(ts)
    # 6 cube faces with outward-facing winding
    face_specs = [
        (lambda a, b: (a, b, 1.0), False),    # +Z top
        (lambda a, b: (a, b, -1.0), True),    # -Z bottom
        (lambda a, b: (a, 1.0, b), True),     # +Y back
        (lambda a, b: (a, -1.0, b), False),   # -Y front
        (lambda a, b: (1.0, a, b), False),    # +X right
        (lambda a, b: (-1.0, a, b), True),    # -X left
    ]
    for fn, flip in face_specs:
        for i in range(m - 1):
            for j in range(m - 1):
                i0, i1, j0, j1 = ts[i], ts[i + 1], ts[j], ts[j + 1]
                v00 = project(*fn(i0, j0))
                v10 = project(*fn(i1, j0))
                v11 = project(*fn(i1, j1))
                v01 = project(*fn(i0, j1))
                q = (v00, v01, v11, v10) if flip else (v00, v10, v11, v01)
                if len(set(q)) == 4:
                    faces.append(q)

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts, [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.materials.append(skin)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj
