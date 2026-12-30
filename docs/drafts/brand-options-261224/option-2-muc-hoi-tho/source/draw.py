"""Draw the woodblock sumi open breath ring + inline carved breath-wave chop for Yoga Đúng Biên Độ (Hướng 02)."""
from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from shapely.affinity import scale as shp_scale, translate
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

import brush as b
import common

HERE = common.HERE
MARK = HERE / "mark"
REFS = HERE / "refs"


def woodblock_enso(with_kasure: bool = True) -> Polygon | MultiPolygon:
    """Bold ~280° sumi open breath circle (-10° CCW to -290°/+70°), leaving an 80° open mouth at +30° (~4 o'clock)."""
    cx, cy = 38.0, 38.0
    rx, ry = 30.5, 29.8
    start_deg = -10.0
    end_deg = -290.0
    steps = 120
    discs = []

    def spine_point(s: float):
        ang = math.radians(start_deg + s * (end_deg - start_deg))
        r_mod = 1.0 + 0.014 * math.sin(2.0 * ang + 0.4)
        px = cx + rx * r_mod * math.cos(ang)
        py = cy + ry * r_mod * math.sin(ang)
        nx = math.cos(ang)
        ny = math.sin(ang)
        return px, py, nx, ny

    for i in range(steps + 1):
        s = i / steps
        px, py, _, _ = spine_point(s)
        if s < 0.14:
            k = s / 0.14
            rad = 5.4 + 0.4 * math.sin(k * math.pi * 0.5)
        elif s < 0.76:
            k = (s - 0.14) / 0.62
            rad = 5.8 - 0.7 * (k ** 1.05) + 0.2 * math.sin(math.pi * 2.0 * k)
        else:
            k = (s - 0.76) / 0.24
            # Confident rounded calligraphy lift down to r=3.4 (zero needle hairline collapse at 40px)
            rad = 5.1 - 1.7 * math.sin(k * math.pi * 0.5)
        discs.append(Point(px, py).buffer(rad, quad_segs=16))

    body = unary_union(discs)

    if with_kasure:
        # Carve two smooth asymmetrical woodblock kasure dry-brush ink channels exiting cleanly out the release tip
        cuts = []
        for s0, s1, offset, r_groove in ((0.64, 1.04, 1.45, 0.96), (0.79, 1.04, -1.35, 0.88)):
            pts = []
            for j in range(48):
                u = j / 47.0
                s = s0 + u * (s1 - s0)
                px, py, nx, ny = spine_point(s)
                pts.append((px + offset * nx, py + offset * ny))
            cuts.append(LineString(pts).buffer(r_groove, cap_style="round", join_style="round", quad_segs=12))
        body = body.difference(unary_union(cuts))

    settled = b.settle(body, ink=0.65, gap=1.35, min_area=8.0)
    if isinstance(settled, Polygon):
        return orient(settled, sign=1.0)
    parts = [orient(p, sign=1.0) for p in settled.geoms if p.area >= 8.0]
    return parts[0] if len(parts) == 1 else MultiPolygon(parts)


def carved_chop(side: float = 24.0) -> Polygon:
    """Hand-carved vermilion stone seal punched with ONE 180°-symmetric smooth horizontal breath wave (~)."""
    s = side / 24.0
    r = 2.6 * s
    cx, cy = side * 0.5, side * 0.5
    base = box(r, r, side - r, side - r).buffer(r, join_style="round", quad_segs=16)

    # Subtle gentle hand-hewn stone-seal pillow warmth (smooth low-frequency convex faces)
    ext = list(base.exterior.coords)[:-1]
    warm_pts = []
    for x, y in ext:
        dx, dy = x - cx, y - cy
        ang = math.atan2(dy, dx)
        cushion = 0.28 * s * math.cos(4.0 * ang)
        dist = math.hypot(dx, dy) or 1.0
        warm_pts.append((x + cushion * dx / dist, y + cushion * dy / dist))
    outer = Polygon(warm_pts).buffer(0.35 * s, quad_segs=12).buffer(-0.35 * s, quad_segs=12)

    # ONE calm gentle 180°-symmetric breath wave (low amplitude so never a snake/worm/mustache)
    wave_pts = []
    n_steps = 48
    for i in range(n_steps + 1):
        u = i / n_steps
        gx = (5.4 + u * 13.2) * s
        gy = (12.0 + 1.15 * math.sin(2.0 * math.pi * (u - 0.5))) * s
        wave_pts.append((gx, gy))
    wave = LineString(wave_pts).buffer(1.85 * s, cap_style="round", join_style="round", quad_segs=14)

    chop = outer.difference(wave)
    return orient(chop, sign=1.0)


def text_outline_path(
    text: str, size: float, tx: float, ty: float, font: Path = common.DISPLAY
) -> tuple[str, tuple[float, float, float, float], float]:
    """Return baked SVG path `d`, shifted `(x0, y0, x1, y1)` bounds, and advance width."""
    line = common.typeface.outline(font, text, size)
    pen = SVGPathPen(None)
    common.svg_reader.parse_path(line.d, TransformPen(pen, (1, 0, 0, 1, tx, ty)))
    bx0, by0, bx1, by1 = line.bounds
    return pen.getCommands(), (bx0 + tx, by0 + ty, bx1 + tx, by1 + ty), line.width


def compose_symbol(target_height: float | None = None, scale_factor: float = 1.0, with_kasure: bool = True):
    """Build tight ~1.03:1 woodblock open breath ring with inline chop centered in its +30° mouth."""
    enso = woodblock_enso(with_kasure=with_kasure)
    cx, cy = 38.0, 38.0
    chop_side = 23.0
    chop_raw = carved_chop(chop_side)

    # Nest chop cleanly inside the +30° mouth so clearance >= 4.4 from both ink ends without protruding outside ring bbox
    ux, uy = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))
    r_chop = 26.5
    best_chop = None
    for step in range(30):
        rc = r_chop + step * 0.4
        cand = translate(
            chop_raw,
            xoff=cx + rc * ux - chop_side * 0.5,
            yoff=cy + rc * uy - chop_side * 0.5,
        )
        if cand.distance(enso) >= 4.4:
            best_chop = cand
            break
    chop = best_chop if best_chop is not None else translate(
        chop_raw,
        xoff=cx + 28.5 * ux - chop_side * 0.5,
        yoff=cy + 28.5 * uy - chop_side * 0.5,
    )

    both = unary_union([enso, chop])
    bx0, by0, bx1, by1 = both.bounds
    enso = translate(enso, xoff=-bx0, yoff=-by0)
    chop = translate(chop, xoff=-bx0, yoff=-by0)
    W, H = bx1 - bx0, by1 - by0

    sc = (target_height / H) if target_height is not None else scale_factor
    if sc != 1.0:
        enso = shp_scale(enso, xfact=sc, yfact=sc, origin=(0, 0))
        chop = shp_scale(chop, xfact=sc, yfact=sc, origin=(0, 0))
        W *= sc
        H *= sc

    enso_out = orient(enso, sign=1.0) if isinstance(enso, Polygon) else MultiPolygon([orient(p, sign=1.0) for p in enso.geoms])
    return enso_out, orient(chop, sign=1.0), W, H


def write_svg(path: Path, width: float, height: float, elements: list[tuple[str, str, dict | None]]) -> None:
    """Write pure-path SVG in millimetres matching its viewBox."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.3f}mm" height="{height:.3f}mm" viewBox="0 0 {width:.3f} {height:.3f}">',
    ]
    for d, fill, attrs in elements:
        extra = ""
        if attrs:
            extra = " " + " ".join(f'{k}="{escape(str(v))}"' for k, v in attrs.items())
        lines.append(f'  <path d="{d}" fill="{fill}"{extra}/>')
    lines.append("</svg>\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    MARK.mkdir(parents=True, exist_ok=True)
    REFS.mkdir(parents=True, exist_ok=True)

    # 1. mark/seal.svg (24x24 hand-carved breath-wave stone chop)
    seal = carved_chop(24.0)
    sx0, sy0, sx1, sy1 = seal.bounds
    seal = translate(seal, xoff=-sx0, yoff=-sy0)
    seal_w, seal_h = sx1 - sx0, sy1 - sy0
    write_svg(MARK / "seal.svg", seal_w, seal_h, [(common.compose.path_of(seal), common.SEAL, {"fill-rule": "evenodd"})])

    # 2. mark/symbol.svg (~76x74 woodblock breath ring + inline stone chop)
    sym_ink, sym_chop, sym_w, sym_h = compose_symbol(with_kasure=True)
    write_svg(
        MARK / "symbol.svg",
        sym_w,
        sym_h,
        [
            (common.compose.path_of(sym_ink), common.INK, {"fill-rule": "evenodd"}),
            (common.compose.path_of(sym_chop), common.SEAL, {"fill-rule": "evenodd"}),
        ],
    )

    # 3. refs/vong-muc-ho.svg (hero reference with breathing room)
    pad = 8.0
    ref_ink = translate(sym_ink, xoff=pad, yoff=pad)
    ref_chop = translate(sym_chop, xoff=pad, yoff=pad)
    write_svg(
        REFS / "vong-muc-ho.svg",
        sym_w + 2 * pad,
        sym_h + 2 * pad,
        [
            (common.compose.path_of(ref_ink), common.INK, {"fill-rule": "evenodd"}),
            (common.compose.path_of(ref_chop), common.SEAL, {"fill-rule": "evenodd"}),
        ],
    )

    # 4. mark/master.svg (horizontal lockup: symbol h=34 left, 2-line Newsreader right)
    ms_ink, ms_chop, ms_w, ms_h = compose_symbol(target_height=34.0, with_kasure=True)
    m_size = 14.8
    ml1 = common.typeface.outline(common.DISPLAY, "Yoga Đúng", m_size)
    ml2 = common.typeface.outline(common.DISPLAY, "Biên Độ", m_size)
    ml1x0, ml1y0, ml1x1, ml1y1 = ml1.bounds
    ml2x0, ml2y0, ml2x1, ml2y1 = ml2.bounds
    m_text_x = ms_w + 7.5
    m_step = 17.0
    text_block_h = (ml2y1 + m_step) - ml1y0
    master_h = max(ms_h, text_block_h)
    ms_ink = translate(ms_ink, xoff=0.0, yoff=(master_h - ms_h) / 2.0)
    ms_chop = translate(ms_chop, xoff=0.0, yoff=(master_h - ms_h) / 2.0)
    text_top_y = (master_h - text_block_h) / 2.0
    md1, mb1, _ = text_outline_path("Yoga Đúng", m_size, m_text_x - ml1x0, text_top_y - ml1y0, font=common.DISPLAY)
    md2, mb2, _ = text_outline_path("Biên Độ", m_size, m_text_x - ml2x0, text_top_y - ml1y0 + m_step, font=common.DISPLAY)
    master_w = max(mb1[2], mb2[2]) + 0.5
    write_svg(
        MARK / "master.svg",
        master_w,
        master_h,
        [
            (common.compose.path_of(ms_ink), common.INK, {"fill-rule": "evenodd"}),
            (common.compose.path_of(ms_chop), common.SEAL, {"fill-rule": "evenodd"}),
            (md1, common.INK, None),
            (md2, common.INK, None),
        ],
    )

    # 5. mark/stacked.svg (editorial vertical lockup: symbol w=62 centered top, 2-line Newsreader below)
    st_ink, st_chop, st_sym_w, st_sym_h = compose_symbol(scale_factor=62.0 / sym_w, with_kasure=True)
    st_size = 14.0
    sl1 = common.typeface.outline(common.DISPLAY, "Yoga Đúng", st_size)
    sl2 = common.typeface.outline(common.DISPLAY, "Biên Độ", st_size)
    sl1x0, sl1y0, sl1x1, sl1y1 = sl1.bounds
    sl2x0, sl2y0, sl2x1, sl2y1 = sl2.bounds
    st_w = max(st_sym_w, sl1x1 - sl1x0, sl2x1 - sl2x0) + 1.0
    st_ink = translate(st_ink, xoff=(st_w - st_sym_w) / 2.0, yoff=0.0)
    st_chop = translate(st_chop, xoff=(st_w - st_sym_w) / 2.0, yoff=0.0)
    st_gap = 7.0
    st_step = 16.2
    st_base1 = st_sym_h + st_gap - sl1y0
    std1, _, _ = text_outline_path("Yoga Đúng", st_size, (st_w - (sl1x1 - sl1x0)) / 2.0 - sl1x0, st_base1, font=common.DISPLAY)
    std2, stb2, _ = text_outline_path("Biên Độ", st_size, (st_w - (sl2x1 - sl2x0)) / 2.0 - sl2x0, st_base1 + st_step, font=common.DISPLAY)
    st_h = stb2[3] + 0.5
    write_svg(
        MARK / "stacked.svg",
        st_w,
        st_h,
        [
            (common.compose.path_of(st_ink), common.INK, {"fill-rule": "evenodd"}),
            (common.compose.path_of(st_chop), common.SEAL, {"fill-rule": "evenodd"}),
            (std1, common.INK, None),
            (std2, common.INK, None),
        ],
    )

    # 6. mark/small.svg (1-ink Yoga Muc: solid smooth symbol h=32 left + BeVietnamPro-Medium 2-line right)
    sm_ink, sm_chop, sm_sym_w, sm_sym_h = compose_symbol(target_height=32.0, with_kasure=False)
    sm_size = 15.2
    bl1 = common.typeface.outline(common.TEXT, "Yoga Đúng", sm_size)
    bl2 = common.typeface.outline(common.TEXT, "Biên Độ", sm_size)
    bl1x0, bl1y0, bl1x1, bl1y1 = bl1.bounds
    bl2x0, bl2y0, bl2x1, bl2y1 = bl2.bounds
    sm_text_x = sm_sym_w + 6.5
    sm_step = 17.8
    sm_tb_h = (bl2y1 + sm_step) - bl1y0
    sm_h = max(sm_sym_h, sm_tb_h)
    sm_ink = translate(sm_ink, xoff=0.0, yoff=(sm_h - sm_sym_h) / 2.0)
    sm_chop = translate(sm_chop, xoff=0.0, yoff=(sm_h - sm_sym_h) / 2.0)
    sm_top_y = (sm_h - sm_tb_h) / 2.0
    bd1, bb1, _ = text_outline_path("Yoga Đúng", sm_size, sm_text_x - bl1x0, sm_top_y - bl1y0, font=common.TEXT)
    bd2, bb2, _ = text_outline_path("Biên Độ", sm_size, sm_text_x - bl2x0, sm_top_y - bl1y0 + sm_step, font=common.TEXT)
    sm_w = max(bb1[2], bb2[2]) + 0.5
    write_svg(
        MARK / "small.svg",
        sm_w,
        sm_h,
        [
            (common.compose.path_of(sm_ink), common.INK, {"fill-rule": "evenodd"}),
            (common.compose.path_of(sm_chop), common.INK, {"fill-rule": "evenodd"}),
            (bd1, common.INK, None),
            (bd2, common.INK, None),
        ],
    )

    print(
        f"seal={seal_w:.2f}x{seal_h:.2f} symbol={sym_w:.2f}x{sym_h:.2f} "
        f"master={master_w:.2f}x{master_h:.2f} stacked={st_w:.2f}x{st_h:.2f} "
        f"small={sm_w:.2f}x{sm_h:.2f} SMALL_RATIO={sm_h / sm_w:.4f}"
    )


if __name__ == "__main__":
    main()
