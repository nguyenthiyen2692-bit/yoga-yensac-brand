from shapely.affinity import translate

from design_os_brand import compose, typeface

import common as c
from draw import INK, SEAL, TEXT, seal

MIST = c.MIST


def put(shape, fill):
    return f'<path d="{compose.path_of(shape.simplify(.006))}" fill="{fill}"/>'


def say(text, x, y, size, ink=INK, font=TEXT):
    line = typeface.outline(font, text, size)
    return f'<path transform="translate({x:g} {y:g})" d="{line.d}" fill="{ink}"/>'


def stamp(x, y, side, ground):
    shape = translate(seal(side), x, y)
    return put(shape, SEAL), put(shape, ground)