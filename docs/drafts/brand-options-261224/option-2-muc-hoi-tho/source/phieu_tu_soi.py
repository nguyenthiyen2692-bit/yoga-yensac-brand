"""Piece 4: Phiếu Tự Soi Thói Quen Cơ Thể 3 Phút — A4 (297 x 210 mm) gate-fold folio."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from shapely.geometry import LineString, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

HERE = common.HERE
OUT = HERE / "folio"

WIDE = 297.0
HIGH = 210.0
LEFT_W = 74.25
MID_W = 148.50
RIGHT_X = LEFT_W + MID_W  # 222.75

QUESTIONS = [
    "1. Lưng dưới có chỗ tựa, hai bàn chân đặt vững?",
    "2. Màn hình ở thẳng trước mặt?",
    "3. Bàn phím đủ gần để khuỷu tay ở sát thân?",
    "4. Chuột nằm sát bàn phím, tay không phải với?",
    "5. Cổ tay thẳng hàng với cẳng tay khi gõ?",
    "6. Làm trên laptop: có bàn phím và chuột rời?",
    "7. Trong ngày có lúc đứng lên, đi vài bước?",
]


def draw_dieline() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    cut = [(0, 0), (WIDE, 0), (WIDE, HIGH), (0, HIGH)]
    crease = [[(LEFT_W, 0), (LEFT_W, HIGH)], [(RIGHT_X, 0), (RIGHT_X, HIGH)]]
    names = {
        "left": (LEFT_W * 0.5, HIGH * 0.5),
        "center": (LEFT_W + MID_W * 0.5, HIGH * 0.5),
        "right": (RIGHT_X + (WIDE - RIGHT_X) * 0.5, HIGH * 0.5),
    }
    return common.form(OUT / "folio-dieline.svg", WIDE, HIGH, names, cut, crease=crease)


def build_layout() -> None:
    hdr_rule = LineString([(LEFT_W + 10.0, 44.0), (RIGHT_X - 10.0, 44.0)]).buffer(0.22)
    dividers = []
    boxes_ink = []
    boxes_seal = []
    for i in range(7):
        y = 67.0 + i * 16.5
        dividers.append(LineString([(LEFT_W + 10.0, y + 5.2), (RIGHT_X - 10.0, y + 5.2)]).buffer(0.20))
        bx1, bx2 = RIGHT_X - 31.0, RIGHT_X - 16.0
        boxes_ink.append(box(bx1, y - 5.2, bx1 + 6.2, y + 1.0).difference(box(bx1 + 0.4, y - 4.8, bx1 + 5.8, y + 0.6)))
        boxes_seal.append(box(bx2, y - 5.2, bx2 + 6.2, y + 1.0).difference(box(bx2 + 0.4, y - 4.8, bx2 + 5.8, y + 0.6)))

    scenes = [
        common.scene(
            "folio", "folio-center-guides",
            [(unary_union([hdr_rule, *dividers, *boxes_ink]), common.INK), (unary_union(boxes_seal), common.SEAL)],
            (WIDE, HIGH), (LEFT_W, 0.0), ["center"],
        ),
        common.scene(
            "folio", "folio-left-rule",
            [(LineString([(9.0, 164.0), (LEFT_W - 9.0, 164.0)]).buffer(0.18), common.INK)],
            (WIDE, HIGH), (0.0, 0.0), ["left"],
        ),
        common.scene(
            "folio", "folio-right-rule",
            [(LineString([(RIGHT_X + 9.0, 164.0), (WIDE - 9.0, 164.0)]).buffer(0.18), common.INK)],
            (WIDE, HIGH), (RIGHT_X, 0.0), ["right"],
        ),
    ]
    floods = [
        {"panels": ["left"], "colour": "stone"},
        {"panels": ["right"], "colour": "clay"},
    ]

    items = [
        common.mark_item("center", [LEFT_W, 0.0], [LEFT_W + 40.0, 22.0], width=60.0, high=common.SMALL_RATIO),
        common.words("center", [LEFT_W, 0.0], RIGHT_X - 10.0, 17.5, ["Phiếu Tự Soi 3 Phút"], 5.2, face="display", align="end", colour="seal-deep"),
        common.words("center", [LEFT_W, 0.0], RIGHT_X - 10.0, 24.5, ["THÓI QUEN CƠ THỂ TRƯỚC BUỔI TẬP"], 2.3, face="label", align="end", colour="ink"),
        common.words("center", [LEFT_W, 0.0], LEFT_W + 10.0, 38.0, ["Bảy câu tự nhìn hôm nay — đóng dấu vào ô vừa với mình."], 3.1, face="text", colour="ink"),
        common.words("center", [LEFT_W, 0.0], RIGHT_X - 27.9, 52.0, ["Cần chỉnh"], 2.0, face="label", align="middle", colour="ink"),
        common.words("center", [LEFT_W, 0.0], RIGHT_X - 12.9, 52.0, ["Vừa"], 2.0, face="label", align="middle", colour="seal-deep"),
    ]
    for i, q in enumerate(QUESTIONS):
        y = 65.8 + i * 16.5
        items.append(common.words("center", [LEFT_W, 0.0], LEFT_W + 10.0, y, [q], 3.0, face="text", colour="ink"))

    items.extend([
        common.words(
            "center", [LEFT_W, 0.0], LEFT_W + 10.0, 189.0,
            ["Để tự quan sát, không thay tư vấn y tế.", "Khó chịu kéo dài hay tăng dần thì nên đi khám."],
            2.65, face="text", colour="seal-deep",
        ),
        common.words("left", [0.0, 0.0], 9.0, 26.0, ["Trước khi", "mở thảm"], 5.4, face="display", colour="ink"),
        common.words("left", [0.0, 0.0], 9.0, 48.0, ["Ghi lại một lượt", "bảy thói quen ngồi,", "nhìn và đặt tay.", "Không cần làm đúng hết", "ngay hôm nay."], 2.95, face="text", colour="ink"),
        common.words("left", [0.0, 0.0], 9.0, 174.0, ["CHỈ TỰ QUAN SÁT", "KHÔNG CHẤM BÀI"], 2.2, face="label", colour="ink"),
        common.words("right", [RIGHT_X, 0.0], RIGHT_X + 9.0, 26.0, ["Trong buổi", "6–10 người"], 5.4, face="display", colour="ink"),
        common.words("right", [RIGHT_X, 0.0], RIGHT_X + 9.0, 48.0, ["Bật camera vừa khung.", "Giữ nhịp thở chậm,", "dừng ngay trước chỗ", "cơ thể bắt đầu gồng."], 2.95, face="text", colour="ink"),
        common.words("right", [RIGHT_X, 0.0], RIGHT_X + 9.0, 174.0, ["TẬP CHẬM · RÕ", "VỪA BIÊN ĐỘ HÔM NAY"], 2.2, face="label", colour="ink"),
    ])
    common.layout("folio", "folio", floods, scenes, items)


def write_poses() -> None:
    poses = {
        "poses": [
            {
                "name": "Mở rộng đọc bảy câu",
                "turn": 22,
                "tilt": 38,
                "packs": [
                    {
                        "surface": "folio",
                        "root": "center",
                        "at": [-74.25, 105.0, 1.5],
                        "across": [1.0, 0.0, 0.0],
                        "down": [0.0, -1.0, 0.0],
                        "inside": "stone",
                        "folds": {"left": -34.0, "right": -34.0},
                    }
                ],
            },
            {
                "name": "Khép hai cánh cất gọn",
                "turn": 28,
                "tilt": 34,
                "packs": [
                    {
                        "surface": "folio",
                        "root": "center",
                        "at": [-74.25, 105.0, 1.5],
                        "across": [1.0, 0.0, 0.0],
                        "down": [0.0, -1.0, 0.0],
                        "inside": "stone",
                        "folds": {"left": -174.0, "right": -174.0},
                    }
                ],
            },
        ]
    }
    (OUT / "folio-pose.json").write_text(json.dumps(poses, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def surface_entry() -> dict:
    sz = draw_dieline()
    build_layout()
    write_poses()
    return common.surface("folio", "Phiếu Tự Soi Thói Quen Cơ Thể 3 Phút (A4 gấp ba cánh)", "folio", "folio", sz, mark_width=52.0, poses="folio/folio-pose.json", form_id="small")


def main() -> None:
    surface_entry()
    print("Built folio dieline, guides, layout, poses")


if __name__ == "__main__":
    main()
