"""Quạt Hôm Nay: the leaf that a workshop folds and glues on ribs, and the flat sleeve it slides out of.

Run with design_os_brand importable: python source/paper_fan.py
Leaf: 29 pleats of 5 degrees. Pleat 0 is the one that opens first and is glued under a guard.
Sleeve: mouth at the top of the sheet. Lying with the mouth to the left it reads left to right, the seam fin on the far side.
"""
import json
from math import radians

from shapely.affinity import translate
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from brush import brush
import common as c

PIVOT, OUTER, INNER, PLEATS, TURN = (210.76, 220), 200, 90, 29, 5.0
RIGHT = 90 - PLEATS * TURN / 2
IN, UP, BEGIN, WET, DRY, WORD_R = 99, 175, .4, 6.5, 28.6, 182.5
SL, FACE, SIDE, FIN, EDGE, DIP = 216, 26.5, 22.5, 13, 14, 8


def spot(radius, degrees):
    x, y = c.at(radius, degrees, *PIVOT)
    return round(x, 3), round(y, 3)


def leaf_ink(seed=11):
    """The stroke unrolled: t along the leaf from the first pleat, u from the outer arc inwards. A hair of ground at each fold."""
    mm = radians(TURN) * (IN + UP) / 2
    ink = brush((DRY - BEGIN) * mm, UP - IN, (WET - BEGIN) * mm, strands=33, seed=seed, first=.02, tail=1.8, ink=.36, gap=.55,
                rough=.006, skips=2)
    for p in range(1, PLEATS):
        ink = ink.difference(box((p - BEGIN) * mm - .42, -1, (p - BEGIN) * mm + .42, 99))
    return ink, mm


def on_leaf(ink, mm):
    place = lambda t, u: spot(UP - u, RIGHT + TURN * (BEGIN + t / mm))
    out = []
    for part in getattr(ink, "geoms", [ink]):
        rings = [[place(*q) for q in r.segmentize(1.5).coords] for r in (part.exterior, *part.interiors)]
        out.append(Polygon(rings[0], rings[1:]).buffer(0))
    return unary_union(out)


def word_size(words):
    widest = max(c.width_of(w, 10, c.DISPLAY) for w in words)
    return min(7.0, 10 * (radians(TURN) * WORD_R - 2 * 1.1) / widest)


def leaf(folder, name, colour, sentence):
    ends = [RIGHT + TURN * k for k in range(PLEATS + 1)]
    fine = [RIGHT + TURN * PLEATS * k / 232 for k in range(233)]
    cut = [spot(OUTER, a) for a in fine] + [spot(INNER, a) for a in fine[::-1]]
    size = c.form(c.HERE / folder / f"{name}-dieline.svg", 421.5, 240, {"front": spot(145, 90)}, cut,
                  pleat=[[spot(INNER, a), spot(OUTER, a)] for a in ends[1:-1]])
    corner = (min(p[0] for p in cut), min(p[1] for p in cut))
    said = sentence.split()
    items = []
    for k, word in enumerate(said):                       # one word on one pleat; the last word opens first
        a = RIGHT + TURN * (len(said) - k + .5)
        x, y = spot(WORD_R, a)
        items.append(c.words("front", corner, x, y, [word], word_size(said), turn=90 - a, align="middle"))
    middle = RIGHT + TURN * .5
    items.append(c.mark("front", corner, spot(186, middle), 8, turn=90 - middle))
    scenes = [c.scene(folder, name, [(on_leaf(*leaf_ink()), c.INK)], (421.5, 240), corner, ["front"])]
    c.layout(folder, name, [{"panels": ["front"], "colour": colour}], scenes, items)
    return size


def sleeve(folder, name, colour, title, amount):
    widths = [("fin-back", FIN), ("side-b", SIDE), ("back", FACE), ("side-a", SIDE), ("front", FACE), ("fin", FIN)]
    x = [20.0]
    for _, w in widths:
        x.append(round(x[-1] + w, 3))
    x0, x1, x2, x3, x4, x5, x6 = x
    top, foot, mid = 20, 20 + SL, (x4 + x5) / 2
    dip = [(mid - DIP * c.at(1, a)[0], top + DIP * abs(c.at(1, a)[1])) for a in range(0, 181, 10)]
    cut = [(x0, top + 1), (x0 + 1, top), (x4, top), *dip, (x5, top), (x6 - 1, top), (x6, top + 1),
           (x6, foot - 1), (x6 - 1, foot), (x5, foot), (x5 - .5, foot + SIDE), (x5 - 3, foot + SIDE + EDGE), (x4 + 3, foot + SIDE + EDGE),
           (x4 + .5, foot + SIDE), (x4, foot), (x4 - 1.5, foot + 15), (x3 + 1.5, foot + 15), (x3, foot), (x2, foot), (x2 - 1.5, foot + 15),
           (x1 + 1.5, foot + 15), (x1, foot), (x0 + 1, foot), (x0, foot - 1)]
    crease = [[(p, top), (p, foot)] for p in (x1, x2, x3, x4, x5)]
    crease += [[(x4 + .5, foot + SIDE), (x5 - .5, foot + SIDE)], [(x4, foot), (x5, foot)], [(x3, foot), (x4, foot)], [(x1, foot), (x2, foot)]]
    names = {n: ((x[i] + x[i + 1]) / 2, 120) for i, (n, _) in enumerate(widths)}
    names |= {"base": (mid, foot + 8), "base-tuck": (mid, foot + SIDE + 6), "bottom-a": ((x3 + x4) / 2, foot + 7),
              "bottom-b": ((x1 + x2) / 2, foot + 7)}
    page = (x6 + 20, foot + SIDE + EDGE + 20)
    size = c.form(c.HERE / folder / f"{name}-dieline.svg", *page, names, cut, crease,
                  glue=[[(x0 + 4, top + 8), (x0 + 4, foot - 8)]])
    # the stroke runs only along the fin: wet at the foot, dry at the mouth, where the peg parks
    ink = brush(SL - 9, FIN - .2, 44, strands=9, seed=7, first=.10, tail=.8, ink=.36, gap=.5, rough=.004, skips=2)
    wet = brush(SL - 9, FIN + 3.8, 44, strands=12, seed=7, first=.10, tail=.8, ink=.36, gap=.5, rough=.004, skips=2)
    def turned(shape, wide):                              # t from the foot upwards, u from the outer edge of the fin inwards
        return unary_union([Polygon([(x6 + wide - u, foot + .5 - t) for t, u in p.exterior.coords],
                                    [[(x6 + wide - u, foot + .5 - t) for t, u in r.coords] for r in p.interiors]).buffer(0)
                            for p in getattr(shape, "geoms", [shape])])
    stroke = turned(ink, 0).union(turned(wet, 3.8).intersection(box(x6 - .3, top, x6 + 4, foot + 6)))     # runs on into the bleed
    front = (x4, top)
    items = [c.words("front", front, x4 + 7.2, top + 12, [title], 15.5, turn=90),
             c.words("front", front, x4 + 15.6, top + 17 + c.width_of(title, 15.5, c.DISPLAY), list(amount), 9, "text", turn=90,
                     leading=1.02),
             c.mark("back", (x2, top), ((x2 + x3) / 2, foot - 14), 9, turn=90)]
    panels = ["fin-back", "side-b", "back", "side-a", "front", "fin", "base", "base-tuck", "bottom-a", "bottom-b"]
    scenes = [c.scene(folder, name, [(stroke, c.INK)], page, (x5, top), ["fin"])]
    c.layout(folder, name, [{"panels": panels, "colour": colour}], scenes, items)
    return size


def poses(folder, name, ident):
    """Shut into its tube and lying flat: fin on the table side of the front face, mouth at the far end of the sheet's top."""
    folds = {"side-a": 90, "back": 90, "side-b": 90, "fin-back": -90, "fin": 0, "base": 90, "base-tuck": 94,
             "bottom-a": 90.5, "bottom-b": 90.5}
    pose = {"name": "lying",                               # the glued back ply of the fin lies exactly under the front one, so it is left out
            "through": [[f"{ident}:side-a", f"{ident}:base-tuck"], [f"{ident}:side-b", f"{ident}:base-tuck"]],
            "packs": [{"surface": ident, "root": "front", "at": [-13.25, 0, 22.5], "across": [1, 0, 0], "down": [0, -1, 0], "folds": folds, "hide": ["fin-back"]}]}
    (c.HERE / folder / f"{name}.json").write_text(json.dumps({"poses": [pose]}, ensure_ascii=False) + "\n", encoding="utf-8")
    return f"{folder}/{name}.json"


def build(folder="fan", ids=("fan-leaf", "fan-sleeve"), colour="mist", sentence="Mở tới chỗ hôm nay còn dễ chịu",
          title="Quạt Hôm Nay", amount=("1 quạt", "1 kẹp")):
    big = leaf(folder, "leaf", colour, sentence)
    tube = sleeve(folder, "sleeve", colour, title, amount)
    pose = poses(folder, "sleeve-pose", ids[1])
    c.record([c.surface(ids[0], f"Lá quạt giấy 21 cm, {title}", folder, "leaf", big, 8),
              c.surface(ids[1], f"Bao giấy đựng {title}", folder, "sleeve", tube, 9, pose)])


if __name__ == "__main__":
    build()
