"""Летящие ручные звери для крит-ударов ветки пастуха: art/birds.png.   python -B birds.py [просмотр.png]
Клетка 64x64, середина зверя в середине клетки, все смотрят вправо, размер точки как у бойцов.
Ряд 0 — тёмный ястреб (Дрессировщик, Пугач), ряд 1 — светлый ястреб Ястребника: 0–5 взмахи, 6 пике, 7 удар когтями.
Ряд 2 — дракончик Хозяина чудовищ: 0–5 полёт, 6 вдох, 7 пасть открыта (огонь рисует игра, пасть в точке MOUTH клетки).
Ещё art/bare.png и data/bare.json: стойка хозяев без питомца, пока он улетел бить врага. Клетка 160x160, кадры и опора как в строке idle листа folk/sheets,
строка на бойца, моргание, если оно есть, последним кадром, как там же.
Ястребов рисует hawkfly, голову дракончика drakehead из folk.py: они те же, что сидят на плече."""
import os, sys, math, json
from pathlib import Path
from PIL import Image
import numpy as np
HERE = Path(__file__).resolve().parent; GAME = HERE.parent
ART = next(q for q in (Path(os.environ.get('ZNAMENA_ART', '-')), GAME.parent / 'znamena-severa-units' / 'art', Path.home() / 'Desktop' / 'Znamena Severa' / 'znamena-severa-units' / 'art') if (q / 'folk' / 'folk.py').exists())
sys.path[:0] = [str(ART), str(ART / 'folk'), str(ART / 'hero')]
import folk, engine
from kit import Art, OX, OY, INK as K, N
C = 64; COLS = 8
FLAP = (1, .5, -.45, -1, -.4, .55)                              # взмах по кадрам: вверх, вниз, вверх
MOUTH = (56, 33)                                                # откуда на кадре 7 вылетает огонь дракончика


def cell(draw, dx=0, dy=0):
    a = Art(); a.layers.clear(); a.order.clear(); a.use('body')
    with a.at(C / 2 - OX + dx, C / 2 - OY + dy): draw(a)
    im = a.compose(); b = im.getbbox(); assert b[0] > 0 and b[1] > 0 and b[2] < C and b[3] < C, ('не влезло в клетку', b); return im.crop((0, 0, C, C))


def bat(a, x, y, z, near, m='red', mem='rust'):
    """перепончатое крыло сбоку: плечо в (x, y), z — взмах от -1 до 1"""
    L = 20 * abs(z) + 2.6; j = -1 if z > 0 else 1; e = 1 - abs(z); q = [(x + u, y + j * v * L) for u, v in ((3, 0), (5 - 3 * e, .56), (-5 - 6 * e, 1.02), (-10 - 5 * e, .66), (-12 - 3 * e, .36), (-9, 0))]
    dip = lambda p, r, k: ((p[0] + r[0]) / 2 + k, (p[1] + r[1]) / 2 - j * k * abs(z))                        # край перепонки провисает между пальцами
    a.P(mem, *q[0], *q[1], *q[2], *dip(q[2], q[3], 2.2), *q[3], *dip(q[3], q[4], 2), *q[4], *dip(q[4], q[5], 1.4), *q[5], vol=2, lift=0 if near else -1)
    if abs(z) > .3: [a.l(m, 1 if near else 0, 1.1, *q[1], *q[i]) for i in (3, 4)]
    a.L(m, 2.4, *q[0], *q[1], *q[2], vol=1, lift=0 if near else -1)
    a.P('bone', q[1][0] - 1, q[1][1], q[1][0] + 2.6, q[1][1] + j * 3.2, q[1][0] + 1.4, q[1][1] - j * .6, vol=0)


def drake(a, z, f=0, puff=0., roar=0, m='red'):
    """дракончик в полёте: длинная шея, хвост с золотым остриём, золотое брюхо, ошейник с шипами. puff — вдох, roar — пасть"""
    s = math.sin(f / 6 * math.tau); bat(a, 3, -2, z, False)
    a.L(m, 3.6, -6, 1, -12, 2.4 + s, -18, .6 + 1.6 * s, vol=2); a.L(m, 2.2, -17, 1 + 1.4 * s, -21, -1 + 2 * s, -24, -1.6 + 2.4 * s, vol=1); a.P('gold', -23, -4 + 2.4 * s, -28.6, -2.4 + 2.8 * s, -23, 1.4 + 2.4 * s, vol=1)
    for x in (-6, 2): a.L(m, 2.8, x, 3, x - 3, 6.4, vol=1); [a.tone('bone', 3, x - 5 + i, 7.4) for i in (0, 2)]                      # поджатые лапы
    a.S(m, -9, 0, -4, -4.6, 5, -4.6 - puff, 9 + puff, -1, 6, 4 + puff, -3, 4.4, vol=3); a.S('gold', -5, 2.6, 2, 1, 8 + puff, -.4, 6, 3.4 + puff, -2, 4, vol=1, ink=False); [a.l('dgold', 1, 1, x, 1.6, x + .6, 4) for x in (-2, 1, 4)]
    hx, hy = (12, -11) if puff else (16, -5) if roar else (14.4, -7.6 - .6 * s); bat(a, -1, -2.6, z, True)
    a.L(m, 5, 6, -2, (hx + 7) / 2 + (2.4 if not puff else 3.6), (hy - 1) / 2 + 1, hx, hy, vol=2); a.l('gold', 2, 1.5, 7.6, .4, (hx + 8) / 2 + 3.4, hy / 2 + 2, hx + 1, hy + 2)
    x, y = (hx + 6) / 2 + 1.6, (hy - 2) / 2 + .4; a.L('leath', 2.6, x - 2, y - 2.6, x + 1.6, y + 2.6, vol=1); [a.tone('silver', 4, x - 2 + 1.7 * i, y - 2.4 + 2.2 * i) for i in (0, 1, 2)]      # ошейник
    with a.at(hx, hy, -16 if puff else 4 if roar else 0): folk.drakehead(a, m, roar)
    if puff: a.l('flame', 3, 1.6, hx + 5, hy + .6, hx + 9, hy - .8); a.tone('glow', 3, hx + 7, hy - 1)                                  # в пасти уже тлеет


BARE = ('pa_dressirovshchik', 'pa_khozyain_chudovishch', 'pa_pugach', 'pa_yastrebnik', 'eger')
def stand(i, pet=False, empty=False):
    """строка idle бойца i, по умолчанию без питомца, цепи и кружащего ястреба"""
    import archers, bows, branch; u = next(U for U in (*folk.ALL, archers.Eger) if U.id == i)(); S = Image.new('RGBA', (N * 10, N)); bow = i == 'eger'; ps = branch.poses('archer', u, 'idle') if bow else engine.poses(u, 'idle'); FR = bows.frame if bow else engine.frame
    if not pet: u.pet = None
    shut = [c for c, p in enumerate(ps) if p.get('blink')]; ps += [dict(ps[c]) for c in shut]; [ps[c].update(blink=False) for c in shut]
    if empty: [p.update(gone=True) for p in ps]
    for c, p in enumerate(ps): S.paste(FR(u, p).compose(), (c * N, 0))
    return S


EMPTY = ('pa_pugach', 'pa_yastrebnik')


def bare():
    S = Image.new('RGBA', (N * 10, N * (len(BARE) + len(EMPTY))))
    for r, i in enumerate(BARE):
        sheet = Image.open(ART / ('archer' if i == 'eger' else 'folk') / 'sheets' / (i + '.png')).convert('RGBA').crop((0, 0, N * 10, N)); assert (np.array(stand(i, True)) != np.array(sheet)).any(2).sum() < 200, i + ': лист устарел, пересоберите branch.py ' + i      # поза та же, что в листе
        S.paste(stand(i), (0, r * N))
    for r, i in enumerate(EMPTY):      # бумеранг тоже в полёте: рука пуста
        S.paste(stand(i, empty=True), (0, (len(BARE) + r) * N))
    S.save(GAME / 'art' / 'bare.png', optimize=True); (GAME / 'data').mkdir(exist_ok=True); (GAME / 'data' / 'bare.json').write_text(json.dumps({**{i: r for r, i in enumerate(BARE)}, **{i + '_empty': len(BARE) + r for r, i in enumerate(EMPTY)}}), encoding='utf8'); print('art/bare.png', S.size)


def _owl(a, P, i):
    with a.at(0, 14, 0, .6): P.owlfly.__wrapped__(a, i, i / 6) if hasattr(P.owlfly, '__wrapped__') else P.owlfly(a, i, i / 6)


def main():
    S = Image.new('RGBA', (C * COLS, C * 4))
    for r, m in enumerate(('hawk', 'lhawk')):
        L = [cell(lambda a, z=z: folk.hawkfly(a, z, m), 2, -1.6 * z + (3 if z > 0 else -3) * abs(z)) for z in FLAP] + [cell(lambda a: folk.hawkfly(a, m=m, dive=True), 2, 0), cell(lambda a: folk.hawkfly(a, m=m, strike=True), 0, 1)]
        for c, im in enumerate(L): S.paste(im, (c * C, r * C))
    L = [cell(lambda a, z=z, i=i: drake(a, z, i), 0, 3 + 1.4 * z) for i, z in enumerate(FLAP)] + [cell(lambda a: drake(a, .8, 0, puff=1.6), 0, 5), cell(lambda a: drake(a, -.55, 3, roar=1), 0, 3)]
    for c, im in enumerate(L): S.paste(im, (c * C, 2 * C))
    import props_folk; k = lambda i: (lambda a: _owl(a, props_folk, i))      # белая сова Егеря: та же, что сидит у него на плече, только в полёте
    for c, i in enumerate((0, 1, 2, 3, 2, 1, 4, 5)): S.paste(cell(k(i), 0, 0), (c * C, 3 * C))
    S.save(GAME / 'art' / 'birds.png', optimize=True); S.save(ART / 'fx' / 'birds.png', optimize=True); print('art/birds.png', S.size)
    if len(sys.argv) > 1: o = Image.new('RGB', (S.width * 4, S.height * 5), (86, 104, 84)); q = S.resize((S.width * 4, S.height * 4), 0); o.paste(q, (0, 0), q); o.paste(S, (0, S.height * 4), S); o.save(sys.argv[1])


if __name__ == '__main__': main(); bare()
