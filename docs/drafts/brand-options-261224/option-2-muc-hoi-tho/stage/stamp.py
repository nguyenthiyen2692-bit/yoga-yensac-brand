"""Wood maple hanko stamp (stepped collar + wood grain) and textured vermilion ink pad maker."""
from __future__ import annotations

import sys
from pathlib import Path

_STAGE_DIR = str(Path(__file__).resolve().parent)
if _STAGE_DIR not in sys.path:
    sys.path.insert(0, _STAGE_DIR)
from mesh import rounded_box


def _maple_material():
    skin = studio.material("maple-wood", rough=0.52, coat=0.06, grain=0.0)
    nt = skin.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes["Principled BSDF"]

    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (14.0, 14.0, 1.1)

    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65
    noise.inputs["Distortion"].default_value = 1.8

    ramp = nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.25
    cr.elements[0].color = studio.linear("#ad8152")
    cr.elements[1].position = 0.85
    cr.elements[1].color = studio.linear("#e3c89f")
    e_mid = cr.elements.new(0.55)
    e_mid.color = studio.linear("#cfa978")

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.0006

    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Factor"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return skin


def _felt_material():
    skin = studio.material("stamp-vermilion-felt", rough=0.92, coat=0.0, grain=0.0)
    nt = skin.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes["Principled BSDF"]

    tc = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 550.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.78

    ramp = nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.30
    cr.elements[0].color = studio.linear("#a6321e")
    cr.elements[1].position = 0.72
    cr.elements[1].color = studio.linear("#ce523a")

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.0009

    links.new(tc.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Factor"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return skin


def make(item: dict, plan: dict):
    part = item.get("part", "both")
    mm = studio.MM
    maple = _maple_material()
    rubber = studio.material("stamp-vermilion", colour="#b83c26", rough=0.72, grain=0.18, grain_mm=0.25)
    felt = _felt_material()
    clay_case = studio.material("pad-clay", colour="#e2cabd", rough=0.64, grain=0.12, grain_mm=0.25)

    created = []
    if part in ("stamp", "both"):
        sx, sy, sz = item.get("stamp_offset", (0.0, 0.0, 0.0))
        created.append(rounded_box("hanko-rubber", 23.0, 23.0, 4.2, 0.9, rubber, (sx, sy, sz), segs=4, mm=mm))
        created.append(rounded_box("hanko-collar", 20.4, 20.4, 4.5, 1.4, maple, (sx, sy, sz + 3.8), segs=4, mm=mm))
        created.append(rounded_box("hanko-wood", 24.0, 24.0, 45.0, 2.4, maple, (sx, sy, sz + 7.8), segs=4, mm=mm))
        created.append(rounded_box("hanko-finial", 21.0, 21.0, 5.5, 2.6, maple, (sx, sy, sz + 51.5), segs=4, mm=mm))
    if part in ("pad", "both"):
        px, py, pz = item.get("pad_offset", (0.0, 0.0, 0.0))
        created.append(rounded_box("inkpad-case", 36.0, 36.0, 11.5, 2.0, clay_case, (px, py, pz), segs=4, mm=mm))
        created.append(rounded_box("inkpad-felt", 30.0, 30.0, 3.2, 0.8, felt, (px, py, pz + 10.5), segs=3, mm=mm))
    return created[0] if created else None
