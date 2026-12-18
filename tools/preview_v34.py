"""Build the V34 preview sheet: a front elevation, a plan, and the pond."""
import sys
sys.path.insert(0, '/home/user/hotline-game/tools')

from PIL import Image, ImageDraw, ImageFont
import bedrock_world as W
import elev
from plan import plan

WIDTH, HEIGHT = 1400, 1000
BG = (22, 27, 34)
GOLD = (255, 200, 60)
GREY = (176, 186, 200)
DIM = (128, 140, 158)
WHITE = (240, 244, 250)


def font(size, bold=False):
    for name in (('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),):
        try:
            return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/' + name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def main(world_path, out):
    world = W.World(world_path)
    sheet = Image.new('RGB', (WIDTH, HEIGHT), BG)
    d = ImageDraw.Draw(sheet)

    d.text((28, 22), 'KUBIX PE  /  SPAWN  ·  V34', font=font(38, True), fill=GOLD)
    d.text((28, 72), 'Западный фасад, площадь с фонтаном и бассейн  ·  '
                     'зимний спавн · Minecraft Bedrock / PowerNukkitX',
           font=font(19), fill=GREY)

    # --- 1. front elevation ------------------------------------------------
    elev.elevation(world, '/tmp/_pv_front.png', 'z', (-24, 3), -8, 32, 74, 140, cell=5)
    front = Image.open('/tmp/_pv_front.png')
    sheet.paste(front, (40, 130))
    d.rectangle([40, 130, 40 + front.size[0], 130 + front.size[1]], outline=(70, 80, 95))
    d.text((40, 130 + front.size[1] + 12), '01  Западный фасад ворот  ·  X -4…29   Z -31…-24',
           font=font(20, True), fill=GOLD)
    d.text((40, 130 + front.size[1] + 40),
           'Две башни 8x8 со шпилями, портал-шатёр, роза,\n'
           'фронтон и снег на скатах. Спавн 13 78 -26 — внутри портала.',
           font=font(16), fill=GREY)

    # --- 2. plan of the plaza ----------------------------------------------
    plan(world_path, -8, 34, -36, 12, ytop=80, ybot=76, cell=11,
         out='/tmp/_pv_plan.png', labels=False)
    pl = Image.open('/tmp/_pv_plan.png')
    sheet.paste(pl, (700, 120))
    d.rectangle([700, 120, 700 + pl.size[0], 120 + pl.size[1]], outline=(70, 80, 95))
    d.text((700, 120 + pl.size[1] + 10), '02  Площадь  ·  бассейн и фонтан',
           font=font(20, True), fill=GOLD)
    d.text((700, 120 + pl.size[1] + 38),
           'Радиальная мостовая, восемь фонарей,\n'
           'льдины с аметистом, замёрзший фонтан.',
           font=font(16), fill=GREY)

    # --- 3. what changed ----------------------------------------------------
    y = 700
    d.line([40, y - 22, WIDTH - 40, y - 22], fill=(60, 70, 84))
    d.text((40, y), 'ЧТО ИЗМЕНИЛОСЬ', font=font(20, True), fill=GOLD)
    lines = [
        'Шерстяной шар 24x24x25, висевший над площадью, полностью удалён.',
        'Две деревянные беседки снесены; на их месте — две каменные башни высотой 138.',
        'Портал ворот: свод с 84, вершина 98, сквозной проход по оси спавна.',
        'Бассейн: радиальная звезда, 8 фонарей, льдины с аметистом, замёрзший фонтан.',
        '',
        'Контрольные точки целы: спавн 13 79 -26  ·  KUBIX на арке 13 92  ·  вход 13 79 96',
        'Стол зачарований 30 79 46  ·  портал 4x4 на 77  ·  площадка кейсов и её маркеры.',
        'Ни одно живое растение не потеряно; зимняя палитра сохранена.',
    ]
    for i, ln in enumerate(lines):
        d.text((40, y + 34 + i * 24), ln, font=font(16), fill=WHITE if i < 4 else DIM)

    d.text((40, HEIGHT - 34), 'Виды собраны из сохранения, отрисованы вне игры',
           font=font(15), fill=DIM)
    sheet.save(out)
    return sheet.size


if __name__ == '__main__':
    print(main(sys.argv[1], sys.argv[2]))
