"""Quạt Hôm Nay: the leaf that a workshop folds and glues on ribs, and the flat sleeve it slides out of.

Run with design_os_brand importable: python source/paper_fan.py
Leaf: 29 pleats of 5 degrees. Pleat 0 is the one that opens first and is glued under a guard, pleat 28 lies on the other one: nothing is
printed there that must be seen. The seal signs the sentence on pleat 1, the first that stays in sight. source/check_seal.py looks after it.
Sleeve: mouth at the top of the sheet. Lying with the mouth to the left it reads left to right, the seam fin on the far side.
"""
import json
from math import radians

from shapely.geometry import LineString, box
from shapely.ops import unary_union

import brush as b
import common as c

PIVOT, OUTER, INNER, PLEATS, TURN = (210.76, 220), 200, 90, 29, 5.0
RIGHT = 90 - PLEATS * TURN / 2
IN, UP, BEGIN, WET, DRY, WORD_R = 99, 175, .4, 6.5, 28.6, 182.5
SL, FACE, SIDE, FIN, EDGE, DIP = 216, 26.5, 22.5, 13, 14, 8
NAME_WIDE = 74
# the two bamboo guards on the flat leaf: degrees from the outer edge of their pleat to their middle, and how wide they are along the radius
GUARDS = {"near": {"middle": 1.6, "at": [-9, 0, 30, 70, 120, 170, 203], "wide": [7.4, 8.6, 9.0, 10.4, 11.8, 13.4, 15.0]},
          "far": {"middle": 2.5, "at": [-9, 0, 30, 70, 120, 170, 203], "wide": [7.4, 8.6, 9.6, 11.2, 13.0, 14.8, 16.2]}}


def spot(radius, degrees):
    x, y = c.at(radius, degrees, *PIVOT)
    return round(x, 3), round(y, 3)


def leaf_ink(seed):
    """The stroke, drawn flat and then laid round the pivot: t runs along the leaf from the first pleat, u from the outer arc inwards.
    Where the ink is solid a hair of ground stays free on each fold; the dry hairs cross the folds."""
    mm = radians(TURN) * (IN + UP) / 2
    flat = b.brush((DRY - BEGIN) * mm, UP - IN, (WET - BEGIN) * mm, seed=seed, fine=.42, dry=.7, grain=1.6)
    round_it = b.bent(flat, lambda t, u: spot(UP - u, RIGHT + TURN * (BEGIN + t / mm)))
    folds = [[spot(INNER, RIGHT + TURN * p), spot(OUTER, RIGHT + TURN * p)] for p in range(1, PLEATS)]
    return b.settle(b.slots(round_it, folds, gap=.66), ink=.24, gap=.56)


def word_size(words):
    widest = max(c.width_of(w, 10, c.DISPLAY) for w in words)
    return min(7.0, 10 * (radians(TURN) * WORD_R - 2 * 1.1) / widest)


def leaf(folder, name, colour, sentence, seed):
    ends = [RIGHT + TURN * k for k in range(PLEATS + 1)]
    fine = [RIGHT + TURN * PLEATS * k / 232 for k in range(233)]
    cut = [spot(OUTER, a) for a in fine] + [spot(INNER, a) for a in fine[::-1]]
    size = c.form(c.HERE / folder / f"{name}-dieline.svg", 421.5, 240, {"front": spot(145, 90)}, cut,
                  pleat=[[spot(INNER, a), spot(OUTER, a)] for a in ends[1:-1]])
    corner = (min(p[0] for p in cut), min(p[1] for p in cut))
    said = sentence.split()
    items = []
    for k, word in enumerate(said):                       # one word on one pleat; the seal opens first, then the last word
        a = RIGHT + TURN * (len(said) - k + 1.5)
        x, y = spot(WORD_R, a)
        items.append(c.words("front", corner, x, y, [word], word_size(said), turn=90 - a, align="middle"))
    middle = RIGHT + TURN * 1.5
    items.append(c.mark("front", corner, spot(186, middle), 8, turn=90 - middle))
    scenes = [c.scene(folder, name, [(leaf_ink(seed), c.INK)], (421.5, 240), corner, ["front"])]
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
    # the stroke runs only along the fin: wet at the foot, dry at the mouth, where the peg parks. It runs on into the bleed.
    run = b.brush(SL - 5, FIN + 3.6, 40, seed=8, fine=.36, dry=.6, grain=1.7)
    stroke = b.settle(b.bent(run, lambda t, u: (x6 + 3.8 - u, foot + 4 - t)).intersection(box(x5, top, x6 + 3.8, foot + 3.4)), ink=.24, gap=.56)
    fin_outer = LineString([(x6, top - 3.4), (x6, foot + 3.4)])
    stroke = unary_union([stroke, fin_outer.buffer(3.3, cap_style=2).intersection(box(x6 - 3.35, top - 3.4, x6 + 3.35, foot + 3.4))])
    front = (x4, top)
    items = [c.words("front", front, x4 + 7.2, top + 12, [title], 15.5, turn=90),
             c.words("front", front, x4 + 15.6, top + 17 + c.width_of(title, 15.5, c.DISPLAY), list(amount), 9, "text", turn=90,
                     leading=1.02),
             c.mark("back", (x2, top), ((x2 + x3) / 2, (top + foot) / 2 - 20), NAME_WIDE, turn=90, high=c.NAME),
             c.contact_back("back", (x2, top), x2 + 14.5, top + foot - 72, turn=90, size=2.45)]
    # the back stays bare board: the small logo needs plain paper, a ground of several inks would fill its narrowest gaps
    bare = c.scene(folder, f"{name}-bare", [(box(x2, top - 3.4, x3, foot + 3.4), c.PAPER)], page, (x2, top), ["back"])
    panels = ["fin-back", "side-b", "back", "side-a", "front", "fin", "base", "base-tuck", "bottom-a", "bottom-b"]
    scenes = [bare, c.scene(folder, name, [(stroke, c.INK)], page, (x5, top), ["fin"])]
    c.layout(folder, name, [{"panels": panels, "colour": colour}], scenes, items)
    return size


def poses(folder, name, ident):
    """Shut into its tube and lying flat: fin on the table side of the front face, mouth at the far end of the sheet's top."""
    folds = {"side-a": 90, "back": 90, "side-b": 90, "fin-back": -90, "fin": 0, "base": 90, "base-tuck": 94,
             "bottom-a": 90.5, "bottom-b": 90.5}
    pose = {"name": "lying",                               # the glued back ply of the fin lies exactly under the front one, so it is left out
            "through": [[f"{ident}:side-a", f"{ident}:base-tuck"], [f"{ident}:side-b", f"{ident}:base-tuck"]],
            "packs": [{"surface": ident, "root": "front", "at": [-FACE / 2, 0, SIDE], "across": [1, 0, 0], "down": [0, -1, 0], "folds": folds, "hide": ["fin-back"]}]}
    turned = {**pose, "name": "back up", "packs": [{**pose["packs"][0], "at": [FACE / 2, 0, .5], "across": [-1, 0, 0], "hide": ["fin"]}]}
    (c.HERE / folder / f"{name}.json").write_text(json.dumps({"poses": [pose, turned]}, ensure_ascii=False) + "\n", encoding="utf-8")
    return f"{folder}/{name}.json"


def build(folder="fan", ids=("fan-leaf", "fan-sleeve"), colour="mist", sentence="Mở tới chỗ hôm nay còn dễ chịu",
          title="Quạt Hôm Nay", amount=("1 quạt", "1 kẹp"), seed=8):
    big = leaf(folder, "leaf", colour, sentence, seed)
    tube = sleeve(folder, "sleeve", colour, title, amount)
    pose = poses(folder, "sleeve-pose", ids[1])
    (c.HERE / "fan/guards.json").write_text(json.dumps(GUARDS) + "\n", encoding="utf-8")
    c.record([c.surface(ids[0], f"Lá quạt giấy 21 cm, {title}", folder, "leaf", big, 8),
              c.surface(ids[1], f"Bao giấy đựng {title}", folder, "sleeve", tube, NAME_WIDE, pose, "small")])


if __name__ == "__main__":
    build()
