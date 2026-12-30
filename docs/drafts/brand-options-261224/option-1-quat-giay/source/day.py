"""Dây Tới Đây: the artwork of a woven or printed strap 2,440 x 38 mm, both faces, and its making drawing.

Run with design_os_brand importable: python source/day.py
Lengths along the strap are measured from the free end, where the brush lands. There is no surface record for it:
the tool records board and labels only, so no check of the tool covers these files.
"""
import json

import brush as b
import common as c
import tag
from sheet import BLANK, EDGE, WIDE as SHEET, Sheet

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
    """The whole strap from both sides, and its ring end larger, where the words, the woven tag and the seam are."""
    page, room = Sheet("Dây tập 2440 × 38 mm, in cả hai mặt"), SHEET - 2 * EDGE
    read = lambda side: (FOLDER / f"strap-{side}.svg").read_text(encoding="utf-8").split(">", 1)[1].rsplit("</svg>", 1)[0]
    k = room / LONG
    for side, y, words in (("front", 21, "Mặt trước. Số đo tính từ đầu tự do."), ("back", 33.5, "Mặt sau, lật theo cạnh dài. Cùng một nét mực, cùng chữ.")):
        page.say(words, EDGE, y - 1.6)
        page.put(read(side), EDGE, y, k)
    for spot, words, anchor in ((0, "0", "start"), (640, "640: hết mực đặc", "middle"), (2055, "2055: hết nét", "middle"), (LONG, "2440", "end")):
        page.tick(EDGE + spot * k, 38.5, words, anchor=anchor)
    left = name_start - 14
    k = room / (LONG - left)
    x = lambda spot: EDGE + (spot - left) * k
    for side, y, words in (("front", 60, f"Đầu có khoen, mặt trước, khổ dây {WIDE:g}"), ("back", 112, "Đầu có khoen, mặt sau: không có nhãn")):
        page.say(words, EDGE, y - 2)
        page.put(read(side), EDGE, y, k, (left, 0, LONG - left, WIDE))
        a, b, top, foot = x(STITCH[0]), x(STITCH[1]), y + 6 * k, y + (WIDE - 6) * k
        page.draw(f"M{a:.2f} {top:.2f}H{b:.2f}V{foot:.2f}H{a:.2f}ZL{b:.2f} {foot:.2f}M{b:.2f} {top:.2f}L{a:.2f} {foot:.2f}", .3, "1.6 1")
    page.put(tag.body() + f'<rect width="{tag.WIDE:g}" height="{tag.HIGH:g}" fill="none" stroke="#000" stroke-width=".3"/>', x(TAG_AT), 60 + (WIDE - tag.HIGH) / 2 * k, k)
    low = 60 + WIDE * k
    page.tick(x(name_start), low, f"{name_start:.0f}: chữ")
    page.across(x(TAG_AT), x(TAG_AT + tag.WIDE), low + 4, f"nhãn dệt, {TAG_AT:g} đến {TAG_AT + tag.WIDE:g}", below=True)
    page.across(x(STITCH[0]), x(STITCH[1]), low + 4, "may", below=True)
    y, third = 152, (room - 12) / 3
    page.notes("May", (f"Hộp chéo từ {STITCH[0]:g} đến {STITCH[1]:g}, cách mép 6.", "2 khoen chữ D lọt dây 38 ở đầu này.", f"Nhãn {tag.WIDE:g} × {tag.HIGH:g} may phẳng, chỉ ở mặt trước."), EDGE, y, third)
    page.notes("Xưởng cho số", (f"Phần gập qua khoen: {BLANK}", f"Lai đầu tự do: {BLANK}", f"Khổ dư khi cắt: {BLANK}"), EDGE + third + 6, y, third)
    page.notes("Chưa biết, chưa thử", ("Chất dây, độ dày, co rút, cỡ khoen.", "Sức chịu kéo, khoen có trượt không, mực có phai hay mòn không."), EDGE + 2 * third + 12, y, third)
    page.save(FOLDER / "strap-drawing.svg")


if __name__ == "__main__":
    start = faces()
    drawing(start)
    print(json.dumps({"strap": [LONG, WIDE], "text_from_mm": round(start, 1)}))
