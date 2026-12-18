"""Perspective ray-caster for previewing the spawn from ground level.

No Z-buffer tricks: for every screen pixel we march a ray through the block
grid (DDA) and shade the first solid block we hit, so the result reads like
an in-game screenshot and the *real* shapes are visible.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')

import math
import numpy as np
from PIL import Image
import bedrock_world as W
import render


def _name(world, x, y, z):
    b = world.block(int(x), int(y), int(z))
    return b[0] if b else None


def trace(world, origin, yaw, pitch, width=960, height=540, fov=70,
          max_dist=90.0):
    """Render one view.  yaw/pitch in degrees, origin = (x, y, z) eye point."""
    cache = {}

    def solid(x, y, z):
        key = (x, y, z)
        c = cache.get(key, 0)
        if c == 0:
            n = _name(world, x, y, z)
            c = 0 if (n is None or n == 'minecraft:air') else n
            cache[key] = c
        return c

    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    # forward vector
    fx, fy, fz = sy * cp, sp, -cy * cp
    # right vector
    rx, rz = cy, sy
    half = math.tan(math.radians(fov) / 2.0)
    aspect = width / height

    img = np.zeros((height, width, 3), dtype=np.uint8)
    # sky gradient
    for row in range(height):
        t = row / height
        img[row, :] = (int(120 + 40 * (1 - t)), int(170 + 30 * (1 - t)), 235)

    ox, oy, oz = origin
    hit = np.zeros((height, width), dtype=bool)

    for py in range(height):
        ndc_y = (0.5 - (py + 0.5) / height) * 2.0 * half
        for px in range(width):
            ndc_x = ((px + 0.5) / width - 0.5) * 2.0 * half * aspect
            dx = fx + rx * ndc_x
            dy = fy + ndc_y
            dz = fz + rz * ndc_x
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            dx, dy, dz = dx / ln, dy / ln, dz / ln

            # DDA
            x = int(math.floor(ox)); y = int(math.floor(oy)); z = int(math.floor(oz))
            sx = 1 if dx > 0 else -1
            sy_ = 1 if dy > 0 else -1
            sz = 1 if dz > 0 else -1
            tdx = abs(1.0 / dx) if dx else 1e30
            tdy = abs(1.0 / dy) if dy else 1e30
            tdz = abs(1.0 / dz) if dz else 1e30
            tmx = ((x + (sx > 0)) - ox) / dx if dx else 1e30
            tmy = ((y + (sy_ > 0)) - oy) / dy if dy else 1e30
            tmz = ((z + (sz > 0)) - oz) / dz if dz else 1e30
            t = 0.0
            axis = 1
            while t < max_dist:
                if tmx < tmy and tmx < tmz:
                    x += sx; t = tmx; tmx += tdx; axis = 0
                elif tmy < tmz:
                    y += sy_; t = tmy; tmy += tdy; axis = 1
                else:
                    z += sz; t = tmz; tmz += tdz; axis = 2
                n = solid(x, y, z)
                if n:
                    c = render.color_for(n, {})
                    if c is None:
                        continue
                    if axis == 1:
                        f = 1.0 if dy < 0 else 0.62
                    elif axis == 0:
                        f = 0.78
                    else:
                        f = 0.60
                    # distance fog toward the sky
                    fog = min(0.55, (t / max_dist) ** 1.5)
                    col = tuple(int(v * f * (1 - fog) + sky * fog)
                                for v, sky in zip(c, (150, 185, 235)))
                    img[py, px] = col
                    hit[py, px] = True
                    break
    return img


def save_view(world_path, out, origin, yaw, pitch, **kw):
    w = W.World(world_path)
    img = trace(w, origin, yaw, pitch, **kw)
    Image.fromarray(img).save(out)
    return out


if __name__ == '__main__':
    path = sys.argv[1]
    save_view(path, '/tmp/pv_cases.png', (-12.5, 81.6, 12.5), 4, -22,
              width=1100, height=620)
    save_view(path, '/tmp/pv_portal.png', (-36.5, 82.2, 64.5), 2, -20,
              width=1100, height=620)
    print('ok')
