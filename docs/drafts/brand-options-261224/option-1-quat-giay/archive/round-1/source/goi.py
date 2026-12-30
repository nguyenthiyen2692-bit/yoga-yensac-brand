"""Gối Ba Tầng: the print and cutting drawing of one slab cover and of the loop.

Run with design_os_brand importable: python source/goi.py
A cover is a top and a base of 300 x 220 mm with 40 mm corners and one wall strip 45 mm wide, joined at the middle
of the back. --prove checks the strip against the panel's seam and shows that a wrong strip is caught. The lines drawn are SEAM lines. The seam allowance is the sewer's number and is
left as a named gap. There is no surface record: the tool records board and labels only, so no check of the tool covers these.
"""
import re
import sys
from math import cos, dist, pi, radians, sin

from shapely.geometry import Polygon
from design_os_brand import compose

from brush import brush
import common as c

WIDE, DEEP, HIGH, BELT, BELT_AT, LABEL = 300.0, 220.0, 45.0, 38.0, 52.0, 27.0
CORNER, RISE = 40.0, 99          # corner of the panels; height the picture model shows when filled, not tried
FILLED = 676                     # once round the two filled slabs in the picture model
TURN_AT, OUT_R, SWEEP = (WIDE - 12, DEEP - 24), 176.0, 98.0
RUN = radians(86) * (OUT_R - SWEEP / 2)
FOLDER = c.HERE / "goi"
SEAM = 2 * (WIDE - 2 * CORNER + DEEP - 2 * CORNER) + 2 * pi * CORNER          # once round the panel
FRONT_AT = (WIDE - 2 * CORNER) / 2 + (DEEP - 2 * CORNER) + pi * CORNER         # where the straight front starts on the strip
FREE = 8.0
FRONTS = {"front-a": [(27, "display", 110, 28, "Gối Ba Tầng")],          # x is measured on the 300 mm face, clear of the loop
          "front-b": [(22, "text", 110, 28, "3 tấm, 1 quai")],
          "front-c": [(11, "text", 48, 14, "Để ngồi. Rút một tấm, thấp một tầng."), (11, "text", 48, 28, "Dừng ở tầng còn dễ chịu.")]}


def type_(text, size, face, x, y, fill=c.INK, middle=False):
    line = c.typeface.outline(c.DISPLAY if face == "display" else c.TEXT, text, size)
    return f'<path transform="translate({x - (line.width / 2 if middle else 0):.3f} {y:.3f})" d="{line.d}" fill="{fill}"/>'


def stroke():
    ink = brush(RUN, SWEEP, RUN * .40, strands=26, seed=7, ink=.8, gap=1.3, first=.30, tail=.8, rough=.004, skips=2)

    def place(t, u):
        a, r = pi / 2 + t / (OUT_R - SWEEP / 2), OUT_R - u
        return TURN_AT[0] + r * cos(a), TURN_AT[1] - r * sin(a)
    out = []
    for part in getattr(ink, "geoms", [ink]):
        rings = [[place(*q) for q in ring.segmentize(2).coords] for ring in (part.exterior, *part.interiors)]
        out.append(Polygon(rings[0], rings[1:]).buffer(0))
    return "".join(f'<path d="{compose.path_of(p.simplify(.05))}" fill="{c.INK}"/>' for p in out)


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


def cover_sheet(top, strips):
    """Top, base and the three wall strips, each to size, seam lines only."""
    wide, x, line = SEAM + 40, 20, ' stroke="#000" stroke-width=".5"'
    out, y = [ground(wide, 640, "#ffffff")], 36
    out.append(type_("Gối Ba Tầng: bọc một tấm. Tỷ lệ 1:1 (mm). Nét mảnh là đường may, chưa có chừa may. "
                     f"Góc tròn bán kính {CORNER:g}.", 11, "text", x, 22, "#000000"))
    out.append(f'<clipPath id="cloth">{panel("#000")}</clipPath>')
    out.append(f'<g transform="translate({x} {y})">{panel(c.MIST)}<g clip-path="url(#cloth)">{top}</g>{panel("none", line)}</g>')
    out.append(f'<g transform="translate({x + 320} {y})">{panel(c.MIST, line)}</g>')
    out.append(type_("mặt trên 300 x 220", 8, "text", x, y + DEEP + 10, "#000000"))
    out.append(type_("mặt đáy 300 x 220, để trơn", 8, "text", x + 320, y + DEEP + 10, "#000000"))
    y += DEEP + 26
    for name, body in strips.items():
        out.append(f'<g transform="translate({x} {y})">{ground(SEAM, HIGH)}{body}'
                   f'<rect width="{SEAM:.3f}" height="{HIGH:g}" fill="none"{line}/></g>')
        for at in (FRONT_AT, FRONT_AT + WIDE - 2 * CORNER):                     # where the straight front starts and ends
            out.append(f'<path d="M{x + at:.3f} {y - 7}v7M{x + at:.3f} {y + HIGH}v7" stroke="#000" stroke-width=".8" fill="none"/>')
        out.append(type_(f"thành, tấm {name}: {SEAM:.1f} x {HIGH:g}; hai đầu nối ở giữa thành sau", 8, "text", x, y + HIGH + 10, "#000000"))
        out.append(type_(f"thành trước thẳng {WIDE - 2 * CORNER:g}", 8, "text", x + FRONT_AT + 4, y + HIGH + 10, "#000000"))
        y += HIGH + 26
    for n, words in enumerate(("CHỪA MAY: ______ mm (xưởng may cho số; chưa cộng vào hình).",
                               f"Nhồi đầy thì mặt trên phồng lên: mô hình ảnh cao tới {RISE} mm ở giữa (thành {HIGH:g} mm), chưa thử.",
                               "Đường may viền ở mép trên và mép dưới; chỉ diễu ở giữa thành sau và hai thành bên (không chạy qua chữ).",
                               "Chưa thiết kế: khóa hay miệng nhồi, ruột, chất vải, co rút. Vải và mực in vải chưa được xưởng xác nhận.",
                               "Ba tấm A, B, C giống nhau mặt trên, khác chữ ở thành. Một bộ: A 1, B 1, C 1.")):
        out.append(type_(words, 10, "text", x, y + 8 + n * 16, "#000000"))
    write("cover", round(wide, 1), 640, "".join(out))


def loop_sheet():
    out = [ground(720, 200, "#ffffff"), type_("Gối Ba Tầng: quai và nhãn. Tỷ lệ 1:1 (mm).", 11, "text", 20, 22, "#000000")]
    girth = 2 * (DEEP + 2 * HIGH)
    out.append(f'<rect x="20" y="40" width="{girth:g}" height="{BELT:g}" fill="{c.MIST}" stroke="#000" stroke-width=".5"/>')
    out.append(type_(f"dây {BELT:g} mm, cùng loại với dây tập; một vòng quanh hai tấm theo thành 45 = {girth:g}; nhồi đầy theo mô hình ảnh khoảng {FILLED:g}, chưa thử; chưa kể phần gập và đuôi", 9, "text", 20, 94, "#000000"))
    seal = (c.HERE / "mark/seal.svg").read_text(encoding="utf-8")              # drawn in, so the sheet travels alone
    out.append(seal[seal.index("<svg"):].replace("<svg ", f'<svg x="20" y="112" width="{LABEL}" height="{LABEL}" ', 1))
    out.append(type_(f"nhãn triện dệt {LABEL:g} x {LABEL:g}, may trên quai, trên mặt trên, tâm cách mép sau 174; mép quai cách mép trái tấm {BELT_AT:g}", 9, "text", 56, 129, "#000000"))
    out.append(type_("2 khoen lọt dây 38 mm. PHẦN GẬP, ĐUÔI, CHỪA MAY NHÃN: ______ mm (xưởng may cho số).", 10, "text", 20, 168, "#000000"))
    write("loop", 720, 200, "".join(out))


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
             strip_faults(wide, points, {"front-c": [(12.4, "text", 34, 14, "Để ngồi. Rút một tấm, thấp một tầng.")]})]
    print("sound", sound or "no fault")
    for found in wrong:
        print("planted, caught:" if found else "planted, MISSED", *found)
    sys.exit(0 if not sound and all(wrong) else 1)


def main():
    top = stroke()
    write("top", WIDE, DEEP, ground(WIDE, DEEP) + top + f'<path id="seam" d="{seam_path()}" fill="none"/>')
    strips = {}
    for (key, rows), name in zip(FRONTS.items(), "ABC"):
        strips[name] = "".join(type_(text, size, face, FRONT_AT + x - CORNER, y) for size, face, x, y, text in rows)
        write(f"strip-{name.lower()}", round(SEAM, 3), HIGH, ground(SEAM, HIGH) + strips[name])
    cover_sheet(top, strips)
    loop_sheet()


if __name__ == "__main__":
    prove() if "--prove" in sys.argv else main()
