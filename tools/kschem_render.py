"""Render a .kschem to a picture so the build can actually be judged.

Two views per schematic: an isometric-ish front-left view and a top plan.
No ray casting - the box is small, so a simple painter's-order pass over the
voxels is enough and it runs in milliseconds.
"""
import sys
import math

from PIL import Image, ImageDraw

sys.path.insert(0, '/home/user/hotline-game/tools')
import render    # the block colour table used by the world previews

SCALE = 18
BG = (26, 31, 38)


def parse(path):
    lines = open(path, encoding='utf-8').read().splitlines()
    sx, sy, sz = map(int, lines[1].split()[1:])
    cells = {}
    for ln in lines[2:]:
        f = ln.split(' ')
        cells[(int(f[1]), int(f[2]), int(f[3]))] = f[4]
    return sx, sy, sz, cells


def colour(name):
    c = render.color_for(name, {})
    return c if c else (255, 0, 255)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def iso(path, out, scale=SCALE):
    sx, sy, sz, cells = parse(path)
    W = int((sx + sz) * scale * 0.78) + 80
    H = int((sx + sz) * scale * 0.40 + sy * scale) + 120
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    ox, oy = W // 2, sy * scale + 30

    def proj(x, y, z):
        return (ox + (x - z) * scale * 0.72,
                oy + (x + z) * scale * 0.36 - y * scale)

    order = sorted(cells, key=lambda p: (-(p[0] + p[2]), p[1], p[0]))
    for (x, y, z) in order:
        name = cells[(x, y, z)]
        base = colour(name)
        px, py = proj(x, y, z)
        w, h = scale * 0.72, scale * 0.36
        # top
        d.polygon([(px, py), (px + w, py + h), (px, py + 2 * h), (px - w, py + h)],
                  fill=shade(base, 1.0))
        # left
        d.polygon([(px - w, py + h), (px, py + 2 * h), (px, py + 2 * h + scale),
                   (px - w, py + h + scale)], fill=shade(base, 0.72))
        # right
        d.polygon([(px + w, py + h), (px, py + 2 * h), (px, py + 2 * h + scale),
                   (px + w, py + h + scale)], fill=shade(base, 0.55))
    img.save(out)
    return img.size


def plan(path, out, scale=SCALE):
    sx, sy, sz, cells = parse(path)
    img = Image.new('RGB', (sx * scale + 20, sz * scale + 20), BG)
    d = ImageDraw.Draw(img)
    # highest block in each column, and its height, for a little relief
    for z in range(sz):
        for x in range(sx):
            col = [y for (xx, y, zz) in cells if xx == x and zz == z]
            if not col:
                continue
            y = max(col)
            base = colour(cells[(x, y, z)])
            k = 0.62 + 0.09 * (y - max(0, min(col)))
            d.rectangle([10 + x * scale, 10 + z * scale,
                         10 + (x + 1) * scale - 1, 10 + (z + 1) * scale - 1],
                        fill=shade(base, min(1.15, k)))
    img.save(out)
    return img.size


if __name__ == '__main__':
    p = sys.argv[1]
    print(iso(p, '/tmp/ks_iso.png'), plan(p, '/tmp/ks_plan.png'))
