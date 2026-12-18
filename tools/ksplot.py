"""Isometric plotter for .kschem that draws every voxel, not just the tops.

The world plotter (tools/iso.py) only knows the top block of each column,
which is fine for a landscape and useless for a sculpture.  This one walks
the whole voxel set in painter's order, so a mast, a keel or a hanging
icicle actually appears.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')

import math
from PIL import Image, ImageDraw
import render
import kschem_render as K

SCALE = 16
BG = (17, 24, 34)

# how much of the cell a partial block fills (top at y + frac)
PARTIAL = [
    ('snow_layer', 0.14),
    ('_carpet', 0.10),
    ('_slab', 0.50),
    ('cluster', 0.45),
    ('amethyst_bud', 0.40),
    ('chain', 0.90),
    ('lantern', 0.60),
    ('_pane', 0.95),
    ('torch', 0.55),
]


def part(name, props=''):
    n = name.replace('minecraft:', '')
    h = 1.0
    for suf, frac in PARTIAL:
        if suf.strip('_') in n:
            h = frac
    if '_slab' in n and 'vertical_half=top' in props:
        return (0.5, 1.0)          # top slab: sits in the upper half
    return (0.0, h)


def plot(path, out, scale=SCALE, rotate=0, bg=BG, tilt=0.5):
    sx, sy, sz, cells = K.parse(path)
    hw, hh = 0.5 * math.sqrt(3), tilt

    # rotate the footprint so the view shows the interesting side
    def rot(x, z):
        for _ in range(rotate % 4):
            x, z = (sx - 1 - z), x
        return x, z

    pts = [(*rot(x, z), y) for (x, y, z) in cells]
    xs = [p[0] for p in pts]
    zs = [p[1] for p in pts]
    ys = [p[2] for p in pts]
    W = int((max(xs) - min(xs) + max(zs) - min(zs) + 3) * hw * scale) + 24
    H = int(((max(ys) - min(ys)) + (max(xs) - min(xs) + max(zs) - min(zs)) * 0.5 + 3)
            * scale) + 24
    img = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(img)
    cx = (min(xs) + max(xs)) / 2.0
    cz = (min(zs) + max(zs)) / 2.0
    cy = min(ys)

    def proj(x, y, z):
        px = (x - cx) - (z - cz)
        py = ((x - cx) + (z - cz)) * 0.5 - (y - cy)
        return (W / 2 + px * hw * scale, H / 2 + py * hh * scale)

    order = []
    for (vx, vy, vz) in cells:
        rx, rz = rot(vx, vz)
        order.append((rx, vy, rz, cells[(vx, vy, vz)]))
    # far to near: larger (x+z) painted first
    order.sort(key=lambda t: (-(t[0] + t[2]), t[1], t[0]))

    for (x, y, z, name) in order:
        col = K.colour(name)
        z0, z1 = part(name)
        top, bot = y + z1, y + z0
        # top face
        topP = [proj(x - 0.5, top, z - 0.5), proj(x + 0.5, top, z - 0.5),
                proj(x + 0.5, top, z + 0.5), proj(x - 0.5, top, z + 0.5)]
        d.polygon(topP, fill=K.shade(col, 1.15))
        # east face (x + 0.5) - the one the camera sees on the right
        east = [proj(x + 0.5, top, z - 0.5), proj(x + 0.5, top, z + 0.5),
                proj(x + 0.5, bot, z + 0.5), proj(x + 0.5, bot, z - 0.5)]
        d.polygon(east, fill=K.shade(col, 0.72))
        # south face (z + 0.5) - the one it sees on the left
        south = [proj(x - 0.5, top, z + 0.5), proj(x + 0.5, top, z + 0.5),
                 proj(x + 0.5, bot, z + 0.5), proj(x - 0.5, bot, z + 0.5)]
        d.polygon(south, fill=K.shade(col, 0.90))
    img.save(out)
    return img.size


def front(path, out, scale=26):
    """Orthographic elevation: nearest written block per (x, y) column.

    No perspective tricks - this is the honest test of whether a build has a
    silhouette at all, which is exactly what an isometric squashes flat.
    """
    sx, sy, sz, cells = K.parse(path)
    W, H = sx * scale + 24, sy * scale + 24
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(sx):
        for y in range(sy):
            best = None
            for z in range(sz):
                if (x, y, z) in cells:
                    best = (z, cells[(x, y, z)])
                    break
            if best is None:
                continue
            z, name = best
            col = K.shade(K.colour(name), 0.75 + 0.25 * (1 - z / max(1, sz)))
            x0 = 12 + x * scale
            y0 = 12 + (sy - 1 - y) * scale
            d.rectangle([x0, y0, x0 + scale - 1, y0 + scale - 1], fill=col,
                        outline=K.shade(col, 0.8))
    img.save(out)
    return img.size


def sheet(path, out, scale=22):
    """Four yaw views side by side - a diagonal build only reads from some."""
    imgs = []
    for r in range(4):
        tmp = '/tmp/_rot%d.png' % r
        plot(path, tmp, scale=scale, rotate=r)
        imgs.append(Image.open(tmp))
    w = sum(i.width for i in imgs)
    h = max(i.height for i in imgs)
    sheet_img = Image.new('RGB', (w, h), BG)
    x = 0
    for i in imgs:
        sheet_img.paste(i, (x, (h - i.height) // 2))
        x += i.width
    sheet_img.save(out)
    return sheet_img.size


if __name__ == '__main__':
    print(plot(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '/tmp/plot.png'))
