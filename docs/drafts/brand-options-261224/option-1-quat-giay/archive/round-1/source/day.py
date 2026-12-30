"""Dây Tới Đây: the artwork of a woven or printed strap 2,440 x 38 mm, both faces, and its making drawing.

Run with design_os_brand importable: python source/day.py
Lengths along the strap are measured from the free end, where the brush lands. There is no surface record for it:
the tool records board and labels only, so no check of the tool covers these files.
"""
import json

from shapely.geometry import box

from brush import brush
import common as c

LONG, WIDE, INSET, STITCH = 2440.0, 38.0, 2.0, (2403.0, 2431.0)
NAME_END, FOLDER = LONG - 45, c.HERE / "strap"
NAME, AMOUNT = "Dây Tới Đây", "2,44 m, 1 kẹp"


def letters(text, size, face, x, y, fill=c.INK, anchor="end"):
    line = c.typeface.outline(face, text, size)
    along = {"start": 0, "middle": .5, "end": 1}[anchor] * line.width
    return f'<path transform="translate({x - along:.3f} {y:.3f})" d="{line.d}" fill="{fill}"/>', line.width


def faces():
    ink = brush(2070, WIDE - 2 * INSET, 760, strands=17, seed=9, ink=.4, gap=.8, first=.05, tail=1.0, rough=0, even=True, skips=16)
    size = (21.5, 15.5)
    name, wide = letters(NAME, size[0], c.DISPLAY, NAME_END, WIDE / 2 + 7)
    amount, _ = letters(AMOUNT, size[1], c.TEXT, NAME_END - wide - 6, WIDE / 2 + 5.4)
    from design_os_brand import compose
    for side, turn in (("front", None), ("back", True)):
        shapes = []
        for part in ink.geoms:                                 # the same brush on both faces, hair for hair through the cloth
            move = lambda r: [(x, WIDE - (y + INSET) if turn else y + INSET) for x, y in r.coords]
            shapes.append(type(part)(move(part.exterior), [move(r) for r in part.interiors]))
        body = f'<rect width="{LONG:g}" height="{WIDE:g}" fill="{c.MIST}"/>'
        body += "".join(f'<path d="{compose.path_of(s.simplify(.02))}" fill="{c.INK}"/>' for s in shapes) + name + amount
        FOLDER.mkdir(exist_ok=True)
        (FOLDER / f"strap-{side}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{LONG:g}mm" height="{WIDE:g}mm" '
                                                  f'viewBox="0 0 {LONG:g} {WIDE:g}">{body}</svg>\n', encoding="utf-8")
    return NAME_END - wide - 6 - c.width_of(AMOUNT, size[1])


def drawing(name_start):
    """One page at 1:4 for the whole length and 2:1 for the ring end."""
    out = []
    read = lambda side: (FOLDER / f"strap-{side}.svg").read_text(encoding="utf-8").split(">", 1)[1].rsplit("</svg>", 1)[0]
    say = lambda t, x, y, s=9, a="start": out.append(letters(t, s, c.TEXT, x, y, "#000000", a)[0])
    line = lambda a, b, d, e, extra="": out.append(f'<path d="M{a} {b}L{d} {e}" stroke="#000" stroke-width=".35" fill="none"{extra}/>')
    say("Dây Tới Đây: dây 2.440 x 38 mm, hai mặt. Số đo tính từ đầu tự do (mm). Tỷ lệ 1:4, đầu khoen 2:1.", 20, 20, 10)
    out += [f'<g transform="translate(20 {y}) scale(.25)">{read(side)}</g>' for side, y in (("front", 40), ("back", 72))]
    say("mặt trước", 20, 37, 7)
    say("mặt sau (lật theo cạnh dài)", 20, 68, 7)
    for mm, note in ((0, "0"), (760, "760: hết mực đặc"), (2070, "2070: hết nét"), (name_start, f"{name_start:.0f}: chữ"), (LONG, "2440")):
        x = 20 + mm / 4
        line(x, 84, x, 92)
        say(note, x, 111 if mm == name_start else 101, 7, "start" if mm == 0 else "end" if mm == LONG else "middle")
    x0, y0, k = 40, 140, 2.0
    out.append(f'<svg x="{x0}" y="{y0}" width="{270 * k}" height="{WIDE * k}" viewBox="{LONG - 270} 0 270 {WIDE}">'
               f'{read("front")}</svg>')
    a, b = (x0 + (s - (LONG - 270)) * k for s in STITCH)
    out.append(f'<path d="M{a} {y0 + 12}H{b}V{y0 + WIDE * k - 12}H{a}Z M{a} {y0 + 12}L{b} {y0 + WIDE * k - 12} M{b} {y0 + 12}L{a} {y0 + WIDE * k - 12}" '
               'stroke="#000" stroke-width=".6" stroke-dasharray="3 2" fill="none"/>')
    say("đường may hộp chéo: 2403 đến 2431, cách mép 6", x0, y0 + WIDE * k + 14, 8)
    say("2 khoen D lọt dây 38 mm ở đầu này", x0, y0 + WIDE * k + 26, 8)
    say("CHỖ ĐỂ TRỐNG, xưởng may cho số: phần gập qua khoen, lai đầu tự do, khổ dư khi cắt.", x0, y0 + WIDE * k + 46, 9)
    say("Không biết: chất dây, độ dày, co rút, độ bền màu, cỡ khoen và dây thép. Chưa thử dệt hay in.", x0, y0 + WIDE * k + 60, 9)
    (FOLDER / "strap-drawing.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="670mm" height="290mm" viewBox="0 0 670 290"><rect width="670" height="290" fill="#fff"/>'
                                              + "".join(out) + "</svg>\n", encoding="utf-8")


if __name__ == "__main__":
    start = faces()
    drawing(start)
    print(json.dumps({"strap": [LONG, WIDE], "text_from_mm": round(start, 1)}))
