"""The group picture: every piece's own studio scene, moved to its place on one table.

Run: python source/family.py
"""
import json
from pathlib import Path

STAGE = Path(__file__).resolve().parents[1] / "stage"
PLACES = {"quat-hom-nay": (-350, 180), "quat-tho-cham": (60, 180), "goi": (320, 120), "thu": (-335, -90), "day": (80, -142),
          "the-xoe": (-690, 70), "the-keo": (-655, -235)}

if __name__ == "__main__":
    items = []
    for scene, (x, y) in PLACES.items():
        for item in json.loads((STAGE / f"{scene}.json").read_text(encoding="utf-8"))["items"]:
            at = item.get("at", [0, 0, 0])
            items.append({**item, "at": [round(at[0] + x, 2), round(at[1] + y, 2), at[2]]})
    plan = {"size": [2400, 1500], "table": "#f7f4ec", "reach": 1500,
            "camera": {"look": [-40, -14, 0], "turn": 0, "tilt": 58, "away": 3624, "lens": 85, "sharp": 16}, "items": items}
    (STAGE / "family.json").write_text(json.dumps(plan, indent=1) + "\n", encoding="utf-8")
