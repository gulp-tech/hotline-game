import sys
sys.path.insert(0, '/home/user/hotline-game/tools')
import bedrock_world as W, render
from PIL import Image, ImageDraw

def view(path, x0, x1, z0, z1, scale=6, out='/tmp/view.png', ytop=130, ybot=60, marks=()):
    w = W.World(path)
    img, h = render.render_top(w, x0, x1, z0, z1, ytop=ytop, ybot=ybot, scale=scale)
    im = Image.fromarray(img).convert('RGB')
    d = ImageDraw.Draw(im)
    step = 10 if (x1-x0) > 60 else 5
    for x in range(x0 - x0 % step, x1 + 1, step):
        px = (x - x0) * scale
        d.line([(px, 0), (px, im.height)], fill=(255, 255, 255), width=1)
        d.text((px + 2, 2), str(x), fill=(255, 255, 0))
    for z in range(z0 - z0 % step, z1 + 1, step):
        py = (z - z0) * scale
        d.line([(0, py), (im.width, py)], fill=(255, 255, 255), width=1)
        d.text((2, py + 1), str(z), fill=(255, 255, 0))
    for (mx, mz, col) in marks:
        px, py = (mx - x0) * scale, (mz - z0) * scale
        d.ellipse([px-5, py-5, px+5, py+5], outline=col, width=2)
    im.save(out)
    return im.size
