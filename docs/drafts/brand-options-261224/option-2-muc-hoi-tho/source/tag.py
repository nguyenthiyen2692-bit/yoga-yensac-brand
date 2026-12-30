"""Piece 6b: Woven cotton garment tag (82 x 19 mm) shared across linen blanket & cotton strap."""
from __future__ import annotations

import sys
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

HERE = common.HERE
OUT = HERE / "tag"


def outline_path(font: Path, text: str, size: float, x: float, y: float) -> str:
    line = common.typeface.outline(font, text, size)
    pen = SVGPathPen(None)
    common.svg_reader.parse_path(line.d, TransformPen(pen, (1, 0, 0, 1, x, y)))
    return pen.getCommands()


def build_woven_tag() -> None:
    W, H = 82.0, 19.0
    seal_svg = (HERE / "mark/seal.svg").read_text(encoding="utf-8")
    # Embed scaled 11x11 seal cleanly into woven cotton tag (2.5mm fold margins at left & right ends)
    d_name = outline_path(common.TEXT, "Yoga Đúng Biên Độ", 4.6, 20.0, 11.4)
    svg = f'''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{common.PAPER}"/>
  <line x1="6.0" y1="0.5" x2="6.0" y2="18.5" stroke="{common.STONE}" stroke-width="0.4" stroke-dasharray="1,1"/>
  <line x1="76.0" y1="0.5" x2="76.0" y2="18.5" stroke="{common.STONE}" stroke-width="0.4" stroke-dasharray="1,1"/>
  <svg x="7.5" y="4.0" width="11.0" height="11.0" viewBox="0 0 23.61 23.61">{seal_svg[seal_svg.index(">", seal_svg.index("<svg")) + 1:seal_svg.rindex("</svg>")]}</svg>
  <path d="{d_name}" fill="{common.INK}"/>
</svg>
'''
    (OUT / "woven-tag.svg").write_text(svg, encoding="utf-8")


def write_drawing() -> None:
    W, H = 260.0, 120.0
    l1 = "Nhãn vải dệt cotton thô 82 × 19 mm (gồm hai đầu gập may 6 mm)"
    l2 = "Dệt hai màu chỉ chàm Yoga Muc &amp; đỏ son Yoga Son trên nền sợi mộc"
    svg = f'''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{common.PAPER}"/>
  <rect x="28" y="34" width="164" height="38" fill="{common.PAPER}" stroke="{common.INK}" stroke-width="0.6"/>
  <line x1="40" y1="34" x2="40" y2="72" stroke="{common.SEAL}" stroke-dasharray="2,2"/>
  <line x1="180" y1="34" x2="180" y2="72" stroke="{common.SEAL}" stroke-dasharray="2,2"/>
  <g fill="{common.INK}" font-family="Be Vietnam Pro, sans-serif" font-size="6.4">
    <text x="28" y="20" font-size="8.5" font-weight="600" data-text="Bản vẽ kỹ thuật: Nhãn Dệt 82 × 19 mm">Bản vẽ kỹ thuật: Nhãn Dệt 82 × 19 mm</text>
    <text x="28" y="92" data-text="{l1}">{l1}</text>
    <text x="28" y="104" data-text="{l2}">{l2}</text>
  </g>
</svg>
'''
    (OUT / "tag-drawing.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    build_woven_tag()
    write_drawing()
    print("Built tag/woven-tag.svg and tag/tag-drawing.svg")


if __name__ == "__main__":
    main()
