"""Dây Tới Đây: the artwork of a woven or printed strap 2,440 x 38 mm, both faces, and its making drawing.

Run with design_os_brand importable: python source/day.py
Lengths along the strap are measured from the free end, where the brush lands. There is no surface record for it:
the tool records board and labels only, so no check of the tool covers these files.
"""
import json

import brush as b
import common as c
import tag

LONG, WIDE, INSET, STITCH = 2440.0, 38.0, 2.0, (2403.0, 2431.0)
TAG_AT = STITCH[0] - 9 - tag.WIDE                          # the woven tag with the brand's name, between the stitched box and the words
NAME_END, FOLDER = TAG_AT - 12, c.HERE / "strap"
NAME, AMOUNT = "Dây Tới Đây", "2,44 m, 1 kẹp"


def letters(text, size, face, x, y, fill=c.INK, anchor="end"):
    line = c.typeface.outline(face, text, size)
    along = {"start": 0, "middle": .5, "end": 1}[anchor] * line.width
    return f'<path transform="translate({x - along:.3f} {y:.3f})" d="{line.d}" fill="{fill}"/>', line.width


def faces():
    ink = b.settle(b.brush(2055, WIDE - 2 * INSET, 640, seed=8, fine=.75, dot=.18, dry=.85, grain=1.6), ink=.42, gap=.84)
    size = (20.5, 14)
    amount, last = letters(AMOUNT, size[1], c.TEXT, NAME_END, WIDE / 2 + 6.6)
    name, wide = letters(NAME, size[0], c.DISPLAY, NAME_END - last - 7, WIDE / 2 + 6.6)
    from design_os_brand import compose
    for side, turn in (("front", None), ("back", True)):
        shapes = []
        for part in ink.geoms:                                 # the same brush on both faces, hair for hair through the cloth
            move = lambda r: [(x, WIDE - (y + INSET) if turn else y + INSET) for x, y in r.coords]
            shapes.append(type(part)(move(part.exterior), [move(r) for r in part.interiors]))
        body = f'<rect width="{LONG:g}" height="{WIDE:g}" fill="{c.MIST}"/>'
        body += "".join(f'<path d="{compose.path_of(s)}" fill="{c.INK}"/>' for s in shapes) + name + amount
        FOLDER.mkdir(exist_ok=True)
        (FOLDER / f"strap-{side}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{LONG:g}mm" height="{WIDE:g}mm" '
                                                  f'viewBox="0 0 {LONG:g} {WIDE:g}">{body}</svg>\n', encoding="utf-8")
    return NAME_END - last - 7 - wide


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
    for mm, note in ((0, "0"), (640, "640: hết mực đặc"), (2055, "2055: hết nét"), (name_start, f"{name_start:.0f}: chữ"), (LONG, "2440")):
        x = 20 + mm / 4
        line(x, 84, x, 92)
        say(note, x, 111 if mm == name_start else 101, 7, "start" if mm == 0 else "end" if mm == LONG else "middle")
    x0, y0, k = 40, 140, 2.0
    out.append(f'<svg x="{x0}" y="{y0}" width="{270 * k}" height="{WIDE * k}" viewBox="{LONG - 270} 0 270 {WIDE}">'
               f'{read("front")}</svg>')
    a, b = (x0 + (s - (LONG - 270)) * k for s in STITCH)
    out.append(f'<path d="M{a} {y0 + 12}H{b}V{y0 + WIDE * k - 12}H{a}Z M{a} {y0 + 12}L{b} {y0 + WIDE * k - 12} M{b} {y0 + 12}L{a} {y0 + WIDE * k - 12}" '
               'stroke="#000" stroke-width=".6" stroke-dasharray="3 2" fill="none"/>')
    spot = x0 + (TAG_AT - (LONG - 270)) * k
    out.append(f'<g transform="translate({spot} {y0 + (WIDE - tag.HIGH) * k / 2}) scale({k})">{tag.body()}<rect width="{tag.WIDE:g}" height="{tag.HIGH:g}" fill="none" stroke="#000" stroke-width=".25"/></g>')
    say(f"nhãn dệt {tag.WIDE:g} x {tag.HIGH:g} (xem tag/tag-drawing.svg), may phẳng ở mặt trước, giữa khổ dây, từ {TAG_AT:g} đến {TAG_AT + tag.WIDE:g}", x0, y0 + WIDE * k + 38, 8)
    say("đường may hộp chéo: 2403 đến 2431, cách mép 6", x0, y0 + WIDE * k + 14, 8)
    say("2 khoen D lọt dây 38 mm ở đầu này", x0, y0 + WIDE * k + 26, 8)
    say("CHỖ ĐỂ TRỐNG, xưởng may cho số: phần gập qua khoen, lai đầu tự do, khổ dư khi cắt.", x0, y0 + WIDE * k + 58, 9)
    say("Không biết: chất dây, độ dày, co rút, độ bền màu, cỡ khoen và dây thép.", x0, y0 + WIDE * k + 72, 9)
    say("Chưa thử: dệt, in, sức chịu kéo, khoen có trượt không, mực mòn khi dùng.", x0, y0 + WIDE * k + 84, 9)
    (FOLDER / "strap-drawing.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="670mm" height="306mm" viewBox="0 0 670 306"><rect width="670" height="306" fill="#fff"/>'
                                              + "".join(out) + "</svg>\n", encoding="utf-8")


if __name__ == "__main__":
    start = faces()
    drawing(start)
    print(json.dumps({"strap": [LONG, WIDE], "text_from_mm": round(start, 1)}))
