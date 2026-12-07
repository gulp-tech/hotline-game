"""Front / side elevations of a build, rendered straight from the save.

The isometric view is good for the layout but useless for judging a facade:
blocks overlap, and the projection distorts heights.  This tool shoots one
ray per pixel along a single axis and shades the *first* solid block it hits,
which is exactly what a player sees standing in front of the wall.  It is
also fast: no DDA, just a scanline over the depth range.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')

from PIL import Image
import bedrock_world as W
import render

SHADE = {'n': (0.72, 0.72, 0.72), 'e': (0.88, 0.88, 0.88), 's': (1.0, 1.0, 1.0)}


def color_of(name, states, depth, span):
    """Flat colour of a block, faded with depth so the wall reads in layers."""
    base = render.color_for(name, states or {})
    if not base:
        base = (255, 0, 255)
    k = 1.0 - 0.55 * (depth / max(float(span), 1.0))
    return tuple(max(0, min(255, int(c * k))) for c in base[:3])


def elevation(world, out, axis='z', fixed=None, a0=0, a1=1, b0=0, b1=1,
              cell=4, direction=1):
    """Render a wall-on view.

    axis='z' looks along -Z (front view, what you see walking north);
    the horizontal axis is X and the vertical axis is Y.
    """
    img_w = (a1 - a0) * cell
    img_h = (b1 - b0) * cell
    img = Image.new('RGB', (img_w, img_h), (135, 206, 235))
    px = img.load()

    for i, a in enumerate(range(a0, a1)):
        for j, y in enumerate(range(b1 - 1, b0 - 1, -1)):
            hit = None
            # walk the depth range in the direction the camera looks
            lo, hi = fixed
            seq = range(lo, hi) if direction > 0 else range(hi - 1, lo - 1, -1)
            span = abs(hi - lo)
            for k, d in enumerate(seq):
                b = world.block(a, y, d) if axis == 'z' else world.block(d, y, a)
                if b and b[0] not in ('minecraft:air', 'minecraft:cave_air'):
                    hit = (b[0], b[1], k, span)
                    break
            if hit is None:
                continue
            col = color_of(hit[0], hit[1], hit[2], hit[3])
            for oy in range(cell):
                for ox in range(cell):
                    px[i * cell + ox, j * cell + oy] = col
    img.save(out)
    return img.size


if __name__ == '__main__':
    path = sys.argv[1]
    w = W.World(path)
    print(elevation(w, '/tmp/elev.png', 'z', (0, 35), -8, 32, 76, 120, cell=6))
