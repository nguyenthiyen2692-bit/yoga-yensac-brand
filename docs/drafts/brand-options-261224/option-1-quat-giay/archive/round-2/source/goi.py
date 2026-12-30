"""Gối Ba Tầng: the print and cutting drawing of one slab cover and of the loop.

Run with design_os_brand importable: python source/goi.py
A cover is a top and a base of 300 x 220 mm with 40 mm corners and one wall strip 45 mm wide, joined at the middle
of the back. --prove checks the strip against the panel's seam and shows that a wrong strip is caught. The lines drawn are SEAM lines. The seam allowance is the sewer's number and is
left as a named gap. There is no surface record: the tool records board and labels only, so no check of the tool covers these.
"""
import re
import sys
from math import cos, dist, pi, sin

from shapely.affinity import translate
from shapely.geometry import box
from design_os_brand import compose

import brush as b
import common as c
import tag

WIDE, DEEP, HIGH, BELT = 300.0, 220.0, 45.0, 38.0
CORNER, RISE = 40.0, 97          # corner of the panels; height the picture model shows when filled, not tried
FILLED = 930                     # once round the three filled slabs in the picture model
FOLDER = c.HERE / "goi"
SEAM = 2 * (WIDE - 2 * CORNER + DEEP - 2 * CORNER) + 2 * pi * CORNER          # once round the panel
FRONT_AT = (WIDE - 2 * CORNER) / 2 + (DEEP - 2 * CORNER) + pi * CORNER         # where the straight front starts on the strip
FREE = 8.0
LANDS = FRONT_AT - pi * CORNER / 2 - (DEEP - 2 * CORNER) / 2      # the middle of the left wall, hidden under the loop
REACH, LEAN, RIM = 355.0, .66, 4.0                          # how far the stroke runs on the top layer; how much less at the foot
# x is measured on the 300 mm face. A lies on top, C at the foot: the name stands on C, the layer that always stays.
FRONTS = {"front-a": [],
          "front-b": [(9.6, "text", 0, 19, "Rút một tấm thì thấp hơn."), (9.6, "text", 0, 32, "Ngồi vừa là được.")],
          "front-c": [(23, "display", 0, 26, "Gối Ba Tầng"), (9.6, "text", 0, 39.5, "3 tấm, 1 quai")]}


def width(text, size, face):
    return c.typeface.outline(c.DISPLAY if face == "display" else c.TEXT, text, size).width


def left(rows):
    """Where the words of one wall start: together they end at the end of the straight front, clear of the stroke."""
    return WIDE - CORNER - FREE - max(width(t, size, face) for size, face, _, _, t in rows) if rows else 0


FRONTS = {k: [(size, face, round(left(rows), 2), y, t) for size, face, _, y, t in rows] for k, rows in FRONTS.items()}


def type_(text, size, face, x, y, fill=c.INK, middle=False):
    line = c.typeface.outline(c.DISPLAY if face == "display" else c.TEXT, text, size)
    return f'<path transform="translate({x - (line.width / 2 if middle else 0):.3f} {y:.3f})" d="{line.d}" fill="{fill}"/>'


def stroke():
    """One brush as wide as three walls, laid along them: from under the loop, round the front left corner and out along the front.
    It runs furthest on the top layer, so the stroke gets shorter with every layer taken away. Returns the part of each wall."""
    whole = b.brush(REACH, 3 * HIGH - 2 * RIM, REACH * .28, seed=4, fine=1.0, dot=.25, dry=.62, lean=LEAN, grain=1.7, edge=.8)
    whole = translate(whole, LANDS, RIM)
    out = {}
    for n, name in enumerate("ABC"):
        band = translate(whole.intersection(box(0, n * HIGH - .5, SEAM, (n + 1) * HIGH + .5)), 0, -n * HIGH)
        out[name] = b.settle(band, ink=.85, gap=1.3)
    return out


def write(name, wide, high, body, scale=1.0):
    FOLDER.mkdir(exist_ok=True)
    (FOLDER / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{wide * scale:g}mm" height="{high * scale:g}mm" '
                                        f'viewBox="0 0 {wide:g} {high:g}">{body}</svg>\n', encoding="utf-8")


def ground(wide, high, fill=c.MIST):
    return f'<rect width="{wide:g}" height="{high:g}" fill="{fill}"/>'


def rect(x, y, w, h, name, note=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#000" stroke-width=".5"/>'
            + type_(name + note, 8, "text", x, y + h + 10, "#000000"))        # captions stand off the cloth


def outline(steps=90):
    """The seam of the top and base panels as points, once round."""
    out = []
    for cx, cy, start in ((WIDE - CORNER, CORNER, -pi / 2), (WIDE - CORNER, DEEP - CORNER, 0), (CORNER, DEEP - CORNER, pi / 2),
                          (CORNER, CORNER, pi)):
        out += [(cx + CORNER * cos(start + pi / 2 * i / steps), cy + CORNER * sin(start + pi / 2 * i / steps)) for i in range(steps + 1)]
    return out + out[:1]


def seam_path():
    return "M" + "L".join(f"{x:.3f} {y:.3f}" for x, y in outline())


def panel(fill, extra=""):
    return f'<path d="{seam_path()}Z" fill="{fill}"{extra}/>'


def cover_sheet(strips):
    """Top, base and the three wall strips, each to size, seam lines only."""
    wide, x, line = SEAM + 40, 20, ' stroke="#000" stroke-width=".5"'
    out, y = [ground(wide, 640, "#ffffff")], 36
    out.append(type_("Gối Ba Tầng: bọc một tấm. Tỷ lệ 1:1 (mm). Nét mảnh là đường may, chưa có chừa may. "
                     f"Góc tròn bán kính {CORNER:g}.", 11, "text", x, 22, "#000000"))
    out.append(f'<clipPath id="wall"><rect width="{SEAM:.3f}" height="{HIGH:g}"/></clipPath>')
    out.append(f'<g transform="translate({x} {y})">{panel(c.MIST, line)}</g>')
    out.append(f'<g transform="translate({x + 320} {y})">{panel(c.MIST, line)}</g>')
    out.append(type_("mặt trên 300 x 220, để trơn", 8, "text", x, y + DEEP + 10, "#000000"))
    out.append(type_("mặt đáy 300 x 220, để trơn", 8, "text", x + 320, y + DEEP + 10, "#000000"))
    y += DEEP + 26
    for name, body in strips.items():
        out.append(f'<g transform="translate({x} {y})">{ground(SEAM, HIGH)}<g clip-path="url(#wall)">{body}</g>'
                   f'<rect width="{SEAM:.3f}" height="{HIGH:g}" fill="none"{line}/></g>')
        for at in (FRONT_AT, FRONT_AT + WIDE - 2 * CORNER):                     # where the straight front starts and ends
            out.append(f'<path d="M{x + at:.3f} {y - 7}v7M{x + at:.3f} {y + HIGH}v7" stroke="#000" stroke-width=".8" fill="none"/>')
        out.append(type_(f"thành, tấm {name}: {f"{SEAM:.1f}".replace(".", ",")} x {HIGH:g}; hai đầu nối ở giữa thành sau", 8, "text", x, y + HIGH + 10, "#000000"))
        out.append(type_(f"thành trước thẳng {WIDE - 2 * CORNER:g}", 8, "text", x + FRONT_AT + 4, y + HIGH + 10, "#000000"))
        y += HIGH + 26
    for n, words in enumerate(("CHỪA MAY: ______ mm (xưởng may cho số; chưa cộng vào hình).",
                               f"Nhồi đầy thì mặt trên phồng lên: mô hình ảnh cao tới {RISE} mm ở giữa (thành {HIGH:g} mm), chưa thử.",
                               "Đường may viền ở mép trên và mép dưới; chỉ diễu ở giữa thành sau và hai thành bên (không chạy qua chữ hay nét), chỉ cùng màu vải.",
                               "Chưa thiết kế: khóa hay miệng nhồi, ruột, chất vải, co rút. Vải và mực in vải chưa được xưởng xác nhận.",
                               "Ba tấm A, B, C khác nhau ở thành. Xếp A trên, B giữa, C dưới thì nét mực liền. Một bộ: A 1, B 1, C 1. Chưa thử in: hình ở góc tròn, độ khớp giữa ba tấm.")):
        out.append(type_(words, 10, "text", x, y + 8 + n * 16, "#000000"))
    write("cover", round(wide, 1), 640, "".join(out))


def loop_sheet():
    out = [ground(720, 200, "#ffffff"), type_("Gối Ba Tầng: quai và nhãn. Tỷ lệ 1:1 (mm).", 11, "text", 20, 22, "#000000")]
    girth = 2 * (WIDE + 3 * HIGH)
    out[0] = ground(910, 200, "#ffffff")
    out.append(f'<rect x="20" y="40" width="{girth:g}" height="{BELT:g}" fill="{c.MIST}" stroke="#000" stroke-width=".5"/>')
    out.append(type_(f"dây {BELT:g} mm, cùng loại với dây tập; một vòng quanh ba tấm theo chiều dài, thành {HIGH:g}: {girth:g}; nhồi đầy theo mô hình ảnh khoảng {FILLED:g}, chưa thử; chưa kể phần gập và đuôi", 9, "text", 20, 94, "#000000"))
    out.append(f'<g transform="translate(20 112)">{tag.body()}<rect width="{tag.WIDE:g}" height="{tag.HIGH:g}" fill="none" stroke="#000" stroke-width=".4"/></g>')
    out.append(type_(f"nhãn dệt {tag.WIDE:g} x {tag.HIGH:g} (xem tag/tag-drawing.svg), may dọc trên quai, giữa khổ quai, nằm trên mặt trên", 9, "text", 108, 124, "#000000"))
    out.append(type_("Quai vòng qua giữa hai thành bên. Tháo quai rồi mới ngồi.", 9, "text", 20, 150, "#000000"))
    out.append(type_("2 khoen lọt dây 38 mm. PHẦN GẬP, ĐUÔI, CHỪA MAY NHÃN: ______ mm (xưởng may cho số).", 10, "text", 20, 168, "#000000"))
    write("loop", 910, 200, "".join(out))


def strip_faults(wide, panel_points, rows=FRONTS):
    """What is wrong with a wall strip of this width and these words. Empty when all is well."""
    seam = sum(dist(a, b) for a, b in zip(panel_points, panel_points[1:]))
    out = [] if abs(wide - seam) <= .5 else [f"strip {wide:.1f} mm, panel seam {seam:.1f} mm"]
    for key, lines in rows.items():
        for size, face, x, _, text in lines:
            font = c.DISPLAY if face == "display" else c.TEXT
            end = x + c.typeface.outline(font, text, size).width
            low = c.typeface.outline(font, "x", size).bounds
            if x < CORNER + FREE or end > WIDE - CORNER - FREE:
                out.append(f"{key}: words from {x:.0f} to {end:.0f} leave the straight front")
            if low[3] - low[1] < 3.5:
                out.append(f"{key}: x-height {low[3] - low[1]:.1f} mm")
    return out


def prove():
    """Read the files as written, then plant faults."""
    wide = float(re.search(r'viewBox="0 0 ([\d.]+)', (FOLDER / "strip-a.svg").read_text(encoding="utf-8")).group(1))
    path = re.search(r'id="seam" d="M([^"]+)"', (FOLDER / "top.svg").read_text(encoding="utf-8")).group(1)
    points = [tuple(map(float, p.split())) for p in path.split("L")]
    square = 2 * (WIDE + DEEP)
    sound = strip_faults(wide, points)
    wrong = [strip_faults(square, points), strip_faults(wide - 1, points),
             strip_faults(wide, points, {"front-b": [(12.4, "text", 34, 14, "Rút một tấm thì thấp hơn, ngồi vừa là được.")]})]
    print("sound", sound or "no fault")
    for found in wrong:
        print("planted, caught:" if found else "planted, MISSED", *found)
    sys.exit(0 if not sound and all(wrong) else 1)


def main():
    write("top", WIDE, DEEP, ground(WIDE, DEEP) + f'<path id="seam" d="{seam_path()}" fill="none"/>')
    inked, strips = stroke(), {}
    for (key, rows), name in zip(FRONTS.items(), "ABC"):
        strips[name] = f'<path d="{compose.path_of(inked[name])}" fill="{c.INK}"/>'
        strips[name] += "".join(type_(text, size, face, FRONT_AT + x - CORNER, y) for size, face, x, y, text in rows)
        write(f"strip-{name.lower()}", round(SEAM, 3), HIGH, ground(SEAM, HIGH) + strips[name])
        far = inked[name].bounds[2] - FRONT_AT + CORNER
        print(f"layer {name}: the stroke ends {far:.0f} mm along the front, words start at {left(rows):.0f}" if rows else f"layer {name}: the stroke ends {far:.0f} mm along the front")
    cover_sheet(strips)
    loop_sheet()


if __name__ == "__main__":
    prove() if "--prove" in sys.argv else main()
