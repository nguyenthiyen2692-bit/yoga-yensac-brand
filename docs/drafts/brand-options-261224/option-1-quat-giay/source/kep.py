"""The peg: its making drawing (also read by the studio) and the one-colour stamp of its seal.

Run with design_os_brand importable: python source/kep.py
The peg is 50 x 14 mm, red all over. Spring place, handle spread and opening are assumptions of the settled drawing.
The tool has no limit for wood, spring or paint: a peg maker confirms every number.
"""
import json
from math import cos, pi, sin

from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from design_os_brand import compose, svg as svg_reader

import common as c
from sheet import EDGE, LINE, STEEL, Sheet, mm

LONG, WIDE, STAMP, SEAL_MID = 50.0, 14.0, 10.0, 37.0
FOLDER = c.HERE / "peg"
NEEDS = 2.6 + 12 * .3                    # the thickest thing it holds: the fan's outer stick and its shut pleats, not measured on a sample
# one leg seen from the side: (from the jaw tip towards the handle as a negative number, height above the middle)
LEG = [(0, 0), (-6, .2), (-8, 1.4), (-13, 1.4), (-15, .5), (-19, 1.0), (-23, 1.2), (-26, 1.6), (-50, 5.6), (-50, 8.8), (-28, 8.1),
       (-14, 7.1), (-4, 5.9), (-1, 4.8), (0, 3.6)]
SPRING = {"from_tip": 21.0, "coil_radius": 3.2, "wire": 0.9}


def opening():
    """How far the jaws stand apart when the two handles touch: the legs turn round the middle of the spring."""
    return 2 * LEG[8][1] * SPRING["from_tip"] / (LONG - SPRING["from_tip"])


def letters():
    """The cut letters of the seal: what is printed pale on the red wood."""
    area = unary_union([s.area for s in svg_reader.read(c.HERE / "mark/seal.svg").shapes])
    square = max(getattr(area, "geoms", [area]), key=lambda p: Polygon(p.exterior).area)
    left, top, right, bottom = square.bounds
    inner = Polygon(square.exterior).buffer(-.6).difference(area)
    return inner, (left, top, right - left, bottom - top)


def above(turn=0):
    """The shut peg as it lies on a fan, seen from straight above: the wood, the wire over it with a coil at each side, and the letters.
    Millimetres: the jaw tip is at 0, 0 and the handle runs to the left. `turn` sets the letters upright, in degrees."""
    wood = box(-LONG, -WIDE / 2, 0, WIDE / 2).buffer(-1.3).buffer(1.3)
    hinge, coil, thick, side = -SPRING["from_tip"], SPRING["coil_radius"], SPRING["wire"] / 2, WIDE / 2 + .6
    half = [(-15 - .4 * (v / 5) ** 2, v) for v in (0, 1, 2, 3, 4, 5)]
    half += [((1 - t) ** 2 * -15.4 + 2 * t * (1 - t) * -15.7 + t * t * -18.4, (1 - t) ** 2 * 5 + (1 - (1 - t) ** 2) * side) for t in (k / 12 for k in range(1, 13))]
    wire = [LineString([(u, -v) for u, v in half[:0:-1]] + half).buffer(thick)]
    wire += [LineString([(hinge - coil, way * (side + .25)), (hinge + coil, way * (side + .25))]).buffer(thick + .25) for way in (1, -1)]
    shape, (x, y, wide, high) = letters()
    shape = translate(scale(rotate(translate(shape, -x - wide / 2, -y - high / 2), turn, origin=(0, 0)), STAMP / wide, STAMP / high, origin=(0, 0)), -SEAL_MID, 0)
    return wood, unary_union(wire), shape


def stamp():
    shape, (x, y, wide, high) = letters()
    FOLDER.mkdir(exist_ok=True)
    (FOLDER / "peg-stamp.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{STAMP:g}mm" height="{STAMP:g}mm" viewBox="{x:g} {y:g} {wide:g} {high:g}">'
        f'<path d="{compose.path_of(shape)}" fill="#000000"/></svg>\n', encoding="utf-8")


def spring_side():
    """The round wire from the side: one coil beside the wood, and an arm over each leg that crosses it as a bar."""
    hinge, r, half = -SPRING["from_tip"], SPRING["coil_radius"], SPRING["wire"] / 2
    ring = Point(hinge, 0).buffer(r + half, 48).difference(Point(hinge, 0).buffer(r - half, 48))
    arms = [LineString([(hinge + r * cos(pi * .62 - k * .1), way * r * sin(pi * .62 - k * .1)) for k in range(4)] + [(-15.6, way * 7.75)]).buffer(half) for way in (1, -1)]
    return unary_union([ring, *arms]), [Point(-15.4, way * 7.75).buffer(half) for way in (1, -1)]


def drawing():
    page, k, right = Sheet("Kẹp gỗ 50 × 14 mm, đỏ toàn thân"), 3.4, 186
    page.say("Hình 3,4:1", 124, 11)
    x, at = lambda u: right + u * k, lambda s, y: compose.path_of(translate(scale(s, k, k, origin=(0, 0)), right, y))
    side, face, hinge, high = 53, 133, SPRING["from_tip"], LEG[9][1] * k
    page.say("Nhìn cạnh, kẹp đang đóng", EDGE, 20)
    for way in (1, -1):
        page.draw(at(Polygon([(u, -way * v) for u, v in LEG]), side), fill=c.SEAL)
    wire, bars = spring_side()
    for part in [wire, *bars]:
        page.draw(at(part, side), .2, fill=STEEL)
    page.down(side - high, side + high, x(-LONG) - 4, mm(2 * LEG[9][1]), left=True)
    page.draw(f"M{x(-hinge):.2f} {side + SPRING['coil_radius'] * k + 3:.2f}V{side + 34}", .2, "1.4 1")
    page.across(x(-hinge), right, side + 34, f"{hinge:g} tới tâm lò xo")
    page.across(x(-LONG), right, side + 42.5, f"{LONG:g}")
    page.say(f"dây tròn {mm(SPRING['wire'])}, vòng cuộn {mm(2 * SPRING['coil_radius'])}", x(-hinge) - 3, side + 35, anchor="end")
    page.say("Nhìn từ trên", EDGE, face - 27)
    wood, over, shape = above()
    page.draw(at(wood, face), fill=c.SEAL)
    page.draw(at(over, face), .2, fill=STEEL)
    page.out.append(f'<path d="{at(shape, face)}" fill="#f3e7d6"/>')
    page.down(face - WIDE / 2 * k, face + WIDE / 2 * k, x(-LONG) - 4, f"{WIDE:g}", left=True)
    page.draw(f"M{x(-SEAL_MID):.2f} {face + 8}V{face + 35}", .2, "1.4 1")
    page.across(x(-SEAL_MID), right, face + 35, f"{SEAL_MID:g} tới tâm dấu; dấu {STAMP:g} × {STAMP:g}, mực nhạt")
    page.put(f'<path d="{compose.path_of(translate(shape, SEAL_MID, 0))}" fill="{LINE}"/>', 24, face + 40)
    page.say("dấu 1:1", 31, face + 41.4)
    y = page.notes("Xưởng cho số và xác nhận", (
        "Loại gỗ. Sơn hay nhuộm đỏ, mã màu trên gỗ.", "Mực nhạt có in được trên nền đỏ không, nét nhỏ nhất của dấu.",
        "Cỡ, lực và chỗ đặt lò xo.", f"Khe mở: tính trên máy {mm(opening())} mm. Quạt gập cả nan cái cần khoảng {mm(NEEDS)} mm.", "An toàn khi trẻ em cầm."), 207, 20, 64)
    page.notes("Chưa thử", ("Chưa làm mẫu, chưa hỏi giá. Chỗ đặt lò xo là giả định.",), 207, y + 4, 64)
    page.save(FOLDER / "peg-drawing.svg")


if __name__ == "__main__":
    if opening() < NEEDS + 1:
        raise SystemExit(f"the peg opens {opening():.1f} mm, the shut fan needs {NEEDS:.1f} mm and room to slip on")
    stamp()
    drawing()
    (FOLDER / "peg.json").write_text(json.dumps({"long": LONG, "wide": WIDE, "leg": LEG, "spring": SPRING, "stamp": STAMP,
                                                 "seal_from_tip": SEAL_MID}) + "\n", encoding="utf-8")
