"""Piece 6a: Khăn Gấp Nệm (180 x 125 cm linen blanket) & Dây Vừa Hôm Nay (2,44 m woven cotton strap)."""
from __future__ import annotations

import sys
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

HERE = common.HERE
OUT = HERE / "blanket"


def outline_path(font: Path, text: str, size: float, x: float, y: float) -> str:
    line = common.typeface.outline(font, text, size)
    pen = SVGPathPen(None)
    common.svg_reader.parse_path(line.d, TransformPen(pen, (1, 0, 0, 1, x, y)))
    return pen.getCommands()


def build_strap_art() -> None:
    """2440 x 38 mm cotton strap repeat artwork (for Blender wrap texture & maker spec)."""
    W, H = 610.0, 38.0  # 1:4 repeat scale pattern
    d1 = outline_path(common.TEXT, "Dây Vừa Hôm Nay", 5.2, 24.0, 21.0)
    d2 = outline_path(common.MONO, "2,44 m, cotton dệt", 3.6, 110.0, 20.5)
    # Lengthwise woven cotton selvedge stripes + horizontal breathing dash (zero vertical ruler ticks)
    stripes = (
        f'<rect x="0.0" y="3.8" width="{W}" height="1.4" fill="#b7aea0"/>'
        f'<rect x="0.0" y="32.8" width="{W}" height="1.4" fill="#b7aea0"/>'
        f'<rect x="24.0" y="28.0" width="150.0" height="1.2" rx="0.5" fill="{common.SEAL}"/>'
    )
    svg = f'''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{common.STONE}"/>
  {stripes}
  <path d="{d1}" fill="{common.INK}"/>
  <path d="{d2}" fill="{common.INK}"/>
</svg>
'''
    (OUT / "strap-art.svg").write_text(svg, encoding="utf-8")


def write_drawing() -> None:
    W, H = 360.0, 210.0
    l1 = "Khăn Gấp Nệm — 180 × 125 cm, vải lanh thô màu đá ấm, gập nâng hông hoặc lót gối êm"
    l2 = "Dây Vừa Hôm Nay — 2,44 m, cotton dệt rộng 38 mm kèm hai khoen D thép mờ"
    l3 = "Chỉ may viền gấp đôi quanh mép khăn; không tẩy trắng hóa chất"
    svg = f'''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{common.PAPER}"/>
  <g stroke="{common.INK}" stroke-width="0.6" fill="none">
    <rect x="28" y="38" width="170" height="106" rx="4" fill="{common.STONE}"/>
    <rect x="36" y="46" width="154" height="90" stroke-dasharray="2,2"/>
    <rect x="218" y="64" width="114" height="24" rx="2" fill="{common.CLAY}"/>
    <rect x="320" y="66" width="8" height="20" rx="2" fill="{common.INK}"/>
  </g>
  <g fill="{common.INK}" font-family="Be Vietnam Pro, sans-serif" font-size="6.4">
    <text x="28" y="22" font-size="8.5" font-weight="600" data-text="Bản vẽ kỹ thuật: Khăn Gấp Nệm &amp; Dây Cotton">Bản vẽ kỹ thuật: Khăn Gấp Nệm &amp; Dây Cotton</text>
    <text x="28" y="168" data-text="{l1}">{l1}</text>
    <text x="28" y="180" data-text="{l2}">{l2}</text>
    <text x="28" y="192" data-text="{l3}">{l3}</text>
  </g>
</svg>
'''
    (OUT / "blanket-drawing.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    build_strap_art()
    write_drawing()
    print("Built blanket/strap-art.svg and blanket/blanket-drawing.svg")


if __name__ == "__main__":
    main()
