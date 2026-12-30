"""The brush stroke of every piece, against the limits of its press. The tool checks letters and marks, not drawn shapes.

Run: python source/check_strokes.py [--prove]
Read from the finished files, not from the scripts that drew them. A hair or a gap may run out to a point: thinner than the limit, but only for
a short way. A long thin line or a long narrow gap is a fault: on a press the first breaks up and the second fills in.
"""
import re
import sys
from pathlib import Path

from shapely.geometry import LineString
from shapely.ops import unary_union

from design_os_brand import svg

HERE = Path(__file__).resolve().parents[1]
INK, POINT = "#1c232b", 10.0                    # a point may be this many times as long as the limit is wide
OFFSET = .1524, .5291                           # mm: ink line; gap where the ground is a tint of several inks
FILES = {"fan/leaf-artwork.svg": OFFSET, "fan/sleeve-artwork.svg": OFFSET, "fan-slow/leaf-artwork.svg": OFFSET, "fan-slow/sleeve-artwork.svg": OFFSET,
         "letter/letter-back-artwork.svg": OFFSET, "pull/card-artwork.svg": OFFSET, "cards/cards-artwork.svg": OFFSET,
         "strap/strap-front.svg": (.4, .8), "strap/strap-back.svg": (.4, .8),                          # screen print on webbing, our own guess
         "goi/strip-a.svg": (.8, 1.2), "goi/strip-b.svg": (.8, 1.2), "goi/strip-c.svg": (.8, 1.2)}      # screen print on canvas, our own guess


def stroke(file):
    """Every ink shape that is not a letter or a mark."""
    text = re.sub(r'<g id="mark-.*?</g>', "", file.read_text(encoding="utf-8"), flags=re.S)
    paths = [m for m in re.findall(r"<path[^>]*>", text) if f'fill="{INK}"' in m and "transform" not in m and "data-text" not in m]
    drawn = "".join(p if p.endswith("/>") else p[:-1] + "/>" for p in paths)
    return unary_union([s.area for s in svg.read_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9">{drawn}</svg>').shapes])


def longest(area, wide):
    """How far the thinnest places run: the longest piece that a round tool of this width cannot reach."""
    left = area.difference(area.buffer(-wide / 2, 8).buffer(wide / 2 + .004, 8))
    best = 0.0
    for piece in getattr(left, "geoms", [left]):
        if piece.area > wide * wide * .05:
            x, y = piece.minimum_rotated_rectangle.exterior.coords.xy
            best = max(best, *(((x[k] - x[k + 1]) ** 2 + (y[k] - y[k + 1]) ** 2) ** .5 for k in (0, 1)))
    return best


def faults(name, area):
    line, gap = FILES[name]
    around = area.envelope.buffer(12 * gap).difference(area)
    found = [(what, limit, longest(part, limit)) for what, limit, part in (("line", line, area), ("gap", gap, around))]
    return [f"{name}: a {what} under {limit:g} mm runs on for {far:.1f} mm" for what, limit, far in found if far > POINT * limit], found


if __name__ == "__main__":
    if "--prove" in sys.argv:
        name = "fan/leaf-artwork.svg"
        area, (line, gap) = stroke(HERE / name), FILES[name]
        a, b, c, d = area.bounds
        thin = LineString([(a - 30, d + 5), (a - 5, d + 5)]).buffer(line * .3, cap_style="flat")
        wide = LineString([(a - 30, d + 12), (a - 5, d + 12)]).buffer(3, cap_style="flat").difference(
            LineString([(a - 31, d + 12), (a - 4, d + 12)]).buffer(gap * .3, cap_style="flat"))
        got = faults(name, unary_union([area, thin, wide]))[0]
        print("planted:", *got, sep="\n  ")
        raise SystemExit(0 if len(got) == 2 and not faults(name, area)[0] else 1)
    wrong = []
    for name in FILES:
        bad, found = faults(name, stroke(HERE / name))
        wrong += bad
        print(f"{name}: longest point under the limit: " + ", ".join(f"{what} {far:.1f} mm (may be {POINT * limit:.1f})" for what, limit, far in found))
    print(*(wrong or ["every stroke holds"]), sep="\n")
    raise SystemExit(1 if wrong else 0)
