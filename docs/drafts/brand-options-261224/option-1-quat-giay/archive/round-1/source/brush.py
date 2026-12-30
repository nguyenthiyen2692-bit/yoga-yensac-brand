"""One brush stroke for the whole range, as shapes in millimetres. The same brush as the settled drawings."""
import math
from random import Random

from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union

f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".") if abs(v) > .004 else "0"


def brush(long, wide, wet, strands=30, seed=3, ink=.36, gap=.4, first=.0, tail=1.0, rough=.012, even=False, skips=0):
    """Ink from t = 0 (wet) to t = long (dry), u = 0..wide. Solid up to `wet`; then hairs part and end one by one. Cleaned to the thinnest line and gap a press can hold."""
    rng = Random(seed); cut = [0.0]
    for _ in range(strands): cut.append(cut[-1] + rng.uniform(.45, 1.6))
    cut = [c / cut[-1] * wide for c in cut]; wave = [(rng.uniform(.25, .6), rng.uniform(0, 6.3)), (rng.uniform(.9, 1.7), rng.uniform(0, 6.3))]
    high = []
    for k in range(strands):
        n = .5 + .3 * math.sin(wave[0][0] * k + wave[0][1]) + .2 * math.sin(wave[1][0] * k + wave[1][1]) + rng.uniform(-.22, .22); high.append(n)
    if even:                                           # one hair ends after another, so the fade never stands still
        rank = sorted(range(strands), key=lambda k: high[k]); high = [rank.index(k) / (strands - 1) for k in range(strands)]
    lo, hi = min(high), max(high); parts = []
    for k in range(strands):
        e = wet + (long - wet) * (first + (1 - first) * ((high[k] - lo) / (hi - lo)) ** tail)
        part_at = wet + (e - wet) * rng.uniform(0, .5); w, m = cut[k + 1] - cut[k], (cut[k] + cut[k + 1]) / 2; bow = rng.uniform(-.35, .35) * w
        thin = rng.uniform(.16, .5); start = rng.uniform(0, rough) * long
        def half(t):
            if t < part_at: return w / 2 * 1.12
            s = (t - part_at) / max(1, e - part_at); return w / 2 * (1 - (1 - thin) * s ** .7) * (1 if s < .9 else max(.12, (1 - s) / .1) ** .6)
        ts = sorted({start + (e - start) * j / 60 for j in range(61)} | {part_at}); mid = lambda t: m + bow * (t / long) ** 2
        strand = Polygon([(t, mid(t) - half(t)) for t in ts] + [(t, mid(t) + half(t)) for t in ts[::-1]]).buffer(0)
        for _ in range(rng.choice((0, 0, 1, 1, 2))):   # places where the hair lifts off the paper
            a = part_at + (e - part_at) * rng.uniform(.35, .95); b = a + (e - part_at) * rng.uniform(.06, .22); c = mid(a) + rng.uniform(-.35, .35) * w; h = w * rng.uniform(.12, .3)
            strand = strand.difference(Polygon([(a + (b - a) * j / 12, c - h * math.sin(math.pi * j / 12) ** .7) for j in range(13)] + [(b - (b - a) * j / 12, c + h * math.sin(math.pi * j / 12) ** .7) for j in range(13)]).buffer(0))
        for _ in range(rng.randint(skips // 2, skips) if skips else 0):   # a dry brush only touches the high threads: the hair breaks, more often towards its end
            a = part_at + (e - part_at) * rng.uniform(.12, 1) ** .7; b = a + rng.uniform(8, 46); c = mid(a) + rng.uniform(-.55, .55) * w; h = w * rng.uniform(.2, .75)
            strand = strand.difference(Polygon([(a + (b - a) * j / 10, c - h * math.sin(math.pi * j / 10) ** .5 * rng.uniform(.5, 1)) for j in range(11)] + [(b - (b - a) * j / 10, c + h * math.sin(math.pi * j / 10) ** .5 * rng.uniform(.5, 1)) for j in range(11)]).buffer(0))
        parts.append(strand)
    g = unary_union(parts).intersection(rect(-1, 0, long, wide)); r = .3 + wide * .014
    if rough:                                          # the brush lands with a soft, uneven edge, not with steps
        head = g.intersection(rect(-1, -9, wet * .6, wide + 9)).buffer(r, 6).buffer(-2 * r, 6).buffer(r, 6); g = head.union(g.intersection(rect(wet * .5, -9, long, wide + 9)))
    g = g.buffer(gap / 2, 4).buffer(-gap / 2, 4).buffer(-ink / 2, 4).buffer(ink / 2, 4)
    return unary_union([p for p in getattr(g, "geoms", [g]) if p.area > ink * ink * 6])
def bend(g, place, step=3):
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon": continue
        for r in [p.exterior, *p.interiors]:
            c = list(r.coords)[:-1]; q = []
            for (x, y), (u, v) in zip(c, c[1:] + c[:1]):
                n = max(1, int(math.hypot(u - x, v - y) / step)); q += [place(x + (u - x) * k / n, y + (v - y) * k / n) for k in range(n)]
            out.append("M" + "L".join(f"{f(a)} {f(b)}" for a, b in q) + "Z")
    return "".join(out)
