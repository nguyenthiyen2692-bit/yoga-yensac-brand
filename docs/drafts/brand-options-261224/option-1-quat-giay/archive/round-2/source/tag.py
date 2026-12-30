"""The woven tag with the name, one drawing for Dây Tới Đây and Gối Ba Tầng.

Run with design_os_brand importable: python source/tag.py [--prove]
The name stands on one line, so the open question of where the logo breaks does not touch it. Two yarns: ink letters on a pale ground.
The two limits below only guard this drawing against getting finer. THE WEAVER MUST SAY what the loom holds. Nothing was woven yet.
"""
import sys

from shapely.geometry import box

from design_os_brand import compose, measure, svg

import common as c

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
    wide, k, notes = 212, 2.0, []
    _, part, low = measured()
    comma = lambda v: f"{v:g}".replace(".", ",")
    say = lambda text, x, y, s=4.2: notes.append(f'<path transform="translate({x} {y})" d="{c.typeface.outline(c.TEXT, text, s).d}" fill="#000"/>')
    say("Nhãn dệt mang tên, dùng cho Dây Tới Đây và Gối Ba Tầng. Trên 1:1, dưới 2:1 (mm).", 12, 12, 4.6)
    say(f"thành phẩm {WIDE:g} x {HIGH:g}; gập xuống mỗi đầu {FOLD:g}; may bốn cạnh, cách mép 1,5", 12, 46)
    say(f"cỡ chữ {comma(SIZE)}, chữ thường cao {comma(round(low, 1))}, nét mảnh nhất {comma(round(part, 2))}. Hai màu sợi: chữ mực, nền sáng.", 12, 53)
    y = 62
    notes.append(f'<g transform="translate(12 20)">{body()}<rect width="{WIDE:g}" height="{HIGH:g}" fill="none" stroke="#000" stroke-width=".25"/></g>')
    notes.append(f'<g transform="translate({12 + FOLD * k} {y}) scale({k})">{body()}'
                 f'<rect x="{-FOLD}" width="{WIDE + 2 * FOLD}" height="{HIGH}" fill="none" stroke="#000" stroke-width=".2"/>'
                 f'<path d="M0 0V{HIGH}M{WIDE} 0V{HIGH}" stroke="#000" stroke-width=".2" stroke-dasharray="1.4 1"/>'
                 f'<rect x="1.5" y="1.5" width="{WIDE - 3}" height="{HIGH - 3}" fill="none" stroke="#000" stroke-width=".15" stroke-dasharray=".8 .6"/></g>')
    say("XƯỞNG DỆT CHO SỐ: mật độ sợi, chữ nhỏ nhất và nét mảnh nhất dệt được, co rút, độ dày.", 12, y + HIGH * k + 10)
    say("Chưa dệt thử.", 12, y + HIGH * k + 17)
    (FOLDER / "tag-drawing.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{wide}mm" height="124mm" viewBox="0 0 {wide} 124">'
                                            f'<rect width="{wide}" height="124" fill="#fff"/>{"".join(notes)}</svg>\n', encoding="utf-8")


if __name__ == "__main__":
    main()
    sound, planted = faults(), faults(4.0)
    print("woven tag:", sound or "no fault", "| planted small letters:", planted or "MISSED")
    if sound or ("--prove" in sys.argv and not planted):
        raise SystemExit(1)
