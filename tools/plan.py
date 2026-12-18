"""Plan view for the V33 preview sheet: strict top-down, shaded by height.

A strict vertical view is the only one that shows a terrace's *layout*
honestly - an isometric projection folds the far wall over the near floor.
Height is encoded by brightness and a soft contour so steps and the sunken
court still read without tilting the camera.
"""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')

from PIL import Image, ImageDraw, ImageFilter
import bedrock_world as W
import render


def plan(path, x0, x1, z0, z1, ytop=96, ybot=70, cell=14,
         out='/tmp/plan.png', labels=True):
    world = W.World(path)

    grid = {}
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            for y in range(ytop, ybot - 1, -1):
                b = world.block(x, y, z)
                if b and b[0] != 'minecraft:air':
                    grid[(x, z)] = (y, b[0])
                    break

    hmin = min(v[0] for v in grid.values())
    hmax = max(v[0] for v in grid.values())
    span = max(1, hmax - hmin)

    cw = (x1 - x0 + 1) * cell
    ch = (z1 - z0 + 1) * cell
    img = Image.new('RGB', (cw + 2, ch + 2), (12, 20, 31))
    d = ImageDraw.Draw(img)

    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            if (x, z) not in grid:
                continue
            y, name = grid[(x, z)]
            c = render.color_for(name, {})
            if c is None:
                continue
            # lift by height: every level step is worth a little brightness
            t = (y - hmin) / span
            f = 0.88 + 0.40 * t
            col = tuple(max(0, min(255, int(v * f))) for v in c)
            px = (x - x0) * cell
            pz = (z - z0) * cell
            d.rectangle([px, pz, px + cell - 1, pz + cell - 1], fill=col)

    # contour lines where the height changes - this is what makes steps read
    edge = Image.new('RGB', img.size, (0, 0, 0))
    de = ImageDraw.Draw(edge)
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            if (x, z) not in grid:
                continue
            y = grid[(x, z)][0]
            px = (x - x0) * cell
            pz = (z - z0) * cell
            for (dx, dz) in ((1, 0), (0, 1)):
                nb = grid.get((x + dx, z + dz))
                if nb and nb[0] != y:
                    if dx:
                        de.line([px + cell - 1, pz, px + cell - 1, pz + cell],
                                fill=(20, 24, 30), width=1)
                    else:
                        de.line([px, pz + cell - 1, px + cell, pz + cell - 1],
                                fill=(20, 24, 30), width=1)
    img = Image.blend(img, edge, 0.38)

    if labels:
        d = ImageDraw.Draw(img)
        for x in range(x0 - x0 % 5, x1 + 1, 5):
            px = (x - x0) * cell + cell // 2
            d.text((px - 5, 1), str(x), fill=(235, 220, 120))
            d.line([px, 0, px, 4], fill=(235, 220, 120))
        for z in range(z0 - z0 % 5, z1 + 1, 5):
            pz = (z - z0) * cell + cell // 2
            d.text((1, pz - 3), str(z), fill=(235, 220, 120))
            d.line([0, pz, 4, pz], fill=(235, 220, 120))

    img.save(out)
    return img.size


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else '/tmp/t7'
    print(plan(path, -24, 1, -6, 11, cell=22, out='/tmp/plan_cases.png'))
    print(plan(path, -44, -29, 46, 62, cell=22, out='/tmp/plan_portal.png'))
