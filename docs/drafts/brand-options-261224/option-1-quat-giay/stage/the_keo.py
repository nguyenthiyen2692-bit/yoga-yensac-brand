"""The card of the month half drawn out of its sleeve. Shapes follow the two dieline files; print follows the artwork files."""
from pathlib import Path

WIDE, HIGH, MARGIN, BODY, EAR, EAR_HIGH = 182.0, 126.0, 10.0, 166.0, 174.0, 12.0
TOP, ROW, ROWS, SHOWN = 49.0, 14.4, 6, 4
CARD_HIGH = TOP + ROW * ROWS + 8
MOUTH = TOP + ROW * SHOWN + 2.5                          # how much of the card stands above the sleeve


def load(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    made = importlib.util.module_from_spec(spec)
    made.studio = studio
    spec.loader.exec_module(made)
    return made


def make(item, plan):
    from math import cos, pi, sin
    mesh = load("mesh")
    brand = plan["brand"]
    under = studio.material("pull inside", "#f3efe6", rough=0.85)

    def printed(name):
        art = mesh.raster(brand, f"pull/{name}-artwork.svg", 12)
        return art, studio.material(f"pull {name}", image=art[0], rough=0.78, grain=0.3, grain_mm=0.12)
    art, skin = printed("card")
    left, ear, foot = MARGIN + (EAR - BODY) / 2, (EAR - BODY) / 2, MARGIN + CARD_HIGH

    def corner(cx, cy, a):
        return [(cx + 3 * cos(k * pi / 16 + a), cy + 3 * sin(k * pi / 16 + a)) for k in range(9)]
    outline = [*corner(left + 3, MARGIN + 3, pi), *corner(left + BODY - 3, MARGIN + 3, 1.5 * pi), (left + BODY, foot - EAR_HIGH),
               (left + BODY + ear, foot - EAR_HIGH + 3), (left + BODY + ear, foot), (left - ear, foot),
               (left - ear, foot - EAR_HIGH + 3), (left, foot - EAR_HIGH)]
    # the sleeve's mouth is at y = 0 of the picture, its middle at x = 0
    mesh.plate("card", mesh.dense(outline), lambda x, y: (x - MARGIN - EAR / 2, MARGIN + MOUTH - y, 1.0), skin, under, 0.4, mesh.sheet_uv(art), smooth=12,
               points=[(left + 7.0 * i, MARGIN + 7.0 * j) for i in range(1, 24) for j in range(1, 20)])

    art, skin = printed("sleeve")
    front = MARGIN + WIDE

    def panel(x0, name, z, face, back):
        ring = [(x0, MARGIN), (x0 + WIDE, MARGIN), (x0 + WIDE, MARGIN + HIGH), (x0, MARGIN + HIGH)]

        def place(x, y):
            side = min(x - x0, x0 + WIDE - x)
            swell = z * min(1.0, max(side, 0.0) / 4.0) ** .5
            return (x - x0 - WIDE / 2, MARGIN - y, 0.45 + swell)
        lines = [[(x0 + d, MARGIN + .02 + (HIGH - .04) * k / 24) for k in range(25)] for d in (1, 2.5, 4, WIDE - 4, WIDE - 2.5, WIDE - 1)]
        mesh.plate(name, mesh.dense(ring), place, face, back, 0.4, mesh.sheet_uv(art), lines=lines, smooth=12,
                   points=[(x0 + 7.0 * i, MARGIN + 7.0 * j) for i in range(1, 26) for j in range(1, 18)])
    panel(front, "sleeve front", 1.25, skin, under)
    panel(front, "sleeve back", -0.05, under, under)
