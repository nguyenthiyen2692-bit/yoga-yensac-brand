"""One dry brush stroke for the whole range, as shapes. Lengths are in the unit of the piece: millimetres on paper and cloth.

A flat brush is drawn as a field, not as lines: every hair carries a load of ink, the paper has a grain, and a place is inked while
the load is above what the paper asks for there. The need grows along the stroke. So a gap opens as a needle, a hair thins out before
it ends, and nothing starts or stops with a step. The edge of that field is traced between the grid points and stays smooth.

`brush` gives the raw stroke. Bend it, cut it at folds, and then `settle` it: only then does every line and gap reach the press limit.
"""
import numpy as np
from shapely import STRtree, prepare
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union


def _spline(size, step, count):
    """Four neighbours and their weights for each of `size` places, on a grid `step` apart."""
    at = np.arange(size) / step
    low = np.floor(at).astype(int)
    f = at - low
    weights = np.stack([(1 - f) ** 3, 3 * f ** 3 - 6 * f ** 2 + 4, -3 * f ** 3 + 3 * f ** 2 + 3 * f + 1, f ** 3]) / 6
    return np.minimum(low[None] + np.arange(4)[:, None], count - 1), weights


def _noise(rng, shape, steps):
    """Smooth noise with a spread of 1: `steps` are the distances, in grid points, over which it changes along and across."""
    counts = [int(n / s) + 5 for n, s in zip(shape, steps)]
    field = rng.standard_normal(counts)
    for axis, (size, step, count) in enumerate(zip(shape, steps, counts)):
        near, weights = _spline(size, step, count)
        field = sum(np.take(field, near[k], axis) * (weights[k][:, None] if axis == 0 else weights[k][None]) for k in range(4))
    return (field - field.mean()) / (field.std() or 1)


def _even(values):
    """The same profile, spread so that every load from 0 to 1 is equally common: the share of paper still inked is then exact."""
    order = np.argsort(values)
    out = np.empty(len(values))
    out[order] = np.linspace(0, 1, len(values))
    return out


def brush(long, wide, wet, seed=3, fine=.9, dot=.1, dry=1.0, lean=0.0, drift=1.0, grain=1.0, edge=.4, start=1.0, last=0.0):
    """Ink from t = 0, where the brush lands, to t = long, u = 0..wide. Solid up to about `wet`.

    fine   width of a single hair
    dot    distance between grid points
    dry    above 1 the stroke stays full for longer, below 1 it opens at once and ends in few long hairs
    lean   share of the length by which the side u = wide ends before the side u = 0
    drift  how far the hairs wander sideways; 0 keeps each hair at one u, so that cards cut from the stroke always meet
    grain  how much the paper breaks the hairs
    edge   how rough the long sides are; `start` how uneven the landing is
    last   share of paper still inked at t = long, for a stroke that is cut off there
    """
    rng = np.random.default_rng(seed)
    margin = 4 * dot + 2.4 * edge
    nt, nu = int((long + 2 * margin) / dot) + 1, int((wide + 2 * margin) / dot) + 1
    t, u = np.arange(nt) * dot - margin, np.arange(nu) * dot - margin
    size = (nt, nu)
    # the load of each hair: tufts, then locks, then single hairs. The rim of a brush holds a little more.
    tall = 4 * nu
    lines = [_noise(rng, (tall, 1), (4 * w / dot, 1))[:, 0] for w in (max(wide / 9, 3 * fine), max(wide / 24, 1.8 * fine), fine)]
    spot = (np.arange(tall) / 4 * dot - margin) / wide
    load = _even(.55 * lines[0] + .7 * lines[1] + .8 * lines[2] + .5 * (np.exp(-(spot / .035) ** 2) + np.exp(-((1 - spot) / .035) ** 2)))
    # every hair follows the hand: a slow, shared drift, with neighbours close together
    move = drift * (_noise(rng, size, (long / 3.5 / dot, wide / 2.5 / dot)) * wide * .010 + _noise(rng, size, (long / 9 / dot, wide / 8 / dot)) * wide * .0035)
    where = np.clip((np.arange(nu)[None] + move / dot) * 4, 0, tall - 1.001)
    low = where.astype(int)
    held = load[low] + (load[low + 1] - load[low]) * (where - low)
    # what the paper asks for: nothing where the brush is wet, everything at the end
    ends = long * (1 - lean * np.clip(u / wide, 0, 1))[None]
    gone = np.clip((t[:, None] - wet * ends / long) / (ends - wet * ends / long), -.6, 1.3)
    need = np.where(gone > 0, np.abs(gone) ** dry * (1 - last if last else 1.08), gone)
    share = np.clip(need, 0, 1)
    tooth = _noise(rng, size, (24 * fine / dot, .8 * fine / dot))
    speck = _noise(rng, size, (6 * fine / dot, .75 * fine / dot))
    pull = _noise(rng, size, (70 * fine / dot, 1.6 * fine / dot))
    rough = grain * (.03 + .42 * share * (1.15 - share))
    field = held - need + rough * (.42 * tooth + .3 * speck + .4 * pull)
    # the landing and the two long sides: a slow swing with a little unevenness, never a comb
    land = start * (.35 * edge + wide * .006) * (1.1 * _noise(rng, (nu, 1), (wide / 4 / dot, 1))[:, 0] + .45 * _noise(rng, (nu, 1), (wide / 13 / dot, 1))[:, 0] + .3 * _noise(rng, (nu, 1), (1.6 * fine / dot, 1))[:, 0])
    bow = start * wide * .012 * (2 * np.clip(u / wide, 0, 1) - 1) ** 2
    side = [edge * (.5 * _noise(rng, (nt, 1), (max(long / 9, 12 * fine) / dot, 1))[:, 0] + .28 * _noise(rng, (nt, 1), (7 * fine / dot, 1))[:, 0]) for _ in range(2)]
    slope = 1.2 * max(fine, 3 * dot)
    rims = [(t[:, None] - (land + bow)[None]) / slope, (u[None] - side[0][:, None]) / slope, (wide + side[1][:, None] - u[None]) / slope]
    for rim in rims:                                      # soft where two edges meet, so that a corner is round
        field = -np.logaddexp(-9 * field, -9 * rim) / 9
    field[[0, -1]] = -1
    field[:, [0, -1]] = -1
    return _trace(field, t[0], u[0], dot)


# which way the edge runs through a square of the grid, for each pattern of inked corners: from one side to another, ink on the left
TURNS = {1: "ws", 2: "se", 3: "we", 4: "en", 6: "sn", 7: "wn", 8: "nw", 9: "ns", 11: "ne", 12: "ew", 13: "es", 14: "sw", 5: "ws en", 10: "se nw"}


def _trace(field, left, top, dot):
    """The edge of field > 0 as polygons, found between the grid points. t runs with the rows, u with the columns."""
    inside = field > 0
    nt, nu = field.shape
    code = inside[:-1, :-1] + 2 * inside[1:, :-1] + 4 * inside[1:, 1:] + 8 * inside[:-1, 1:]
    rows, columns = np.nonzero((code > 0) & (code < 15))
    kinds = code[rows, columns]
    # every side of a square has one number: those that run along t first, then those along u
    number = {"s": lambda i, j: i * nu + j, "n": lambda i, j: i * nu + j + 1,
              "w": lambda i, j: nt * nu + i * nu + j, "e": lambda i, j: nt * nu + (i + 1) * nu + j}
    follow = {}
    for kind, ways in TURNS.items():
        pick = kinds == kind
        i, j = rows[pick], columns[pick]
        for way in ways.split():
            follow.update(zip(number[way[0]](i, j).tolist(), number[way[1]](i, j).tolist()))
    ids = np.fromiter(follow, dtype=np.int64, count=len(follow))
    along = ids < nt * nu
    i, j = np.where(along, ids // nu, (ids - nt * nu) // nu), np.where(along, ids % nu, (ids - nt * nu) % nu)
    one, two = field[i, j], field[np.where(along, i + 1, i), np.where(along, j, j + 1)]
    share = one / (one - two)
    x, y = left + (i + np.where(along, share, 0)) * dot, top + (j + np.where(along, 0, share)) * dot
    place = dict(zip(ids.tolist(), zip(x.tolist(), y.tolist())))
    solids, holes = [], []
    while follow:
        first, now = follow.popitem()
        ring = [place[first]]
        while now != first:
            ring.append(place[now])
            now = follow.pop(now)
        if len(ring) > 6:
            made = Polygon(ring).simplify(dot * .05)
            (solids if Polygon(ring).exterior.is_ccw else holes).append(made if made.is_valid else made.buffer(0))
    if sum(r.area for r in solids) < sum(r.area for r in holes):
        solids, holes = holes, solids
    tree, inner = STRtree(solids), [[] for _ in solids]
    for hole in holes:
        around = [n for n in tree.query(hole.representative_point(), "within") if solids[n].area > hole.area]
        if around:
            inner[min(around, key=lambda n: solids[n].area)].append(hole)
    return parts_of(unary_union([r.difference(unary_union(h)) if h else r for r, h in zip(solids, inner)]))


def parts_of(area):
    """Always the same kind of thing: a MultiPolygon with its largest part first."""
    parts = [p for p in getattr(area, "geoms", [area]) if p.geom_type == "Polygon" and not p.is_empty]
    return MultiPolygon(sorted(parts, key=lambda p: -p.area))


def bent(area, place, step=1.5):
    """The stroke laid along another line: `place` moves each point (t, u) to its place on the sheet."""
    out = []
    for part in getattr(area, "geoms", [area]):
        rings = [[place(*q) for q in ring.segmentize(step).coords] for ring in (part.exterior, *part.interiors)]
        out.append(Polygon(rings[0], rings[1:]).buffer(0))
    return parts_of(unary_union(out))


def slots(area, lines, gap=.84, solid=2.4, tip=5.0, least=24):
    """Cut a hair of ground along each fold, but only where the ink is solid: there it would crack. A slot opens like a needle
    inside the ink and runs out where the ink stops. Bands shorter than `least` along the fold cross it whole."""
    full, cuts = area.buffer(-solid, 8).buffer(solid, 8), []
    for line in map(LineString, lines):
        both = line.intersection(full)
        for piece in getattr(both, "geoms", [both]):
            if piece.geom_type != "LineString" or piece.length < least:
                continue
            a, b = sorted(line.project(Point(piece.coords[k])) for k in (0, -1))
            shut = [area.contains(line.interpolate(s)) for s in (a - .9, b + .9)]
            (px, py), (qx, qy) = line.coords[0], line.coords[-1]
            dx, dy = (qx - px) / line.length, (qy - py) / line.length
            a, b = a - (0 if shut[0] else 2.5), b + (0 if shut[1] else 2.5)
            spots = [a + (b - a) * k / 40 for k in range(41)]
            half = [gap / 2 * min(1, max(.02, (s - a) / tip) ** .8 if shut[0] else 1, max(.02, (b - s) / tip) ** .8 if shut[1] else 1) for s in spots]
            cuts.append(Polygon([(px + dx * s - dy * h, py + dy * s + dx * h) for s, h in zip(spots, half)]
                                + [(px + dx * s + dy * h, py + dy * s - dx * h) for s, h in zip(spots[::-1], half[::-1])]))
    return parts_of(area.difference(unary_union(cuts))) if cuts else area


def _kept(area, wide, reach):
    """The part of `area` at least `wide` across, with its points: they run on, each step narrower, for `reach` widths in all.
    The way is measured along the hair itself. Measured straight, a long narrow gap would be kept because another gap lies beside it."""
    out = area.buffer(-wide / 2, 6).buffer(wide / 2 + .002, 6)
    steps = (.9, .8, .71, .62, .54, .46, .39, .32)
    for k, share in enumerate(steps):
        whole, edge = area.buffer(-wide * share / 2, 4).buffer(wide * share / 2, 4), out.buffer(.01, 2)
        slim = whole.buffer(-wide * .026 * k, 4) if k else whole       # a hair of one width gets a point too, not a square end
        more = whole.difference(out)
        prepare(edge)
        points = [piece for piece in getattr(more, "geoms", [more]) if piece.area > (wide * .05) ** 2 and edge.intersects(piece)]
        out = unary_union([out, *(slim.intersection(p.buffer(wide * .026 * k + .01, 2)).intersection(p.intersection(edge).buffer(reach * wide / len(steps), 3))
                                  for p in points)])
    return out.buffer(-wide * .12, 4).buffer(wide * .12, 4)


def settle(area, ink=.24, gap=.54, reach=4.6):
    """Nothing thinner than `ink`, no gap narrower than `gap`, apart from the points: hairs and needles end sharp, within `reach`
    widths. A press holds a short point, it does not hold a long thin line."""
    frame = area.envelope.buffer(6 * gap)
    whole = frame.difference(_kept(frame.difference(area), gap, reach))
    out = _kept(whole, ink, reach).simplify(min(ink, gap) * .015)
    return parts_of(unary_union([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > gap * gap * 2])
                                 for p in parts_of(out).geoms if p.area > ink * ink * 16]))
