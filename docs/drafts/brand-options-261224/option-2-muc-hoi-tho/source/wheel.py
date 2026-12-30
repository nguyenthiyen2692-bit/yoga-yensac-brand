"""Piece 1 (Hero pair): Vòng Thở Hôm Nay (stone) & Vòng Khớp Hôm Nay (clay) — 140 mm rotating disc + 146 x 106 mm sleeve."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

HERE = common.HERE

VARIANTS = {
    "wheel": {
        "folder": "wheel",
        "disc_id": "wheel-breath-disc",
        "sleeve_id": "wheel-breath-sleeve",
        "title": "Vòng Thở Hôm Nay",
        "kicker": "DÒNG THỞ · ĐĨA XOAY BIÊN ĐỘ",
        "centre": ["VÒNG THỞ", "HÔM NAY"],
        "sleeve_note": ["Xoay đĩa tới một câu vừa sức hôm nay.", "Chỉ một nhịp thở — không cần xoay hết vòng."],
        "back_note": ["Sáu nhịp dừng cho lồng ngực và hơi thở.", "Chọn nơi vai còn mềm, bụng còn êm."],
        "cues": [
            "ĐẶT CHÂN VỮNG",
            "THỞ RA CHẬM",
            "THẢ LỎNG VAI",
            "CẰM THU NHẸ",
            "GIỮ BỤNG ÊM",
            "DỪNG VỪA SỨC",
        ],
        "flood": "stone",
        "pose_file": "wheel/sleeve-pose.json",
    },
    "wheel-joint": {
        "folder": "wheel-joint",
        "disc_id": "wheel-joint-disc",
        "sleeve_id": "wheel-joint-sleeve",
        "title": "Vòng Khớp Hôm Nay",
        "kicker": "DÒNG KHỚP · ĐĨA XOAY BIÊN ĐỘ",
        "centre": ["VÒNG KHỚP", "HÔM NAY"],
        "sleeve_note": ["Xoay đĩa tới vùng khớp cần giữ êm hôm nay.", "Dừng lại ngay trước chỗ bắt đầu gồng."],
        "back_note": ["Cùng dáng đĩa xoay, nền đất nung nhạt cho dòng khớp.", "Mỗi buổi chỉ cần chọn một vùng."],
        "cues": [
            "CỔ XOAY VỪA",
            "VAI HẠ XUỐNG",
            "CỔ TAY THẲNG",
            "HÔNG CÂN BẰNG",
            "GỐI THEO CHÂN",
            "KHÔNG GÒ ÉP",
        ],
        "flood": "clay",
        "pose_file": "wheel-joint/sleeve-pose.json",
    },
}

DISC_D = 140.0
DISC_R = 70.0
PIVOT_R = 3.2

GLUE_W = 15.0
WALL_W = 3.0
FRONT_W = 146.0
HIGH = 106.0
BOT_H = 15.0
SLV_W = GLUE_W + WALL_W + FRONT_W + WALL_W + FRONT_W  # 313.0
SLV_H = HIGH + WALL_W + BOT_H                         # 124.0


def circle_pts(cx: float, cy: float, r: float, n: int = 48) -> list[tuple[float, float]]:
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def build_variant(spec: dict) -> list[dict]:
    folder_name = spec["folder"]
    folder = HERE / folder_name
    folder.mkdir(parents=True, exist_ok=True)
    stem_d = spec["disc_id"]
    stem_s = spec["sleeve_id"]
    d_name = stem_d.split("-", 1)[1] if stem_d.startswith(folder_name + "-") else stem_d
    s_name = stem_s.split("-", 1)[1] if stem_s.startswith(folder_name + "-") else stem_s

    # --- 1. DISC (140 x 140 mm, outer polygon + 6.4 mm pivot hole) ---
    disc_cut = circle_pts(DISC_R, DISC_R, DISC_R, 48)
    disc_holes = [circle_pts(DISC_R, DISC_R, PIVOT_R, 20)]
    disc_names = {
        "disc": (DISC_R, 26.0),
        "hole-pivot": (DISC_R, DISC_R),
    }
    disc_size = common.form(folder / f"{d_name}-dieline.svg", DISC_D, DISC_D, disc_names, disc_cut, holes=disc_holes)

    # Radial divider strokes & concentric guide ring (pure filled shapes via Shapely)
    ring_band = Point(DISC_R, DISC_R).buffer(39.7, quad_segs=24).difference(Point(DISC_R, DISC_R).buffer(39.2, quad_segs=24))
    ticks = unary_union([
        LineString([
            common.at(40.0, 90.0 - (30.0 + k * 60.0), DISC_R, DISC_R),
            common.at(63.5, 90.0 - (30.0 + k * 60.0), DISC_R, DISC_R),
        ]).buffer(0.25, cap_style="round")
        for k in range(6)
    ])
    d_scenes = [
        common.scene(folder_name, f"{d_name}-guides", [(unary_union([ring_band, ticks]), common.INK)], (DISC_D, DISC_D), (0.0, 0.0), ["disc"]),
    ]
    d_floods = [{"panels": ["disc"], "colour": spec["flood"]}]
    d_items = [
        common.mark_item("disc", [0.0, 0.0], [DISC_R, 94.0], width=15.0, high=common.SEAL_RATIO),
        common.words("disc", [0.0, 0.0], DISC_R, 49.0, spec["centre"], 3.2, face="label", align="middle", colour="ink"),
    ]
    for k, cue in enumerate(spec["cues"]):
        clock_deg = k * 60.0
        px, py = common.at(52.5, 90.0 - clock_deg, DISC_R, DISC_R)
        d_items.append(common.words("disc", [0.0, 0.0], px, py, [cue], 2.45, face="label", turn=clock_deg, align="middle", colour="ink"))

    common.layout(folder_name, d_name, d_floods, d_scenes, d_items)

    # --- 2. SLEEVE (146 x 106 x 3 mm open-top pocket) ---
    x_gl0, x_wl = 0.0, GLUE_W               # 0, 15
    x_fr0, x_sp0 = x_wl + WALL_W, x_wl + WALL_W + FRONT_W  # 18, 164
    x_bk0, x_end = x_sp0 + WALL_W, SLV_W    # 167, 313
    y_top, y_bot = 0.0, HIGH                # 0, 106
    y_wb = y_bot + WALL_W                   # 109
    y_gb = SLV_H                            # 124

    outer_poly = [
        (x_gl0, 5.0), (x_wl, 5.0), (x_wl, y_top), (x_end, y_top), (x_end, y_bot),
        (x_sp0, y_bot), (x_sp0, y_wb), (x_sp0 - 5.0, y_wb),
        (x_sp0 - 5.0, y_gb), (x_fr0 + 5.0, y_gb), (x_fr0 + 5.0, y_wb),
        (x_fr0, y_wb), (x_fr0, y_bot), (x_wl, y_bot), (x_wl, 101.0), (x_gl0, 101.0),
    ]
    slv_crease = [
        [(x_wl, 5.0), (x_wl, 101.0)],
        [(x_fr0, y_top), (x_fr0, y_bot)],
        [(x_sp0, y_top), (x_sp0, y_bot)],
        [(x_bk0, y_top), (x_bk0, y_bot)],
        [(x_fr0, y_bot), (x_sp0, y_bot)],
        [(x_fr0 + 5.0, y_wb), (x_sp0 - 5.0, y_wb)],
    ]
    slv_glue = [
        [(x_gl0 + 1.5, 8.0), (x_wl - 3.6, 8.0), (x_wl - 3.6, 98.0), (x_gl0 + 1.5, 98.0), (x_gl0 + 1.5, 8.0)],
        [(x_fr0 + 8.0, y_wb + 3.6), (x_sp0 - 8.0, y_wb + 3.6), (x_sp0 - 8.0, y_gb - 1.5), (x_fr0 + 8.0, y_gb - 1.5), (x_fr0 + 8.0, y_wb + 3.6)],
    ]
    slv_names = {
        "glue-side": (x_wl * 0.5, 53.0),
        "wall-l": (x_wl + WALL_W * 0.5, 53.0),
        "front": (x_fr0 + FRONT_W * 0.5, 53.0),
        "spine": (x_sp0 + WALL_W * 0.5, 53.0),
        "back": (x_bk0 + FRONT_W * 0.5, 53.0),
        "wall-bot": (x_fr0 + FRONT_W * 0.5, y_bot + WALL_W * 0.5),
        "glue-bot": (x_fr0 + FRONT_W * 0.5, y_wb + BOT_H * 0.5),
    }
    slv_size = common.form(folder / f"{s_name}-dieline.svg", SLV_W, SLV_H, slv_names, outer_poly, crease=slv_crease, glue=slv_glue)

    # Graphic rules on front (paper) and back (flooded)
    front_rule_top = LineString([(x_fr0 + 12, 13.0), (x_sp0 - 12, 13.0)]).buffer(0.45)
    front_notch = LineString([(x_fr0 + FRONT_W * 0.5 - 3, 5.0), (x_fr0 + FRONT_W * 0.5, 9.5), (x_fr0 + FRONT_W * 0.5 + 3, 5.0)]).buffer(0.45)
    front_rule_bot = LineString([(x_fr0 + 12, 66.0), (x_sp0 - 12, 66.0)]).buffer(0.22)
    back_rule = LineString([(x_bk0 + 14, 62.0), (x_end - 14, 62.0)]).buffer(0.22)

    s_scenes = [
        common.scene(folder_name, f"{s_name}-front-guides", [(unary_union([front_rule_top, front_notch]), common.SEAL), (front_rule_bot, common.INK)], (SLV_W, SLV_H), (x_fr0, y_top), ["front"]),
        common.scene(folder_name, f"{s_name}-back-guides", [(back_rule, common.INK)], (SLV_W, SLV_H), (x_bk0, y_top), ["back"]),
    ]
    # Flood side walls, spine, bottom wall, and back — compose handles exact 3.175 mm bleed & glue overlap automatically!
    s_floods = [{"panels": ["wall-l", "spine", "back", "wall-bot"], "colour": spec["flood"]}]
    s_items = [
        common.words("front", [x_fr0, y_top], x_fr0 + 14.0, 26.0, [spec["kicker"]], 2.4, face="label", colour="seal-deep"),
        common.words("front", [x_fr0, y_top], x_fr0 + 14.0, 38.0, [spec["title"]], 6.2, face="display", colour="ink"),
        common.words("front", [x_fr0, y_top], x_fr0 + 14.0, 52.0, spec["sleeve_note"], 3.1, face="text", colour="ink"),
        common.mark_item("front", [x_fr0, y_top], [x_fr0 + 44.0, 84.5], width=56.0, high=common.SMALL_RATIO),
        common.words("front", [x_fr0, y_top], x_sp0 - 14.0, 86.0, ["MỘT CHỖ DỪNG MỖI BUỔI"], 2.2, face="label", align="end", colour="ink"),
        common.words("back", [x_bk0, y_top], x_bk0 + 14.0, 28.0, [spec["title"]], 5.2, face="display", colour="ink"),
        common.words("back", [x_bk0, y_top], x_bk0 + 14.0, 42.0, spec["back_note"], 3.0, face="text", colour="ink"),
        *common.contact_back_items("back", [x_bk0, y_top], x_bk0 + 14.0, 68.0),
    ]
    common.layout(folder_name, s_name, s_floods, s_scenes, s_items)

    # --- 3. POSE JSON ---
    poses = {
        "poses": [
            {
                "name": "Túi áo dựng mặt trước",
                "turn": 28,
                "tilt": 26,
                "glued": [
                    [f"{stem_s}:glue-side", f"{stem_s}:back"],
                    [f"{stem_s}:glue-bot", f"{stem_s}:back"],
                ],
                "packs": [
                    {
                        "surface": stem_s,
                        "root": "front",
                        "at": [-FRONT_W * 0.5, 0.0, HIGH],
                        "across": [1.0, 0.0, 0.0],
                        "down": [0.0, 0.0, -1.0],
                        "inside": "paper",
                        "folds": {
                            "wall-l": 90.0,
                            "glue-side": 90.0,
                            "spine": 90.0,
                            "back": 90.0,
                            "wall-bot": 90.0,
                            "glue-bot": 90.0,
                        },
                    },
                    {
                        "surface": stem_d,
                        "root": "disc",
                        "at": [-DISC_R, 1.5, HIGH + 34.0],
                        "across": [1.0, 0.0, 0.0],
                        "down": [0.0, 0.0, -1.0],
                        "inside": "paper",
                    },
                ],
            },
            {
                "name": "Xoay nhìn mặt lưng màu dòng",
                "turn": 152,
                "tilt": 26,
                "glued": [
                    [f"{stem_s}:glue-side", f"{stem_s}:back"],
                    [f"{stem_s}:glue-bot", f"{stem_s}:back"],
                ],
                "packs": [
                    {
                        "surface": stem_s,
                        "root": "front",
                        "at": [-FRONT_W * 0.5, 0.0, HIGH],
                        "across": [1.0, 0.0, 0.0],
                        "down": [0.0, 0.0, -1.0],
                        "inside": "paper",
                        "folds": {
                            "wall-l": 90.0,
                            "glue-side": 90.0,
                            "spine": 90.0,
                            "back": 90.0,
                            "wall-bot": 90.0,
                            "glue-bot": 90.0,
                        },
                    },
                ],
            },
        ]
    }
    (HERE / spec["pose_file"]).write_text(json.dumps(poses, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return [
        common.surface(
            stem_d,
            f"{spec['title']} — Đĩa xoay 140 mm",
            folder_name,
            d_name,
            disc_size,
            mark_width=14.0,
            form_id="seal",
        ),
        common.surface(
            stem_s,
            f"{spec['title']} — Áo túi trượt 146 x 106 mm",
            folder_name,
            s_name,
            slv_size,
            mark_width=52.0,
            poses=spec["pose_file"],
            form_id="small",
        ),
    ]


def surface_entries() -> list[dict]:
    out = []
    for spec in VARIANTS.values():
        out.extend(build_variant(spec))
    return out


def main() -> None:
    entries = surface_entries()
    print(f"Built {len(entries)} wheel surfaces (stone + clay)")


if __name__ == "__main__":
    main()
