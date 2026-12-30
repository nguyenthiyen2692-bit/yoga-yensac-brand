"""The group picture: every piece's own studio scene, moved to its place on one table.

Run: python source/family.py
"""
import json
from math import cos, radians, sin
from pathlib import Path

STAGE = Path(__file__).resolve().parents[1] / "stage"
# scene: where its middle goes, how far it is turned, and how many of its items come along
PLACES = {"quat-hom-nay": (-350, 180, 0, None), "quat-tho-cham": (75, 180, 0, None), "goi": (405, -75, 30, 1), "thu": (-335, -90, 0, None),
          "day": (80, -142, 0, None), "the-xoe": (-690, 70, 0, None), "the-keo": (-655, -235, 0, None), "kep": (478, -232, 0, None)}

if __name__ == "__main__":
    items = []
    for scene, (x, y, turn, count) in PLACES.items():
        for item in json.loads((STAGE / f"{scene}.json").read_text(encoding="utf-8"))["items"][:count]:
            (ax, ay, az), a = item.get("at", [0, 0, 0]), radians(turn)
            items.append({**item, "at": [round(ax * cos(a) - ay * sin(a) + x, 2), round(ax * sin(a) + ay * cos(a) + y, 2), az],
                          "turn": item.get("turn", 0) + turn})
    plan = {"size": [2400, 1500], "table": "#f7f4ec", "reach": 1500,
            "camera": {"look": [-45, -14, 0], "turn": 0, "tilt": 58, "away": 3750, "lens": 85, "sharp": 16}, "items": items}
    (STAGE / "family.json").write_text(json.dumps(plan, indent=1) + "\n", encoding="utf-8")
