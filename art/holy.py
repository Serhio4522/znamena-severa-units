"""Чудеса Церкви для критических ударов: архангел с копьём (Священник), шестикрылый серафим (Святитель), колокол с неба, горящий крест из земли (Великий инквизитор), царь-гриб (Травник), солнце (Целитель), мечи света, поющие святые, ноты.
Кадры для fx.png (crit.sheets() забирает их отсюда). Показывает их в игре scripts/holy.gd. Посмотреть: python -B holy.py out.png [имя …]"""
import sys, math
from pathlib import Path
ART = Path(__file__).resolve().parent
sys.path[:0] = [str(ART), str(ART / 'merchant'), str(ART / 'archer')]
import numpy as np
from kit import Art, M, N, OX, OY, YY, XX, ramp, INK
import angel, brand, crit
from crit import PAL, HEX, grid, grow, paint, put, seg, star_, rnd, TAU
FX = angel.FX; S_ = 'soft'; sin = lambda q: math.sin(math.radians(q)); cos = lambda q: math.cos(math.radians(q))
M.update(warm=ramp('f0a850', 'f8c878', 'ffe2a4', 'fff2cc', 'ffffff'), plume=ramp('b02c34', 'd8484a', 'f27a68', 'ffb09a', 'ffe0d4'), spirit_=ramp('6a86b0', '8fa9cc', 'b4c8e2', 'd8e4f2', 'ffffff'))


for k_, v_ in dict(mist=ramp('2a4478', '4c7cb8', '8cc4ec', 'cceeff', 'ffffff'), glow=ramp('ffb040', 'ffd060', 'ffe88a', 'fff6c0', 'ffffff'), ruby=ramp('500a2c', '9c1438', 'f03048', 'ff7c78', 'ffffff')).items(): M.setdefault(k_, v_)


def crop(a, w, h, x, y):
    """кадр w×h, опора (x, y) поля рисования — в точке (ox, oy) кадра"""
    ox, oy, img = x[0], x[1], a; px, py = OX + y[0], OY + y[1]; out = np.zeros((h, w, 4), np.uint8); x0, y0 = round(px - ox), round(py - oy)
    s = img[max(0, y0):min(N, y0 + h), max(0, x0):min(N, x0 + w)]; out[max(0, -y0):max(0, -y0) + s.shape[0], max(0, -x0):max(0, -x0) + s.shape[1]] = s; return out
def lit(a, cx, cy, glow, order, fade=1.):
    """собрать слои света в один полупрозрачный кадр, как у ангела: светлое плотнее, края мягкие"""
    rgb = np.zeros((N, N, 3)); al = np.zeros((N, N)); far = np.hypot(XX + .5 - OX - cx, (YY + .5 - OY - cy) * .85)
    for r, v in ((44, .06), (32, .11), (21, .17)): m = far < r * glow; rgb[m] = (255, 236, 180); al[m] = v
    for n, z in order:
        L = a.layers[n]; m = L[..., 3] > 0; lum = L[..., :3].astype(float).sum(-1) / 765; v = angel.TONE[np.clip(((lum - .6) / .4 * 4).round(), 0, 4).astype(int)] * z
        e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); v = np.where(e & n.startswith('w'), np.minimum(v, .42), v); rgb[m] = L[m][:, :3]; al[m] = v[m]
    return np.dstack([rgb, np.clip(al * 255 * fade, 0, 235)]).astype(np.uint8)
def layers(*n):
    a = Art(); a.layers.clear(); a.order.clear(); [a.use(k) for k in n]; return a
def ringlet(a, x, y, r, m='beam'): a.l(m, 1, 1.6, *[c for q in range(0, 361, 20) for c in (x + r * sin(q), y - r * .32 * cos(q))]); a.l(m, 4, 1.2, *[c for q in range(100, 261, 20) for c in (x + r * sin(q), y - r * .32 * cos(q))])


# --- архангел Священника: воин в золотых латах, летит сбоку с копьём наперевес. Опора — остриё копья. Кадры 0–3 — полёт, 4–5 — удар, 6 — тает
def archangel(f):
    a = layers('wings', 'robe', 'plate', 'head', 'arm', 'spear', 'flash'); lift = (24, 14, 2, 12, 26, 22, 20)[f]; o = (.95, 1, .92, .96, 1, 1, .9)[f]; k0 = f >= 4; th = 9 * k0
    with a.at(FX - 18 + th, 34, 24 + 8 * k0), a.at(-FX, 0):
        a.use('wings'); [angel.wing(a, k, o, 15, lift) for k in (1, -1)]
        a.use('robe'); s = 2 * math.sin(f * 1.7); a.S('plume', FX - 5, 20, FX + 5, 20, FX + 4, 31, FX - 1, 40 + s, FX - 6, 52, FX - 11, 45 + s, FX - 19, 56 - s, FX - 17, 40, FX - 10, 30, vol=4, ink=S_); [a.l('plume', t, 1.2, FX + x, 24, FX + x * 1.6 - 5, 34, FX + x * 2 - 10, 44) for x, t in ((-3, 4), (1, 1), (3, 4))]
        a.use('plate'); a.S('gild', FX - 6.4, 11, FX, 9, FX + 6.4, 11, FX + 5.4, 17, FX + 4.6, 22, FX - 4.6, 22, FX - 5.4, 17, vol=3, ink=S_); a.l('beam', 4, 1.6, FX, 11, FX, 20); a.l('beam', 4, 1.6, FX - 3.4, 14, FX + 3.4, 14); [a.E('gild', FX + k * 6.6, 12.4, 3.4, 2.8, vol=2, ink=S_) for k in (-1, 1)]
        a.use('head'); a.S('plume', FX - 2, -7, FX - 8, -12, FX - 16, -8 + s, FX - 13, -4, FX - 9, 2, FX - 6, -3, vol=2, ink=S_)      # гребень летит по ветру
        a.S('gild', FX - 6.8, 8, FX - 7.4, 0, FX - 4, -5.6, FX + 1, -7, FX + 5.8, -4, FX + 7.2, 1, FX + 6, 8, FX, 10, vol=3, ink=S_); a.S('pure', FX - 2.4, 2, FX + 6, 1.4, FX + 5.4, 6.6, FX + 1.6, 9, FX - 2, 6.6, vol=1, ink=False); a.l('gild', 4, 1.6, FX - 3.4, .8, FX + 6.8, .4); [a.tone((120, 62, 60), 0, FX + x, 3.6, FX + x + 1.4, 3.6) for x in (.4, 4)]
        a.use('arm'); a.L('gild', 4.6, FX - 6, 13, FX - 9 + th * .4, 20, FX - 2 + th * .8, 21, vol=2, ink=S_)
    with a.at(FX + 40, 66, 112):                               # копьё света: остриё — опора
        a.use('spear'); a.L('gild', 2.6, 0, 74, 0, 14, vol=1, ink=S_); a.P('beam', -4.6, 15, -3.4, 7, 0, 0, 3.4, 7, 4.6, 15, 0, 12, vol=1, ink=S_); a.l('beam', 4, 1.6, 0, 3, 0, 24); a.L('gild', 2.2, -5.4, 17, 5.4, 17, vol=0, ink=S_)
        a.S('plume', -1, 19, -9, 22, -16, 20 + s, -12, 26, -1, 27, vol=1, ink=S_)
    with a.at(FX - 18 + th, 34, 24 + 8 * k0), a.at(-FX, 0): a.use('spear'); a.L('gild', 4.6, FX + 6, 13, FX + 10, 19, FX + 9 + th * .5, 25, vol=2, ink=S_); a.E('pure', FX + 9 + th * .5, 25, 2.4, 2.4, vol=1, ink=False)
    if f in (4, 5):
        a.use('flash')
        for i in range(10): c, z = cos(i * 36 + 9), sin(i * 36 + 9); R = (17, 26)[f - 4]; a.l('beam', 4, 2, FX + 40 + c * R * .5, 66 + z * R * .5, FX + 40 + c * R, 66 + z * R)
    return crop(lit(a, FX - 10, 44, 1, (('wings', .95), ('robe', 1.1), ('plate', 1.4), ('head', 1.45), ('arm', 1.3), ('spear', 1.5), ('flash', 1.2)), .5 if f == 6 else 1), 154, 152, (128, 108), (FX + 40, 66))


# --- серафим Святителя: шесть огненных крыльев. Кадр 5 — удар. Опора — ноги цели
def seraph(f):
    a = layers('wup', 'wlow', 'wmid', 'robe', 'head', 'hand', 'light'); o = (.15, .4, .75, .95, 1, 1, 1, 1, .95, .85)[f]; y = (8, 11, 14, 15, 14, 16, 16, 15, 13, 9)[f]; b = 3 * math.sin(f * 1.3); keep = M['ray'], M['pearl']; M['ray'], M['pearl'] = M['warm'], M['beam']
    a.use('wup'); [angel.wing(a, k, .5 + .22 * o, y + 13, 34 * o + b) for k in (-1, 1)]
    a.use('wlow')
    for k in (-1, 1):                                          # нижняя пара накрывает ноги
        for i in range(8)[::-1]: angel.quill(a, k, 3 + i * .7, y + 24 + i * .5, (4 + 8.4 * i) * o, 34 + 1.5 * i - (i > 5) * 7, 5, 'ray')
    a.use('wmid'); [angel.wing(a, k, o, y + 16, 9 * o - b) for k in (-1, 1)]
    M['ray'], M['pearl'] = keep
    a.use('robe'); a.S('pearl', FX - 6, y + 11, FX, y + 9.6, FX + 6, y + 11, FX + 6, y + 22, FX + 8, y + 34, FX + 3, y + 44, FX, y + 48, FX - 3, y + 44, FX - 8, y + 34, FX - 6, y + 22, vol=3, ink=S_); a.S('gild', FX - 6.4, y + 10.6, FX, y + 9, FX + 6.4, y + 10.6, FX + 2, y + 15, FX + 1.6, y + 40, FX - 1.6, y + 40, FX - 2, y + 15, vol=1, ink=False)
    a.use('head'); a.S('warm', FX - 6.4, y + 12, FX - 8.4, y + 3, FX - 6, y - 5, FX, y - 9, FX + 6, y - 5, FX + 8.4, y + 3, FX + 6.4, y + 12, FX + 3.6, y + 9, FX - 3.6, y + 9, vol=3, ink=S_); a.S('pure', FX - 5, y, FX, y - 3.6, FX + 5, y, FX + 4.6, y + 5.6, FX, y + 9.6, FX - 4.6, y + 5.6, vol=1, ink=False)
    [(a.l('beam', 4, 2, FX + k * 3 - 1, y + 2.4, FX + k * 3 + 1, y + 2.4), a.tone((190, 104, 60), 0, FX + k * 3 - 1, y + 1, FX + k * 3 + 1, y + 1)) for k in (-1, 1)]; a.tone((206, 120, 106), 0, FX - .6, y + 6, FX + .6, y + 6)
    ringlet(a, FX, y - 11, 9.5)
    for i in range(9): q = -80 + i * 20; a.l('beam', 3, 1.4, FX + sin(q) * 11.5, y - 1 - cos(q) * 12.5, FX + sin(q) * (15.6 + i % 2 * 3), y - 1 - cos(q) * (16.6 + i % 2 * 3))      # лучистый венец
    a.use('hand'); z = min(1, f / 4); [(a.L('pearl', 4.4, FX + k * 5.6, y + 13, FX + k * (9 + 2 * z), y + 21, FX + k * (5 + 9 * z), y + 25 + 3 * z, vol=2, ink=S_), a.E('pure', FX + k * (5 + 9 * z), y + 26 + 3 * z, 2.2, 2.2, vol=1, ink=False)) for k in (-1, 1)]
    a.use('light')
    if 5 <= f <= 7:                                            # из ладоней на врага льётся огонь света
        for i in range(12): c, s = cos(i * 30 + 15), sin(i * 30 + 15); R = (22, 32, 40)[f - 5]; a.l('beam', 4 if f < 7 else 3, (2.8, 2, 1.4)[f - 5], FX + c * R * .62, 86 + s * R * .45, FX + c * R, 86 + s * R * .74)
    return crop(lit(a, FX, y + 14, .6 + .55 * o, (('wup', 1.35), ('wlow', 1.2), ('wmid', 1.5), ('robe', 1.3), ('head', 1.42), ('hand', 1.3), ('light', 1.2)), (.5, .85, 1, 1, 1, 1, 1, 1, .7, .35)[f]), 156, 158, (78, 152), (FX, 104))


# --- колокол с неба: накрывает врага целиком. Опора — земля под ним. 0 падает, 1–3 дрожит от звона
def bigbell(f):
    a = layers('b'); a.use('b'); q = (0, -7, 6, -2)[f]
    with a.at(30, 62, q, 1.5, 1.5 * (1, .95, 1.02, 1)[f]):
        a.S('gold', -24, 0, -23, -6, -18.6, -14, -16, -27, -14, -38, -8.6, -45, 0, -47, 8.6, -45, 14, -38, 16, -27, 18.6, -14, 23, -6, 24, 0, 0, 3, vol=6)
        for y, w in ((-7, 20.6), (-30, 15), (-37.6, 13)): a.l('gold', 0, 2.2, -w, y + .8, 0, y + 3, w, y + .8); a.l('gold', 4, 1, -w, y - .6, 0, y + 1.6, w, y - .6)
        a.l('gold', 4, 2.4, -12, -36, -13.6, -26, -16, -14); a.l('gold', 4, 1.4, -21.4, -3, -12, -1); a.l('gold', 0, 2, 17.6, -13, 15, -27, 12.6, -37)
        a.P('gold', -2, -27, 2, -27, 1.6, -22.4, 6.4, -23.4, 6.4, -18, 1.6, -19, 2.2, -11, -2.2, -11, -1.6, -19, -6.4, -18, -6.4, -23.4, -1.6, -22.4, vol=1, lift=2)      # крест на боку
        a.L('gold', 3.2, -6, -45, -6, -52, 0, -55, 6, -52, 6, -45, vol=1); a.L('gold', 3, 0, -46, 0, -55, vol=1)
    return crop(np.array(a.compose()), 100, 104, (50, 96), (30, 62))


# --- горящий крест: поднимается из земли, горит, рассыпается. Кадр 5 — удар
def firecross(f):
    H, W, GY = brand.H, brand.W, brand.GY; X, Y = brand.XX, brand.YY; out = np.zeros((H, W, 4), np.uint8); c = W / 2; up = (.12, .3, .52, .78, .95, 1.04, 1, 1, 1, 1, 1, 1)[f]; heat = (.5, .7, .8, .9, 1, 1.12, 1.1, 1.05, 1, .8, .5, .2)[f]
    brand.disk(out, 34, brand.FIRE[3], 60 if f < 10 else 24); top = GY - 118 * up; bar = top + 36; D = np.full((H, W), 99.)
    for s in range(0, 15, 2):                                  # огонь облизывает крест снизу вверх
        w = s * .33 * np.sin(Y * .23 + f * 2.1 + s * .4); x = X + w; d = np.minimum(seg(x, Y + s, c, top + 3, c, GY + 6)[0], seg(x, Y + s, c - 29, bar, c + 29, bar)[0] if bar < GY else 99); D = np.minimum(D, d + s * (.62 - .16 * heat))
    q = heat * (1 - D / 10.5) + .11 * min(1, heat) ** 2 * np.sin(Y * .4 + f * 2.7 + X * .5); lv = np.zeros((H, W), int)
    for i, v in enumerate((.04, .2, .38, .58)): lv[q > v] = i + 2
    lv[Y > GY + 3 - ((X - c) / 15) ** 2] = 0; m = lv > 0; lv[grow(m) & ~m] = 1
    for i, k in enumerate(brand.FIRE[:5]): out[lv == i + 1] = k + (235 if i else 200,)
    a = Art(); a.mat = (1, 0, 0, 1, c, 30); y = lambda v: v - GY + 30 + 60; L = 118; P = np.zeros((N, N), bool); T = 118 * (1 - up); o = round(GY - 118 + T)
    a.mat = (1, 0, 0, 1, c, 0)                                 # сам крест — раскалённое железо с расширенными концами
    P |= a._poly([(-6, 0), (6, 0), (3.6, 9), (3.4, 32), (24, 32), (31, 29), (31, 43), (24, 40), (3.4, 40), (4, 118), (-4, 118), (-3.4, 40), (-24, 40), (-31, 43), (-31, 29), (-24, 32), (-3.4, 32), (-3.6, 9)]); m = np.zeros((H, W), bool); h = min(H - o, 124, GY - o + 2); m[o:o + h] = P[:h, :W]
    hot = (3, 3, 4, 4, 5, 5, 5, 5, 4, 3, 2, 1)[f]; H_ = brand.HOT; core = m & ~grow(~m); out[grow(m) & ~m & (Y < GY + 2)] = H_[0] + (255,); out[m] = H_[max(1, hot - 1)] + (255,); out[core] = H_[hot] + (255,)
    for i in range(16):
        u = (f * .17 + rnd(i, 3)) % 1; x, z = c + (rnd(i, 5) - .5) * (30 + 46 * u), GY - 6 - 122 * u * up; brand.spark(out, x, z, brand.FIRE[5 - int(u * 2.4)], 2 if u < .7 else 1)
    if f < 5:                                                  # комья земли: крест рвётся наружу
        for i in range(11): r = 12 + f * 7 + i % 3 * 4; t = 200 + i * 14; brand.spark(out, c + cos(t) * r * 1.2, GY + sin(t) * r * .9 + f * f * 1.2, ((74, 50, 38), (112, 78, 52))[i % 2], 4 - i % 3)
    if f > 8: out[..., 3] = (out[..., 3] * (.85, .55, .25)[f - 9]).astype(np.uint8)
    return out


# --- царь-гриб: лезет из-под земли под врагом. Опора — земля. Кадр 3 — подбросил
def kingcap(f):
    a = layers('m'); a.use('m'); s, sq = ((.3, .8), (.55, 1.2), (.85, 1.15), (1.12, 1.16), (1.06, .9), (1, 1.02), (1, 1), (.98, .98))[f]
    with a.at(30, 60, (0, -3, 2, 0, 2, -1, 0, 0)[f], 1.25 * s, 1.25 * s * sq):
        a.S('linen', -8, 1, -7, -12, -8.4, -26, 8.4, -26, 7, -12, 9, 1, 0, 3, vol=5); [a.l('linen', 1, 1.2, x, -22, x * .8, -4) for x in (-4, 0, 4)]; a.S('linen', -11, -22, 0, -26, 11, -22, 8, -17, 4, -19, 0, -16, -4, -19, -8, -17, vol=1)      # юбочка
        [a.E(INK, x, -10, 1.4, 1.8, vol=0, ink=False) for x in (-3, 3)]; a.l(INK, 0, 1.4, -3, -5, 0, -6, 3, -5)                                                                                     # хмурое лицо
        a.S('ruby', -25, -25, -23, -36, -14, -46, 0, -50, 14, -46, 23, -36, 25, -25, 14, -22, 0, -21, -14, -22, vol=8); a.l('linen', 1, 2, -22, -24, 0, -21.6, 22, -24)
        [a.E('white', x, y, r, r * .8, vol=1) for x, y, r in ((-13, -34, 4), (1, -41, 4.8), (14, -33, 3.6), (-3, -29, 2.8), (19, -28, 2.2), (-20, -28, 2.2))]
    im = np.array(a.compose())
    if f == 7: im[..., 3] = (im[..., 3] * .6).astype(np.uint8)
    return crop(im, 84, 100, (42, 92), (30, 60))


def sun(f, w=96, h=96):
    """солнце над врагом: диск и два ряда вращающихся лучей, петля 8 кадров"""
    X, Y = grid(w, h); c = w / 2; lv = np.zeros((h, w), int); r = np.hypot(X - c, Y - c); A = np.arctan2(Y - c, X - c)
    for n, turn, r0, R in ((12, f / 8 * TAU / 12, 25, 44), (12, -f / 8 * TAU / 12 + .26, 24, 34)):
        k = np.abs(((A + turn) / TAU * n) % 1 - .5) * 2; m = (r > r0) & (r < R + (f % 2) * 1.5) & (k > .52 + .42 * (r - r0) / (R - r0)); lv[m] = np.maximum(lv[m], 3 if R > 40 else 2)
    put(lv, r < 21, 2); put(lv, r < 19, 3); put(lv, np.hypot(X - c + 3, Y - c + 4) < 14, 4); a = paint(lv, PAL['gold']); halo = (a[..., 3] == 0) & (r < 46); a[halo] = (255, 226, 130, 60); return a
def holysword(f, w=34, h=104):
    """меч света остриём вниз"""
    X, Y = grid(w, h); c = w / 2; lv = np.zeros((h, w), int); k = np.clip((h - 3 - Y) / 14, 0, 1); b = (Y > 26); put(lv, b & (np.abs(X - c) < 5 * k), 3); put(lv, b & (X < c) & (X > c - 4 * k), 4); a = paint(lv, PAL['steel']); g = np.zeros((h, w), int)
    put(g, (np.abs(X - c) < 2.4) & (Y > 6) & (Y < 26), 2); put(g, (np.abs(X - c + .8) < .8) & (Y > 6) & (Y < 26), 4); put(g, (np.abs(Y - 25) < 2.6 + np.abs(X - c) * .12) & (np.abs(X - c) < 13), 3); put(g, (np.abs(Y - 24) < 1) & (np.abs(X - c) < 12), 4); put(g, np.hypot(X - c, Y - 5) < 3.8, 3); G = paint(g, PAL['gold']); a[G[..., 3] > 0] = G[G[..., 3] > 0]
    t = (a[..., 3] == 0) & (np.abs(X - c) < 10 - np.abs(Y - 58) * .1) & (Y > 26); a[t] = (255, 232, 150, 70); return a
def crux(f, w=84, h=112):
    """светящийся крест рыцаря: вспыхнул на враге и растаял"""
    X, Y = grid(w, h); c, y = w / 2, 42; lv = np.zeros((h, w), int); s = (.55, 1, 1.08, 1.04, 1, .96)[f]; t = (9, 8, 6.4, 4.6, 3, 1.6)[f]
    for x0, y0, x1, y1 in ((c, y, c, y - 34 * s), (c, y, c, y + 60 * s), (c, y, c - 34 * s, y), (c, y, c + 34 * s, y)): d, q = seg(X, Y, x0, y0, x1, y1); e = t * (.55 + .75 * q ** 2); m = (q < 1); [put(lv, m & (d < e * z), v) for z, v in ((1, 2), (.72, 3), (.42, 4))]
    if f < 3: star_(lv, X, Y, c, y, 22 - 4 * f, 8)
    for i in range(8):
        if f > 1: g = i / 8 * TAU + .4; r = 14 + f * 7; px, py = int(c + r * math.cos(g)), int(y + r * math.sin(g)); lv[max(0, py):py + 3, max(0, px):px + 3] = 4
    return paint(lv, PAL['gold'])
def note(f, pal, w=30, h=32):
    """крупная нота: восьмая, две под ребром, шестнадцатая"""
    X, Y = grid(w, h); lv = np.zeros((h, w), int); head = lambda x, y: (put(lv, ((X - x) * .94 + (Y - y) * .34) ** 2 / 21 + ((Y - y) * .94 - (X - x) * .34) ** 2 / 12 < 1, 3), put(lv, np.hypot(X - x + 1.4, Y - y + 1) < 1.8, 4)); stem = lambda x, y, z: put(lv, (np.abs(X - x) < 1.5) & (Y > y) & (Y < z), 3)
    if f == 1: head(8, 25), head(21, 22), stem(11.5, 7, 25), stem(24.5, 4, 22); put(lv, (X > 10) & (X < 26) & (np.abs(Y - 8.5 + (X - 11) * .23) < 2.4), 3); put(lv, (X > 10) & (X < 26) & (np.abs(Y - 7.4 + (X - 11) * .23) < .8), 4)
    else:
        head(11, 25), stem(14.5, 4, 25)
        for y in (5, 11)[:1 + f // 2]: put(lv, seg(X, Y, 15, y, 21, y + 5)[0] < 2.1, 3); put(lv, seg(X, Y, 21, y + 5, 20, y + 10)[0] < 1.6, 3)
    return paint(lv, PAL[pal])


def singer(a, x, y, s, o, m='mist'):
    """призрачный певчий по пояс: капюшон, нимб, закрытые глаза, поющий рот. o — насколько открыт рот. Его же рисует folk.py за спиной Регента"""
    with a.at(x, y, 0, s):
        a.S(m, -8, 21, -7.6, 10, -3, 6, 3, 6, 7.6, 10, 8, 21, 3, 24, -3, 24, vol=3); a.l(m, 4, 1.2, -1.6, 9, -2.4, 21); a.l(m, 1, 1.2, 2, 9, 3, 21); a.S(m, -7.4, 6, -7.6, -3, -3, -8, 3, -8, 7.6, -3, 7.4, 6, 0, 9.6, vol=3); a.S('white', -4.8, 2, -4.4, -3, 0, -5, 4.4, -3, 4.8, 2, 2.6, 6.4, 0, 7.4, -2.6, 6.4, vol=1, ink=False)
        [a.l(INK, 0, 1.2, k * 3.4, -.6, k * 1.4, -.2) for k in (-1, 1)]; a.E(INK, 0, 3, 1.2 + .5 * o, .5 + 2 * o, vol=0, ink=False)
        a.l('glow', 2, 1.4, *[c for q in range(0, 361, 30) for c in (6.6 * sin(q), -10 - 2 * cos(q))])
def saint(f):
    a = layers('s'); a.use('s'); singer(a, 30, 30, 1.35, (.1, .8, 1, .5)[f]); im = np.array(a.compose()); im[..., 3] = (im[..., 3] * .8).astype(np.uint8); d = YY - OY - 48; im[..., 3] = np.where(d > 0, im[..., 3] * np.clip(1 - d / 15, 0, 1), im[..., 3]).astype(np.uint8); return crop(im, 40, 60, (20, 30), (30, 34))


# --- малые эффекты для ранних бойцов: искра, пыль у ног, тонкий крест двух росчерков
def spark(f, w=38, h=38):
    X, Y = grid(w, h); lv = np.zeros((h, w), int); c = w / 2
    if f < 3: crit.star_(lv, X, Y, c, c, (9, 15, 11)[f], 4, 0, (.5, .3, .2)[f])
    for i in range(6):
        if f: a = i / 6 * TAU + .5; k = 5 + f * 3.1 * (.75 + .4 * rnd(i)); x, y = int(c + k * math.cos(a)), int(c + k * math.sin(a)); s = 2 if f < 4 else 1; lv[y:y + s, x:x + s] = 4 if f < 3 else 3
    return lv
def puff(f, w=58, h=26):
    X, Y = grid(w, h); lv = np.zeros((h, w), int); c, g = w / 2, h - 8
    for i in range(7):
        k = (i - 3) / 3; x = c + k * (8 + f * 4); y = g - (1 + f * 1.3) * (1 - abs(k)) - rnd(i) * 2; r = (3.4, 4.6, 4, 2.9, 1.7)[f] * (.7 + .5 * rnd(i, 2)); m = np.hypot((X - x) / 1.25, Y - y) < r; put(lv, m, 2); put(lv, m & (Y < y - r * .2), 3)
    return lv
def cutx(f, w=60, h=60):
    X, Y = grid(w, h); lv = np.zeros((h, w), int); fd = (0, 0, 0, .35, .7)[f]
    crit.blade(lv, X, Y, w / 2, 6, w / 2 - 1, h - 6, 3.4, fd, 3)
    if f: crit.blade(lv, X, Y, 8, h / 2 - 5, w - 8, h / 2 - 5, 3.4, fd, -3)
    return lv


def sheets():
    out = dict(archangel=([archangel(f) for f in range(7)], (128, 108), 12), seraph=([seraph(f) for f in range(10)], (78, 152), 11), bigbell=([bigbell(f) for f in range(4)], (50, 96), 14), firecross=([firecross(f) for f in range(12)], (brand.W // 2, brand.GY), 11), kingcap=([kingcap(f) for f in (0, 1, 2, 3, 4, 5, 6, 6, 5, 6, 6, 5, 6, 7)], (42, 92), 13),
        sun=([sun(f) for f in range(8)], (48, 48), 10), holysword=([holysword(0)], (17, 101), 1), crux=([crux(f) for f in range(6)], (42, 46), 12), saint=([saint(f) for f in range(4)], (20, 30), 8), note_ice=([note(f, 'aqua') for f in range(3)], (15, 16), 1), note_gold=([note(f, 'gold') for f in range(3)], (15, 16), 1))
    for p in ('gold', 'steel', 'aqua'): out['spark_' + p] = ([paint(spark(f), PAL[p]) for f in range(5)], (19, 19), 15)
    out['puff'] = ([paint(puff(f), PAL['dust']) for f in range(5)], (29, 18), 12); out['cutx'] = ([paint(cutx(f), PAL['steel']) for f in range(5)], (30, 30), 14)
    out['shards_glass'] = ([paint(crit.shards(f), PAL['aqua']) for f in range(6)], (50, 47), 14); return out


if __name__ == '__main__':
    from PIL import Image
    S = sheets(); L = sys.argv[2:] or list(S); W = max(sum(a.shape[1] + 2 for a in S[n][0]) for n in L); im = Image.new('RGBA', (W, sum(S[n][0][0].shape[0] + 2 for n in L)), (58, 74, 58, 255)); y = 0
    for n in L:
        x = 0
        for a in S[n][0]: im.alpha_composite(Image.fromarray(np.ascontiguousarray(a), 'RGBA'), (x, y)); x += a.shape[1] + 2
        y += S[n][0][0].shape[0] + 2
    im.resize((im.width * 2, im.height * 2), 0).convert('RGB').save(sys.argv[1]); print(im.size)
