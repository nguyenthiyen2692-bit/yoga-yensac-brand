"""The woven tag with the name, one drawing for Dây Tới Đây and Gối Ba Tầng.

Run with design_os_brand importable: python source/tag.py [--prove]
The name stands on one line, so the open question of where the logo breaks does not touch it. Two yarns: ink letters on a pale ground.
The two limits below only guard this drawing against getting finer. THE WEAVER MUST SAY what the loom holds. Nothing was woven yet.
"""
import sys

from shapely.geometry import box

from design_os_brand import compose, measure, svg

import common as c
from sheet import EDGE, LINE, Sheet, mm

WIDE, HIGH, SIZE, FOLD = 82.0, 19.0, 8.6, 6.0             # finished tag, letters, and what is turned under at each end
THIN, X_HEIGHT = 0.3, 2.5                                # thinnest line and lowest small letter this drawing allows
NAME, FOLDER = "Yoga Đúng Biên Độ", c.HERE / "tag"


def name(size=SIZE):
    line = c.typeface.outline(c.DISPLAY, NAME, size)
    x0, y0, x1, y1 = line.bounds
    return line, (WIDE - (x1 - x0)) / 2 - x0, (HIGH - (y1 - y0)) / 2 - y0


def body(ground=c.PAPER, ink=c.INK):
    """The tag's face, for this file and for the sheets of the two pieces that wear it."""
    line, x, y = name()
    return f'<rect width="{WIDE:g}" height="{HIGH:g}" fill="{ground}"/><path transform="translate({x:.3f} {y:.3f})" d="{line.d}" fill="{ink}"/>'


def measured(size=SIZE):
    """The drawn name, its thinnest line and the height of its small letters."""
    line, x, y = name(size)
    from shapely.ops import unary_union
    path = FOLDER / "check.svg"
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDE:g} {HIGH:g}"><path transform="translate({x:.3f} {y:.3f})" d="{line.d}" fill="{c.INK}"/></svg>',
                    encoding="utf-8")
    ink = unary_union([s.area for s in svg.read(path).shapes])
    path.unlink()
    low = c.typeface.outline(c.DISPLAY, "x", size).bounds
    return ink, measure.narrowest(ink), low[3] - low[1]


def faults(size=SIZE):
    ink, part, low = measured(size)
    out = [f"small letters {low:.2f} mm, allowed {X_HEIGHT}"] if low < X_HEIGHT else []
    out += [f"thinnest line {part:.2f} mm, allowed {THIN}"] if part < THIN else []
    out += [] if box(3, 2, WIDE - 3, HIGH - 2).contains(ink) else ["the name comes too close to the edge"]
    return out


def main():
    FOLDER.mkdir(exist_ok=True)
    (FOLDER / "woven-tag.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDE:g}mm" height="{HIGH:g}mm" '
                                          f'viewBox="0 0 {WIDE:g} {HIGH:g}">{body()}</svg>\n', encoding="utf-8")
    _, part, low = measured()
    page, k = Sheet(f"Nhãn dệt {WIDE:g} × {HIGH:g} mm, dùng cho dây tập và gối"), 2.55
    edge = f'<rect width="{WIDE:g}" height="{HIGH:g}" fill="none" stroke="{LINE}" stroke-width=".25"/>'
    page.say("Hình 2,55:1. Nét đứt dài: nếp gập. Nét đứt ngắn: đường may.", EDGE, 19)
    x, y = EDGE + 11 + FOLD * k, 42
    page.put(f'<rect x="{-FOLD}" width="{WIDE + 2 * FOLD}" height="{HIGH}" fill="{c.PAPER}"/>{body()}<rect x="{-FOLD}" width="{WIDE + 2 * FOLD}" height="{HIGH}" fill="none" stroke="{LINE}" stroke-width=".12"/>'
             f'<path d="M0 0V{HIGH}M{WIDE} 0V{HIGH}" stroke="{LINE}" stroke-width=".12" stroke-dasharray="1.4 1"/>'
             f'<rect x="1.5" y="1.5" width="{WIDE - 3}" height="{HIGH - 3}" fill="none" stroke="{LINE}" stroke-width=".12" stroke-dasharray=".6 .5"/>', x, y, k)
    foot = y + HIGH * k
    page.across(x, x + WIDE * k, foot + 7, f"thành phẩm {WIDE:g}", below=True)
    page.across(x - FOLD * k, x, y - 4, f"gập {FOLD:g}")
    page.across(x + WIDE * k, x + (WIDE + FOLD) * k, y - 4, f"gập {FOLD:g}")
    page.down(y, foot, x - FOLD * k - 4, f"{HIGH:g}", left=True)
    page.put(body() + edge, x, foot + 30, 1)
    page.say("cỡ thật khi in đúng 100 %", x, foot + 30 + HIGH + 6)
    y = foot + 34
    page.notes("Hình dệt", (f"Hai màu sợi: chữ mực, nền sáng. Cỡ chữ {mm(SIZE)}, chữ thường cao {mm(low)}, nét mảnh nhất {mm(part, 2)}.", "May bốn cạnh, cách mép 1,5."), x + WIDE + 14, y, 62)
    page.notes("Xưởng dệt cho số", ("Mật độ sợi, chữ nhỏ nhất và nét mảnh nhất dệt được, co rút, độ dày.", "Chưa dệt thử."), x + WIDE + 84, y, 62)
    page.save(FOLDER / "tag-drawing.svg")


if __name__ == "__main__":
    main()
    sound, planted = faults(), faults(4.0)
    print("woven tag:", sound or "no fault", "| planted small letters:", planted or "MISSED")
    if sound or ("--prove" in sys.argv and not planted):
        raise SystemExit(1)
