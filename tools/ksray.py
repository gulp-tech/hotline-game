"""Ray-cast renderer: eye/target in, honest 3D image out.

The isometric plotter foreshortens hard, which makes a tall build look like a
pie.  This one marches a ray per pixel, so occlusion and silhouette are real.
Camera basis is built directly from eye and target - no yaw/pitch conversions
to get the sign wrong.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')

import math
from PIL import Image
import render
import kschem_render as K

BG_TOP = (206, 220, 238)
BG_BOT = (238, 242, 248)


def _norm(v):
    l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1.0
    return (v[0] / l, v[1] / l, v[2] / l)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def render(path, out, eye, target, width=760, height=560, fov=42,
           step=0.16, background=True):
    sx, sy, sz, cells = K.parse(path)
    fwd = _norm((target[0] - eye[0], target[1] - eye[1], target[2] - eye[2]))
    right = _norm(_cross(fwd, (0.0, 1.0, 0.0)))
    up = _cross(right, fwd)
    focal = 0.5 * height / math.tan(math.radians(fov) * 0.5)

    img = Image.new('RGB', (width, height), BG_BOT)
    px = img.load()
    if background:
        for j in range(height):
            t = j / float(max(1, height - 1))
            px_c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t)
                         for i in range(3))
            for i in range(width):
                px[i, j] = px_c

    air = BG_BOT
    taken = 0
    # the march must outlast a ray that crosses the whole box; size it from
    # the eye's distance to the farthest corner rather than a guessed multiple
    corners = ((0, 0, 0), (sx, 0, 0), (0, sy, 0), (0, 0, sz),
               (sx, sy, sz), (sx, 0, sz), (0, sy, sz), (sx, sy, 0))
    far = max(math.sqrt((eye[0] - c[0]) ** 2 + (eye[1] - c[1]) ** 2
                        + (eye[2] - c[2]) ** 2) for c in corners)
    maxsteps = int((far * 2.4 + 20) / step)

    for j in range(height):
        dy = (0.5 * height - j)
        for i in range(width):
            dx = (i - 0.5 * width)
            d = (fwd[0] * focal + right[0] * dx + up[0] * dy,
                 fwd[1] * focal + right[1] * dx + up[1] * dy,
                 fwd[2] * focal + right[2] * dx + up[2] * dy)
            d = _norm(d)
            x, y, z = eye
            hit = None
            entered = False
            for _ in range(maxsteps):
                b = (int(math.floor(x)), int(math.floor(y)), int(math.floor(z)))
                if b in cells:
                    hit = (cells[b], b)
                    break
                # stop only when the ray has passed the box along its own
                # direction - a fixed cell window fails whenever the eye sits
                # far outside it, which is exactly what a wide shot needs
                t = (x - eye[0], y - eye[1], z - eye[2])
                along = t[0] * d[0] + t[1] * d[1] + t[2] * d[2]
                if along > far:
                    break
                x += d[0] * step
                y += d[1] * step
                z += d[2] * step
            if hit is None:
                continue
            taken += 1
            name, (bx, by, bz) = hit
            base = K.colour(name)
            # which face did the ray actually cross first?
            fx, fy, fz = x - bx - 0.5, y - by - 0.5, z - bz - 0.5
            ax = max(abs(fx), abs(fy), abs(fz))
            if abs(fy) == ax:
                k = 1.18 if fy > 0 else 0.50
            elif abs(fx) == ax:
                k = 0.86 if fx > 0 else 0.66
            else:
                k = 0.72 if fz > 0 else 0.60
            px[i, j] = K.shade(base, k)
    img.save(out)
    return (width, height, taken)


def three(path, out, width=560, height=440, fov=42):
    """Three-quarter view, a bit above, plus a low one - the honest test."""
    views = [(16.0, 11.0, 16.0), (14.0, 4.5, 15.0), (17.0, 8.0, 6.0)]
    tgts = [(4.6, 2.6, 4.6), (4.6, 2.6, 4.6), (4.6, 2.6, 4.6)]
    imgs = []
    for i, (eye, tgt) in enumerate(zip(views, tgts)):
        tmp = '/tmp/_rc%d.png' % i
        render(path, tmp, eye, tgt, width=width, height=height, fov=fov)
        imgs.append(Image.open(tmp).copy())
    sheet = Image.new('RGB', (sum(i.width for i in imgs),
                              max(i.height for i in imgs)), BG_BOT)
    x = 0
    for im in imgs:
        sheet.paste(im, (x, 0))
        x += im.width
    sheet.save(out)
    return sheet.size


if __name__ == '__main__':
    print(three(sys.argv[1], '/tmp/rc3.png'))
