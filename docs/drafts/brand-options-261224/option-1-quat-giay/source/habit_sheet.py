"""The three-minute habit sheet: an A4 page to colour in, then fold into a fan.
Every row is one pleat. Folded in a zigzag and pinched at the left end, the sheet opens as a fan and shows the reader's own strokes.
Run with design_os_brand importable: python source/habit_sheet.py"""
from math import radians
from random import Random

from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from design_os_brand import compose
from draw import HERE, INK, NAME, PAPER, SEAL, TEXT, name
from habit_sheet_helpers import MIST, put, say, stamp

WIDE, HIGH, ROWS = 210, 297, 12
STEP = HIGH / ROWS
BAR, END, WORDS = 44, 116, 122  # the blade that is coloured in, then the words
QUESTIONS = [
    ("Lưng dưới có chỗ tựa,", "hai bàn chân đặt vững?"),
    ("Màn hình ở thẳng", "trước mặt?"),
    ("Bàn phím đủ gần để", "khuỷu tay ở sát thân?"),
    ("Chuột nằm sát bàn phím,", "tay không phải với?"),
    ("Cổ tay thẳng hàng với", "cẳng tay khi gõ?"),
    ("Làm trên laptop: có bàn phím", "và chuột rời?"),
    ("Trong ngày có lúc đứng lên,", "đi vài bước?"),
]


def blade(row, begin, end, inset=0):
    """A piece of the pleat between two distances. It widens with the fan, so no neighbour covers it when the sheet is folded."""
    middle, half = STEP * (row + .5), lambda x: STEP / 2 * x / WIDE * .8 - inset
    return Polygon([(begin + inset, middle - half(begin)), (end - inset, middle - half(end)), (end - inset, middle + half(end)),
                    (begin + inset, middle + half(begin))])


def rib(row):
    return blade(row, 9, 38).buffer(-.4).buffer(.4)


def strip(row):
    """An empty blade in three parts: rarely, sometimes, often."""
    whole, third = blade(row, BAR, END), (END - BAR) / 3
    marks = [box(BAR + third * k - .17, 0, BAR + third * k + .17, HIGH).intersection(whole) for k in (1, 2)]
    return unary_union([whole.difference(blade(row, BAR, END, .35)), *marks])


def folded(strokes, wide=150):
    """The sheet itself, coloured in, folded and opened: every pleat turned about the pinched end and pressed narrower."""
    rng, step, narrow = Random(5), wide / ROWS, radians(wide / ROWS) * 206 / STEP
    inner = sheet().split(">", 1)[1].rsplit("</svg>", 1)[0]
    clips, parts = [], []
    for row in range(ROWS):
        turn = (180 - wide) / 2 + step * (row + .5) - 180
        ends = [(0, STEP * (row + .5)), (210, STEP * row), (210, STEP * (row + 1))]
        clips.append(f'<clipPath id="p{row}"><path d="{compose.path_of(Polygon(ends))}"/></clipPath>')
        ink, long = "", strokes[row - 3] if 3 <= row < 3 + len(strokes) else 0
        if long:
            end, middle = BAR + (END - BAR) * long, STEP * (row + .5)
            hairs = [box(BAR, middle - 6 + n * .8, end - rng.uniform(0, 9), middle - 6 + n * .8 + rng.uniform(.6, .84)) for n in range(15)]
            ink = put(unary_union(hairs).intersection(blade(row, BAR, END, .8)), INK)
        shade = f'<path d="{compose.path_of(Polygon(ends))}" fill="{INK}" fill-opacity="{.09 if row % 2 else 0}"/>'
        parts.append(f'<g transform="rotate({turn:.3f}) scale(1 {narrow:.4f}) translate(0 {-STEP * (row + .5):.3f})">'
                     f'<g clip-path="url(#p{row})"><use href="#sheet"/>{ink}{shade}</g></g>')
    return f'<defs><g id="sheet">{inner}</g>{"".join(clips)}</defs>{"".join(parts)}{put(Point(0, 0).buffer(7), INK)}'


def lines(row, words, size, x=WORDS, font=TEXT, ink=INK):
    """Words centred on the middle of a pleat, one line or two."""
    lead = size * 1.36
    first = STEP * (row + .5) + size * .34 - lead * (len(words) - 1) / 2
    return "".join(say(text, x, first + lead * k, size, ink, font) for k, text in enumerate(words))


def sheet():
    parts = [put(rib(row), INK) for row in range(ROWS)]
    folds = unary_union([LineString([(x, STEP * k), (x + 2.2, STEP * k)]).buffer(.1) for k in range(1, ROWS) for x in range(6, 204, 5)])
    parts += [put(folds, "#656b70"), lines(0, ["Phiếu Tự Soi"], 13.5, 84, NAME), stamp(13, 191, STEP / 2, PAPER)[1],
              lines(1, ["Thói Quen Cơ Thể 3 Phút"], 9.8, 84, NAME)]
    parts += [put(strip(2), INK), lines(2, ["Tô từ trong ra ngoài,", "đúng nhiều thì tô dài."], 4.6)]
    third = (END - BAR) / 3
    parts += [say(word, BAR + third * k + 1.6, STEP * 2.5 + 1, size, INK, TEXT)
              for k, (word, size) in enumerate((("ít khi", 2.9), ("có lúc", 3.1), ("thường xuyên", 3.1)))]
    for number, question in enumerate(QUESTIONS):
        parts += [put(strip(number + 3), INK), lines(number + 3, question, 4.6)]
    parts.append(lines(10, ["Gấp dích dắc, kẹp đầu trái, xoè ra.", "Nếp nào ngắn nhất, chỉnh thử tuần này."], 4))
    ink, red = name(["Yoga Đúng Biên Độ"], 8.2, 0)
    down = STEP * 11 + 9.6
    parts += [put(translate(ink, WORDS, down), INK), put(translate(red, WORDS, down), SEAL),
              say("Để tự quan sát, không để chẩn đoán.", WORDS, down + 6.4, 3, INK, TEXT),
              say("Đau kéo dài hay đau tăng thì đi khám.", WORDS, down + 10.4, 3, INK, TEXT)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDE} {HIGH}" width="{WIDE}mm" height="{HIGH}mm">'
            f'<rect width="{WIDE}" height="{HIGH}" fill="#ffffff"/>{"".join(parts)}</svg>\n')


if __name__ == "__main__":
    (HERE / "paper").mkdir(exist_ok=True)
    (HERE / "paper/habit-sheet.svg").write_text(sheet(), encoding="utf-8")
    drawn = f'<g transform="translate(222 232)">{folded((.9, .62, .35, .74, .5, .2, .84))}</g>'
    (HERE / "paper/habit-sheet-folded.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 444 256"><rect width="444" height="256" fill="{MIST}"/>{drawn}</svg>\n', encoding="utf-8")
