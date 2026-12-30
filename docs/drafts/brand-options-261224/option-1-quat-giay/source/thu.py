"""Thư Gấp Thành Quạt: one sheet 420 x 148.5 mm, printed on both sides, 11 folds scored in advance, 12 punched holes.

Run with design_os_brand importable: python source/thu.py [--prove]
The message is on the front, the stroke on the back. The sheet turns over about its upright edge: the holes stay at the foot.
"""
import sys

import brush as b
import common as c

WIDE, HIGH, PANELS, HOLE, RADIUS, MARGIN = 420, 148.5, 12, 9, 2.5, 10
PANEL = WIDE / PANELS
PAGE = (WIDE + 2 * MARGIN, HIGH + 2 * MARGIN)
HELLO, FOOT = "Chào bạn,", "Thư Gấp Thành Quạt: 1 tờ, 1 dây, 1 kẹp"
LINES = {51: "Hôm nay bạn mở tới đâu cũng được.", 68: "Tới chỗ còn dễ chịu thì dừng, thở ra.",                    # the greeting, then what to do
         87: "Đọc xong, gấp theo nếp, luồn dây qua lỗ.", 104: "Thư thành quạt. Dừng ở đâu, kẹp ở đó."}
FOLDER, NAME_WIDE = "letter", 92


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
    """On the back of the sheet the stroke starts at the right and runs out to the left. Solid ink leaves a hair of ground at each fold."""
    run = b.bent(b.brush(WIDE - 14, 62, 92, seed=12, fine=.42, dry=.6, grain=1.7), lambda t, u: (MARGIN + WIDE - (t + 5), MARGIN + 16 + u))
    folds = [[(MARGIN + i * PANEL, MARGIN), (MARGIN + i * PANEL, MARGIN + HIGH)] for i in range(1, PANELS)]
    return b.settle(b.slots(run, folds, gap=.8), ink=.24, gap=.56)


def main():
    front, back = shape(None), shape("x")
    ok, off = register(front, back)
    if not ok:
        raise SystemExit(f"the two sides are {off} mm out of register")
    corner = (MARGIN, MARGIN)
    size = dieline("letter", front)
    dieline("letter-back", back)
    low = MARGIN + HIGH - HOLE - RADIUS - 9                                # the foot line and the name stand on one line, clear of the holes
    items = [c.words("front", corner, MARGIN + 12, MARGIN + 30, [HELLO], 25.5)]
    items += [c.words("front", corner, MARGIN + 12.5, MARGIN + y, [line], 14, "text") for y, line in LINES.items()]
    items.append(c.words("front", corner, MARGIN + 12.5, low, [FOOT], 7.5, "text"))
    # signed like a letter: the name at the lower right, clear of the holes. This side stays bare paper, the back carries the tint
    items.append(c.mark("front", corner, (MARGIN + WIDE - 12 - NAME_WIDE / 2, low - NAME_WIDE * c.NAME / 2), NAME_WIDE,
                        high=c.NAME))
    c.layout(FOLDER, "letter", [], [], items)
    scenes = [c.scene(FOLDER, "letter-back", [(stroke(), c.INK)], PAGE, corner, ["front"])]
    c.layout(FOLDER, "letter-back", [{"panels": ["front"], "colour": "mist-pale"}], scenes,
             [c.mark("front", corner, (MARGIN + WIDE - PANEL / 2, MARGIN + 8), 9)])       # at the rim of the panel that opens first, as on the fans
    c.record([c.surface("letter", "Thư Gấp Thành Quạt, mặt chữ", FOLDER, "letter", size, NAME_WIDE, form="small"),
              c.surface("letter-back", "Thư Gấp Thành Quạt, mặt nét mực", FOLDER, "letter-back", size, 9)])


if __name__ == "__main__":
    if "--prove" in sys.argv:
        sound, planted = register(shape(None), shape("x")), register(shape(None), shape("y"))
        print(f"register: sound {sound}; back turned about the wrong edge {planted}")
        raise SystemExit(0 if sound[0] and not planted[0] else 1)
    main()
