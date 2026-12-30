"""Is the seal in sight when the object is used? On the first leaf it was printed on the pleat that the bamboo guard covers.

Run: python source/check_seal.py [--prove]
Read from the finished artwork and from the studio scenes, not from the scripts that placed it. On a fan leaf the seal may not lie under a
guard or on a pleat that stays folded in any scene, and keeps clear of folds and words. On the letter it may not lie on a panel that stays folded.
"""
import json
import re
import sys
from math import cos, radians, sin
from pathlib import Path

from shapely.affinity import affine_transform, rotate, translate
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import common as c
import paper_fan as fan
import thu
from design_os_brand import svg

FREE = 1.0                                               # mm between the seal and a fold, a word or a guard
LEAVES = {"fan-leaf": "fan/leaf-artwork.svg", "fan-slow-leaf": "fan-slow/leaf-artwork.svg"}


def moved(area, how):
    """The shape after an SVG transform made of translate, rotate and scale."""
    for name, values in reversed(re.findall(r"(\w+)\(([^)]*)\)", how)):
        v = [float(x) for x in values.replace(",", " ").split()]
        if name == "scale":
            area = affine_transform(area, [v[0], 0, 0, v[-1], 0, 0])
        else:
            area = translate(area, *v) if name == "translate" else rotate(area, v[0], origin=(0, 0))
    return area


def read(file):
    """The seals and the words of a finished sheet, in page millimetres."""
    text, area = (c.HERE / file).read_text(encoding="utf-8"), lambda paths: unary_union([s.area for s in svg.read_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9">{paths}</svg>').shapes])
    seals = [moved(area(body), how) for how, body in re.findall(r'<g id="mark-\d+" transform="([^"]*)">(.*?)</g>', text, re.S)]
    words = [moved(area(f'<path d="{d}" fill="#000000"/>'), how)
             for d, how in re.findall(r'<path d="([^"]*)" transform="([^"]*)"[^>]*data-text=', text)]
    return seals, words


def pleats(first, last):
    """The sector from fold line `first` to fold line `last` of the flat leaf."""
    turn = [fan.RIGHT + fan.TURN * (first + (last - first) * k / 40) for k in range(41)]
    return Polygon([fan.spot(fan.OUTER, a) for a in turn] + [fan.spot(fan.INNER, a) for a in turn[::-1]])


def guard(which):
    """The bamboo stick as it lies over its pleat."""
    one = json.loads((c.HERE / "fan/guards.json").read_text(encoding="utf-8"))[which]
    a = fan.RIGHT + (0 if which == "near" else fan.TURN * (fan.PLEATS - 1)) + one["middle"]
    side = lambda way: [(fan.spot(r, a)[0] + way * w / 2 * sin(radians(a)), fan.spot(r, a)[1] + way * w / 2 * cos(radians(a))) for r, w in zip(one["at"], one["wide"])]
    return Polygon(side(1) + side(-1)[::-1])


def opened(key, value, count):
    """The fewest pleats that lie open in any studio scene with this piece."""
    items = [i for f in sorted((c.HERE / "stage").glob("*.json")) for i in json.loads(f.read_text(encoding="utf-8"))["items"]]
    return min(i[count] for i in items if i.get(key) == value and i.get(count))


def leaf_faults(seals, words, least):
    out = [] if seals else ["no seal"]
    hidden = {"under the near guard": unary_union([pleats(0, 1), guard("near")]), "under the far guard": unary_union([pleats(fan.PLEATS - 1, fan.PLEATS), guard("far")]),
              f"on a pleat that stays folded when {least} are open": pleats(least, fan.PLEATS)}
    folds = unary_union([LineString([fan.spot(fan.INNER, a), fan.spot(fan.OUTER, a)]) for a in (fan.RIGHT + fan.TURN * k for k in range(fan.PLEATS + 1))])
    for seal in seals:
        out += [f"the seal lies {where}" for where, area in hidden.items() if seal.distance(area) < (FREE if "guard" in where else .01)]
        out += ["the seal touches a fold"] if seal.distance(folds) < FREE else []
        out += ["the seal touches a word"] if words and seal.distance(unary_union(words)) < FREE else []
    return out


def letter_faults(seals, shown):
    """Seen from the back, panel 0 is at the right of the sheet and opens first."""
    sight = box(thu.MARGIN + thu.WIDE - shown * thu.PANEL, thu.MARGIN, thu.MARGIN + thu.WIDE, thu.MARGIN + thu.HIGH)
    folds = [thu.MARGIN + k * thu.PANEL for k in range(thu.PANELS + 1)]
    out = [] if seals else ["no seal"]
    for seal in seals:
        out += [] if sight.contains(seal) else [f"the seal lies on a panel that stays folded when {shown} are open"]
        out += ["the seal touches a fold"] if any(seal.bounds[0] - FREE < x < seal.bounds[2] + FREE for x in folds) else []
    return out


def main():
    wrong, planted = [], []
    for ident, file in LEAVES.items():
        (seals, words), least = read(file), opened("leaf", ident, "opened")
        found = leaf_faults(seals, words, least)
        wrong += found
        print(f"{file}: {len(seals)} seal, {len(words)} words, {least} pleats open at least: {found or 'in sight'}")
        turned = lambda k: [rotate(s, -k * fan.TURN, origin=fan.PIVOT) for s in seals]                     # the same seal some pleats further
        planted += [(f"{ident}, {k:+} pleats", want, leaf_faults(turned(k), words, least)) for k, want in
                    ((-1, "near guard"), (fan.PLEATS - 2, "far guard"), (least, "stays folded"), (.5, "fold"), (1, "word"))]
    (seals, _), shown = read("letter/letter-back-artwork.svg"), opened("part", "fan", "open")
    found = letter_faults(seals, shown)
    wrong += found
    print(f"letter/letter-back-artwork.svg: {len(seals)} seal, {shown} panels open: {found or 'in sight'}")
    planted.append(("letter, last panel", "stays folded", letter_faults([translate(s, -(thu.PANELS - 1) * thu.PANEL, 0) for s in seals], shown)))
    if "--prove" in sys.argv:
        for what, want, got in planted:
            print("planted, caught:" if any(want in g for g in got) else "planted, MISSED:", what, got)
        raise SystemExit(0 if all(any(want in g for g in got) for _, want, got in planted) and not wrong else 1)
    raise SystemExit(1 if wrong else 0)


if __name__ == "__main__":
    main()
