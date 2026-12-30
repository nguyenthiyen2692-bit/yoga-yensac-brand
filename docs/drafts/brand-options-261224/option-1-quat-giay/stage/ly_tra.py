"""A plain glass of tea, 110 mm high: something everybody knows the size of, beside the fan. It is not a product."""
import sys
from math import cos, pi, sin
from pathlib import Path

import bpy

HIGH, FOOT, RIM, WALL, BASE, LEVEL = 110.0, 27.0, 36.0, 1.8, 9.0, 82.0        # mm: height, radius at the foot and the rim, glass, tea


def rim():
    """The melted edge of the glass. Light caught inside it comes out black here, so the edge is a pale, shiny line of its own."""
    paint = bpy.data.materials.new("glass rim")
    paint.use_nodes = True
    base = paint.node_tree.nodes["Principled BSDF"].inputs
    base["Base Color"].default_value, base["Roughness"].default_value = (0.72, 0.77, 0.73, 1), 0.08
    base["Alpha"].default_value = 0.45
    return paint


def make(item, plan):
    import importlib.util
    spec = importlib.util.spec_from_file_location("objects", Path(sys.modules["stage"].__file__).with_name("objects.py"))
    o = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(o)

    def outer(z):
        return FOOT + (RIM - FOOT) * z / HIGH

    def inner(z):
        return outer(z) - WALL
    walls = [HIGH * k / 12 for k in range(1, 12)]
    line = o.soft([(0.01, 1.2), (FOOT - 7, 1.2), (FOOT - 5, 0.05), (FOOT, 0.05), (outer(6), 6)], 1.6, 5)
    line += [(outer(z), z) for z in walls if z > 8]
    line += [(outer(HIGH - d), HIGH - d) for d in (4, 2, 1.2)]                    # close together where a long wall meets a tight bend
    line += [(RIM + WALL * (cos(a) - 1) / 2, HIGH - WALL / 2 + WALL / 2 * sin(a)) for a in (pi * k / 10 for k in range(11))]
    line += [(inner(HIGH - d), HIGH - d) for d in (1.2, 2, 4)]
    line += [(inner(z), z) for z in walls[::-1] if z > BASE + 6]
    line += o.soft([(inner(BASE + 6), BASE + 6), (inner(BASE), BASE), (0.01, BASE)], 4.0, 6)
    glass = o.turned("glass", line, o.glass("clear glass"))
    glass.data.materials.append(rim())
    top = max(v.co.z for v in glass.data.vertices)
    for face in glass.data.polygons:
        face.material_index = int(face.center.z > top * (1 - 1.5 / HIGH))
    tea = o.glass("tea", "#d9bd70")
    tea.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
    for node in tea.node_tree.nodes:                       # what the sun throws on the table has the colour of tea
        if node.type == "BSDF_TRANSPARENT":
            node.inputs["Color"].default_value = (0.86, 0.76, 0.50, 1)
    gap = 0.12
    fill = o.soft([(0.01, BASE + gap), (inner(BASE) - gap, BASE + gap), (inner(BASE + 6) - gap, BASE + 6)], 4.0, 6)
    fill += [(inner(z) - gap, z) for z in walls if BASE + 6 < z < LEVEL - 4]
    fill += [(inner(LEVEL - d) - gap, LEVEL - d) for d in (3, 1, .3)]
    fill += [(inner(LEVEL) - gap, LEVEL + 0.7), (inner(LEVEL) - 1.4, LEVEL + 0.1), (inner(LEVEL) - 3, LEVEL), (0.01, LEVEL)]
    o.turned("tea", fill, tea)
