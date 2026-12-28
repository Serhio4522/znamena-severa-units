"""Как ловушки выглядят на поле: три картинки на каждого ловца — поставил, что видит враг, сработала.
python -B trapper/field.py  ->  trapper/field/<боец>-1..3.png (в 2 раза крупнее пикселей игры). Их ставит на страницу 11 generator/build7.py. Нужны готовые sheets и traps.png"""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; ART = HERE.parent; W, H, HW, HR, Z = 226, 150, 62, 54, 2
T = json.loads((HERE / 'traps.json').read_text(encoding='utf8')); TP = Image.open(HERE / 'traps.png').convert('RGBA'); IC = json.loads((ART / 'icons' / 'icons.json').read_text(encoding='utf8')); IP = Image.open(ART / 'icons' / 'icons.png').convert('RGBA')
# боец: ловушка, клетки, видна ли врагу, жертва, сколько урона, значки под жертвой
WHO = dict(lov_zverolov=('silok', [(2, 0)], True, ('skeleton', 'skelet_voin'), '', [('slow', 1)]), lov_kapkanshchik=('kapkan', [(2, 0)], False, ('skeleton', 'skelet_voin'), '15', [('trap', 1)]),
           lov_brakoner=('rossyp', [(2, 0), (1.5, -1)], False, ('skeleton', 'skelet_voin'), '15', [('trap', 1)]), lov_setochnik=('set', [(1.5, -1), (2, 0), (2.5, 1)], True, ('skeleton', 'kostyanoy_latnik'), '', [('trap', 1), ('slow', 2)]),
           lov_zhelezny=('zhelezny', [(2, 0)], False, ('skeleton', 'kostyanoy_latnik'), '30', [('trap', 1), ('slow', 2)]), lov_titanov=('titan', [(2, 0)], False, ('giant', 'velikan'), '140', [('trap', 1), ('crack', 0)]))
X0, Y0 = 42, 76


def xy(c): return X0 + c[0] * HW, Y0 + c[1] * HR


def field(red=()):
    im = Image.new('RGBA', (W * Z, H * Z), '#3b5642'); d = ImageDraw.Draw(im); r = HW / math.sqrt(3)
    def cell(x, y, r, **k): d.polygon([((x + math.cos(math.pi / 3 * i + math.pi / 6) * r) * Z, (y - 8 + math.sin(math.pi / 3 * i + math.pi / 6) * r) * Z) for i in range(6)], **k)
    for j in range(-2, 3):
        for i in range(-2, 5): x, y = xy((i + (j % 2) / 2, j)); cell(x, y, r, fill='#4a6a50', outline='#3a5440')
    for c in red: cell(*xy(c), r - 2, fill='#6b5a49', outline='#e0705a')
    return im


def unit(im, who, anim, n, c, f=1, alpha=1):
    m = json.loads((ART / who[0] / 'sheets' / (who[1] + '.json')).read_text(encoding='utf8')); s = Image.open(ART / who[0] / 'sheets' / (who[1] + '.png')).convert('RGBA'); N = m['frame']; r = m['anims'][anim]['row']; k = Z * m.get('scale', 1)
    q = s.crop((n * N, r * N, n * N + N, r * N + N)); ax, ay = m['anchor']
    if f < 0: q = q.transpose(Image.FLIP_LEFT_RIGHT); ax = N - ax
    q = q.resize((round(N * k), round(N * k)), 0); x, y = xy(c); sh = Image.new('RGBA', im.size); ImageDraw.Draw(sh).ellipse([(x - 20) * Z, (y - 4) * Z, (x + 20) * Z, (y + 6) * Z], fill=(17, 19, 37, 90)); im.alpha_composite(sh); lay = Image.new('RGBA', im.size); lay.paste(q, (round(x * Z - ax * k), round(y * Z - ay * k)), q); im.alpha_composite(lay)


def trap(im, kind, n, c, alpha=1):
    q = TP.crop((n * T['w'], T['rows'].index(kind) * T['h'], (n + 1) * T['w'], (T['rows'].index(kind) + 1) * T['h'])).resize((T['w'] * Z, T['h'] * Z), 0); q.putalpha(q.getchannel('A').point(lambda v: int(v * alpha))); x, y = xy(c); lay = Image.new('RGBA', im.size); lay.paste(q, (round((x - T['anchor'][0]) * Z), round((y - T['anchor'][1]) * Z)), q); im.alpha_composite(lay)


def text(im, s, x, y, col, z=15):
    d = ImageDraw.Draw(im); d.text((x * Z, y * Z), s, font=ImageFont.truetype('segoeuib.ttf', z * Z // 2 + 6), fill=col, stroke_width=3, stroke_fill='#111325', anchor='mm')


def signs(im, l, c):
    x, y = xy(c); d = ImageDraw.Draw(im)
    for i, (n, k) in enumerate(l):
        X, Y = x + (i - (len(l) - 1) / 2) * 20, y + 20; [d.ellipse([(X - r) * Z, (Y - r) * Z, (X + r) * Z, (Y + r) * Z], fill=f) for r, f in ((9.5, '#1f2933'), (8.3, '#e9e2cf'))]
        q = IP.crop((IC[n] % 64 * 32, IC[n] // 64 * 32, IC[n] % 64 * 32 + 32, IC[n] // 64 * 32 + 32)); im.alpha_composite(q, (round((X - 8) * Z), round((Y - 8) * Z)))
        if k: d.rectangle([(X + 4) * Z, (Y + 3) * Z, (X + 12) * Z, (Y + 12) * Z], fill='#1f2933'); d.text(((X + 8) * Z, (Y + 7.4) * Z), str(k), font=ImageFont.truetype('segoeuib.ttf', 16), fill='#fff', anchor='mm')


if __name__ == '__main__':
    (HERE / 'field').mkdir(exist_ok=True)
    for i, (k, cells, seen, foe, dmg, st) in WHO.items():
        a = field(); [trap(a, k, 0, c, 1 if seen else .78) for c in cells if c[1] < 0]; unit(a, ('trapper', i), 'attack_side', 6, (0, 0)); [trap(a, k, 0, c, 1 if seen else .78) for c in cells if c[1] >= 0]
        b = field(); [trap(b, k, 0, c) for c in cells if seen and c[1] <= 0]; unit(b, foe, 'walk', 2, (.35, 0)); [trap(b, k, 0, c) for c in cells if seen and c[1] > 0]
        c_ = field([(2, 0)]); [trap(c_, k, 0, c) for c in cells if c[1] < 0]; unit(c_, foe, 'hurt', 1, (2, 0)); trap(c_, k, T['frames'] - 1, (2, 0)); [trap(c_, k, 0, c) for c in cells if c[1] > 0]
        unit(c_, ('trapper', i), 'idle', 1, (0, 0)); signs(c_, st, (2, 0))
        if dmg: text(c_, '−' + dmg, X0 + 2 * HW, Y0 - (65 if foe[0] == 'giant' else 62), '#ff8f7a', 18)
        for n, im in enumerate((a, b, c_), 1): im.convert('RGB').quantize(128).save(HERE / 'field' / f'{i}-{n}.png', optimize=True)
    print('сцен:', 3 * len(WHO))
