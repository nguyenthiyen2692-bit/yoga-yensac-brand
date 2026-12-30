"""Shared by the piece scripts: drawn dielines, pictures, layouts, the record, and the tool's own composer."""
import json
from math import cos, radians, sin
from pathlib import Path

from shapely.geometry import box
from shapely.ops import unary_union

from design_os_brand import compose, record as rec, typeface

HERE = Path(__file__).resolve().parents[1]
INK, SEAL, MIST, PALE, PEACH, PAPER = "#1c232b", "#c8402b", "#b9cfc6", "#cfdfd8", "#f1cfc5", "#fbf8f2"
DISPLAY, TEXT = HERE / "fonts/CrimsonPro-Bold.ttf", HERE / "fonts/BeVietnamPro-Medium.ttf"
PRESS = {"condition": "Giấy không tráng, xưởng xác nhận lại", "profile_name": "Euroscale Uncoated v2",
         "profile_sha256": "990ff8ae33980a5d51846e17afef684946f659e2f834eb1b8eefa63ecb6ce316"}
MORE_COLOURS = [{"role": "mist-pale", "name": "Hồ thủy nhạt", "srgb": [0.8118, 0.8745, 0.8471], "cmyk": [18, 5, 13, 0]},
                {"role": "peach", "name": "Hồng nhạt", "srgb": [0.9451, 0.8118, 0.7725], "cmyk": [3, 22, 20, 0]}]
ONE_RED = ("Trên giấy và vải, tên và triện màu mực; chỉ kẹp gỗ màu đỏ. "
           "Trên màn hình, chỉ kẹp, triện và dấu nặng của chữ Độ màu đỏ")
NAME = 121.5 / 524.77                                       # height of the small logo for a width of 1
CONTACT_BACK_LINES = (
    "Lớp online",
    "Fanpage: facebook.com/yensac10",
    "Liên hệ qua inbox Fanpage",
    "để biết thêm thông tin",
)


def at(radius, degrees, x=0.0, y=0.0):
    return x + radius * cos(radians(degrees)), y - radius * sin(radians(degrees))


def width_of(words, size, face=TEXT):
    return typeface.outline(face, words, size).width


def segments(points, closed=False):
    points = list(points) + ([points[0]] if closed else [])
    return "".join(f'<line x1="{a:.3f}" y1="{b:.3f}" x2="{c:.3f}" y2="{d:.3f}"/>' for (a, b), (c, d) in zip(points, points[1:]))


def form(path, wide, high, names, cut, crease=(), pleat=(), glue=(), holes=()):
    """A drawn dieline. `cut`, `holes` are closed rings; `crease`, `pleat`, `glue` are lines. Returns the size for the record."""
    layers = {"CUT": "".join(segments(r, True) for r in [cut, *holes]), "CREASE": "".join(segments(l) for l in crease),
              "PLEAT": "".join(segments(l) for l in pleat), "GLUE": "".join(segments(l) for l in glue)}
    body = "".join(f'<g id="{k}">{v}</g>' for k, v in layers.items())
    points = "".join(f'<circle id="{n}" cx="{x:.3f}" cy="{y:.3f}" r="0.5"/>' for n, (x, y) in names.items())
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide:g} {high:g}" fill="none" stroke="#000000" stroke-width="0.2">'
                    f'{body}<g id="NAMES" stroke="none">{points}</g></svg>\n', encoding="utf-8")
    every = [p for ring in (cut, *holes) for p in ring]                # several pieces on one sheet count as one form
    return {"width": round(max(p[0] for p in every) - min(p[0] for p in every), 2),
            "height": round(max(p[1] for p in every) - min(p[1] for p in every), 2)}


def picture(path, parts, page):
    """Shapes on the page in millimetres, each with its colour. Returns the scene fields that put them back where they are."""
    from design_os_brand import svg as svg_reader
    paths = "".join(f'<path d="{compose.path_of(shape.simplify(.006))}" fill="{ink}"/>' for shape, ink in parts if not shape.is_empty)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {page[0]:g} {page[1]:g}">{paths}</svg>\n', encoding="utf-8")
    return unary_union([s.area for s in svg_reader.read(path).shapes]).bounds


def scene(folder, name, parts, page, corner, panels, wraps=False):
    """A scene entry. `corner` is the top left corner of the first panel named, on the page."""
    low = picture(HERE / folder / f"{name}.svg", parts, page)
    entry = {"panels": panels, "file": f"{folder}/{name}.svg", "x": round(low[0] - corner[0], 3), "y": round(low[1] - corner[1], 3),
             "width": round(low[2] - low[0], 3)}
    if wraps:
        entry["wraps"] = True
    return entry


def words(panel, corner, x, y, lines, size, face="display", turn=0, align="start", **more):
    """A text item at (x, y) on the page: the start, middle or end of its first baseline."""
    item = {"panel": panel, "kind": "text", "x": round(x - corner[0], 3), "y": round(y - corner[1], 3), "size_mm": round(size, 2),
            "font": face, "colour": "ink", "lines": list(lines), "align": align, **more}
    if turn % 360:
        item["turn"] = round(turn % 360, 3)
    return item


def contact_back(panel, corner, x, y, turn=0, size=2.6, align="start"):
    return words(panel, corner, x, y, list(CONTACT_BACK_LINES), size, "text", turn=turn, align=align, leading=1.12)


def mark(panel, corner, middle, width, turn=0, high=1.0):
    """The mark in one ink, its middle at `middle` on the page. `high` is its height for a width of 1: the seal is square."""
    from shapely.affinity import rotate
    half = rotate(box(0, 0, width, width * high), turn, origin=(0, 0)).bounds
    return {"panel": panel, "kind": "mark", "x": round(middle[0] - (half[2] - half[0]) / 2 - corner[0], 3),
            "y": round(middle[1] - (half[3] - half[1]) / 2 - corner[1], 3), "width": width, "recolour": {"seal": "ink"},
            **({"turn": round(turn % 360, 3)} if turn % 360 else {})}


def layout(folder, name, floods, scenes, items):
    plan = {"floods": floods, "scenes": scenes, "items": items}
    (HERE / folder / f"{name}-layout.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def surface(ident, what, folder, name, size, mark_width, poses=None, form="seal"):
    entry = {"id": ident, "object": what, "material": "uncoated-board", "process": "offset", "mark_width_mm": mark_width,
             "mark_form": form, "press": PRESS,
             "dieline": {"generator": "design-os-brand", "style": "drawn", "size_mm": size, "svg": f"{folder}/{name}-dieline.svg"},
             "layout": f"{folder}/{name}-layout.json", "artwork": f"{folder}/{name}-artwork.svg"}
    return {**entry, **({"poses": poses} if poses else {})}


def record(entries):
    """Put the surfaces in the record (a known id stays in its place, a new one goes to the end) and compose them."""
    data = rec.load(HERE)
    for colour in MORE_COLOURS:
        if colour["role"] not in [c["role"] for c in data["colours"]]:
            data["colours"].append(colour)
            data["pairs"].append({"front": "ink", "back": colour["role"], "use": "text"})
    for entry in entries:
        ids = [s["id"] for s in data["surfaces"]]
        data["surfaces"] = [entry if s["id"] == entry["id"] else s for s in data["surfaces"]] + ([] if entry["id"] in ids else [entry])
    for rule in data["rules"]:
        if rule["id"] == "one-red":
            rule["statement"] = ONE_RED
    rec.save(HERE, data)
    for entry in entries:
        compose.write(HERE, entry["id"])
