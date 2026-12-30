"""Thẻ Xòe: ten cards and a cover on one rivet, one hole each.

Run with design_os_brand importable: python source/the_xoe.py
Four words are those of the settled drawing. The other six are DRAFTS, taken from the teacher's own lines in the record:
"đứng lên", "đi vài bước" (habit sheet), "cúi nhặt đồ", "Chỉnh Từ Đời Thường", "Chậm lại một nhịp", "Mở tới đâu" (screens).
"""
import json
from math import atan2, cos, degrees, pi, radians, sin

from shapely.affinity import rotate
from shapely.geometry import Point, Polygon

from brush import brush
import common as c

FOLDER = "cards"
LONG, NEAR, FAR, RIVET, HOLE, MARGIN, PITCH = 170, 38, 54, 11, 4.0, 10, 64
FAN, OPEN, PACK = 20, 4, 115
WORDS = ("Thở", "Ngồi", "Xoay", "Nằm", "Đứng", "Cúi", "Đi", "Chậm", "Mở", "Chỉnh")
COVER = ((141, "Thẻ", 19, "display"), (124.5, "Xòe", 19, "display"),            # the name, then the amount smaller and apart
         (108, "10 thẻ", 10, "text"), (96.5, "1 kẹp", 10, "text"))


def shape(r=3):
    """A card in its own frame: x from the rivet towards the far end, y across."""
    a, b = NEAR / 2, FAR / 2
    return Polygon([(-RIVET, -a), (LONG - RIVET, -b), (LONG - RIVET, b), (-RIVET, a)]).buffer(-r).buffer(r, 6)


def arc(angle):
    """The part of one quarter stroke that lies on the card standing at `angle` when four cards are open."""
    ink = brush(140, 50, 55, strands=22, seed=14, first=.03, tail=.85, ink=.36, gap=.5, rough=.004)
    low = PACK - FAN * OPEN - 10

    def place(t, u):
        r, a = 94 - u, radians(low + degrees(t / 69) - angle)
        return r * cos(a), -r * sin(a)
    out = []
    for part in getattr(ink, "geoms", [ink]):
        rings = [[place(*q) for q in ring.segmentize(1.5).coords] for ring in (part.exterior, *part.interiors)]
        out.append(Polygon(rings[0], rings[1:]).buffer(0).intersection(shape().buffer(3.2, join_style="mitre")))
    return out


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
    angles = {name: PACK - FAN * (OPEN - n) for n, name in enumerate(names[:OPEN])} | {"cover": PACK}
    for n, name in enumerate(names):
        if name in angles:
            for piece in arc(angles[name]):
                for part in getattr(piece, "geoms", [piece]):
                    if part.geom_type == "Polygon" and not part.is_empty:
                        ring = lambda r: [on(n, x, y) for x, y in r.coords]
                        parts.append((n, Polygon(ring(part.exterior), [ring(r) for r in part.interiors])))
        if name == "cover":
            items += [c.words(name, corner(n), *on(n, r, 0), [word], size_, face, align="middle") for r, word, size_, face in COVER]
        else:
            items.append(c.words(name, corner(n), *on(n, 130, 20.5), [WORDS[n]], 15.5, align="end"))
    items.append(c.mark("card-10", corner(9), on(9, 40, 0), 9))            # on the last card, inside the pack
    scenes = []
    for n, name in enumerate(names):
        inked = [(p, c.INK) for m, p in parts if m == n]
        if inked:
            scenes.append(c.scene(FOLDER, name, inked, page, corner(n), [name]))
    c.layout(FOLDER, "cards", [{"panels": names, "colour": "mist-pale"}], scenes, items)
    (c.HERE / FOLDER / "cards.json").write_text(json.dumps({"words": list(WORDS), "drafts": list(WORDS[4:]), "names": names,
                                                            "page": page, "rivets": [seat(n) for n in range(len(names))],
                                                            "outline": list(shape().exterior.coords)[:-1]}, ensure_ascii=False) + "\n",
                                                encoding="utf-8")
    c.record([c.surface("cards", "Thẻ Xòe: mười thẻ và bìa", FOLDER, "cards", size, 8)])


if __name__ == "__main__":
    main()
