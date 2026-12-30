"""Thư Gấp Thành Quạt: one sheet 420 x 148.5 mm, printed on both sides, 11 folds scored in advance, 12 punched holes.

Run with design_os_brand importable: python source/thu.py [--prove]
The message is on the front, the stroke on the back. The sheet turns over about its upright edge: the holes stay at the foot.
"""
import sys

from shapely.affinity import scale
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from brush import brush
import common as c

WIDE, HIGH, PANELS, HOLE, RADIUS, MARGIN = 420, 148.5, 12, 9, 2.5, 10
PANEL = WIDE / PANELS
PAGE = (WIDE + 2 * MARGIN, HIGH + 2 * MARGIN)
LINES = ("Hôm nay bạn mở tới đâu cũng được.", "Tới chỗ còn dễ chịu thì dừng, thở ra.", "Đọc xong, gấp theo nếp, luồn dây qua lỗ.",
         "Thư thành quạt. Dừng ở đâu, kẹp ở đó.")
FOLDER = "letter"


def shape(flip="x"):
    """Outline, folds and holes in page millimetres, as seen on the front (flip None) or after turning the sheet over."""
    outline = [(0, 0), (WIDE, 0), (WIDE, HIGH), (0, HIGH)]
    folds = [[(i * PANEL, 0), (i * PANEL, HIGH)] for i in range(1, PANELS)]
    holes = [[(round((i + .5) * PANEL + RADIUS * a, 3), round(HIGH - HOLE + RADIUS * b, 3))
              for a, b in (c.at(1, k * 15) for k in range(24))] for i in range(PANELS)]

    def move(p):
        x, y = p
        x, y = (WIDE - x, y) if flip == "x" else (x, HIGH - y) if flip == "y" else (x, y)
        return x + MARGIN, y + MARGIN
    return [[move(p) for p in ring] for ring in (outline,)][0], [[move(p) for p in f] for f in folds], [[move(p) for p in h] for h in holes]


def register(front, back):
    """Do the two sides match? Each hole of one, seen through the sheet, must be a hole of the other."""
    spot = lambda ring: (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    through = [(PAGE[0] - x, y) for x, y in map(spot, front[2])]
    worst = max(min(abs(x - a) + abs(y - b) for a, b in map(spot, back[2])) for x, y in through)
    return worst < 0.05, round(worst, 2)


def dieline(name, drawn):
    outline, folds, holes = drawn
    names = {"front": (MARGIN + 3, MARGIN + 3)}
    names |= {f"hole-{i + 1}": (sum(p[0] for p in h) / len(h), sum(p[1] for p in h) / len(h)) for i, h in enumerate(holes)}
    return c.form(c.HERE / FOLDER / f"{name}-dieline.svg", *PAGE, names, outline, pleat=folds, holes=holes)


def stroke():
    ink = brush(WIDE - 14, 62, 88, strands=24, seed=8, first=.03, tail=1.5, ink=.36, gap=.5, rough=.004, skips=2)
    for i in range(1, PANELS):
        ink = ink.difference(box(i * PANEL - 5.5, -1, i * PANEL - 4.5, 99))       # a hair of ground at each fold
    # on the back of the sheet the stroke starts at the right and runs out to the left
    out = []
    for part in ink.geoms:
        rings = [[(MARGIN + WIDE - (t + 5), MARGIN + 16 + u) for t, u in r.coords] for r in (part.exterior, *part.interiors)]
        out.append(Polygon(rings[0], rings[1:]).buffer(0))
    return unary_union(out)


def main():
    front, back = shape(None), shape("x")
    ok, off = register(front, back)
    if not ok:
        raise SystemExit(f"the two sides are {off} mm out of register")
    corner = (MARGIN, MARGIN)
    size = dieline("letter", front)
    dieline("letter-back", back)
    title = "Thư Gấp Thành Quạt"
    items = [c.words("front", corner, MARGIN + 12, MARGIN + 36, [title], 25.5),
             c.words("front", corner, MARGIN + 22 + c.width_of(title, 25.5, c.DISPLAY), MARGIN + 36, ["1 tờ, 1 dây, 1 kẹp"], 15, "text")]
    items += [c.words("front", corner, MARGIN + 12.5, MARGIN + 65 + 18.5 * k, [line], 14, "text") for k, line in enumerate(LINES)]
    items.append(c.mark("front", corner, (MARGIN + WIDE - 17.5, MARGIN + HIGH - 26), 9))
    c.layout(FOLDER, "letter", [{"panels": ["front"], "colour": "mist-pale"}], [], items)
    scenes = [c.scene(FOLDER, "letter-back", [(stroke(), c.INK)], PAGE, corner, ["front"])]
    c.layout(FOLDER, "letter-back", [{"panels": ["front"], "colour": "mist-pale"}], scenes,
             [c.mark("front", corner, (MARGIN + 17.5, MARGIN + HIGH - 26), 9)])       # on the last panel, which folds under the pile
    c.record([c.surface("letter", "Thư Gấp Thành Quạt, mặt chữ", FOLDER, "letter", size, 9),
              c.surface("letter-back", "Thư Gấp Thành Quạt, mặt nét mực", FOLDER, "letter-back", size, 9)])


if __name__ == "__main__":
    if "--prove" in sys.argv:
        sound, planted = register(shape(None), shape("x")), register(shape(None), shape("y"))
        print(f"register: sound {sound}; back turned about the wrong edge {planted}")
        raise SystemExit(0 if sound[0] and not planted[0] else 1)
    main()
