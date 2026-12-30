"""What people see on a screen: avatar, cover, three posts and the frame of the live class. One unit is 10 pixels, y runs down.

    python source/screens.py [FOLDER]        writes screen/ in the brand folder, or the folder named

The posts and the cover are the fan itself, close up and flat: pleats, one brush stroke, and the shut peg biting the pleats that stay folded
today. Each stops at another place: the widest fan is not the best one. Peg and leaf keep the sizes they have on the table.
"""
import subprocess
import sys
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import common as c
import brush as b
import kep
from draw import name
from design_os_brand import compose, svg as reader, typeface

POSTS = {"post-1": (("Thở cho", "dịu lại"), "Chậm lại một nhịp, rồi mới làm tiếp."),
         "post-2": (("Để ý dáng trong", "việc hằng ngày"), "Cách ngồi, cách đứng, cách cúi nhặt đồ."),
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


def seal_at(page, x, y, side, red=c.SEAL, pale=c.PAPER):
    """The seal alone, its top left corner at (x, y)."""
    shape = unary_union([s.area for s in reader.read(c.HERE / "mark/seal.svg").shapes])
    left, top, right, _ = shape.bounds
    k = side / (right - left)
    put = lambda s: affinity.translate(affinity.scale(affinity.translate(s, -left, -top), k, k, origin=(0, 0)), x, y)
    square = Polygon(max(getattr(shape, "geoms", [shape]), key=lambda p: Polygon(p.exterior).area).exterior)
    page.draw(put(square), pale)
    page.draw(put(shape), red)


def peg(page, tip, turn, k):
    """The shut peg from above, its jaw tip at `tip`; the handle runs away from there at `turn` degrees. The letters stay the right way up."""
    put = lambda s: affinity.translate(affinity.scale(affinity.rotate(s, 180 - turn, origin=(0, 0)), k, k, origin=(0, 0)), *tip)
    for shape, ink in zip(kep.above(180 if cos(radians(turn)) > 0 else 0), (c.SEAL, c.PAPER, c.PAPER)):
        page.draw(put(shape), ink)


class Leaf:
    """The paper of an open fan round `middle`, from `start` to `stop` degrees. The last pleats stand ever closer: they stay folded today."""
    STEP, SHUT, DEEP = 5.0, (.7, .8, 1.0, 1.3, 1.8, 2.6, 3.6), .009

    def __init__(self, middle, outer, start, stop):
        self.middle, self.outer, self.inner, self.stop = middle, outer, outer * .45, stop
        folds = [stop]
        for wide in self.SHUT:
            folds.append(folds[-1] - wide)
        while folds[-1] > start:
            folds.append(folds[-1] - self.STEP)
        self.folds = folds[::-1]

    def at(self, r, a):
        """A point on the paper: a hill lies a little further out than a valley, so rim and stroke run in a zigzag."""
        k = min(max(sum(f <= a for f in self.folds) - 1, 0), len(self.folds) - 2)
        share = (a - self.folds[k]) / (self.folds[k + 1] - self.folds[k])
        way = (1 if (len(self.folds) - k) % 2 else -1) * (1 - 2 * share)
        return c.at(r * (1 + self.DEEP * way), a, *self.middle)

    def pleat(self, k):
        a, d = self.folds[k], self.folds[k + 1]
        return Polygon([self.at(self.inner, a), self.at(self.outer, a), self.at(self.outer, d), self.at(self.inner, d)])

    def ribs(self, page, ink):
        """The bamboo below the paper: a stick for every other pleat, and the guard along the folded edge."""
        a, d = self.folds[0] + self.STEP / 2, self.folds[-len(self.SHUT) - 1]
        k, spots = self.outer / 200, []
        while a < d:
            spots.append((a, 3.0))
            a += 2 * self.STEP
        for a, wide in [*spots, (self.stop - 1.5, 7.5)]:
            page.draw(LineString([c.at(12 * k, a, *self.middle), c.at(self.inner + 4 * k, a, *self.middle)]).buffer(wide * k / 2), ink)

    def draw(self, page, paper, shade, wet, seed, ink=c.INK):
        pleats = [self.pleat(k) for k in range(len(self.folds) - 1)]
        whole = unary_union(pleats).buffer(.01)
        page.draw(whole, paper)
        page.draw(unary_union(pleats[::-2]), *shade)
        low, high = self.inner + self.outer * .045, self.outer * .875                          # the free rims of the real leaf
        radius, start = (low + high) / 2, self.folds[0]
        long = radians(self.stop - start) * radius
        ring = b.bent(stroke(long, high - low, long * wet, seed), lambda t, u: self.at(high - u, min(start + degrees(t / radius), self.stop)), .4)
        lines = [[self.at(low - 2, a), self.at(high + 2, a)] for a in self.folds[1:-1]]
        page.draw(b.settle(b.slots(ring, lines, gap=.42, solid=1.1, tip=3, least=9).intersection(whole), ink=.13, gap=.2), ink)
        page.draw(unary_union([LineString(line).buffer(.07) for line in ([self.at(self.inner, a), self.at(self.outer, a)] for a in self.folds[-len(self.SHUT) - 1:-1])]).difference(ring), ink, .55)

    def peg(self, page, share=.86, bite=7.5):
        """Across the folded edge as on the table, the jaws `bite` mm over the pleats."""
        k = self.outer / 200
        x, y = c.at(self.outer * share, self.stop, *self.middle)
        a = radians(self.stop - 90)
        peg(page, (x + bite * k * cos(a), y - bite * k * sin(a)), self.stop + 90, k)


def post(rows, line, ground, words, paper, shade, stop, wet, seed):
    page = Picture(108, 135, ground)
    leaf = Leaf((71, 158), 98, 45, stop)
    leaf.ribs(page, words)
    leaf.draw(page, paper, shade, wet, seed)
    leaf.peg(page)
    for k, row in enumerate(rows):
        page.say(row, 8, 19 + 12.4 * k, 13.4, ink=words)
    page.say(line, 8.2, 19 + 12.4 * len(rows) - 3.2, 3.8, c.TEXT, words)
    seal_at(page, 8, 118, 9)
    return page


def avatar():
    """The seal where the stroke stops, on the dark ground: it still reads at 40 pixels."""
    page = Picture(80, 80, c.INK)
    page.draw(sweep((52, 92), 30, 70, -4, 118, .5, 7), c.MIST)
    page.draw(box(13.5, 17.5, 40.5, 44.5).buffer(1.6), c.INK)
    seal_at(page, 13.5, 17.5, 27)
    return page


def cover():
    """164 by 62.4. Phones cut the sides, so the words stay inside the middle 123."""
    page = Picture(164, 62.4, c.MIST)
    leaf = Leaf((132, 114), 104, 40, 108)
    leaf.draw(page, c.PAPER, (c.MIST, .5), .45, 7)
    leaf.peg(page)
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
    left, right, top, foot = 74, 134, 97.2, 105.6                                           # a strip of the same pleats, shut at its left end
    folds = [left]
    while folds[-1] < right:
        folds.append(folds[-1] + min(.55 + .42 * (len(folds) - 1), 3.6))
    pleats = [box(p, top + .22 * (n % 2), min(q, right), foot - .22 * (n % 2)) for n, (p, q) in enumerate(zip(folds, folds[1:]))]
    page.draw(unary_union(pleats), c.PALE)
    page.draw(unary_union(pleats[::2]), c.MIST, .8)
    bar = affinity.translate(affinity.scale(stroke(right - left, foot - top - 2, 22, 9), -1, 1, origin=(0, 0)), right, top + 1)
    page.draw(b.settle(b.slots(bar.intersection(unary_union(pleats)), [[(x, top), (x, foot)] for x in folds[1:-1]], gap=.24, solid=.6, tip=1.2, least=4),
                       ink=.1, gap=.14), c.INK)
    peg(page, (left + 2.2, (top + foot) / 2), 180, .3)
    words, dot = name(["Yoga Đúng Biên Độ"], 4.6, 4.6)
    move = 3 - words.bounds[0], 98.6 - words.bounds[1]
    page.draw(affinity.translate(words, *move), c.INK)
    page.draw(affinity.translate(dot, *move), c.SEAL)
    page.say(lesson, 189.2 - typeface.outline(c.TEXT, lesson, 3.4).width, 102.7, 3.4, c.TEXT)
    return page


def main(folder):
    folder.mkdir(exist_ok=True)
    pages = {"post-1": post(*POSTS["post-1"], c.PEACH, c.INK, c.PAPER, (c.PEACH, .5), 103, .45, 14),
             "post-2": post(*POSTS["post-2"], c.MIST, c.INK, c.PAPER, (c.MIST, .5), 119, .42, 7),
             "post-3": post(*POSTS["post-3"], c.INK, c.PAPER, c.MIST, (c.INK, .14), 111, .42, 2)}
    pages |= {"avatar": avatar(), "cover": cover(), "live-frame": frame(LESSON)}
    for name, page in pages.items():
        page.save(folder / f"{name}.svg")
        print("wrote", name)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else c.HERE / "screen")
