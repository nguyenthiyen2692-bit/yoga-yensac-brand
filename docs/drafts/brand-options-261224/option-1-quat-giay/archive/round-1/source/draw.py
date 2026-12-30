"""Draw the mark: a paper fan painted in one sweep, the seal where the brush stops, and the name.
Run with design_os_brand importable: python source/draw.py"""
from math import cos, pi, radians, sin
from pathlib import Path
from random import Random

from shapely.affinity import scale, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from design_os_brand import compose, svg, typeface

HERE = Path(__file__).parents[1]
INK, SEAL, PAPER = "#1c232b", "#c8402b", "#fbf8f2"
NAME, TEXT = HERE / "fonts/CrimsonPro-Bold.ttf", HERE / "fonts/BeVietnamPro-Medium.ttf"
START, STOP, INNER, OUTER, FOLDS = 6, 132, 50, 100, 9


def at(radius, degrees):
    return radius * cos(radians(degrees)), -radius * sin(radians(degrees))


def streak(radius, begin, end, narrow, wide, bend, steps=40):
    """A white hair line in the brush stroke. It opens towards the end of the stroke."""
    over, under = [], []
    for k in range(steps + 1):
        t = k / steps
        half, r = (narrow + (wide - narrow) * t ** 1.5) / 2, radius + bend * sin(3.1 * t + bend * 9)
        over.append(at(r + half, begin + (end - begin) * t))
        under.append(at(r - half, begin + (end - begin) * t))
    return Polygon(over + under[::-1]).buffer(0)


def fan(start=START, stop=STOP, inner=INNER, outer=OUTER, folds=FOLDS, seed=9, hairs=25, fold=1.7, least=0.8, reach=44, wide=1.2):
    """The leaf in one sweep, wet at the start and dry where it stops; then the ribs and the pivot."""
    rng, lead, count = Random(seed), stop + 4, 150
    waves = [(rng.uniform(.12, .5), rng.uniform(2, 9), rng.uniform(0, 6)) for _ in range(5)]
    sway = lambda a, k: sum(m * sin(radians(a) * f + p + k) for m, f, p in waves) * .75
    turn = [start + (lead - start) * k / count for k in range(count + 1)]
    leaf = Polygon([at(outer + sway(a, 0), a) for a in turn] + [at(inner + sway(a, 2), a) for a in turn[::-1]])
    first = [at(inner - 4 + (outer - inner + 8) * k / 22, start + rng.uniform(-.1, .35) + (.8 if k in (0, 22) else 0)) for k in range(23)]
    leaf = leaf.difference(Polygon(first + [at(outer + 9, start - 9), at(inner - 9, start - 9)]).buffer(0))
    white = []
    for k in range(hairs):
        r = inner + (outer - inner) * (k + .5 + rng.uniform(-.35, .35)) / hairs
        begin = lead - (9 + reach * rng.random() ** 1.7) * min(1, (stop - start) / 100)
        white.append(streak(r, begin, lead + 3, .35, (outer - inner) / hairs * rng.uniform(.6, wide), rng.uniform(-.35, .35)))
        if rng.random() < .12:
            b, long = rng.uniform(stop - 82, stop - 30), rng.uniform(5, 16)
            white += [streak(r + .4, b, b + long / 2, .05, rng.uniform(.5, 1.1), 0, 14),
                      streak(r + .4, b + long, b + long / 2, .05, rng.uniform(.5, 1.1), 0, 14)]
    leaf = leaf.difference(unary_union(white))
    edge, drift = [], 0
    for k in range(61):
        drift = .55 * drift + .45 * rng.gauss(0, 1)
        edge.append(at(inner - 6 + (outer - inner + 12) * k / 60, stop - 1.5 + 3.4 * drift))
    leaf = leaf.difference(Polygon(edge + [at(outer + 12, stop + 30), at(inner - 8, stop + 30)]).buffer(0))
    step = (stop - start) / folds
    leaf = leaf.difference(unary_union([LineString([at(inner - 6, start + step * k), at(outer + 8, start + step * k)]).buffer(fold / 2)
                                        for k in range(1, folds)]))
    leaf = leaf.buffer(-least / 2).buffer(least / 2).buffer(.3).buffer(-.3)
    ribs = [Point(0, 0).buffer(5.6, 64)]
    for k in range(folds + 1):
        a = start + step * k
        half = 2.7 if k in (0, folds) else 1.2
        (px, py), (qx, qy), nx, ny = at(10, a), at(inner - 3.2, a), sin(radians(a)) * half, cos(radians(a)) * half
        ribs.append(Polygon([(px + nx * .62, py + ny * .62), (qx + nx, qy + ny), (qx - nx, qy - ny), (px - nx * .62, py - ny * .62)]).buffer(.4))
    return unary_union([part for part in leaf.geoms if part.area > 3] + ribs)


def area(d):
    return svg.read_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><path d="{d}" fill="#000000"/></svg>').shapes[0].area


def seal(side=24, seed=3):
    """A hand-cut square with the two first letters taken out."""
    rng, edge = Random(seed), []
    for corner in range(4):
        for k in range(9):
            t = k / 9
            x, y = ((t, 0), (1, t), (1 - t, 1), (0, 1 - t))[corner]
            edge.append(((x - .5) * side + rng.uniform(-.22, .22), (y - .5) * side + rng.uniform(-.22, .22)))
    letters = area(typeface.outline(TEXT, "YĐ", 10).d).buffer(.12)
    left, _, right, _ = letters.bounds
    letters = scale(letters, side * .7 / (right - left), side * .88 / (right - left), origin=(0, 0))
    a, b, c, d = letters.bounds
    return Polygon(edge).buffer(-1.6).buffer(1.6).difference(translate(letters, -(a + c) / 2, -(b + d) / 2))


def name(rows, size, lead):
    """The name. The dot under Ộ is a small seal: one red mark, in the right place."""
    ink, red = [], []
    for row, text in enumerate(rows):
        x = 0
        for letter in text:
            line = typeface.outline(NAME, letter, size)
            if line.d:
                shape = area(line.d)
                if letter == "ộ":
                    *above, dot = sorted(shape.geoms, key=lambda part: part.bounds[1])
                    shape, (a, b, c, d) = unary_union(above), dot.bounds
                    half = (c - a) * .56
                    middle = (a + c) / 2, (b + d) / 2 + size * .012
                    square = box(middle[0] - half, middle[1] - half, middle[0] + half, middle[1] + half)
                    red.append(translate(square.buffer(-half * .24).buffer(half * .24), x, row * lead))
                ink.append(translate(shape, x, row * lead))
            x += line.width + size * .004
    return unary_union(ink), unary_union(red)


def symbol():
    return fan(), translate(seal(), *at(83, 148.5))


def drawing(parts, pad=0, ground=None):
    a, b, c, d = unary_union([shape for shape, _ in parts]).bounds
    a, b, c, d = a - pad, b - pad, c + pad, d + pad
    paths = "".join(f'<path d="{compose.path_of(translate(shape, -a, -b).simplify(.035))}" fill="{ink}"/>' for shape, ink in parts)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {c - a:.2f} {d - b:.2f}">{paths}</svg>\n'


def beside(size=50):
    (fan_ink, fan_red), (ink, red) = symbol(), name(["Yoga Đúng", "Biên Độ"], size, size * .95)
    low, high = fan_ink.bounds[3], fan_ink.bounds[1]
    _, top, _, bottom = ink.bounds
    move = dict(xoff=OUTER + 24, yoff=(low + high) / 2 - (top + bottom) / 2)
    return [(unary_union([fan_ink, translate(ink, **move)]), INK), (unary_union([fan_red, translate(red, **move)]), SEAL)]


def under(size=30):
    (fan_ink, fan_red), (ink, red) = symbol(), name(["Yoga Đúng Biên Độ"], size, 0)
    whole = unary_union([fan_ink, fan_red]).bounds
    a, top, c, _ = ink.bounds
    move = dict(xoff=(whole[0] + whole[2]) / 2 - (a + c) / 2, yoff=whole[3] + 14 - top)
    return [(unary_union([fan_ink, translate(ink, **move)]), INK), (unary_union([fan_red, translate(red, **move)]), SEAL)]


def band(inner, outer, begin, stop, steps=48):
    turn = [begin + (stop - begin) * k / steps for k in range(steps + 1)]
    return Polygon([at(outer, a) for a in turn] + [at(inner, a) for a in turn[::-1]])


def small_fan(gap=3.8, folds=6, start=6, step=21):
    """The same fan with few, broad parts: five wet pleats, and one that dries into four strokes of the brush."""
    low, high, dry = 52, 100, start + step * (folds - 1)
    leaf, wide = [band(low, high, start, dry)], (high - low - 3 * gap) / 4
    for row, end in enumerate((17, 11.5, 19, 24)):  # each stroke stops where its hairs ran out
        inside = low + row * (wide + gap)
        leaf.append(band(inside, inside + wide, dry - 1, dry + end))
    leaf = unary_union(leaf)
    for inside, begin in ((low + wide, 0), (low + 2 * wide + gap, 0), (low + 3 * wide + 2 * gap, 13)):
        leaf = leaf.difference(band(inside, inside + gap, dry - begin, dry + 40))
    rays = [LineString([at(low - 9, start + step * k), at(high + 9, start + step * k)]).buffer(gap / 2) for k in range(1, folds)]
    leaf = leaf.difference(unary_union(rays)).buffer(-1.4).buffer(2.2).buffer(-.8)
    ribs = [Point(0, 0).buffer(6.6, 64)]
    for k in range(folds + 1):
        half = 2.9 if k in (0, folds) else 1.7
        ribs.append(LineString([at(21, start + step * k), at(low - gap - half - 1, start + step * k)]).buffer(half))
    return unary_union([leaf, *ribs])


def small(size=66):
    """For small print: nothing in it is so thin or so close that ink fills it in."""
    big = small_fan()
    (ink, red), stamp = name(["Yoga Đúng", "Biên Độ"], size, size * .95), translate(seal(40), *at(84, 153))
    _, top, _, bottom = ink.bounds
    move = dict(xoff=OUTER + 24, yoff=(big.bounds[3] + big.bounds[1]) / 2 - (top + bottom) / 2)
    return [(unary_union([big, translate(ink, **move)]), INK), (unary_union([stamp, translate(red, **move)]), SEAL)]


if __name__ == "__main__":
    drawings = {"master": beside(), "stacked": under(), "symbol": list(zip(symbol(), (INK, SEAL))), "small": small(), "seal": [(seal(), SEAL)]}
    for title, parts in drawings.items():
        (HERE / f"mark/{title}.svg").write_text(drawing(parts), encoding="utf-8")
