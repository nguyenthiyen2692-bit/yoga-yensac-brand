"""What people see on a screen: avatar, cover, three posts and the frame of the live class. One unit is 10 pixels, y runs down.

    python source/screens.py [FOLDER]        writes screen/ in the brand folder, or the folder named

One brush stroke sweeps up from the lower right corner and runs dry. Each post stops at another place, and the red peg closes on its last
hair there: the longest stroke is not the best one. The peg is the wooden peg of the range seen from the side, from its making drawing.
"""
import json
import subprocess
import sys
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import common as c
import brush as b
from draw import name
from design_os_brand import compose, svg as reader, typeface

MADE = json.loads((c.HERE / "peg/peg.json").read_text(encoding="utf-8"))
POSTS = {"post-1": (("Thở cho", "dịu lại"), "Chậm lại một nhịp, rồi mới làm tiếp."),
         "post-2": (("Chỉnh dáng từ", "việc hằng ngày"), "Cách ngồi, cách đứng, cách cúi nhặt đồ."),
         "post-3": (("Đều đặn,", "không ép mình"), "Đều hơn một chút. Không cần sâu hơn.")}
LINE, LESSON = "Mở tới đâu, vừa tới đó.", "Thở cho dịu lại"


class Picture:
    def __init__(self, wide, high, ground):
        self.wide, self.high, self.ground, self.out = wide, high, ground, []

    def draw(self, shape, ink, solid=1.0):
        seen = shape.intersection(box(0, 0, self.wide, self.high))
        if not seen.is_empty:
            self.out.append(f'<path d="{compose.path_of(seen.simplify(.01))}" fill="{ink}"' + (f' fill-opacity="{solid:g}"' if solid < 1 else "") + "/>")

    def say(self, words, x, y, size, face=c.DISPLAY, ink=c.INK):
        self.out.append(f'<path transform="translate({x:g} {y:g})" d="{typeface.outline(face, words, size).d}" fill="{ink}"/>')

    def save(self, file):
        ground = f'<path d="M0 0H{self.wide:g}V{self.high:g}H0Z" fill="{self.ground}"/>' if self.ground else ""
        file.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.wide:g} {self.high:g}" width="{self.wide * 10:g}" height="{self.high * 10:g}">'
                        f'{ground}{"".join(self.out)}</svg>\n', encoding="utf-8")
        subprocess.run(["rsvg-convert", str(file), "-o", str(file.with_suffix(".png"))], check=True)


def stroke(long, wide, wet, seed):
    """The brush of the printed pieces, with the finer edge a screen can show. It runs furthest along u = 0."""
    return b.brush(long, wide, wet, seed=seed, fine=.24 * (wide / 28) ** .5, dot=.08, dry=.65, lean=.15, grain=1.65, edge=.3)


def sweep(middle, inner, outer, start, stop, wet, seed=4):
    """The stroke on a ring: from `start` to `stop` degrees round the middle, solid for the share `wet`. Angles run against the clock.
    It runs furthest along the outer edge, where the peg holds it."""
    radius = (inner + outer) / 2
    long = radians(stop - start) * radius
    ring = b.bent(stroke(long, outer - inner, long * wet, seed), lambda t, u: c.at(outer - u, start + degrees(t / radius), *middle), .8)
    return b.settle(ring, ink=.13, gap=.2)


def peg(page, tip, turn, k, grip=.8):
    """The peg from the side, 50 mm long: its jaws close at `tip`, its handles run away from there at `turn` degrees."""
    hinge = MADE["spring"]["from_tip"]
    swing = asin(grip / 2 / hinge)                          # the legs turn round the middle of the spring

    def side(u, v, way):
        return hinge - (u + hinge) * cos(swing) + v * sin(swing), way * (v * cos(swing) + (u + hinge) * sin(swing))
    put = lambda s: affinity.translate(affinity.scale(affinity.rotate(s, -turn, origin=(0, 0)), k, k, origin=(0, 0)), *tip)
    legs = [Polygon([side(u, v, way) for u, v in MADE["leg"]]).buffer(-.45).buffer(.45) for way in (1, -1)]
    r, thick = MADE["spring"]["coil_radius"], MADE["spring"]["wire"] / 2 + .12
    coil = Point(hinge, 0).buffer(r + thick, 48).difference(Point(hinge, 0).buffer(r - thick, 48))
    arms = [LineString([(hinge - r * cos(pi * .62), way * r * sin(pi * .62)), (15.2, way * 6.9)]).buffer(thick) for way in (1, -1)]
    page.draw(put(unary_union(legs)), c.SEAL)
    page.draw(put(unary_union([coil, *arms])), c.PAPER)


def clipped(page, swept, middle, outer, k, ink):
    """Draw the stroke, and the peg on the hair that ran furthest near the outer edge: it goes on in the direction of the stroke, with the
    end of the hair between its jaws. Specks beyond the jaws are left out."""
    seen = lambda p: [(degrees(atan2(middle[1] - y, x - middle[0])), hypot(x - middle[0], middle[1] - y)) for x, y in p.exterior.coords]
    parts = [(p, seen(p)) for p in b.parts_of(swept).geoms]
    ends = [(max(spots), spots) for p, spots in parts if max(spots)[0] - min(spots)[0] > 7 and max(spots)[1] > outer - 9]
    (end, _), hair = max(ends, key=lambda e: e[0])
    last = [r for a, r in hair if a > end - .8]
    r = sum(last) / len(last)
    page.draw(unary_union([p for p, spots in parts if min(spots)[0] < end - 3]), ink)
    back = end - degrees(4 * k / r)
    peg(page, c.at(r, back, *middle), back + 90, k)


def post(rows, line, ground, ink, stop, wet, seed):
    page = Picture(108, 135, ground)
    middle, inner, outer = (48, 166), 72, 100
    swept = sweep(middle, inner, outer, 14, stop, wet, seed)
    clipped(page, swept, middle, outer, .62, ink)
    for k, row in enumerate(rows):
        page.say(row, 8, 19 + 12.4 * k, 13.4, ink=ink)
    page.say(line, 8.2, 19 + 12.4 * len(rows) - 3.2, 3.8, c.TEXT, ink)
    return page


def avatar():
    """The seal where the stroke stops, on the dark ground: it still reads at 40 pixels."""
    page = Picture(80, 80, c.INK)
    page.draw(sweep((52, 92), 30, 70, -4, 118, .5, 7), c.MIST)
    letters = unary_union([s.area for s in reader.read(c.HERE / "mark/seal.svg").shapes])
    square = Polygon(max(getattr(letters, "geoms", [letters]), key=lambda p: Polygon(p.exterior).area).exterior)
    k = 27 / (square.bounds[2] - square.bounds[0])
    put = lambda s: affinity.translate(affinity.scale(affinity.translate(s, -square.centroid.x, -square.centroid.y), k, k, origin=(0, 0)), 27, 31)
    page.draw(put(square).buffer(1.6), c.INK)
    page.draw(put(square), c.PAPER)
    page.draw(put(letters), c.SEAL)
    return page


def cover():
    """164 by 62.4. Phones cut the sides, so the words stay inside the middle 123."""
    page = Picture(164, 62.4, c.MIST)
    middle, inner, outer = (118, 108), 70, 96
    swept = sweep(middle, inner, outer, 22, 101, .5, 7)
    clipped(page, swept, middle, outer, .5, c.INK)
    words, dot = name(["Yoga Đúng", "Biên Độ"], 11.4, 10.8)
    move = 23 - words.bounds[0], 14.6 - words.bounds[1]
    page.draw(affinity.translate(words, *move), c.INK)
    page.draw(affinity.translate(dot, *move), c.SEAL)
    page.say(LINE, 23.2, 46, 3.9, c.TEXT)
    return page


def frame(lesson):
    """192 by 108 with a clear window for the camera."""
    page, window = Picture(192, 108, None), box(2.8, 2.8, 189.2, 94.4).buffer(-1.8).buffer(1.8)
    page.draw(box(0, 0, 192, 108).difference(window), c.MIST)
    bar = b.settle(affinity.translate(affinity.scale(stroke(66, 6.4, 24, 9), -1, 1, origin=(0, 0)), 128, 98.2), ink=.1, gap=.14)
    hairs = [p for p in b.parts_of(bar).geoms if p.bounds[2] - p.bounds[0] > 6]
    hair = min(hairs, key=lambda p: p.bounds[0])
    left = hair.bounds[0]
    page.draw(unary_union([p for p in b.parts_of(bar).geoms if p.bounds[0] > left - .01]), c.INK)
    ends = [y for x, y in hair.exterior.coords if x < left + 1]
    peg(page, (left + 1.2, sum(ends) / len(ends)), 180, .3)
    words, dot = name(["Yoga Đúng Biên Độ"], 4.6, 4.6)
    move = 3 - words.bounds[0], 98.6 - words.bounds[1]
    page.draw(affinity.translate(words, *move), c.INK)
    page.draw(affinity.translate(dot, *move), c.SEAL)
    page.say(lesson, 189.2 - typeface.outline(c.TEXT, lesson, 3.4).width, 102.7, 3.4, c.TEXT)
    return page


def main(folder):
    folder.mkdir(exist_ok=True)
    pages = {"post-1": post(*POSTS["post-1"], c.PEACH, c.INK, 84, .45, 14),
             "post-2": post(*POSTS["post-2"], c.MIST, c.INK, 104, .42, 7),
             "post-3": post(*POSTS["post-3"], c.INK, c.PAPER, 94, .42, 2)}
    pages |= {"avatar": avatar(), "cover": cover(), "live-frame": frame(LESSON)}
    for name, page in pages.items():
        page.save(folder / f"{name}.svg")
        print("wrote", name)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else c.HERE / "screen")
