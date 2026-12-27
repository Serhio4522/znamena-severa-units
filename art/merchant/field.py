"""Способность на настоящем поле боя: python -B field.py  ->  field/*.gif (172x112, показывать увеличенным вдвое)
Врагом в этих картинках стоит Провокатор старой ветки Шута. Её убрали, поэтому для пересборки сначала взять его из истории гита: git show 5abb007:art/jester/provokator.png (и .json). Готовые gif лежат в field/."""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = Path(__file__).parent; J = HERE.parent / 'jester2'
W, H, HW, HH = 172, 112, 46, 53
FONT = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 11)
BLUE, RED, GRASS, EDGE = '#BFD9EE', '#E7B1A5', '#DDE8C8', '#A9BC8E'
FEET = 75                                     # y of the main row: where the feet stand
COL = [28 + i * HW for i in range(4)]         # x of the hex centres in the main row


class Sheet:
    def __init__(s, folder, id_, new):
        s.im = Image.open(folder / (id_ + '.png')).convert('RGBA'); m = json.loads((folder / (id_ + '.json')).read_text(encoding='utf8'))
        s.n = m['frame'] if new else m['frame_w']; s.a = m['anims'] if new else m['animations']
        s.ax, s.ay = m['anchor'] if new else (m['anchor']['x'], m['anchor']['y'])
    def get(s, anim, i, flip=False):
        a = s.a[anim]; i = i % a['frames'] if a.get('loop') else min(i, a['frames'] - 1)
        im = s.im.crop((i * s.n, a['row'] * s.n, (i + 1) * s.n, (a['row'] + 1) * s.n))
        return (ImageOps.mirror(im), s.n - s.ax, s.ay) if flip else (im, s.ax, s.ay)


M = lambda i: Sheet(HERE / 'sheets', i, True)
E = lambda i: Sheet(J, i, False)


def hexa(d, cx, cy, fill, edge):
    a, b = HW / 2 - .5, HH / 2 - .5
    d.polygon([(cx, cy - b), (cx + a, cy - b / 2), (cx + a, cy + b / 2), (cx, cy + b), (cx - a, cy + b / 2), (cx - a, cy - b / 2)], fill=fill, outline=edge)


def ground(own, foe):
    im = Image.new('RGBA', (W, H), GRASS); d = ImageDraw.Draw(im); cy = FEET - 6
    for r in (-1, 1, 0, -2):
        for c in range(-1, 5): hexa(d, COL[0] + c * HW + (HW / 2 if r % 2 else 0), cy + r * HH * .75, GRASS, EDGE)
    for c, f, k in ((own, BLUE, '#2B6CB0'), (foe, RED, '#C0392B')):
        if c is not None: hexa(d, COL[c], cy, f, k)
    return im


def put(im, q, x, y):
    s, ax, ay = q; im.paste(s, (round(x - ax), round(y - ay)), s)


def text(im, t, x, y, col):
    d = ImageDraw.Draw(im); d.fontmode = '1'; w = d.textlength(t, font=FONT); x = max(2, min(W - w - 2, x - w / 2))
    d.text((x, y), t, font=FONT, fill=col, stroke_width=1, stroke_fill='#111325')


def bar(im, x, y, k):
    d = ImageDraw.Draw(im); d.rectangle((x - 13, y, x + 13, y + 4), fill='#111325'); d.rectangle((x - 12, y + 1, x - 12 + max(0, round(24 * k)), y + 3), fill='#4BB35F' if k > .4 else '#E5484D')


def coin(im, x, y):
    d = ImageDraw.Draw(im); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill='#FFC93C', outline='#111325'); d.point((x - 1, y - 1), fill='#FFF6C8')


def save(name, frames, ms=90):
    pal = [f.convert('RGB').quantize(128, dither=Image.Dither.NONE) for f in frames]
    (HERE / 'field').mkdir(exist_ok=True)
    pal[0].save(HERE / 'field' / (name + '.gif'), save_all=True, append_images=pal[1:], duration=[ms] * (len(pal) - 1) + [900], loop=0, optimize=True)
    return frames


def purse():      # Богач: +1 брони за каждые 100 золота, до +5; затем враг бьёт
    u, e = M('bogach'), E('provokator'); out = []
    for t in range(30):
        im = ground(1, 2)
        ea = ('attack', t - 16) if 16 <= t < 22 else ('idle', t // 3)
        put(im, e.get(*ea, flip=True), COL[2] - (6 if 17 <= t < 21 else 0), FEET)
        put(im, u.get(*(('skill', t - 3) if 3 <= t < 13 else ('hurt', t - 19) if 19 <= t < 22 else ('idle', t // 2))), COL[1], FEET)
        if 7 <= t < 17: text(im, f'+{min(5, (t - 5) // 1 // 2 + 1)} брони', COL[1], 1, '#FFD866')
        if t >= 19: text(im, 'урон меньше', COL[1] + 10, 1 , '#FFFFFF')
        bar(im, COL[1], FEET + 9, 1 if t < 19 else .93); bar(im, COL[2], FEET + 9, 1); out.append(im)
    return save('bogach', out)


def bribe():      # Подкупщик: враг с ОЗ ниже 40% уходит с поля, стоит 30 золота
    u, e = M('podkupshchik'), E('provokator'); out = []
    for t in range(32):
        im = ground(0, 2 if t < 18 else None); x = COL[2] + max(0, t - 18) * 7
        put(im, e.get('walk', t) if t >= 18 else e.get('idle', t // 3, flip=t < 16), x, FEET)
        put(im, u.get(*(('skill', t - 3) if 3 <= t < 13 else ('idle', t // 2))), COL[0] + 4, FEET)
        if 9 <= t < 16:
            for j in range(3):
                k = min(1, max(0, (t - 9 - j * .8) / 5)); coin(im, COL[0] + 22 + (COL[2] - COL[0] - 26) * k, 56 - 30 * math.sin(math.pi * k))
        if 8 <= t < 17: text(im, '−30 золота', 60, 1, '#FFD866')
        if t >= 18: text(im, 'Враг ушёл', 80, 1, '#FFFFFF')
        bar(im, COL[0] + 4, FEET + 9, 1)
        if t < 25: bar(im, x, FEET + 9, .35)
        out.append(im)
    return save('podkupshchik', out)


def goldhand():   # Толстосум: к удару прибавляется 2% золота сквозь броню (640 золота = 13)
    u, e = M('tolstosum'), E('provokator'); out = []
    for t in range(24):
        im = ground(1, 2); hit = t - 7
        put(im, e.get(*(('hurt', hit) if 0 <= hit < 4 else ('idle', t // 3)), flip=True), COL[2] + (3 if 0 <= hit < 3 else 0), FEET)
        put(im, u.get(*(('attack_side', t - 3) if 3 <= t < 11 else ('idle', t // 2))), COL[1] + (6 if 5 <= t < 10 else 0), FEET)
        if 0 <= hit < 6:
            for j in range(6):
                a = j * 1.05 - 2.6; r = 6 + hit * 4; coin(im, COL[2] - 8 + math.cos(a) * r, 52 + math.sin(a) * r + hit * hit * .6)
        if 0 <= hit < 15: text(im, '+13 урона золотом', COL[2] - 18, 1, '#FFD866')
        bar(im, COL[1], FEET + 9, 1); bar(im, COL[2], FEET + 9, 1 if hit < 0 else .74); out.append(im)
    return save('tolstosum', out)


if __name__ == '__main__':
    import sys
    A = [purse(), bribe(), goldhand()]
    if len(sys.argv) > 1:
        s = Image.new('RGB', (W * 2 * 5, H * 2 * 3))
        for r, f in enumerate(A):
            for c in range(5): s.paste(f[[5, 11, 15, 20, len(f) - 1][c] if r < 2 else [2, 6, 8, 11, 20][c]].convert('RGB').resize((W * 2, H * 2), 0), (c * W * 2, r * H * 2))
        s.save(sys.argv[1])
