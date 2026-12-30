"""Every word a reader meets, against the words this brand does not use (no health claim, promise, pain, score or degrees).

Run: python source/check_words.py [--prove]
Read from the composed artwork, from the pieces set as outlines, from the screens, from the drawings for the makers, and from the lines the board and the book print.
What the brand says it will never do is left out: it has to name those things.
"""
import html
import json
import re
import sys
from pathlib import Path

import screens

HERE = Path(__file__).resolve().parents[1]
BANNED = ["chữa", "trị", "đau", "giảm", "khỏi", "phục hồi", "tiến bộ", "mục tiêu", "điểm", "độ mở", "độ gập", "°", "kết quả",
          "mỗi ngày", "nhiệt", "vai gáy", "sen", "luân xa", "tuần"]
ARTWORK = ["fan", "fan-slow", "letter", "pull", "cards"]
# strap, cushion, woven tag: the same strings their scripts set as outlines
OUTLINED = ["Dây Tới Đây", "2,44 m, 1 kẹp", "Gối Ba Tầng", "3 tấm, 1 quai", "Rút một tấm thì thấp hơn.", "Ngồi vừa là được.", "Yoga Đúng Biên Độ"]


def pieces():
    found = list(OUTLINED)
    for folder in ARTWORK:
        for path in sorted((HERE / folder).glob("*-artwork.svg")):
            found += [html.unescape(t) for t in re.findall(r'data-text="([^"]*)"', path.read_text(encoding="utf-8"))]
    return found


def drawings():
    """The lines on the pages for the makers. The book prints them too."""
    found = []
    for path in sorted(HERE.glob("*/*-drawing.svg")):
        lines = [html.unescape(t) for t in re.findall(r'data-text="([^"]*)"', path.read_text(encoding="utf-8"))]
        if not lines:
            raise SystemExit(f"{path.name} keeps no line to read")
        found += [" ".join(lines)]                       # a sentence may run over two lines
    return found


def shown():
    """The screens, and what the board and the book say about the set."""
    data, plan = (json.loads((HERE / name).read_text(encoding="utf-8")) for name in ("brand.json", "board/board.json"))
    base, taste = data["foundation"], data["taste"]
    return [*(" ".join(rows) + ". " + line for rows, line in screens.POSTS.values()), screens.LINE, screens.LESSON,
            base["promise"], base["audience"], *base["proof"], *(hero["why"] for hero in taste["heroes"]), taste["lane"]["name"], taste["lane"]["why"],
            *(form["use"] for form in data["mark"]["forms"]), *(colour["name"] for colour in data["colours"]), *(rule["statement"] for rule in data["rules"]),
            plan["sample"], *(f"{one['name']}. {one['line']}" for one in plan["objects"]), *(f"{one['name']}, {one['size']}" for one in plan["drawings"]), *plan["open"], *drawings()]


def bad(lines):
    return [(line, word) for line in lines for word in BANNED
            if (word in line if word == "°" else re.search(rf"(?<!\w){re.escape(word)}(?!\w)", line.lower()))]


if __name__ == "__main__":
    on, about = pieces(), shown()
    sources = "".join((HERE / "source" / f"{n}.py").read_text(encoding="utf-8") for n in ("day", "goi", "tag"))
    lost = [t for t in OUTLINED if t not in sources]
    if "--prove" in sys.argv:
        planted = bad([*on, *about, "Đỡ đau vai sau một tuần."])
        print(f"planted line caught: {planted}")
        raise SystemExit(0 if len(planted) == 2 else 1)
    print(f"{len(on)} lines on the pieces, {len(about)} on screens, board and book; banned: {bad(on + about)}; lines no script sets: {lost}")
    raise SystemExit(1 if bad(on + about) or lost or len(on) < 60 or len(about) < 30 else 0)
