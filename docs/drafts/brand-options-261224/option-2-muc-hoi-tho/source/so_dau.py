"""Piece 3: Sổ Dấu Nhịp Thở — 6-panel 420 x 126 mm concertina stamp journal + 48 mm clay belly band."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from shapely.geometry import LineString, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

HERE = common.HERE
OUT = HERE / "journal"

PANEL_W = 70.0
SHEET_W = 6 * PANEL_W  # 420.0
SHEET_H = 126.0

B_GLUE = 15.0
B_THICK = 7.0
B_FACE = 71.0
B_TOT_W = B_GLUE + B_THICK + B_FACE + B_THICK + B_FACE  # 171.0
B_HIGH = 48.0


def build_sheet() -> dict:
    cut = [(0, 0), (SHEET_W, 0), (SHEET_W, SHEET_H), (0, SHEET_H)]
    crease = [[(k * PANEL_W, 0), (k * PANEL_W, SHEET_H)] for k in range(1, 6)]
    names = {f"p{k}": ((k - 0.5) * PANEL_W, SHEET_H * 0.5) for k in range(1, 7)}
    sheet_size = common.form(OUT / "sheet-dieline.svg", SHEET_W, SHEET_H, names, cut, crease=crease)

    scenes = [
        common.scene(
            "journal", "sheet-p1-guide",
            [(LineString([(8.0, 54.0), (PANEL_W - 8.0, 54.0)]).buffer(0.32), common.SEAL)],
            (SHEET_W, SHEET_H), (0.0, 0.0), ["p1"],
        )
    ]
    for idx in range(1, 5):
        px = idx * PANEL_W
        hdr = LineString([(px + 8.0, 26.0), (px + PANEL_W - 8.0, 26.0)]).buffer(0.20)
        sq1 = box(px + 20.0, 40.0, px + 48.0, 68.0).difference(box(px + 20.5, 40.5, px + 47.5, 67.5))
        sq2 = box(px + 20.0, 76.0, px + 48.0, 104.0).difference(box(px + 20.5, 76.5, px + 47.5, 103.5))
        scenes.append(
            common.scene(
                "journal", f"sheet-p{idx + 1}-guide",
                [(hdr, common.INK), (unary_union([sq1, sq2]), common.SEAL)],
                (SHEET_W, SHEET_H), (px, 0.0), [f"p{idx + 1}"],
            )
        )

    floods = [{"panels": ["p6"], "colour": "stone"}]
    headers = [
        ("Buổi sáng", "Chỗ ngực còn nhẹ"),
        ("Giữa buổi", "Lúc vai bắt đầu mỏi"),
        ("Buổi chiều", "Nhịp thở đứng lên"),
        ("Cuối buổi", "Khi khép thảm lại"),
    ]
    items = [
        common.mark_item("p1", [0.0, 0.0], [PANEL_W * 0.5, 24.0], width=54.0, high=common.SMALL_RATIO),
        common.words("p1", [0.0, 0.0], 8.0, 42.0, ["Sổ Dấu Nhịp Thở"], 4.8, face="display", colour="seal-deep"),
        common.words("p1", [0.0, 0.0], 8.0, 66.0, ["Sáu trang giấy gấp", "dùng kèm con dấu son.", "Đóng một dấu lúc dừng,", "chừa trang trắng cũng xong."], 2.9, face="text", colour="ink"),
        common.words("p1", [0.0, 0.0], 8.0, 114.0, ["GIẤY GẠO 250 GSM · GẤP NẾP"], 2.0, face="label", colour="ink"),
    ]
    for k, (h1, h2) in enumerate(headers, start=2):
        x0 = (k - 1) * PANEL_W
        items.append(common.words(f"p{k}", [x0, 0.0], x0 + 8.0, 14.0, [h1], 3.8, face="display", colour="seal-deep"))
        items.append(common.words(f"p{k}", [x0, 0.0], x0 + 8.0, 21.0, [h2], 2.4, face="text", colour="ink"))
        items.append(common.words(f"p{k}", [x0, 0.0], x0 + PANEL_W * 0.5, 116.0, ["Đóng dấu khi vừa đủ"], 2.3, face="label", align="middle", colour="ink"))

    x6 = 5 * PANEL_W
    items.extend([
        common.words("p6", [x6, 0.0], x6 + 8.0, 24.0, ["Không ghi số,", "không giữ chuỗi"], 4.4, face="display", colour="ink"),
        common.words("p6", [x6, 0.0], x6 + 8.0, 46.0, ["Mỗi ô son chỉ nhắc rằng", "hôm nay đã có một lần", "chậm lại đúng nhịp."], 2.9, face="text", colour="ink"),
        common.words("p6", [x6, 0.0], x6 + 8.0, 112.0, ["YOGA ĐÚNG BIÊN ĐỘ"], 2.2, face="label", colour="ink"),
    ])
    common.layout("journal", "sheet", floods, scenes, items)
    return sheet_size


def build_band() -> dict:
    x_gl, x_sl = 0.0, B_GLUE
    x_fr = x_sl + B_THICK
    x_sr = x_fr + B_FACE
    x_bk = x_sr + B_THICK
    x_end = B_TOT_W

    outer = [(x_gl, 3.0), (x_sl, 3.0), (x_sl, 0.0), (x_end, 0.0), (x_end, B_HIGH), (x_sl, B_HIGH), (x_sl, B_HIGH - 3.0), (x_gl, B_HIGH - 3.0)]
    crease = [
        [(x_sl, 3.0), (x_sl, B_HIGH - 3.0)],
        [(x_fr, 0.0), (x_fr, B_HIGH)],
        [(x_sr, 0.0), (x_sr, B_HIGH)],
        [(x_bk, 0.0), (x_bk, B_HIGH)],
    ]
    glue = [
        [(x_gl + 1.5, 6.0), (x_sl - 3.6, 6.0), (x_sl - 3.6, B_HIGH - 6.0), (x_gl + 1.5, B_HIGH - 6.0), (x_gl + 1.5, 6.0)]
    ]
    names = {
        "glue": (B_GLUE * 0.5, B_HIGH * 0.5),
        "side-l": (x_sl + B_THICK * 0.5, B_HIGH * 0.5),
        "front": (x_fr + B_FACE * 0.5, B_HIGH * 0.5),
        "side-r": (x_sr + B_THICK * 0.5, B_HIGH * 0.5),
        "back": (x_bk + B_FACE * 0.5, B_HIGH * 0.5),
    }
    band_size = common.form(OUT / "band-dieline.svg", B_TOT_W, B_HIGH, names, outer, crease=crease, glue=glue)

    floods = [{"panels": ["side-l", "front", "side-r", "back"], "colour": "clay"}]
    items = [
        common.mark_item("front", [x_fr, 0.0], [x_fr + 15.0, B_HIGH * 0.5], width=14.0, high=common.SEAL_RATIO),
        common.words("front", [x_fr, 0.0], x_fr + 26.0, 21.0, ["Sổ Dấu Nhịp Thở"], 4.2, face="display", colour="ink"),
        common.words("front", [x_fr, 0.0], x_fr + 26.0, 31.0, ["ĐAI GIỮ SỔ GẤP SÁU TRANG"], 2.0, face="label", colour="ink"),
        common.words("back", [x_bk, 0.0], x_bk + B_FACE * 0.5, 25.0, ["Mở nhẹ như xếp nếp giấy."], 3.0, face="text", align="middle", colour="ink"),
    ]
    common.layout("journal", "band", floods, [], items)
    return band_size


def write_poses() -> None:
    sheet_poses = {
        "poses": [
            {
                "name": "Dựng chữ chi xem bốn trang",
                "turn": 24,
                "tilt": 26,
                "packs": [
                    {
                        "surface": "journal-sheet",
                        "root": "p1",
                        "at": [-140.0, 10.0, SHEET_H],
                        "across": [1.0, 0.0, 0.0],
                        "down": [0.0, 0.0, -1.0],
                        "inside": "stone",
                        "folds": {"p2": 58.0, "p3": -116.0, "p4": 116.0, "p5": -116.0, "p6": 116.0},
                    }
                ],
            }
        ]
    }
    band_poses = {
        "poses": [
            {
                "name": "Đai đất nung ôm sổ gấp",
                "turn": 28,
                "tilt": 24,
                "glued": [["journal-band:glue", "journal-band:back"]],
                "packs": [
                    {
                        "surface": "journal-band",
                        "root": "front",
                        "at": [-B_FACE * 0.5, 0.0, B_HIGH],
                        "across": [1.0, 0.0, 0.0],
                        "down": [0.0, 0.0, -1.0],
                        "inside": "stone",
                        "folds": {"side-l": 90.0, "glue": 90.0, "side-r": 90.0, "back": 90.0},
                    }
                ],
            }
        ]
    }
    (OUT / "sheet-pose.json").write_text(json.dumps(sheet_poses, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "band-pose.json").write_text(json.dumps(band_poses, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def surface_entries() -> list[dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    sh_size = build_sheet()
    bd_size = build_band()
    write_poses()
    return [
        common.surface("journal-sheet", "Sổ Dấu Nhịp Thở — Giấy gấp sáu trang 420 x 126 mm", "journal", "sheet", sh_size, mark_width=48.0, poses="journal/sheet-pose.json", form_id="small"),
        common.surface("journal-band", "Sổ Dấu Nhịp Thở — Đai ôm sổ 48 mm", "journal", "band", bd_size, mark_width=14.0, poses="journal/band-pose.json", form_id="seal"),
    ]


def main() -> None:
    entries = surface_entries()
    print(f"Built {len(entries)} journal surfaces")


if __name__ == "__main__":
    main()
