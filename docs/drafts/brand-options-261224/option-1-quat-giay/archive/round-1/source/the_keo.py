"""Thẻ Kéo: a card for the month with two ears, in a flat sleeve with a tuck flap at the foot.

Run with design_os_brand importable: python source/the_keo.py [--prove]
The card goes in from below. Its body passes the mouth between the two glued corners; its ears do not.
"""
import sys
from math import cos, pi, sin, sqrt

from shapely.geometry import Polygon
from shapely.ops import unary_union

from brush import brush
import common as c

FOLDER = "pull"
WIDE, HIGH, BODY, EAR, MOUTH, INSIDE = 182, 126, 166, 174, 169, 179      # sleeve; card, its ears; mouth and room inside
ROW, ROWS, TOP, SHOWN, BAND, TURN, EAR_HIGH, MARGIN = 14.4, 6, 49, 4, 25, 100, 12, 10
CARD_HIGH = TOP + ROW * ROWS + 8
GLUE_CORNER, TUCK, FLAP = (WIDE - MOUTH) / 2, 20, 12
FLAT = BODY - 7 - 6 - TURN
BENT = pi / 2 * (TURN - BAND / 2)
RUN = FLAT + BENT + CARD_HIGH - 6 - TURN - 5
LINES = ("Ngồi, nghe mình thở.", "Xoay vai, chậm thôi.", "Nghiêng người sang hai bên.", "Tay đặt lên bụng, thở ra.",
         "Đứng lên, đi vài bước.", "Chậm lại một nhịp.")     # the last two are drafts for the teacher


def fits(body=BODY, mouth=MOUTH, ear=EAR, inside=INSIDE):
    """The card must pass the mouth, its ears must not, and the ears must slide inside."""
    return body + 2 <= mouth and mouth + 4 <= ear and ear + 2 <= inside


def line_start(y):
    """Where a line may begin that starts y below the top of the card: inside the sweep of the stroke."""
    dy = max(0, 6 + TURN - y)
    return 6 + TURN - sqrt((TURN - BAND) ** 2 - dy ** 2) + 5


def card():
    left, top, ear = MARGIN + (EAR - BODY) / 2, MARGIN, (EAR - BODY) / 2
    foot = top + CARD_HIGH
    r = 3
    corner = lambda cx, cy, a: [(cx + r * cos(k * pi / 16 + a), cy + r * sin(k * pi / 16 + a)) for k in range(9)]
    outline = [*corner(left + r, top + r, pi), *corner(left + BODY - r, top + r, 1.5 * pi),
               (left + BODY, foot - EAR_HIGH), (left + BODY + ear, foot - EAR_HIGH + 3), (left + BODY + ear, foot),
               (left - ear, foot), (left - ear, foot - EAR_HIGH + 3), (left, foot - EAR_HIGH)]
    page = (EAR + 2 * MARGIN, CARD_HIGH + 2 * MARGIN)
    size = c.form(c.HERE / FOLDER / "card-dieline.svg", *page, {"front": (left + 10, top + 10)}, outline)
    ink = brush(RUN, BAND, FLAT + BENT * .22, strands=21, seed=7, first=.06, tail=.95, ink=.36, gap=.5, rough=.010, skips=3)

    def place(t, u):                                       # from the top right, round in one sweep to the left side
        if t < FLAT:
            return left + BODY - 7 - t, top + 6 + u
        a = min(pi / 2, (t - FLAT) / (TURN - BAND / 2))
        return (left + 6 + TURN - (TURN - u) * sin(a), top + 6 + TURN - (TURN - u) * cos(a) + max(0, t - FLAT - BENT))
    parts = []
    for part in getattr(ink, "geoms", [ink]):
        rings = [[place(*q) for q in ring.segmentize(1.5).coords] for ring in (part.exterior, *part.interiors)]
        parts.append(Polygon(rings[0], rings[1:]).buffer(0))
    rules = unary_union([Polygon([(left + line_start(y + 3), top + y - .3), (left + BODY - 7, top + y - .3),
                                  (left + BODY - 7, top + y + .3), (left + line_start(y + 3), top + y + .3)])
                         for y in (TOP + ROW * k for k in range(ROWS))])
    origin = (left - ear, top)
    at = (min(p[0] for p in outline), top)
    items = [c.words("front", at, left + line_start(37), top + 44, ["Tháng này, ở nhà"], 10.6)]
    for k, text in enumerate(LINES):
        y = TOP + ROW * k
        items.append(c.words("front", at, left + line_start(y + 3), top + y + 10.2, [text], 8.4, "text"))
    items.append(c.mark("front", at, (left + 16, top + CARD_HIGH - 9), 8))       # low in the card, hidden in the sleeve
    scenes = [c.scene(FOLDER, "card", [(rules, c.MIST), (unary_union(parts), c.INK)], page, origin, ["front"])]
    c.layout(FOLDER, "card", [{"panels": ["front"], "colour": "mist-pale"}], scenes, items)
    return size


def sleeve():
    """One piece: the front with a side flap that wraps onto the back, the back joined to it on the left, and the tuck flap."""
    x0, y0 = MARGIN, MARGIN
    x1, x2, x3 = x0 + WIDE, x0 + 2 * WIDE, x0 + 2 * WIDE + FLAP          # back, front, side flap
    foot = y0 + HIGH
    thumb = lambda mid: [(mid - 15 * cos(k * pi / 18), y0 + 12 * sin(k * pi / 18)) for k in range(19)]
    front_mid = x1 + WIDE / 2
    cut = [(x0, y0), *thumb(x0 + WIDE / 2), (x1, y0), *thumb(front_mid), (x2, y0), (x3, y0 + 8), (x3, foot - 8), (x2, foot),
           (x1, foot), (x0 + WIDE - 2, foot), (x0 + WIDE - 8, foot + TUCK), (x0 + 8, foot + TUCK), (x0 + 2, foot), (x0, foot)]
    crease = [[(x1, y0), (x1, foot)], [(x2, y0), (x2, foot)], [(x0 + 2, foot), (x1 - 2, foot)]]
    page = (x3 + MARGIN, foot + TUCK + MARGIN)
    names = {"back": (x0 + 30, y0 + 60), "front": (x1 + 30, y0 + 60), "side": ((x2 + x3) / 2, y0 + 60), "tuck": (x0 + 90, foot + 8)}
    glue = [[(x1 + 2, y0 + 3), (x1 + GLUE_CORNER, y0 + 3)], [(x2 - GLUE_CORNER, y0 + 3), (x2 - 2, y0 + 3)]]
    size = c.form(c.HERE / FOLDER / "sleeve-dieline.svg", *page, names, cut, crease, glue=glue)
    at = (x1, y0)
    items = [c.words("front", at, x1 + 13, y0 + 54, ["Thẻ Kéo"], 34), c.words("front", at, x1 + 13, y0 + 79, ["1 thẻ, 1 bao, 1 kẹp"], 16, "text"),
             c.words("front", at, x1 + 13, y0 + 107, ["Kéo lên từng dòng. Dừng ở đâu, kẹp ở đó."], 7.9, "text"),
             c.mark("back", (x0, y0), (x0 + WIDE - 20, foot - 20), 9)]
    c.layout(FOLDER, "sleeve", [{"panels": ["back", "front", "side", "tuck"], "colour": "mist-pale"}], [], items)
    return size


def main():
    if not fits():
        raise SystemExit("the card would fall out of the sleeve or not go in")
    one, two = card(), sleeve()
    c.record([c.surface("pull-card", "Thẻ Kéo, thẻ của tháng", FOLDER, "card", one, 8),
              c.surface("pull-sleeve", "Thẻ Kéo, bao", FOLDER, "sleeve", two, 9)])


if __name__ == "__main__":
    if "--prove" in sys.argv:
        print(f"ears and mouth: sound {fits()}; ears 168 mm, narrower than the mouth {fits(ear=168)}")
        raise SystemExit(0 if fits() and not fits(ear=168) else 1)
    main()
