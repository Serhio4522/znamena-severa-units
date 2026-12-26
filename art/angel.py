"""Ангел Святителя: полупрозрачный дух из света. Спускается над целью, раскрывает крылья, заносит меч света и вонзает (кадр 6), потом тает. 12 кадров для fx.png (собирает tools/flame.py в игре).
Прозрачность лежит в самих кадрах: перья и одежда 35–65%, меч и нимб ярче, края мягкие, чернильной обводки нет. Посмотреть: python -B angel.py out.png [-foe]. Точка опоры — ноги цели."""
import sys, math
from pathlib import Path
ART = Path(__file__).resolve().parent
sys.path[:0] = [str(ART), str(ART / 'merchant'), str(ART / 'archer')]
import numpy as np
from kit import Art, M, N, OX, OY, YY, XX, ramp
W, H = 150, 156                                              # размер кадра, опора внизу посередине
FX, FY = 31, 104                                             # ноги цели в поле рисования
M.update(ray=ramp('8fb4e6', 'b4d2f6', 'd6e8fd', 'f0f8ff', 'ffffff'), gild=ramp('eab858', 'f6cf74', 'ffe59a', 'fff4c6', 'ffffff'), pure=ramp('d49c84', 'ecc0a4', 'fbdcc4', 'ffeedd', 'ffffff'), pearl=ramp('d8d4d0', 'ece8e0', 'faf5e8', 'fffdf6', 'ffffff'), beam=ramp('ffc860', 'ffdc84', 'fff0b4', 'fffbe2', 'ffffff'))
TONE = np.array((.34, .50, .62, .70, .76))                   # чем светлее точка, тем она плотнее: тени просвечивают сильнее
S_ = 'soft'                                                  # обводка самым бледным тоном того же света вместо чернил


def quill(a, k, x, y, q, L, w, m, t=None):
    """перо: тонкое, чуть изогнутое вниз, к кончику сходит на нет. q — угол от «вниз» наружу"""
    P, Q = [], []
    for i in range(7):
        s = i / 6; g = math.radians(q + 16 * (1 - s) - 10); u, v = math.sin(g), math.cos(g); r = L * s; h = w * (.55 + .5 * math.sin(math.pi * min(1, s * 1.15) * .8)) * (1 - s ** 3) * .5 + .25
        cx, cy = x + math.sin(math.radians(q)) * r + 3 * math.sin(math.pi * s) * math.cos(math.radians(q)) * .8, y + math.cos(math.radians(q)) * r - 3 * math.sin(math.pi * s) * math.sin(math.radians(q)) * .8
        P += [FX + k * (cx + v * h), cy - u * h]; Q = [FX + k * (cx - v * h), cy + u * h] + Q
    a.P(m, *P, *Q, vol=1, ink=S_)


def wing(a, k, o, y, lift):
    """крыло: дуга от плеча к запястью, от неё веером три ряда перьев. o раскрытие 0..1, lift подъём"""
    X1, Y1 = 9 + 9 * o, y - 9 - lift * .55; X2, Y2 = 10 + 20 * o, y - 7 - lift * 1.0      # локоть и запястье
    def root(t): return ((1 - t) ** 2 * 4 + 2 * t * (1 - t) * X1 + t * t * X2, (1 - t) ** 2 * y + 2 * t * (1 - t) * Y1 + t * t * Y2)
    tip = 26 + 74 * o + lift * 1.1
    for n, L0, L1, w, m, g in ((11, 20, 45, 4.6, 'ray', 0), (9, 14, 28, 4.6, 'ray', 5), (7, 8, 15, 4.4, 'pearl', 8)):
        for i in range(n)[::-1]:
            t = i / (n - 1); x, z = root(t ** .8); quill(a, k, x, z, 6 + (tip - 6 - g) * t ** 1.25, (L0 + (L1 - L0) * t) * (.62 + .38 * o), w * (1.12 - .3 * t), m)
    pts = [c for i in range(9) for c in (FX + k * root(i / 8)[0], root(i / 8)[1])]; a.L('ray', 3.6, *pts, vol=1, ink=False, lift=1); a.l('ray', 4, 1.6, *[v - (.8 if i % 2 else 0) for i, v in enumerate(pts)])


def frame(f):
    a = Art(); a.layers.clear(); a.order.clear()
    for n in ('wings', 'robe', 'head', 'light', 'hand', 'flash'): a.use(n)
    #        высота, раскрытие, подъём крыльев, меч (y рукояти)
    y, o, lift, hy = ((6, .10, 0, None), (18, .24, 4, None), (28, .58, 10, None), (33, .92, 16, None), (31, 1, 20, 'up'), (28, 1, 23, 'up'), (36, .94, 5, 62), (39, .9, 0, 67), (38, .95, 4, 66), (34, 1, 10, None), (27, .9, 15, None), (17, .72, 18, None))[f]
    a.use('wings'); [wing(a, k, o, y + 15, lift) for k in (-1, 1)]
    a.use('robe'); s = 1.8 * math.sin(f * 1.1)
    a.S('ray', FX - 6, y + 11, FX, y + 9.6, FX + 6, y + 11, FX + 6.4, y + 20, FX + 9.6, y + 32, FX + 10 + s, y + 44, FX + 5.4 + s, y + 41, FX + 2.4 + 1.6 * s, y + 56, FX - 1.6 + s, y + 45, FX - 5 + 1.4 * s, y + 52, FX - 9.4 + s, y + 41, FX - 9.4, y + 31, FX - 6.4, y + 20, vol=4, ink=S_)
    for x0, x1, t in ((-3, -6, 4), (.6, -.6, 1), (3.6, 5.6, 1), (-1.4, -2.6, 4), (2.2, 3, 4)): a.l('ray', t, 1.1, FX + x0, y + 23, FX + x1 * .8, y + 33, FX + x1 + s, y + 43)
    a.L('gild', 2, FX - 6.4, y + 20.4, FX, y + 21.6, FX + 6.4, y + 20.4, vol=1, ink=False); a.L('gild', 1.6, FX + 1, y + 21, FX + 2.4 + s * .4, y + 32, vol=0, ink=False); a.S('gild', FX - 6.4, y + 10.6, FX, y + 9, FX + 6.4, y + 10.6, FX + 3, y + 13.6, FX, y + 15, FX - 3, y + 13.6, vol=1, ink=False)
    a.use('head')                                              # волосы из света, спокойное лицо с закрытыми глазами
    a.S('gild', FX - 6.4, y + 13, FX - 8.4, y + 5, FX - 7, y - 3.4, FX, y - 7.4, FX + 7, y - 3.4, FX + 8.4, y + 5, FX + 6.4, y + 13, FX + 3.6, y + 9.6, FX - 3.6, y + 9.6, vol=3, ink=S_)
    a.S('pure', FX - 5, y + .6, FX - 2.4, y - 2.4, FX + .4, y - 3.4, FX + 3, y - 2.4, FX + 5.2, y + .6, FX + 4.8, y + 5.6, FX + .2, y + 9.8, FX - 4.6, y + 5.6, vol=2, ink=False)
    [a.l('gild', 4, 1, FX + k * .6, y - 5.6, FX + k * 4.4, y - 2.6, FX + k * 6.2, y + 4, FX + k * 6, y + 9) for k in (-1, 1)]
    for k in (-4, 1): a.tone((150, 86, 78), 0, FX + k, y + 2, FX + k + 1, y + 3, FX + k + 2, y + 2)
    a.tone((206, 120, 106), 0, FX - .5, y + 6, FX + .5, y + 6)
    a.use('light'); a.l('beam', 1, 1.4, *[c for q in range(0, 361, 20) for c in (FX + 8.6 * math.sin(math.radians(q)), y - 10.6 - 2.7 * math.cos(math.radians(q)))]); a.l('beam', 3, 1.2, *[c for q in range(100, 261, 20) for c in (FX + 8.6 * math.sin(math.radians(q)), y - 10.6 - 2.7 * math.cos(math.radians(q)))])      # нимб
    def blade(L, dn): a.P('beam', -2.6, 3 * dn, 2.6, 3 * dn, 2.2, (L - 7) * dn, 0, L * dn, -2.2, (L - 7) * dn, vol=1, ink=S_); a.l('beam', 4, 1.6, 0, 3 * dn, 0, (L - 5) * dn); a.L('gild', 2, -6.4, 2 * dn, 6.4, 2 * dn, vol=0, ink=S_); a.l('beam', 4, 1, -5, 2 * dn, 5, 2 * dn); a.L('gild', 2, 0, 1 * dn, 0, -6 * dn, vol=0, ink=False)
    def arm(*q): a.L('ray', 4.4, *q, vol=2, ink=S_); a.E('pure', *q[4:], 2.2, 2.2, vol=1, ink=False)
    if hy == 'up':                                             # меч занесён над плечом
        with a.at(FX + 16, y + 1, 22 - 9 * (f - 4)): blade(40, -1)
        a.use('hand'); arm(FX + 5.4, y + 13.4, FX + 12.4, y + 12, FX + 16, y + 3); arm(FX - 5.4, y + 13.4, FX - 11, y + 20, FX - 15, y + 15)
    elif hy:                                                   # и вонзается остриём вниз
        with a.at(FX, hy): blade(39, 1)
        a.use('hand')
        for k in (-1, 1): arm(FX + k * 5.6, y + 13.4, FX + k * 7, (y + 13 + hy) / 2 + 1, FX + k * 1.4, hy - 3)
    else: a.use('hand'); z = min(1, f / 3) if f < 4 else 1; [arm(FX + k * 5.4, y + 13.4, FX + k * (8 + 4 * z), y + 21, FX + k * (7 + 10 * z), y + 20 - 5 * z) for k in (-1, 1)]      # раскрытые ладони
    if f in (6, 7, 8):                                         # вспышка у цели
        a.use('flash'); n = 12; R = (20, 30, 38)[f - 6]
        for i in range(n): c, z = math.cos((i + .5) * math.tau / n), math.sin((i + .5) * math.tau / n); r0 = R * (.6 if i % 2 else .72); a.l('beam', 4 if f < 8 else 3, (2.6, 1.8, 1.2)[f - 6], FX + c * r0, FY - 18 + z * r0 * .75, FX + c * R, FY - 18 + z * R * .75)
    # --- свет собирается в один полупрозрачный кадр
    rgb = np.zeros((N, N, 3)); al = np.zeros((N, N)); cy = OY + y + 14; cx = OX + FX; far = np.hypot(XX + .5 - cx, (YY + .5 - cy) * .82)
    for r, v in ((40, .05), (30, .10), (21, .16)): m = far < r * (.55 + .45 * o); rgb[m] = (255, 240, 190); al[m] = v             # сияние вокруг
    root = np.abs(XX + .5 - cx)
    for n, z in (('wings', .92), ('robe', 1.08), ('light', 1.5), ('head', 1.36), ('hand', 1.15), ('flash', 1.2)):
        L = a.layers[n]; m = L[..., 3] > 0
        if not m.any(): continue
        lum = L[..., :3].astype(float).sum(-1) / 765; t = np.clip(((lum - .66) / .34 * 4).round(), 0, 4).astype(int); v = TONE[t] * z
        e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); v = np.where(e & (n in ('wings', 'robe')), np.minimum(v, .38), v)      # мягкий край
        if n == 'wings': v = v * np.where(root > 46 * o + 12, .55, np.where(root > 34 * o + 10, .72, np.where(root > 24 * o + 8, .87, 1)))            # к кончикам крылья тают
        if n == 'robe': d = YY - OY - y; v = v * np.where(d > 50, .3, np.where(d > 45, .5, np.where(d > 39, .7, np.where(d > 33, .85, 1))))             # подол тает
        rgb[m] = L[m][:, :3]; al[m] = v[m]
    out0 = np.dstack([rgb, np.clip(al * 255, 0, 225)]).astype(np.uint8)
    x0, y0 = OX + FX - W // 2, OY + FY - H + 6; out = np.zeros((H, W, 4), np.uint8); src = out0[max(0, y0):y0 + H, x0:x0 + W]; out[max(0, -y0):max(0, -y0) + src.shape[0], :src.shape[1]] = src
    for i in range(9):                                         # пылинки света: слетаются вниз, а под конец уходят вверх
        q = (f * .13 + i * .29) % 1; x = W // 2 + round(((i * 37) % 71 - 35) * (.4 + .6 * o)); v = round(y - y0 + OY + (46 - 70 * q if f > 8 else -14 + 62 * q)); z = 2 if i % 3 == 0 else 1
        if 0 <= v < H - 2 and out[v, x, 3] < 60: out[v:v + z, x:x + z] = (255, 246, 208, 190 if q < .6 else 110)
    if f in (0, 1, 10, 11): out[..., 3] = (out[..., 3] * (.45, .8, .75, .4)[(0, 1, 10, 11).index(f)]).astype(np.uint8)      # проступает из света и тает
    return out


def sheet(): return [frame(f) for f in range(12)], (W // 2, H - 6), 11


if __name__ == '__main__':
    from PIL import Image
    l, _, _ = sheet(); S = Image.new('RGBA', (W * 6, H * 2), (58, 74, 52, 255)); foe = ART / 'folk' / 'sheets' / 'op_latnik.png'
    for i, q in enumerate(l):
        x, y = i % 6 * W, i // 6 * H
        if '-foe' in sys.argv and foe.exists(): b = Image.open(foe).crop((0, 0, N, N)); S.paste(b, (x + W // 2 - 76, y + H - 6 - 108), b)
        S.alpha_composite(Image.fromarray(q, 'RGBA'), (x, y))
    S.resize((S.width * 2, S.height * 2), 0).convert('RGB').save(sys.argv[1])
