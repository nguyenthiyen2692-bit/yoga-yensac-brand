"""Build screen assets from the same brand drawings & palette: avatar, cover, 3 posts, live-frame."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

HERE = common.HERE
OUT = HERE / "screen"

POSTS = {
    "post-1": (["Lớp 6–10 người", "Bật camera để thấy nhau"], "Không tập theo mẫu hoàn hảo — chỉ dừng đúng biên độ hôm nay."),
    "post-2": (["Dừng trước chỗ gồng", "Giữ hơi thở còn êm"], "Khi vai tự rướn lên hay hơi thở nín lại, đó là lúc lùi một nhịp."),
    "post-3": (["Tự soi 3 phút", "Trước buổi tập đầu"], "Bảy câu hỏi thói quen hàng ngày — quan sát rõ, không chấm bài."),
}
LINE = "Tập chậm, giữ hơi thở vừa biên độ hôm nay"
LESSON = "Lớp nhỏ 6–10 người · bật camera · tập chậm, dừng trước chỗ gồng"


def _embed(svg_path: Path, x: float, y: float, w: float, h: float, recolour: dict | None = None) -> str:
    src = svg_path.read_text(encoding="utf-8")
    if recolour:
        for old, new in recolour.items():
            src = src.replace(old, new)
    vb_start = src.index('viewBox="') + 9
    vb = src[vb_start:src.index('"', vb_start)]
    body = src[src.index(">", src.index("<svg")) + 1:src.rindex("</svg>")]
    return f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{vb}">{body}</svg>'


def _txt(font: Path, text: str, size: float, x: float, y: float, fill: str, align: str = "start") -> str:
    line = common.typeface.outline(font, text, size)
    x0, _, x1, _ = line.bounds
    tx = x - (x0 + (x1 - x0) * (0.5 if align == "center" else 1.0 if align == "end" else 0.0))
    pen = SVGPathPen(None)
    common.svg_reader.parse_path(line.d, TransformPen(pen, (1, 0, 0, 1, tx, y)))
    return f'<path d="{pen.getCommands()}" fill="{fill}"/>'


def _save(name: str, w: int, h: int, body: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    svg = (
        f'<?xml version="1.0" encoding="utf-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f'{body}\n</svg>\n'
    )
    svg_p = OUT / f"{name}.svg"
    png_p = OUT / f"{name}.png"
    svg_p.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), str(svg_p), "-o", str(png_p)], check=True)


def main() -> None:
    sym = HERE / "mark/symbol.svg"
    seal = HERE / "mark/seal.svg"

    # 1. avatar.svg/png (800x800, crisp standalone seal readable down to 40 px)
    _save(
        "avatar",
        800,
        800,
        "\n".join([
            f'  <rect width="800" height="800" fill="{common.PAPER}"/>',
            f'  {_embed(seal, 150, 150, 500, 500)}',
        ]),
    )

    # 2. cover.svg/png (1600x900 Facebook/banner ratio)
    _save(
        "cover",
        1600,
        900,
        "\n".join([
            f'  <rect width="1600" height="900" fill="{common.PAPER}"/>',
            f'  <rect x="0" y="0" width="540" height="900" fill="{common.STONE}"/>',
            f'  {_embed(sym, 125, 290, 290, 260)}',
            f'  {_txt(common.MONO, "LỚP THỰC HÀNH YOGA · MỰC & HƠI THỞ", 24, 650, 270, common.SEAL_DEEP)}',
            f'  {_txt(common.DISPLAY, "Yoga Đúng Biên Độ", 92, 650, 385, common.INK)}',
            f'  {_txt(common.TEXT, LINE, 36, 650, 480, common.INK)}',
            f'  <line x1="650" y1="540" x2="1460" y2="540" stroke="{common.CLAY}" stroke-width="4"/>',
            f'  {_txt(common.MONO, LESSON.upper(), 22, 650, 600, common.INK)}',
        ]),
    )

    # 3-5. post-1, post-2, post-3 (1080x1350 IG portrait 4:5; paper / stone / clay cadence)
    post_palettes = {
        "post-1": (common.PAPER, common.STONE, common.SEAL_DEEP),
        "post-2": (common.STONE, common.PAPER, common.INK),
        "post-3": (common.CLAY, common.PAPER, common.INK),
    }
    for name, (lines, body_line) in POSTS.items():
        bg, band, accent = post_palettes[name]
        # Simple balanced word-wrap for body_line around 30 chars
        words = body_line.split()
        wrapped, cur = [], ""
        for w in words:
            if len(cur) + len(w) + 1 > 34:
                wrapped.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        if cur:
            wrapped.append(cur)

        parts = [
            f'  <rect width="1080" height="1350" fill="{bg}"/>',
            f'  <rect x="0" y="960" width="1080" height="390" fill="{band}"/>',
            f'  {_embed(sym, 100, 110, 180, 162)}',
            f'  {_txt(common.MONO, "YOGA ĐÚNG BIÊN ĐỘ", 26, 320, 198, accent)}',
        ]
        y_head = 460
        for ln in lines:
            parts.append(f'  {_txt(common.DISPLAY, ln, 72, 100, y_head, common.INK)}')
            y_head += 96
        y_body = 760
        for wl in wrapped:
            parts.append(f'  {_txt(common.TEXT, wl, 42, 100, y_body, common.INK)}')
            y_body += 62
        # Clean footer wave bar & small chop seal in band (also crops cleanly for studio/board.py pattern crop!)
        parts.append(f'  {_embed(seal, 100, 1085, 130, 130)}')
        parts.append(f'  {_txt(common.TEXT, "Dừng lại ở chỗ hơi thở còn giữ được êm.", 34, 270, 1162, common.INK)}')
        _save(name, 1080, 1350, "\n".join(parts))

    # 6. live-frame.svg/png (1920x1080 Zoom/Meet studio frame)
    _save(
        "live-frame",
        1920,
        1080,
        "\n".join([
            f'  <rect width="1920" height="1080" fill="{common.PAPER}"/>',
            f'  <rect x="44" y="44" width="1832" height="900" rx="18" fill="{common.STONE}" stroke="{common.INK}" stroke-width="2" stroke-opacity="0.25"/>',
            f'  {_embed(sym, 64, 962, 104, 93)}',
            f'  {_txt(common.DISPLAY, "Yoga Đúng Biên Độ", 40, 192, 1020, common.INK)}',
            f'  {_txt(common.TEXT, "Lớp live 6–10 người · bật camera · dừng trước chỗ gồng", 28, 1856, 1018, common.SEAL_DEEP, align="end")}',
        ]),
    )
    print("Built 6 screen SVG+PNG assets")


if __name__ == "__main__":
    main()
