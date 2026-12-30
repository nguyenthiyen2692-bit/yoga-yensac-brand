"""Piece 5: Đai Gạch Kê Bần — 471 x 64 mm belly band for 228 x 152 x 76 mm cork block + block drawing."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from shapely.geometry import LineString

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

HERE = common.HERE
OUT = HERE / "block"

B_GLUE = 15.0
B_THICK = 76.0
B_FACE = 152.0
B_TOT_W = B_GLUE + B_THICK + B_FACE + B_THICK + B_FACE  # 471.0
B_HIGH = 64.0


def build_band() -> dict:
    x_gl, x_sl = 0.0, B_GLUE
    x_fr = x_sl + B_THICK       # 91.0
    x_sr = x_fr + B_FACE        # 243.0
    x_bk = x_sr + B_THICK       # 319.0
    x_end = B_TOT_W             # 471.0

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

    scenes = [
        common.scene("block", "band-front-guides", [(LineString([(x_fr + 12.0, 44.0), (x_sr - 12.0, 44.0)]).buffer(0.30), common.SEAL)], (B_TOT_W, B_HIGH), (x_fr, 0.0), ["front"]),
        common.scene("block", "band-back-guides", [(LineString([(x_bk + 12.0, 44.0), (x_end - 12.0, 44.0)]).buffer(0.20), common.INK)], (B_TOT_W, B_HIGH), (x_bk, 0.0), ["back"]),
    ]
    floods = [{"panels": ["side-l", "side-r", "back"], "colour": "stone"}]
    items = [
        common.mark_item("front", [x_fr, 0.0], [x_fr + 42.0, 23.0], width=60.0, high=common.SMALL_RATIO),
        common.words("front", [x_fr, 0.0], x_sr - 12.0, 22.0, ["Gạch Kê Gỗ Bần"], 5.0, face="display", align="end", colour="seal-deep"),
        common.words("front", [x_fr, 0.0], x_sr - 12.0, 31.0, ["228 × 152 × 76 MM"], 2.3, face="label", align="end", colour="ink"),
        common.words("front", [x_fr, 0.0], x_fr + B_FACE * 0.5, 53.0, ["Đưa mặt sàn lên cao thêm một nhịp — để vai không phải rướn."], 2.9, face="text", align="middle", colour="ink"),
        common.words("side-l", [x_sl, 0.0], x_sl + B_THICK * 0.5, 34.0, ["ĐẶT DỌC · NGANG · NẰM"], 2.3, face="label", align="middle", colour="ink"),
        common.words("side-r", [x_sr, 0.0], x_sr + B_THICK * 0.5, 34.0, ["BA CHIỀU CAO KÊ TỰA"], 2.3, face="label", align="middle", colour="ink"),
        common.words("back", [x_bk, 0.0], x_bk + 12.0, 22.0, ["Khi tay chưa chạm sàn, gạch gỗ bần đưa mặt đất tới gần hơn."], 3.1, face="text", colour="ink"),
        common.words("back", [x_bk, 0.0], x_bk + 12.0, 53.0, ["KHÔNG ÉP CÚI SÂU · KÊ ĐỂ THỞ ÊM"], 2.2, face="label", colour="ink"),
    ]
    common.layout("block", "band", floods, scenes, items)
    return band_size


def write_poses() -> None:
    poses = {
        "poses": [
            {
                "name": "Đai giấy ôm gạch kê gỗ bần",
                "turn": 28,
                "tilt": 26,
                "glued": [["block-band:glue", "block-band:back"]],
                "packs": [
                    {
                        "surface": "block-band",
                        "root": "front",
                        "at": [-B_HIGH * 0.5, -B_FACE * 0.5, B_THICK - 0.5],
                        "across": [0.0, 1.0, 0.0],
                        "down": [1.0, 0.0, 0.0],
                        "inside": "paper",
                        "folds": {"side-l": 90.0, "glue": 90.0, "side-r": 90.0, "back": 90.0},
                    }
                ],
            }
        ]
    }
    (OUT / "band-pose.json").write_text(json.dumps(poses, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_drawing() -> None:
    W, H = 340.0, 190.0
    l1 = "Gạch kê gỗ bần tự nhiên 228 × 152 × 76 mm — cạnh bo bán kính 8 mm, mặt nhám tự nhiên"
    l2 = "Đai giấy mỹ thuật 471 × 64 mm (300 gsm) gập ôm bốn mặt — giữ đai khi không dùng để giữ nếp góc"
    svg = f'''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{common.PAPER}"/>
  <g stroke="{common.INK}" stroke-width="0.6" fill="none">
    <rect x="28" y="42" width="180" height="84" rx="6" fill="#c79e72"/>
    <rect x="64" y="42" width="46" height="84" fill="{common.STONE}" stroke="{common.INK}"/>
    <rect x="234" y="54" width="76" height="72" rx="4" fill="#c79e72"/>
    <rect x="234" y="72" width="76" height="36" fill="{common.STONE}" stroke="{common.INK}"/>
  </g>
  <g fill="{common.INK}" font-family="Be Vietnam Pro, sans-serif" font-size="6.5">
    <text x="28" y="24" font-size="8.5" font-weight="600" data-text="Bản vẽ kỹ thuật: Gạch Kê Gỗ Bần &amp; Đai Ôm">Bản vẽ kỹ thuật: Gạch Kê Gỗ Bần &amp; Đai Ôm</text>
    <text x="28" y="156" data-text="{l1}">{l1}</text>
    <text x="28" y="168" data-text="{l2}">{l2}</text>
  </g>
</svg>
'''
    (OUT / "block-drawing.svg").write_text(svg, encoding="utf-8")


def surface_entries() -> list[dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    bd_size = build_band()
    write_poses()
    write_drawing()
    return [common.surface("block-band", "Gạch Kê Gỗ Bần — Đai ôm 471 x 64 mm", "block", "band", bd_size, mark_width=48.0, poses="block/band-pose.json", form_id="small")]


def main() -> None:
    entries = surface_entries()
    print(f"Built {len(entries)} block surfaces + block-drawing.svg")


if __name__ == "__main__":
    main()
