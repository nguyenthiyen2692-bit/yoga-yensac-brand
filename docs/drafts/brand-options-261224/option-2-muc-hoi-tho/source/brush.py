"""Dry sumi brush stroke field generator using smooth cubic B-spline hair/grain fields and Shapely polygons.

All units are in the piece's own coordinate space (millimetres on printed artwork/drawings).
"""
import numpy as np
from shapely import STRtree
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import unary_union


def _spline(size: int, step: float, count: int):
    at = np.arange(size) / step
    low = np.floor(at).astype(int)
    f = at - low
    weights = np.stack([
        (1 - f) ** 3,
        3 * f ** 3 - 6 * f ** 2 + 4,
        -3 * f ** 3 + 3 * f ** 2 + 3 * f + 1,
        f ** 3,
    ]) / 6.0
    return np.minimum(low[None] + np.arange(4)[:, None], count - 1), weights


def _noise(rng, shape, steps):
    counts = [int(n / s) + 5 for n, s in zip(shape, steps)]
    field = rng.standard_normal(counts)
    for axis, (size, step, count) in enumerate(zip(shape, steps, counts)):
        near, weights = _spline(size, step, count)
        field = sum(np.take(field, near[k], axis) * (weights[k][:, None] if axis == 0 else weights[k][None]) for k in range(4))
    return (field - field.mean()) / (field.std() or 1.0)


def _even(values):
    order = np.argsort(values)
    out = np.empty(len(values))
    out[order] = np.linspace(0, 1, len(values))
    return out


def parts_of(area):
    parts = [p for p in getattr(area, "geoms", [area]) if p.geom_type == "Polygon" and not p.is_empty]
    return MultiPolygon(sorted(parts, key=lambda p: -p.area))


def _trace(field, left: float, top: float, dot: float):
    turns = {
        1: "ws", 2: "se", 3: "we", 4: "en", 6: "sn", 7: "wn",
        8: "nw", 9: "ns", 11: "ne", 12: "ew", 13: "es", 14: "sw",
        5: "ws en", 10: "se nw",
    }
    inside = field > 0
    nt, nu = field.shape
    code = inside[:-1, :-1] + 2 * inside[1:, :-1] + 4 * inside[1:, 1:] + 8 * inside[:-1, 1:]
    rows, columns = np.nonzero((code > 0) & (code < 15))
    kinds = code[rows, columns]
    number = {
        "s": lambda i, j: i * nu + j,
        "n": lambda i, j: i * nu + j + 1,
        "w": lambda i, j: nt * nu + i * nu + j,
        "e": lambda i, j: nt * nu + (i + 1) * nu + j,
    }
    follow = {}
    for kind, ways in turns.items():
        pick = kinds == kind
        ii, jj = rows[pick], columns[pick]
        for way in ways.split():
            follow.update(zip(number[way[0]](ii, jj).tolist(), number[way[1]](ii, jj).tolist()))
    ids = np.fromiter(follow, dtype=np.int64, count=len(follow))
    along = ids < nt * nu
    i = np.where(along, ids // nu, (ids - nt * nu) // nu)
    j = np.where(along, ids % nu, (ids - nt * nu) % nu)
    one = field[i, j]
    two = field[np.where(along, i + 1, i), np.where(along, j, j + 1)]
    share = one / (one - two)
    x = left + (i + np.where(along, share, 0.0)) * dot
    y = top + (j + np.where(along, 0.0, share)) * dot
    place = dict(zip(ids.tolist(), zip(x.tolist(), y.tolist())))
    solids, holes = [], []
    while follow:
        first, now = follow.popitem()
        ring = [place[first]]
        while now != first:
            ring.append(place[now])
            now = follow.pop(now)
        if len(ring) > 6:
            made = Polygon(ring).simplify(dot * 0.05)
            (solids if Polygon(ring).exterior.is_ccw else holes).append(made if made.is_valid else made.buffer(0))
    if not solids and not holes:
        return MultiPolygon()
    if sum(r.area for r in solids) < sum(r.area for r in holes):
        solids, holes = holes, solids
    tree, inner = STRtree(solids), [[] for _ in solids]
    for hole in holes:
        around = [n for n in tree.query(hole.representative_point(), "within") if solids[n].area > hole.area]
        if around:
            inner[min(around, key=lambda n: solids[n].area)].append(hole)
    return parts_of(unary_union([r.difference(unary_union(h)) if h else r for r, h in zip(solids, inner)]))


def brush(long: float, wide: float, wet: float, seed: int = 3, fine: float = 0.9, dot: float = 0.1,
          dry: float = 1.0, lean: float = 0.0, drift: float = 1.0, grain: float = 1.0,
          edge: float = 0.25, start: float = 1.0, last: float = 0.0, taper: float = 0.0):
    """Smooth dry sumi brush stroke from t=0..long, u=0..wide, solid up to wet, cleanly feathering at the tail."""
    rng = np.random.default_rng(seed)
    margin = 4 * dot + 2.4 * edge
    nt, nu = int((long + 2 * margin) / dot) + 1, int((wide + 2 * margin) / dot) + 1
    t = np.arange(nt) * dot - margin
    u = np.arange(nu) * dot - margin
    size = (nt, nu)

    tall = 4 * nu
    lines = [_noise(rng, (tall, 1), (4 * w / dot, 1))[:, 0] for w in (max(wide / 9, 3 * fine), max(wide / 24, 1.8 * fine), fine)]
    spot = (np.arange(tall) / 4 * dot - margin) / wide
    load = _even(0.55 * lines[0] + 0.7 * lines[1] + 0.8 * lines[2] + 0.4 * (np.exp(-(spot / 0.04) ** 2) + np.exp(-((1 - spot) / 0.04) ** 2)))

    move = drift * (
        _noise(rng, size, (long / 3.5 / dot, wide / 2.5 / dot)) * wide * 0.008
        + _noise(rng, size, (long / 9 / dot, wide / 8 / dot)) * wide * 0.003
    )
    where = np.clip((np.arange(nu)[None] + move / dot) * 4, 0, tall - 1.001)
    low = where.astype(int)
    held = load[low] + (load[low + 1] - load[low]) * (where - low)

    ends = long * (1 - lean * np.clip(u / wide, 0, 1))[None]
    gone = np.clip((t[:, None] - wet * ends / long) / np.maximum(ends - wet * ends / long, 1e-6), -0.6, 1.3)
    need = np.where(gone > 0, np.abs(gone) ** dry * (1 - last if last else 1.08), gone)
    share = np.clip(need, 0, 1)

    tooth = _noise(rng, size, (24 * fine / dot, 0.8 * fine / dot))
    speck = _noise(rng, size, (6 * fine / dot, 0.75 * fine / dot))
    pull = _noise(rng, size, (70 * fine / dot, 1.6 * fine / dot))
    rough = grain * (0.02 + 0.40 * share * (1.15 - share))
    field = held - need + rough * (0.42 * tooth + 0.3 * speck + 0.4 * pull)

    land = start * (0.3 * edge + wide * 0.006) * (
        1.1 * _noise(rng, (nu, 1), (wide / 4 / dot, 1))[:, 0]
        + 0.4 * _noise(rng, (nu, 1), (wide / 13 / dot, 1))[:, 0]
    )
    bow = start * wide * 0.020 * (2 * np.clip(u / wide, 0, 1) - 1) ** 2

    if taper > 0:
        prog = np.clip((t[:, None] / long - 0.15) / 0.85, 0.0, 1.0)
        squeeze = taper * wide * 0.36 * (prog ** 1.4)
    else:
        squeeze = 0.0

    side = [edge * (0.45 * _noise(rng, (nt, 1), (max(long / 8, 12 * fine) / dot, 1))[:, 0]) for _ in range(2)]
    slope = 1.3 * max(fine, 3 * dot)
    rims = [
        (t[:, None] - (land + bow)[None]) / slope,
        (u[None] - side[0][:, None] - squeeze) / slope,
        (wide + side[1][:, None] - squeeze - u[None]) / slope,
    ]
    for rim in rims:
        field = -np.logaddexp(-9 * field, -9 * rim) / 9
    field[[0, -1]] = -1
    field[:, [0, -1]] = -1
    return _trace(field, t[0], u[0], dot)


def bent(area, place, step: float = 1.2):
    out = []
    for part in getattr(area, "geoms", [area]):
        rings = [[place(*q) for q in ring.segmentize(step).coords] for ring in (part.exterior, *part.interiors)]
        p = Polygon(rings[0], rings[1:]).buffer(0)
        if not p.is_empty:
            out.append(p)
    return parts_of(unary_union(out))


def settle(area, ink: float = 0.24, gap: float = 0.56, min_area: float = 0.5):
    """Clean needle cusps and pinholes so the finished vector holds real press ink & gap tolerances."""
    a = area.buffer(gap / 2.0, 16).buffer(-gap / 2.0, 16)
    a = a.buffer(-ink / 2.0, 16).buffer(ink / 2.0, 16)
    kept = []
    for p in getattr(a, "geoms", [a]):
        if p.geom_type == "Polygon" and p.area >= min_area:
            holes = [h for h in p.interiors if Polygon(h).area >= min_area]
            kept.append(Polygon(p.exterior, holes))
    return parts_of(unary_union(kept))
