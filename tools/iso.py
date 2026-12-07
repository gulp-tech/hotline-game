"""Isometric renderer, used to make the V32 preview sheet.

Paints each visible block as a small cube: top face lit, the two side faces
shaded, so the result reads like the in-game screenshots rather than a flat
map.  Painter's-algorithm ordering (far to near) keeps the occlusion right.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')

import math
import numpy as np
from PIL import Image, ImageDraw
import bedrock_world as W
import render


def _shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def iso(path, x0, x1, z0, z1, ytop=90, ybot=74, scale=1.0,
        out='/tmp/iso.png', extra=None):
    world = W.World(path)
    # gather the top solid block per column
    tops = {}
    # sample one block beyond the visible window so border columns know their
    # real neighbour height instead of extruding to the bottom of the map
    for z in range(z0 - 1, z1 + 2):
        for x in range(x0 - 1, x1 + 2):
            for y in range(ytop, ybot - 1, -1):
                b = world.block(x, y, z)
                if b and b[0] != 'minecraft:air':
                    tops[(x, z)] = (y, b[0])
                    break

    hw = 0.5 * math.sqrt(3)          # half width of a cube in iso
    hh = 0.5                          # half height
    # bounding box
    xs = [x for x, _ in tops]
    zs = [z for _, z in tops]
    ys = [y for y, _ in tops.values()]
    if not tops:
        return None
    W_px = int((max(xs) - min(xs) + max(zs) - min(zs) + 4) * hw * 16 * scale)
    H_px = int(((max(ys) - min(ys)) + (max(xs) - min(xs) + max(zs) - min(zs)) * 0.5 + 4)
               * 16 * scale)
    img = Image.new('RGB', (W_px, H_px), (14, 22, 34))
    d = ImageDraw.Draw(img)

    cx = (min(xs) + max(xs)) / 2.0
    cz = (min(zs) + max(zs)) / 2.0

    def project(x, y, z):
        sx = (x - cx) - (z - cz)
        sy = ((x - cx) + (z - cz)) * 0.5 - (y - min(ys))
        return (W_px / 2 + sx * hw * 16 * scale,
                H_px / 2 + sy * 8 * scale)

    def top_of(x, z):
        return tops[(x, z)][0] if (x, z) in tops else ybot

    order = sorted([k for k in tops if x0 <= k[0] <= x1 and z0 <= k[1] <= z1],
                   key=lambda k: (k[0] + k[1], k[1], tops[k][0]))
    for (x, z) in order:
        y, name = tops[(x, z)]
        c = render.color_for(name, {})
        if c is None:
            continue
        # a column is drawn down to the lowest neighbouring top, so posts and
        # steps read as solid shapes instead of floating caps
        floor_y = min(top_of(x - 1, z), top_of(x + 1, z),
                      top_of(x, z - 1), top_of(x, z + 1))
        floor_y = max(min(floor_y, y), y - 6)
        for yy in range(y, floor_y - 1, -1):
            base = world.block(x, yy, z)
            cb = c
            if base and base[0] != 'minecraft:air':
                cb = render.color_for(base[0], {}) or c
            # top face
            p = [project(x - 0.5, yy + 1, z - 0.5), project(x + 0.5, yy + 1, z - 0.5),
                 project(x + 0.5, yy + 1, z + 0.5), project(x - 0.5, yy + 1, z + 0.5)]
            d.polygon(p, fill=_shade(cb, 1.12))
            # left (west) face
            p = [project(x - 0.5, yy + 1, z - 0.5), project(x - 0.5, yy + 1, z + 0.5),
                 project(x - 0.5, yy, z + 0.5), project(x - 0.5, yy, z - 0.5)]
            d.polygon(p, fill=_shade(cb, 0.78))
            # right (south) face
            p = [project(x + 0.5, yy + 1, z + 0.5), project(x - 0.5, yy + 1, z + 0.5),
                 project(x - 0.5, yy, z + 0.5), project(x + 0.5, yy, z + 0.5)]
            d.polygon(p, fill=_shade(cb, 0.62))

    if extra:
        extra(d, project, scale)

    img.save(out)
    return img.size
