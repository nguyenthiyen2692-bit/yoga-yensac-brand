"""Piece 2: Hộp Dấu Nhịp Thở — 80 x 68 x 24 mm sliding tray + 82 x 70 x 25.5 mm outer sleeve + stamp drawing."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from shapely.geometry import LineString, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

HERE = common.HERE
OUT = HERE / "stamp"

T_WALL = 24.0
T_W = 80.0
T_H = 68.0
T_GLUE = 18.0
T_TOT_W = T_WALL + T_W + T_WALL   # 128.0
T_TOT_H = T_WALL + T_H + T_WALL   # 116.0

S_GLUE = 15.0
S_SIDE = 25.5
S_TOP = 82.0
S_HIGH = 70.0
S_TOT_W = S_GLUE + S_SIDE + S_TOP + S_SIDE + S_TOP  # 230.0


def build_tray() -> dict:
    x0, x1, x2, x3 = 0.0, T_WALL, T_WALL + T_W, T_TOT_W
    y0, y1, y2, y3 = 0.0, T_WALL, T_WALL + T_H, T_TOT_H
    gx_l = x1 - T_GLUE  # 6.0
    gx_r = x2 + T_GLUE  # 122.0

    slit = 0.6
    outer = [
        (gx_l, y0 + 2.0), (x1, y0 + 2.0), (x1, y0), (x2, y0), (x2, y0 + 2.0), (gx_r, y0 + 2.0),
        (gx_r, y1 - slit), (x2, y1 - slit), (x2, y1), (x3, y1), (x3, y2), (x2, y2), (x2, y2 + slit), (gx_r, y2 + slit),
        (gx_r, y3 - 2.0), (x2, y3 - 2.0), (x2, y3), (x1, y3), (x1, y3 - 2.0), (gx_l, y3 - 2.0),
        (gx_l, y2 + slit), (x1, y2 + slit), (x1, y2), (x0, y2), (x0, y1), (x1, y1), (x1, y1 - slit), (gx_l, y1 - slit),
    ]
    crease = [
        [(x1, y0 + 2.0), (x1, y1 - slit)],
        [(x1, y1), (x1, y2)],
        [(x1, y2 + slit), (x1, y3 - 2.0)],
        [(x2, y0 + 2.0), (x2, y1 - slit)],
        [(x2, y1), (x2, y2)],
        [(x2, y2 + slit), (x2, y3 - 2.0)],
        [(x1, y1), (x2, y1)],
        [(x1, y2), (x2, y2)],
    ]
    glue = [
        [(gx_l + 1.5, y0 + 4.0), (x1 - 3.6, y0 + 4.0), (x1 - 3.6, y1 - 2.0), (gx_l + 1.5, y1 - 2.0), (gx_l + 1.5, y0 + 4.0)],
        [(x2 + 3.6, y0 + 4.0), (gx_r - 1.5, y0 + 4.0), (gx_r - 1.5, y1 - 2.0), (x2 + 3.6, y1 - 2.0), (x2 + 3.6, y0 + 4.0)],
        [(gx_l + 1.5, y2 + 2.0), (x1 - 3.6, y2 + 2.0), (x1 - 3.6, y3 - 4.0), (gx_l + 1.5, y3 - 4.0), (gx_l + 1.5, y2 + 2.0)],
        [(x2 + 3.6, y2 + 2.0), (gx_r - 1.5, y2 + 2.0), (gx_r - 1.5, y3 - 4.0), (x2 + 3.6, y3 - 4.0), (x2 + 3.6, y2 + 2.0)],
    ]
    names = {
        "base": (x1 + T_W * 0.5, y1 + T_H * 0.5),
        "back": (x1 + T_W * 0.5, y0 + T_WALL * 0.5),
        "front": (x1 + T_W * 0.5, y2 + T_WALL * 0.5),
        "left": (x0 + T_WALL * 0.5, y1 + T_H * 0.5),
        "right": (x2 + T_WALL * 0.5, y1 + T_H * 0.5),
        "glue-tl": (gx_l + T_GLUE * 0.5, y0 + 13.0),
        "glue-tr": (x2 + T_GLUE * 0.5, y0 + 13.0),
        "glue-bl": (gx_l + T_GLUE * 0.5, y2 + 11.0),
        "glue-br": (x2 + T_GLUE * 0.5, y2 + 11.0),
    }
    tray_size = common.form(OUT / "tray-dieline.svg", T_TOT_W, T_TOT_H, names, outer, crease=crease, glue=glue)

    slot1 = box(x1 + 8.0, y1 + 8.0, x1 + 34.0, y1 + 34.0).difference(box(x1 + 8.5, y1 + 8.5, x1 + 33.5, y1 + 33.5))
    slot2 = box(x1 + 40.0, y1 + 8.0, x1 + 72.0, y1 + 40.0).difference(box(x1 + 40.5, y1 + 8.5, x1 + 71.5, y1 + 39.5))
    scenes = [
        common.scene("stamp", "tray-guides", [(slot1, common.INK), (slot2, common.SEAL)], (T_TOT_W, T_TOT_H), (x1, y1), ["base"]),
    ]
    floods = [{"panels": ["base", "back", "front", "left", "right"], "colour": "clay"}]
    items = [
        common.mark_item("base", [x1, y1], [x1 + 21.0, y1 + 21.0], width=14.0, high=common.SEAL_RATIO),
        common.words("base", [x1, y1], x1 + 56.0, y1 + 24.0, ["MỰC SON", "CHU SA"], 2.4, face="label", align="middle", colour="ink"),
        common.words("base", [x1, y1], x1 + 40.0, y1 + 54.0, ["Khay đựng dấu triện & hộp mực — cất sau khi tập."], 2.75, face="text", align="middle", colour="ink"),
    ]
    common.layout("stamp", "tray", floods, scenes, items)
    return tray_size


def build_sleeve() -> dict:
    x_gl, x_sl = 0.0, S_GLUE                      # 0, 15
    x_tp = x_sl + S_SIDE                           # 40.5
    x_sr = x_tp + S_TOP                            # 122.5
    x_bt = x_sr + S_SIDE                           # 148.0
    x_end = S_TOT_W                                # 230.0

    outer = [(x_gl, 3.0), (x_sl, 3.0), (x_sl, 0.0), (x_end, 0.0), (x_end, S_HIGH), (x_sl, S_HIGH), (x_sl, S_HIGH - 3.0), (x_gl, S_HIGH - 3.0)]
    crease = [
        [(x_sl, 3.0), (x_sl, S_HIGH - 3.0)],
        [(x_tp, 0.0), (x_tp, S_HIGH)],
        [(x_sr, 0.0), (x_sr, S_HIGH)],
        [(x_bt, 0.0), (x_bt, S_HIGH)],
    ]
    glue = [
        [(x_gl + 1.5, 6.0), (x_sl - 3.6, 6.0), (x_sl - 3.6, S_HIGH - 6.0), (x_gl + 1.5, S_HIGH - 6.0), (x_gl + 1.5, 6.0)]
    ]
    names = {
        "glue": (S_GLUE * 0.5, S_HIGH * 0.5),
        "side-l": (x_sl + S_SIDE * 0.5, S_HIGH * 0.5),
        "top": (x_tp + S_TOP * 0.5, S_HIGH * 0.5),
        "side-r": (x_sr + S_SIDE * 0.5, S_HIGH * 0.5),
        "bot": (x_bt + S_TOP * 0.5, S_HIGH * 0.5),
    }
    slv_size = common.form(OUT / "sleeve-dieline.svg", S_TOT_W, S_HIGH, names, outer, crease=crease, glue=glue)

    rule_top = LineString([(x_tp + 10.0, 44.0), (x_sr - 10.0, 44.0)]).buffer(0.30)
    rule_bot = LineString([(x_bt + 10.0, 44.0), (x_end - 10.0, 44.0)]).buffer(0.20)
    scenes = [
        common.scene("stamp", "sleeve-top-guides", [(rule_top, common.SEAL)], (S_TOT_W, S_HIGH), (x_tp, 0.0), ["top"]),
        common.scene("stamp", "sleeve-bot-guides", [(rule_bot, common.INK)], (S_TOT_W, S_HIGH), (x_bt, 0.0), ["bot"]),
    ]
    floods = [{"panels": ["side-l", "side-r", "bot"], "colour": "stone"}]
    items = [
        common.mark_item("top", [x_tp, 0.0], [x_tp + S_TOP * 0.5, 19.0], width=52.0, high=common.SMALL_RATIO),
        common.words("top", [x_tp, 0.0], x_tp + 10.0, 36.0, ["Hộp Dấu Nhịp Thở"], 4.8, face="display", colour="seal-deep"),
        common.words("top", [x_tp, 0.0], x_tp + 10.0, 56.0, ["ĐÓNG DẤU NƠI DỪNG HÔM NAY"], 2.3, face="label", colour="ink"),
        common.words("side-r", [x_sr, 0.0], x_sr + S_SIDE * 0.5, 36.0, ["TRƯỢT MỞ"], 2.4, face="label", turn=90.0, align="middle", colour="ink"),
        common.words("bot", [x_bt, 0.0], x_bt + 10.0, 26.0, ["Một dấu son và một hộp mực.", "Đóng lên phiếu soi hoặc sổ gập."], 2.9, face="text", colour="ink"),
        common.words("bot", [x_bt, 0.0], x_bt + 10.0, 55.0, ["82 × 70 × 25,5 MM"], 2.1, face="label", colour="ink"),
    ]
    common.layout("stamp", "sleeve", floods, scenes, items)
    return slv_size


def write_poses() -> None:
    poses = {
        "poses": [
            {
                "name": "Hộp lồng khép vừa",
                "turn": 30,
                "tilt": 26,
                "glued": [
                    ["stamp-sleeve:glue", "stamp-sleeve:bot"],
                    ["stamp-tray:glue-tl", "stamp-tray:left"],
                    ["stamp-tray:glue-tr", "stamp-tray:right"],
                    ["stamp-tray:glue-bl", "stamp-tray:left"],
                    ["stamp-tray:glue-br", "stamp-tray:right"],
                ],
                "packs": [
                    {
                        "surface": "stamp-sleeve",
                        "root": "top",
                        "at": [-S_TOP * 0.5, S_HIGH * 0.5, S_SIDE],
                        "across": [1.0, 0.0, 0.0],
                        "down": [0.0, -1.0, 0.0],
                        "inside": "paper",
                        "folds": {"side-l": 90.0, "glue": 90.0, "side-r": 90.0, "bot": 90.0},
                    },
                    {
                        "surface": "stamp-tray",
                        "root": "base",
                        "at": [-T_W * 0.5, T_H * 0.5 - 38.0, 0.8],
                        "across": [1.0, 0.0, 0.0],
                        "down": [0.0, -1.0, 0.0],
                        "inside": "stone",
                        "folds": {
                            "back": -90.0, "front": -90.0, "left": -90.0, "right": -90.0,
                            "glue-tl": -90.0, "glue-tr": -90.0, "glue-bl": -90.0, "glue-br": -90.0,
                        },
                    },
                ],
            },
        ]
    }
    (OUT / "box-pose.json").write_text(json.dumps(poses, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_drawing() -> None:
    W, H = 320.0, 190.0
    label1 = "Triện gỗ phong 24 × 24 × 58 mm — khắc nổi dấu sóng hơi thở sâu 2 mm"
    label2 = "Hộp mực son chu sa 36 × 36 × 14 mm — dùng cho giấy không tráng phủ"
    label3 = "Khay kéo 80 × 68 × 24 mm và áo bọc 82 × 70 × 25,5 mm — giấy mỹ thuật 300 gsm"
    svg = f'''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{common.PAPER}"/>
  <g stroke="{common.INK}" stroke-width="0.6" fill="none">
    <rect x="24" y="34" width="48" height="106" rx="4" fill="{common.STONE}"/>
    <rect x="24" y="130" width="48" height="10" fill="{common.SEAL}" stroke="none"/>
    <line x1="82" y1="34" x2="82" y2="140"/>
    <rect x="116" y="76" width="72" height="28" rx="3" fill="{common.CLAY}"/>
    <rect x="122" y="72" width="60" height="8" rx="2" fill="{common.SEAL}" stroke="none"/>
    <rect x="218" y="52" width="80" height="68" fill="{common.CLAY}"/>
    <rect x="216" y="50" width="84" height="72" stroke="{common.INK}" stroke-dasharray="3,2"/>
  </g>
  <g fill="{common.INK}" font-family="Be Vietnam Pro, sans-serif" font-size="6.5">
    <text x="24" y="22" font-size="8.5" font-weight="600" data-text="Bản vẽ kỹ thuật: Hộp Dấu Nhịp Thở">Bản vẽ kỹ thuật: Hộp Dấu Nhịp Thở</text>
    <text x="24" y="160" data-text="{label1}">{label1}</text>
    <text x="24" y="170" data-text="{label2}">{label2}</text>
    <text x="24" y="180" data-text="{label3}">{label3}</text>
  </g>
</svg>
'''
    (OUT / "stamp-drawing.svg").write_text(svg, encoding="utf-8")


def surface_entries() -> list[dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    tray_size = build_tray()
    slv_size = build_sleeve()
    write_poses()
    write_drawing()
    return [
        common.surface("stamp-tray", "Hộp Dấu Nhịp Thở — Khay trượt 80 x 68 x 24 mm", "stamp", "tray", tray_size, mark_width=14.0, form_id="seal"),
        common.surface("stamp-sleeve", "Hộp Dấu Nhịp Thở — Áo bọc 82 x 70 x 25,5 mm", "stamp", "sleeve", slv_size, mark_width=48.0, poses="stamp/box-pose.json", form_id="small"),
    ]


def main() -> None:
    entries = surface_entries()
    print(f"Built {len(entries)} stamp surfaces + stamp-drawing.svg")


if __name__ == "__main__":
    main()
