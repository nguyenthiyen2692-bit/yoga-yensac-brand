"""Thẻ Xòe: ten cards and a cover on one rivet, one hole each.

Run with design_os_brand importable: python source/the_xoe.py
Four words are those of the settled drawing. The other six are DRAFTS, taken from the teacher's own lines in the record:
"đứng lên", "đi vài bước", "Chậm lại một nhịp" (pull card), "cúi nhặt đồ", "Mở tới đâu" (letter). All ten short lines are DRAFTS too.
One stroke runs through the ten cards, wet on the first, dry on the last. Every hair keeps its distance from the rivet, so whichever
cards are opened side by side, their hairs meet, and later cards are always drier than earlier ones.
"""
import json
from math import cos, pi, radians, sin

from shapely.geometry import Polygon

import brush as b
import common as c

FOLDER = "cards"
LONG, NEAR, FAR, RIVET, HOLE, MARGIN, PITCH = 170, 38, 54, 11, 4.0, 10, 64
FAN, START = 20, 10                                        # degrees from card to card; where the brush lands, before the first card's middle
WORDS = ("Thở", "Ngồi", "Xoay", "Nằm", "Đứng", "Cúi", "Đi", "Chậm", "Mở", "Chỉnh")
SAID = (("Thở ra,", "đừng vội."), ("Ngồi yên", "một lát."), ("Xoay vai,", "chậm thôi."), ("Nằm xuống,", "thả lỏng."),
        ("Đứng vững", "hai chân."), ("Cúi tới chỗ", "còn dễ chịu."), ("Đi vài bước", "quanh nhà."), ("Chậm lại", "một nhịp."),
        ("Mở tới đâu", "cũng được."), ("Chỉnh một", "chút thôi."))
LINE, NAME_WIDE = 5.4, 62                                   # size of the short line; the name lies along the cover
COVER = ((141, "Thẻ", 19, "display"), (124.5, "Xòe", 19, "display"),            # the name, then the amount smaller and apart
         (110, "10 thẻ, 1 kẹp", 6.6, "text"))


def shape(r=3):
    """A card in its own frame: x from the rivet towards the far end, y across."""
    a, b = NEAR / 2, FAR / 2
    return Polygon([(-RIVET, -a), (LONG - RIVET, -b), (LONG - RIVET, b), (-RIVET, a)]).buffer(-r).buffer(r, 6)


def stroke():
    """The whole stroke, unrolled round the rivet at the middle of its width: it lands on the first card and runs out on the last."""
    return b.brush(radians(START + FAN * 9 + 42) * 69, 50, radians(START + FAN * 1.6) * 69, seed=8, fine=.42, dry=.62, grain=1.6, drift=0)


def slice_of(ink, n):
    """What of the stroke lies on card n, counted from 0, in the frame of that card."""
    def place(t, u):
        r, a = 94 - u, t / 69 - radians(START + FAN * n)
        return r * cos(a), -r * sin(a)
    near = ink.intersection(Polygon([(69 * radians(START + FAN * n + d), y) for d, y in ((-34, -9), (34, -9), (34, 59), (-34, 59))]))
    return b.settle(b.bent(near, place).intersection(shape().buffer(3.4, join_style="mitre")), ink=.24, gap=.56)


def main():
    names = [f"card-{k + 1}" for k in range(len(WORDS))] + ["cover"]
    foot = MARGIN + LONG
    seat = lambda n: (MARGIN + FAR / 2 + n * PITCH, foot - RIVET)          # the rivet of card n on the sheet
    on = lambda n, x, y: (seat(n)[0] + y, seat(n)[1] - x)                  # far end up, so words read straight
    rings, holes, marks, parts, items = [], [], {}, [], []
    for n, name in enumerate(names):
        rings.append([on(n, x, y) for x, y in list(shape().exterior.coords)[:-1]])
        holes.append([on(n, HOLE / 2 * cos(k * pi / 12), HOLE / 2 * sin(k * pi / 12)) for k in range(24)])
        marks[name] = on(n, 30, 10)
        marks[f"hole-{n + 1}"] = on(n, 0, 0)
    page = (MARGIN * 2 + FAR + PITCH * (len(names) - 1), LONG + MARGIN * 2)
    size = c.form(c.HERE / FOLDER / "cards-dieline.svg", *page, marks, rings[0], holes=[*rings[1:], *holes])
    corner = lambda n: (min(p[0] for p in rings[n]), min(p[1] for p in rings[n]))
    ink = stroke()
    for n, name in enumerate(names):
        if name == "cover":
            items += [c.words(name, corner(n), *on(n, r, 0), [word], size_, face, align="middle") for r, word, size_, face in COVER]
            items.append(c.mark(name, corner(n), on(n, 51, 0), NAME_WIDE, turn=90, high=c.NAME))
            items.append(c.contact_back(name, corner(n), *on(n, 128, -6), turn=90, size=2.2, align="middle"))
            continue
        for part in slice_of(ink, n).geoms:
            ring = lambda r: [on(n, x, y) for x, y in r.coords]
            parts.append((n, Polygon(ring(part.exterior), [ring(r) for r in part.interiors])))
        items.append(c.words(name, corner(n), *on(n, 134, 20.5), [WORDS[n]], 15.5, align="end"))
        items.append(c.words(name, corner(n), *on(n, 122.5, 20.5), SAID[n], LINE, "text", align="end", leading=1.28))
    scenes = []
    for n, name in enumerate(names):
        inked = [(p, c.INK) for m, p in parts if m == n]
        if inked:
            scenes.append(c.scene(FOLDER, name, inked, page, corner(n), [name]))
    c.layout(FOLDER, "cards", [{"panels": names[:-1], "colour": "mist-pale"}], scenes, items)
    (c.HERE / FOLDER / "cards.json").write_text(json.dumps({"words": list(WORDS), "said": [" ".join(l) for l in SAID], "names": names,
                                                            "page": page, "rivets": [seat(n) for n in range(len(names))],
                                                            "outline": list(shape().exterior.coords)[:-1]}, ensure_ascii=False) + "\n",
                                                encoding="utf-8")
    c.record([c.surface("cards", "Thẻ Xòe: mười thẻ và bìa", FOLDER, "cards", size, NAME_WIDE, form="small")])


if __name__ == "__main__":
    main()
