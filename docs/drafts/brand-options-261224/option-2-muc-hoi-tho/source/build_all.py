"""Run every brand asset generator and register all printed + screen surfaces into brand.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import draw
import gach_ke
import hop_dau
import khan_gap
import phieu_tu_soi
import screens
import so_dau
import tag
import wheel
from design_os_brand import record as rec

HERE = common.HERE


def main() -> None:
    draw.main()
    surfaces = [
        *wheel.surface_entries(),
        *hop_dau.surface_entries(),
        *so_dau.surface_entries(),
        phieu_tu_soi.surface_entry(),
        *gach_ke.surface_entries(),
    ]
    khan_gap.main()
    tag.main()
    screens.main()

    screens_surface = {
        "id": "screens",
        "object": "Ảnh đại diện, ảnh bìa, ba bài đăng, khung lớp live",
        "material": "screen",
        "mark_width_mm": 60,
    }
    data = json.loads((HERE / "brand.json").read_text(encoding="utf-8"))
    data["surfaces"] = [*surfaces, screens_surface]
    rec.save(HERE, data)
    print(f"Registered {len(surfaces)} printed surfaces + 1 screen surface in brand.json")


if __name__ == "__main__":
    main()
