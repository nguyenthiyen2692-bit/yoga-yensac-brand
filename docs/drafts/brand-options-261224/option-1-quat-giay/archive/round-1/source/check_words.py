"""Every word a piece carries, against the words this brand does not use (no health claim, promise, pain, score or degrees).

Run: python source/check_words.py [--prove]
Printed words are read from the composed artwork, plus the lines of the pieces the tool cannot record.
"""
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
BANNED = ["chữa", "trị", "đau", "giảm", "khỏi", "phục hồi", "tiến bộ", "mục tiêu", "điểm", "độ mở", "độ gập", "°", "kết quả",
          "mỗi ngày", "nhiệt", "vai gáy", "sen", "luân xa", "tuần"]
ARTWORK = ["fan", "fan-slow", "letter", "pull", "cards"]
# strap, cushion: the same strings their scripts set as outlines
OUTLINED = ["Dây Tới Đây", "2,44 m, 1 kẹp", "Gối Ba Tầng", "3 tấm, 1 quai", "Để ngồi. Rút một tấm, thấp một tầng.", "Dừng ở tầng còn dễ chịu."]


def printed():
    found = list(OUTLINED)
    for folder in ARTWORK:
        for path in sorted((HERE / folder).glob("*-artwork.svg")):
            found += [html.unescape(t) for t in re.findall(r'data-text="([^"]*)"', path.read_text(encoding="utf-8"))]
    return found


def bad(lines):
    return [(line, word) for line in lines for word in BANNED
            if (word in line if word == "°" else re.search(rf"(?<!\w){re.escape(word)}(?!\w)", line.lower()))]


if __name__ == "__main__":
    lines = printed()
    sources = "".join((HERE / "source" / f"{n}.py").read_text(encoding="utf-8") for n in ("day", "goi"))
    lost = [t for t in OUTLINED if t not in sources]
    if "--prove" in sys.argv:
        planted = bad(lines + ["Đỡ đau vai sau một tuần."])
        print(f"planted line caught: {planted}")
        raise SystemExit(0 if len(planted) == 2 else 1)
    print(f"{len(lines)} printed lines; banned: {bad(lines)}; lines no script sets: {lost}")
    raise SystemExit(1 if bad(lines) or lost or len(lines) < 40 else 0)
