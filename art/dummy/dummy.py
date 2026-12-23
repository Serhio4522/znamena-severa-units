"""Соломенная мишень: python -B dummy.py -> dummy.png (верхний ряд стоит, нижний ряд получает удар справа налево), клетка 96x96, ноги в точке 48,84"""
import math, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'merchant'))
from kit import Art, M, INK, ramp, N, OX, OY, d
M['straw'] = ramp('5c3422', 'a8692a', 'dba440', 'f6cf68', 'fff2b0'); M['sack'] = ramp('4a3230', '86604a', 'bd9468', 'dfbe8c', 'f8e4b8'); M['pole'] = ramp('32202a', '5a3830', '8a5c3e', 'b48456', 'dcb07c')
C, FX, FY = 96, 48, 84


def tuft(a, x, y, q, n=7, L=9, spread=46, sway=0):
    """пучок соломы: отдельные стебли разной длины"""
    for i in range(n):
        k = i / (n - 1) * 2 - 1; l = L * (1 - .22 * abs(k)) * (1 if i % 2 else .78); u, v = d(q + k * spread / 2 + sway * (1 + i % 3 * .4))
        a.P('straw', x - v * 1.5, y + u * 1.5, x + v * 1.5, y - u * 1.5, x + u * l, y + v * l, vol=1, lift=(i % 3 == 0) - (i % 3 == 2))
    for i in range(n - 1):
        k = (i + .5) / (n - 1) * 2 - 1; u, v = d(q + k * spread / 2 + sway); a.l('straw', 1 + 2 * (i % 2), 1, x, y, x + u * L * .6, y + v * L * .6)


def draw(*k, **q):
    """рост мишени чуть ниже бойца"""
    a = Art()
    with a.at(30, 60, 0, .86), a.at(-30, -60): return paint(a, *k, **q)


def paint(a, sway=0, tilt=0, hit=0, bits=None):
    a.layers.clear(); a.order.clear(); a.use('body')
    # опора: крестовина, клинья, земля
    a.S('dfur', 13, 61, 20, 57.6, 30, 56.6, 40, 57.6, 47, 61, 40, 63.4, 30, 64, 20, 63.4, vol=2); tuft(a, 17, 60, -30, 4, 5, 60); tuft(a, 43, 60, 30, 4, 5, 60)
    a.L('pole', 4, 20, 60, 30, 49, vol=1); a.L('pole', 4, 40, 60, 30, 49, vol=1)
    with a.at(30, 60, tilt), a.at(-30, -60):
        a.L('pole', 5, 30, 60, 30, 8, vol=1); a.l('pole', 1, 1, 29, 58, 29, 47); a.l('pole', 3, 1, 31, 57, 31, 50)
        # руки: перекладина в соломенных рукавах
        a.L('pole', 4, 5, 28, 55, 26.6, vol=1); tuft(a, 10, 28, -92, 8, 10, 62, sway); tuft(a, 50, 26.8, 90, 8, 10, 62, -sway)
        for k in (-1, 1):
            y = 27.4 - k * .6; a.S('straw', 30 + k * 6, y - 5.4, 30 + k * 14, y - 4.4, 30 + k * 21, y - 3.4, 30 + k * 21, y + 3.8, 30 + k * 14, y + 4.8, 30 + k * 6, y + 6, vol=2)
            for i in range(4): a.l('straw', 1 if i % 2 else 3, 1, 30 + k * 9, y - 3 + i * 2, 30 + k * 18, y - 2 + i * 1.5)
            a.L('leath', 2.6, 30 + k * 20, y - 3.6, 30 + k * 20, y + 4, vol=1)
        # юбка из соломы
        for x, q in ((21, 196), (26, 186), (31, 180), (36, 173), (40, 164)): tuft(a, x, 44, q, 5, 12, 34, sway)
        # туловище-сноп
        a.S('straw', 19, 25, 25, 21.6, 36, 21.6, 42, 25, 43.4, 34, 40, 43, 41, 47, 30.6, 49, 20, 47, 21, 43, 17.6, 34, vol=4)
        for i in range(9):
            x = 21 + i * 2.4; a.l('straw', (1, 3, 1, 4)[i % 4], 1, x, 25 + i % 3 * 2, x + (x - 31) * .06, 32 + i % 2 * 3); a.l('straw', (3, 1, 4, 1)[i % 4], 1, x, 38 + i % 2, x + (x - 31) * .05, 46)
        # мишень на груди
        a.E('white', 30.6, 33, 9.6, 9.6, vol=2); a.E('red', 30.6, 33, 7.6, 7.6, vol=1, ink=False); a.E('white', 30.6, 33, 5.2, 5.2, vol=1, ink=False); a.E('red', 30.6, 33, 2.8, 2.8, vol=1, ink=False); a.tone('red', 4, 29, 31)
        a.l('red', 1, 1, 34, 37, 36, 39); a.l(INK, 0, 1, 25, 30, 27.4, 31.6)                              # старые зарубки
        # верёвки
        a.L('leath', 2.8, 19.6, 44.4, 30.6, 46.2, 41.4, 44.4, vol=1); a.l('leath', 4, 1, 21, 44, 25, 45); a.L('leath', 2, 34, 46, 36.6 + sway * .1, 51, vol=1); a.L('leath', 2, 34, 46, 32.6 + sway * .1, 50, vol=1)
        # голова-мешок
        with a.at(30.6, 22, tilt * .6 + sway * .3), a.at(-30.6, -22):
            tuft(a, 30.6, 21, 180, 7, 6, 130); a.S('sack', 20.6, 14, 22, 5, 30.6, 1, 39.4, 5, 41, 14, 37.6, 20.6, 30.6, 22.6, 23.6, 20.6, vol=4); a.L('leath', 2.6, 24.6, 20.6, 30.6, 22, 36.8, 20.6, vol=1)
            a.P('wine', 34, 3.4, 39.4, 6, 38, 10.4, 33.6, 8.4, vol=0, ink=False); [a.tone('linen', 3, x, y) for x, y in ((33, 4), (33, 7), (39, 8), (36, 10), (36, 3))]        # заплатка
            for x in (26, 35.4):                                                              # глаза крестиком
                a.l(INK, 0, 1.4, x - 2, 10.6, x + 2, 14.6); a.l(INK, 0, 1.4, x + 2, 10.6, x - 2, 14.6)
            a.l(INK, 0, 1.2, 26, 18, 35.6, 17.6); [a.l(INK, 0, 1, x, 16.4, x, 19.4) for x in (27.6, 30.6, 33.6)]
            # соломенная шляпа
            tuft(a, 25, 5, -62, 4, 6, 60, sway); a.S('straw', 23, 4, 25, -4, 31, -6.4, 37, -4, 39, 4, vol=2); a.S('straw', 13.6, 6.6, 20, 2, 31, .4, 42, 2, 48, 6, 41, 7.4, 31, 6, 21, 7.6, vol=2); a.L('wine', 2.8, 23.4, 1.6, 31, -.4, 38.6, 1.4, vol=1)
            for x in (18, 23, 28, 33, 38, 43): a.l('straw', 1, 1, x, 4.4 - abs(x - 31) * -.06, x + (x - 31) * .12, 6.6)
            a.l('straw', 1, 1, 27, -3, 27, 0); a.l('straw', 1, 1, 34, -4, 34.4, -1)
    im = a.compose().copy()
    if hit:                                                            # вспышка удара: светлее, без заливки белым
        px = im.load()
        for y in range(N):
            for x in range(N):
                r, g, b, al = px[x, y]
                if al and (r, g, b) != INK: px[x, y] = tuple(int(v + (w - v) * hit) for v, w in zip((r, g, b), (255, 246, 208))) + (al,)
    if bits is not None:                                               # солома летит
        b = Art(); b.layers.clear(); b.order.clear(); b.use('fx')
        for i in range(11):
            u, v = d(-70 + i * 14 + (i * 37) % 11); R = 9 + bits * (5 + i % 4 * 1.7); x, y = 30 + u * R * 1.25, 33 + v * R + bits * bits * 1.7
            if y < 62:
                with b.at(x, y, i * 50 + bits * 60): b.L('straw', 1.6, -2.6 + i % 2, 0, 2.6, 0, vol=0, lift=i % 2, ink=bits < 4)
        im.alpha_composite(b.compose())
    return im.crop((OX + 30 - FX, OY + 60 - FY, OX + 30 - FX + C, OY + 60 - FY + C))


if __name__ == '__main__':
    W = Image.new('RGBA', (C * 6, C * 2))
    for i in range(6): W.paste(draw(sway=5 * math.sin(i / 6 * 6.28), tilt=.7 * math.sin(i / 6 * 6.28 - .7)), (i * C, 0))
    for i, (t, s, h, b) in enumerate(((7, -8, .55, 0), (13, -14, .2, 1), (8, 6, 0, 2), (-6, 12, 0, 3), (-3, -6, 0, 4), (1.5, 3, 0, 5))): W.paste(draw(s, t, h, b), (i * C, C))
    W.save(Path(__file__).resolve().parent / 'dummy.png', optimize=True); print('dummy.png готов')
