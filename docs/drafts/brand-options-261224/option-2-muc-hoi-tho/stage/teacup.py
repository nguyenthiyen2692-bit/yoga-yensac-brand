"""Speckled potter's-wheel stoneware teacup / mug maker with exposed raw clay foot."""
from __future__ import annotations

import bpy


def _ceramic_material(s):
    skin = s.material("cup-glaze", rough=0.26, coat=0.45, grain=0.0)
    nt = skin.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes["Principled BSDF"]

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    mask_ramp = nodes.new("ShaderNodeValToRGB")
    cr_m = mask_ramp.color_ramp
    cr_m.elements[0].position = 0.115
    cr_m.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_m.elements[1].position = 0.138
    cr_m.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 260.0
    vor.inputs["Randomness"].default_value = 1.0

    speck = nodes.new("ShaderNodeValToRGB")
    cr_s = speck.color_ramp
    cr_s.elements[0].position = 0.12
    cr_s.elements[0].color = s.linear("#6d6255")
    cr_s.elements[1].position = 0.24
    cr_s.elements[1].color = s.linear("#d4cec2")

    clay_mix = nodes.new("ShaderNodeMix")
    clay_mix.data_type = "RGBA"
    clay_mix.inputs[6].default_value = s.linear("#8b6f56")

    rough_mix = nodes.new("ShaderNodeMix")
    rough_mix.data_type = "FLOAT"
    rough_mix.inputs[2].default_value = 0.86
    rough_mix.inputs[3].default_value = 0.26

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.0005

    links.new(tc.outputs["Object"], sep.inputs["Vector"])
    links.new(sep.outputs["Z"], mask_ramp.inputs["Factor"])
    links.new(tc.outputs["Object"], vor.inputs["Vector"])
    links.new(vor.outputs["Distance"], speck.inputs["Factor"])

    links.new(mask_ramp.outputs["Color"], clay_mix.inputs[0])
    links.new(speck.outputs["Color"], clay_mix.inputs[7])
    links.new(clay_mix.outputs[2], bsdf.inputs["Base Color"])

    links.new(mask_ramp.outputs["Color"], rough_mix.inputs[0])
    links.new(rough_mix.outputs[0], bsdf.inputs["Roughness"])

    links.new(vor.outputs["Distance"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return skin


def make(item: dict, plan: dict):
    """Turned ceramic cup (`height` mm tall) in speckled ash stoneware glaze over dark toasted clay foot."""
    objs = studio_objects()
    s = studio
    r_bot = float(item.get("bottom_r", 25.0))
    r_top = float(item.get("top_r", 34.0))
    h = float(item.get("height", 85.0))
    wall = 3.2

    def lerp_r(z: float) -> float:
        t = z / h
        return r_bot + (r_top - r_bot) * t

    profile = objs.soft([
        (0.0, 0.0),
        (r_bot * 0.86, 0.0),
        (r_bot, 4.0),
        (r_bot - 0.3, 11.5),
        (lerp_r(22.0) + 0.35, 22.0),
        (lerp_r(36.0) - 0.20, 36.0),
        (lerp_r(52.0) + 0.35, 52.0),
        (lerp_r(68.0) - 0.18, 68.0),
        (r_top, h - 2.0),
        (r_top - wall * 0.5, h),
        (r_top - wall, h - 1.5),
        (r_bot - wall, 8.0),
        (0.0, 7.0),
    ], reach=1.6, steps=5)

    return objs.turned(item.get("name", "teacup"), profile, _ceramic_material(s), steps=96)


def studio_objects():
    import sys
    from pathlib import Path
    studio_dir = str(Path(studio.__file__).resolve().parent)
    if studio_dir not in sys.path:
        sys.path.insert(0, studio_dir)
    import objects
    return objects
