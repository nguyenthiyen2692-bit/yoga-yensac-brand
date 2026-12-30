"""Shared helpers for Yoga Đúng Biên Độ (Option 2 — Mực Hơi Thở): colours, fonts, drawn dielines, layouts, and record updates."""
import json
from math import cos, radians, sin
from pathlib import Path

from shapely.geometry import box
from shapely.ops import unary_union

from design_os_brand import compose, record as rec, svg as svg_reader, typeface

HERE = Path(__file__).resolve().parents[1]

INK = "#1c232b"
SEAL = "#c8523b"
SEAL_DEEP = "#a2341f"
STONE = "#e6dfd3"
CLAY = "#ebd6cb"
PAPER = "#fbf8f2"

DISPLAY = HERE / "fonts/Newsreader-SemiBold.ttf"
MONO = HERE / "fonts/IBMPlexMono-Medium.ttf"
TEXT = HERE / "fonts/BeVietnamPro-Medium.ttf"

PRESS = {
    "condition": "Giấy không tráng phủ, xưởng xác nhận lại",
    "profile_name": "Euroscale Uncoated v2",
    "profile_sha256": "990ff8ae33980a5d51846e17afef684946f659e2f834eb1b8eefa63ecb6ce316",
}

SMALL_RATIO = 0.2723  # height/width ratio of mark/small.svg (set by draw.py)
SEAL_RATIO = 1.000   # height/width ratio of mark/seal.svg
CONTACT_BACK_LINES = (
    "Lớp online",
    "Fanpage: facebook.com/yensac10",
    "Liên hệ qua inbox Fanpage",
    "để biết thêm thông tin",
)


def font_of(role: str) -> Path:
    return {"display": DISPLAY, "label": MONO, "text": TEXT}.get(role, TEXT)


def at(radius: float, degrees: float, x: float = 0.0, y: float = 0.0) -> tuple[float, float]:
    return x + radius * cos(radians(degrees)), y - radius * sin(radians(degrees))


def width_of(words: str, size: float, face: str = "text") -> float:
    return typeface.outline(font_of(face), words, size).width


def segments(points, closed: bool = False) -> str:
    pts = list(points) + ([points[0]] if closed else [])
    return "".join(f'<line x1="{a:.3f}" y1="{b:.3f}" x2="{c:.3f}" y2="{d:.3f}"/>' for (a, b), (c, d) in zip(pts, pts[1:]))


def form(path: Path, wide: float, high: float, names: dict, cut, crease=(), pleat=(), glue=(), holes=(), perf=()):
    """Emit a drawn dieline SVG in mm with standard layers and return its outer bounding dimensions."""
    layers = {
        "CUT": "".join(segments(r, True) for r in [cut, *holes]),
        "CREASE": "".join(segments(l) for l in crease),
        "PLEAT": "".join(segments(l) for l in pleat),
        "PERF": "".join(segments(l) for l in perf),
        "GLUE": "".join(segments(l) for l in glue),
    }
    body = "".join(f'<g id="{k}">{v}</g>' for k, v in layers.items() if v or k in {"CUT", "CREASE", "PLEAT", "GLUE"})
    pts = "".join(f'<circle id="{n}" cx="{x:.3f}" cy="{y:.3f}" r="0.5"/>' for n, (x, y) in names.items())
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide:g} {high:g}" fill="none" stroke="#000000" stroke-width="0.2">'
        f'{body}<g id="NAMES" stroke="none">{pts}</g></svg>\n',
        encoding="utf-8",
    )
    every = [p for ring in (cut, *holes) for p in ring]
    return {
        "width": round(max(p[0] for p in every) - min(p[0] for p in every), 2),
        "height": round(max(p[1] for p in every) - min(p[1] for p in every), 2),
    }


def picture(path: Path, parts, page):
    """Write a cropped SVG scene asset in mm and return its tight union bounds."""
    paths = "".join(f'<path d="{compose.path_of(shape.simplify(0.008))}" fill="{ink}"/>' for shape, ink in parts if not shape.is_empty)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {page[0]:g} {page[1]:g}">{paths}</svg>\n', encoding="utf-8")
    return unary_union([s.area for s in svg_reader.read(path).shapes]).bounds


def scene(folder: str, name: str, parts, page, corner, panels):
    low = picture(HERE / folder / f"{name}.svg", parts, page)
    return {
        "panels": panels,
        "file": f"{folder}/{name}.svg",
        "x": round(low[0] - corner[0], 3),
        "y": round(low[1] - corner[1], 3),
        "width": round(low[2] - low[0], 3),
    }


def contact_back_items(panel: str, corner, x: float, y: float, size: float = 2.4):
    return [
        words(panel, corner, x, y, CONTACT_BACK_LINES[:2], size, face="text", colour="ink", leading=1.1),
        words(panel, corner, x, y + size * 2.6, CONTACT_BACK_LINES[2:], size, face="text", colour="ink", leading=1.1),
    ]


def words(panel: str, corner, x: float, y: float, lines, size: float, face: str = "display", turn: float = 0, align: str = "start", colour: str = "ink", **more):
    item = {
        "panel": panel,
        "kind": "text",
        "x": round(x - corner[0], 3),
        "y": round(y - corner[1], 3),
        "size_mm": round(size, 2),
        "font": face,
        "colour": colour,
        "lines": list(lines),
        "align": align,
        **more,
    }
    if turn % 360:
        item["turn"] = round(turn % 360, 3)
    return item


def mark_item(panel: str, corner, middle, width: float, turn: float = 0, high: float = 1.0, recolour=None):
    from shapely.affinity import rotate
    half = rotate(box(0, 0, width, width * high), turn, origin=(0, 0)).bounds
    out = {
        "panel": panel,
        "kind": "mark",
        "x": round(middle[0] - (half[2] - half[0]) / 2 - corner[0], 3),
        "y": round(middle[1] - (half[3] - half[1]) / 2 - corner[1], 3),
        "width": width,
    }
    if recolour:
        out["recolour"] = recolour
    if turn % 360:
        out["turn"] = round(turn % 360, 3)
    return out


def layout(folder: str, name: str, floods, scenes, items):
    plan = {"floods": floods, "scenes": scenes, "items": items}
    (HERE / folder / f"{name}-layout.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def surface(ident: str, what: str, folder: str, name: str, size: dict, mark_width: float, poses=None, form_id: str = "seal"):
    entry = {
        "id": ident,
        "object": what,
        "material": "uncoated-board",
        "process": "offset",
        "mark_width_mm": mark_width,
        "mark_form": form_id,
        "press": PRESS,
        "dieline": {"generator": "design-os-brand", "style": "drawn", "size_mm": size, "svg": f"{folder}/{name}-dieline.svg"},
        "layout": f"{folder}/{name}-layout.json",
        "artwork": f"{folder}/{name}-artwork.svg",
    }
    return {**entry, **({"poses": poses} if poses else {})}


def record(entries):
    data = rec.load(HERE)
    for entry in entries:
        ids = [s["id"] for s in data["surfaces"]]
        data["surfaces"] = [entry if s["id"] == entry["id"] else s for s in data["surfaces"]] + ([] if entry["id"] in ids else [entry])
    rec.save(HERE, data)
    for entry in entries:
        compose.write(HERE, entry["id"])
