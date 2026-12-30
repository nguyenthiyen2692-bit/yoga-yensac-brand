"""The peg: its making drawing (also read by the studio) and the one-colour stamp of its seal.

Run with design_os_brand importable: python source/kep.py
The peg is 50 x 14 mm, red all over. Spring place, handle spread and opening are assumptions of the settled drawing.
The tool has no limit for wood, spring or paint: a peg maker confirms every number.
"""
import json

from shapely.geometry import Polygon
from shapely.ops import unary_union
from design_os_brand import compose, svg as svg_reader

import common as c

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


def label(text, x, y, size=3.2, anchor="start"):
    line = c.typeface.outline(c.TEXT, text, size)
    return f'<path transform="translate({x - {"start": 0, "middle": .5, "end": 1}[anchor] * line.width:.3f} {y:.3f})" d="{line.d}" fill="#000"/>'


def stamp():
    shape, (x, y, wide, high) = letters()
    FOLDER.mkdir(exist_ok=True)
    (FOLDER / "peg-stamp.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{STAMP:g}mm" height="{STAMP:g}mm" viewBox="{x:g} {y:g} {wide:g} {high:g}">'
        f'<path d="{compose.path_of(shape)}" fill="#000000"/></svg>\n', encoding="utf-8")


def drawing():
    red, k = c.SEAL, 4                                           # views at 4:1
    out = ['<rect width="330" height="250" fill="#fff"/>', label("Kẹp gỗ 50 x 14 mm, đỏ toàn thân. Hình 4:1, con dấu 1:1. Đơn vị mm.", 12, 12, 4)]
    side = lambda way: " ".join(f"{230 + u * k:.2f},{70 - way * v * k:.2f}" for u, v in LEG)
    out += [f'<polygon points="{side(way)}" fill="{red}" stroke="#000" stroke-width=".3"/>' for way in (1, -1)]
    out.append(f'<circle cx="{230 - SPRING["from_tip"] * k}" cy="70" r="{SPRING["coil_radius"] * k}" fill="none" stroke="#000" stroke-width="{SPRING["wire"] * k}"/>')
    out.append(f'<path d="M30 108H230M30 104V112M230 104V112M{230 - SPRING["from_tip"] * k} 98V112" stroke="#000" stroke-width=".3" fill="none"/>')
    out += [label("50", 130, 117, anchor="middle"), label("21 tới tâm lò xo (giả định)", 230 - SPRING["from_tip"] * k + 2, 103), label("nhìn cạnh", 12, 40)]
    out.append(f'<rect x="30" y="135" width="{LONG * k}" height="{WIDE * k}" rx="3" fill="{red}" stroke="#000" stroke-width=".3"/>')
    shape, (x, y, wide, high) = letters()
    at = 230 - SEAL_MID * k - STAMP * k / 2
    out.append(f'<g transform="translate({at} {135 + (WIDE - STAMP) * k / 2}) scale({STAMP * k / wide:.5f}) translate({-x} {-y})">'
               f'<path d="{compose.path_of(shape)}" fill="#f3e7d6"/></g>')
    out += [label("mặt trên: dấu 10 x 10, tâm cách đầu kẹp 37", 30, 203), label("14", 236, 165), label("nhìn mặt", 12, 130)]
    out.append(f'<svg x="270" y="150" width="{STAMP}" height="{STAMP}" viewBox="{x:g} {y:g} {wide:g} {high:g}"><path d="{compose.path_of(shape)}" fill="#000"/></svg>')
    out.append(label("con dấu một màu 1:1", 262, 170))
    for n, text in enumerate(("Xưởng kẹp xác nhận: loại gỗ, sơn hay nhuộm đỏ và mã màu trên gỗ, mực nhạt in được trên nền đỏ, nét nhỏ nhất của dấu,",
                              f"cỡ và lực lò xo, độ mở (tính {opening():.1f} mm; quạt gập cả nan cái cần {NEEDS:.1f} mm), an toàn khi trẻ em cầm. Chưa làm mẫu, chưa hỏi giá.".replace(".", ",", 2))):
        out.append(label(text, 12, 222 + n * 7))
    (FOLDER / "peg-drawing.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="330mm" height="250mm" viewBox="0 0 330 250">{"".join(out)}</svg>\n',
                                            encoding="utf-8")


if __name__ == "__main__":
    if opening() < NEEDS + 1:
        raise SystemExit(f"the peg opens {opening():.1f} mm, the shut fan needs {NEEDS:.1f} mm and room to slip on")
    stamp()
    drawing()
    (FOLDER / "peg.json").write_text(json.dumps({"long": LONG, "wide": WIDE, "leg": LEG, "spring": SPRING, "stamp": STAMP,
                                                 "seal_from_tip": SEAL_MID}) + "\n", encoding="utf-8")
