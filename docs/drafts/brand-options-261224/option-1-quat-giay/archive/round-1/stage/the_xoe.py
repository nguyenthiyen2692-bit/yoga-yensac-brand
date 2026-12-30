"""The ten cards and their cover on one rivet, four fanned open. Outline, places and print come from the cards files."""
import json
import sys
from math import cos, radians, sin
from pathlib import Path

import bpy

PACK, FAN, OPEN, STOCK = 115.0, 20.0, 4, 0.42


def load(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    made = importlib.util.module_from_spec(spec)
    made.studio = studio
    spec.loader.exec_module(made)
    return made


def make(item, plan):
    mesh = load("mesh")
    o = mesh.load(Path(sys.modules["stage"].__file__).with_name("objects.py"))
    data = json.loads((Path(plan["brand"]) / "cards" / "cards.json").read_text(encoding="utf-8"))
    art = mesh.raster(plan["brand"], "cards/cards-artwork.svg", 10)
    skin = studio.material("cards print", image=art[0], rough=0.75, grain=0.3, grain_mm=0.12)
    under = studio.material("cards under", "#c2d3cb", rough=0.85)
    for n, name in enumerate(data["names"]):
        angle = radians(PACK - FAN * max(0, OPEN - n))
        sx, sy = data["rivets"][n]
        outline = [(sx + v, sy - u) for u, v in data["outline"]]
        hole = mesh.circle(sx, sy, 2.0, 24)

        def place(x, y, n=n, angle=angle, sx=sx, sy=sy):
            u, v = sy - y, x - sx                        # u from the rivet to the far end, v to the right of an upright card
            return (u * cos(angle) + v * sin(angle), u * sin(angle) - v * cos(angle), 0.45 + STOCK * n)
        mesh.plate(name, outline, place, skin, under, 0.38, mesh.sheet_uv(art), holes=[hole])
    top = 0.45 + STOCK * (len(data["names"]) - 1)
    brass = studio.material("rivet", "#b9b3a4", rough=0.3, Metallic=1.0)
    o.turned("rivet", [(0.01, top), (4.2, top), (4.3, top + .7), (3.2, top + 1.5), (0.01, top + 1.8)], brass, 48)
    o.turned("rivet shank", [(0.01, 0.0), (1.9, 0.0), (1.9, top), (0.01, top)], brass, 32)
    for curve in bpy.data.curves:                          # a cord's cut end is closed, not a black hole
        curve.use_fill_caps = True
