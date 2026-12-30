"""Natural speckled cork yoga block maker (228 x 150.4 x 74.6 mm with smooth 8 mm beveled edges)."""
from __future__ import annotations

import sys
from pathlib import Path

_STAGE_DIR = str(Path(__file__).resolve().parent)
if _STAGE_DIR not in sys.path:
    sys.path.insert(0, _STAGE_DIR)
from mesh import rounded_box


def _cork_material():
    skin = studio.material("cork-natural", rough=0.88, coat=0.0, grain=0.0)
    nt = skin.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes["Principled BSDF"]

    tc = nodes.new("ShaderNodeTexCoord")
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = 210.0
    vor.inputs["Detail"].default_value = 4.0
    vor.inputs["Roughness"].default_value = 0.65
    vor.inputs["Randomness"].default_value = 1.0

    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 310.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.75

    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs[0].default_value = 0.35

    ramp = nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.16
    cr.elements[0].color = studio.linear("#4b2f17")
    cr.elements[1].position = 0.86
    cr.elements[1].color = studio.linear("#cfb07e")
    e_mid1 = cr.elements.new(0.38)
    e_mid1.color = studio.linear("#7f5530")
    e_mid2 = cr.elements.new(0.64)
    e_mid2.color = studio.linear("#b38552")

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.85
    bump.inputs["Distance"].default_value = 0.002

    links.new(tc.outputs["Object"], vor.inputs["Vector"])
    links.new(tc.outputs["Object"], noise.inputs["Vector"])
    links.new(vor.outputs["Distance"], mix.inputs[2])
    links.new(noise.outputs["Fac"], mix.inputs[3])
    links.new(mix.outputs[0], ramp.inputs["Factor"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(mix.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return skin


def make(item: dict, plan: dict):
    mm = studio.MM
    lx = float(item.get("length", 228.0))
    wy = float(item.get("width", 150.4))
    hz = float(item.get("height", 74.6))
    bev = float(item.get("bevel", 8.0))
    return rounded_box(item.get("name", "cork-block"), lx, wy, hz, bev, _cork_material(), (0.0, 0.0, 0.0), segs=5, mm=mm)
