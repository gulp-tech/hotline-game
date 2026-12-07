"""Compose the V32 preview sheet: two new places, in the V31 layout."""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')

from PIL import Image, ImageDraw, ImageFont
from iso import iso

FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

BG = (11, 17, 26)
CARD = (18, 26, 38)
ACCENT = (240, 176, 32)
TEXT = (222, 230, 240)
MUTED = (140, 156, 176)

W, H = 1400, 1000
PAD = 24


def fit(img, w, h):
    """Scale an image to cover a w x h box, cropping the centre."""
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((max(1, int(iw * s)), max(1, int(ih * s))), Image.LANCZOS)
    iw, ih = img.size
    left = (iw - w) // 2
    top = (ih - h) // 2
    return img.crop((left, top, left + w, top + h))


def main(world='/tmp/v36'):
    from plan import plan
    top, bot = '/tmp/iso_cases.png', '/tmp/iso_portal.png'
    plan(world, -23, 0, -5, 10, cell=40, out=top)
    plan(world, -43, -30, 47, 61, cell=40, out=bot)

    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    fb = ImageFont.truetype(FONT_B, 40)
    fr = ImageFont.truetype(FONT_R, 20)
    fcap = ImageFont.truetype(FONT_B, 22)

    d.text((PAD, 22), 'KUBIX PE  /  WESTERN PVP  ·  V33', font=fb, fill=ACCENT)
    d.text((PAD, 74), 'Площадка кейсов и портал в Энд  ·  зимний спавн · Minecraft Bedrock / PowerNukkitX',
           font=fr, fill=MUTED)

    cw = (W - PAD * 3) // 2
    ch = 372
    y1 = 112

    for i, (path, title, cap) in enumerate([
        (top, '01  Площадка кейсов  ·  X −18…−4   Z 0…5',
         'Утопленный каменный двор, ступени по периметру,\nпьедестал с аметистом и четыре малых пьедестала'),
        (bot, '02  Портал в Энд  ·  X −40…−33   Z 50…57',
         'Утопленная площадка, пурпурная рамка с фонарями,\n4×4 рабочий портал в измерение Энда'),
    ]):
        x = PAD + i * (cw + PAD)
        d.rounded_rectangle([x - 2, y1 - 2, x + cw + 2, y1 + ch + 2], 8, fill=CARD)
        im = fit(Image.open(path).convert('RGB'), cw, ch)
        img.paste(im, (x, y1))
        d.text((x + 4, y1 + ch + 16), title, font=fcap, fill=ACCENT)
        d.multiline_text((x + 4, y1 + ch + 46), cap, font=fr, fill=TEXT, spacing=6)

    # small coordinate strip
    yb = y1 + ch + 150
    d.line([PAD, yb - 16, W - PAD, yb - 16], fill=(38, 50, 66), width=2)
    d.text((PAD, yb), 'Спавн 13 79 −26   ·   KUBIX над аркой PvP 13 92 92   ·   Вход на PvP 13 79 96',
           font=fr, fill=MUTED)
    d.text((PAD, yb + 30), 'Портал ведёт в измерение Энда: сервер создаёт его сам по конфигу мира.',
           font=fr, fill=MUTED)
    d.text((PAD, H - 34), 'Виды собраны из сохранения, отрисованы вне игры', font=fr, fill=(96, 110, 128))
    img.save('/home/user/hotline-game/phoenix-pe-spawn-preview.png', optimize=True)
    print('wrote preview', img.size)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/v36')
