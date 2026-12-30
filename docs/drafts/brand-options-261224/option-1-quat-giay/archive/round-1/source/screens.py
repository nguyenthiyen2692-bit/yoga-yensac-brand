"""What people see on a screen: avatar, cover, three posts and the frame of the live class. One unit is 10 pixels, y runs down.

    python source/screens.py [FOLDER]        writes screen/ in the brand folder, or the folder named

One brush stroke sweeps up from the lower right corner and runs dry. Each post stops at another place, and the red peg sits there: the longest
stroke is not the best one. The peg is the wooden peg of the range, seen from above.
"""
import subprocess
import sys
from math import atan2, degrees, hypot, radians
from pathlib import Path

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import common as c
from brush import brush
from draw import name
from design_os_brand import compose, svg as reader, typeface

RED_SHADE, WIRE = "#9d3020", "#8c8f90"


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


def sweep(middle, inner, outer, start, stop, wet, seed=4, strands=26, thin=.5):
    """The stroke on a ring: from `start` to `stop` degrees round the middle, solid for the share `wet`. Angles run against the clock."""
    radius = (inner + outer) / 2
    long = radians(stop - start) * radius
    ink = brush(long, outer - inner, long * wet, strands=strands, seed=seed, ink=thin, gap=thin * .9, first=.1, tail=1.0, rough=.02, even=True, skips=3)
    place = lambda t, u: c.at(inner + u, start + degrees(t / radius), *middle)

    def ring(points):
        out = []
        for (a, b), (d, e) in zip(points, points[1:]):
            n = max(1, int(((d - a) ** 2 + (e - b) ** 2) ** .5 / 1.2))
            out += [place(a + (d - a) * k / n, b + (e - b) * k / n) for k in range(n)]
        return out
    return unary_union([Polygon(ring(p.exterior.coords), [ring(r.coords) for r in p.interiors]).buffer(0) for p in getattr(ink, "geoms", [ink])])


def peg(page, tip, turn, k):
    """The peg from above, 50 x 14 mm: its jaw at `tip`, its handle away from it at `turn` degrees."""
    letters = unary_union([s.area for s in reader.read(c.HERE / "mark/seal.svg").shapes])
    square = Polygon(max(getattr(letters, "geoms", [letters]), key=lambda p: Polygon(p.exterior).area).exterior)
    cut = square.buffer(-.6).difference(letters)
    side = square.bounds[2] - square.bounds[0]
    cut = affinity.translate(affinity.scale(affinity.translate(cut, -square.centroid.x, -square.centroid.y), 9.4 / side, 9.4 / side, origin=(0, 0)), 37, 0)
    put = lambda s: affinity.translate(affinity.scale(affinity.rotate(s, -turn, origin=(0, 0)), k, k, origin=(0, 0)), *tip)
    body = Polygon([(0, -5.6), (3, -7), (50, -7), (50, 7), (3, 7), (0, 5.6)]).buffer(-1).buffer(1)
    page.draw(affinity.translate(put(body), 1.4 * k, 2.2 * k), c.INK, .22)
    page.draw(put(body), c.SEAL)
    page.draw(put(box(12.5, -7, 14.6, 7)), RED_SHADE)
    page.draw(put(unary_union([box(20.6, -7.6, 21.4, 7.6), box(20.6, -7.9, 27, -7.1), box(20.6, 7.1, 27, 7.9)]).buffer(.15)), WIRE)
    # letters stand upright on the wood when the handle points left
    page.draw(put(affinity.rotate(cut, 180 if 90 < turn % 360 < 270 else 0, origin=(37, 0))), c.PAPER)


def clipped(page, stroke, middle, outer, k):
    """The peg on the hair that ran furthest along the outer edge."""
    ends = [(degrees(atan2(middle[1] - y, x - middle[0])), hypot(x - middle[0], middle[1] - y)) for p in getattr(stroke, "geoms", [stroke]) for x, y in p.exterior.coords]
    turn, r = max((a % 360, r) for a, r in ends if r > outer - 13)
    peg(page, c.at(r - 4, turn - .5, *middle), turn - .5, k)


def post(rows, line, ground, ink, stop, wet, seed):
    page = Picture(108, 135, ground)
    middle, inner, outer = (58, 147), 36, 76
    stroke = sweep(middle, inner, outer, 4, stop, wet, seed)
    page.draw(stroke, ink)
    clipped(page, stroke, middle, outer, .62)
    for k, row in enumerate(rows):
        page.say(row, 8, 19 + 12.4 * k, 13.4, ink=ink)
    page.say(line, 8.2, 19 + 12.4 * len(rows) - 3.2, 3.8, c.TEXT, ink)
    return page


def avatar():
    """The seal alone, on the pale ground: it still reads at 40 pixels."""
    page = Picture(80, 80, c.INK)
    page.draw(sweep((52, 92), 30, 70, -4, 118, .5, 7, 16, .9), c.MIST)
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
    middle, inner, outer = (128, 82), 34, 72
    stroke = sweep(middle, inner, outer, 6, 112, .5, 5)
    page.draw(stroke, c.INK)
    clipped(page, stroke, middle, outer, .5)
    words, dot = name(["Yoga Đúng", "Biên Độ"], 11.4, 10.8)
    move = 23 - words.bounds[0], 14.6 - words.bounds[1]
    page.draw(affinity.translate(words, *move), c.INK)
    page.draw(affinity.translate(dot, *move), c.SEAL)
    page.say("Mở tới đâu, vừa tới đó.", 23.2, 46, 3.9, c.TEXT)
    return page


def frame(lesson):
    """192 by 108 with a clear window for the camera."""
    page, window = Picture(192, 108, None), box(2.8, 2.8, 189.2, 94.4).buffer(-1.8).buffer(1.8)
    page.draw(box(0, 0, 192, 108).difference(window), c.MIST)
    ink = brush(66, 6.4, 24, strands=9, seed=6, ink=.3, gap=.3, first=.1, rough=.02, even=True, skips=2)
    stroke = affinity.translate(affinity.scale(ink, -1, 1, origin=(0, 0)), 128, 98.2)
    page.draw(stroke, c.INK)
    peg(page, (stroke.bounds[0] + 1, 101.4), 180, .3)
    words, dot = name(["Yoga Đúng Biên Độ"], 4.6, 4.6)
    move = 3 - words.bounds[0], 98.6 - words.bounds[1]
    page.draw(affinity.translate(words, *move), c.INK)
    page.draw(affinity.translate(dot, *move), c.SEAL)
    page.say(lesson, 189.2 - typeface.outline(c.TEXT, lesson, 3.4).width, 102.7, 3.4, c.TEXT)
    return page


def main(folder):
    folder.mkdir(exist_ok=True)
    pages = {"post-1": post(("Thở Để", "Hạ Nhiệt"), "Chậm lại một nhịp, rồi mới làm tiếp.", c.PEACH, c.INK, 72, .45, 4),
             "post-2": post(("Chỉnh Từ", "Đời Thường"), "Cách ngồi, cách đứng, cách cúi nhặt đồ.", c.MIST, c.INK, 113, .5, 7),
             "post-3": post(("Kỷ Luật Không", "Cưỡng Cầu"), "Đều hơn một chút. Không cần sâu hơn.", c.INK, c.PAPER, 94, .45, 11)}
    pages |= {"avatar": avatar(), "cover": cover(), "live-frame": frame("Thở Để Hạ Nhiệt")}
    for name, page in pages.items():
        page.save(folder / f"{name}.svg")
        print("wrote", name)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else c.HERE / "screen")
