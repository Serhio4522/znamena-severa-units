"""Постройки «Долины великанов»: башни, дома, стены, кости. Объём считается по свету сверху слева, как у замков игры.
Посмотреть все: python -B vale_kit.py out.png"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.append(str(Path(__file__).resolve().parents[2] / 'znamena-severa-game' / 'tools'))
from bones import Body, BONE, dragonskull, ribs
def pal(s): return np.array([[int(q[i:i + 2], 16) for i in (0, 2, 4)] for q in s.split()], float)
INK = np.array((14, 12, 20.))
P = dict(stone=pal('1c1c26 2e2f3b 45474f 5f6164 7c7c78 9c9a8e bcb8a6'), basalt=pal('121320 1e2030 2f3242 444858 5d6270 7c828c a2a8ac'), ice=pal('14243c 24446a 3a6c98 5c98bc 8cc4d8 bce4ea e8fafa'), red=pal('240c18 44141f 6c1e28 963032 b8483c d46c4c ee9a68'),
         fur=pal('1a1210 30201a 4a3224 684830 8a6440 ac8658 ccaa7a'), wood=pal('170f10 2c1c18 462c20 64402a 86583a a8764e c89a6c'), iron=pal('10121a 1e222c 323844 4a525e 68727e 8e98a0 bcc4c6'), rust=pal('1e100e 3a1c14 5c2c1a 80421f a55f2c c98544 e8b06c'),
         slate=pal('11141f 1d2536 2d3a52 425470 5c7290 7f96ae a9bccb'), purple=pal('170f24 291a3e 40295c 5a3b7a 785296 9a74b2 c2a2d0'), moss=pal('10180f 1c2a18 2e4224 455c30 607a3e 84984e aeb86e'), snow=pal('4a5a74 6a7e98 8ca2b8 aec2d0 cadae2 e2eef0 fafefe'), gold=pal('2c1a0c 56340f 86561a b67e2a dca844 f2cc6c fdeca6'), black=pal('0b0a10 15131b 211e28 312d38 45404a 5e5862 7e7880'))
def h_(*k): v = np.sin(sum((i + 1) * 12.9898 * q for i, q in enumerate(k)) + 4.1) * 43758.5453; return v - np.floor(v)


class B:
    """картинка постройки. Рисуется от дальнего к ближнему"""
    def __init__(s, w, h): s.w, s.h = w, h; s.c = np.zeros((h, w, 3)); s.a = np.zeros((h, w)); s.Y, s.X = np.mgrid[0:h, 0:w].astype(float); s.glow = []
    def stamp(s, m, v, C, edge=.42):
        """v 0..1 — светлота по палитре C; край детали темнее, поэтому детали не сливаются"""
        C = P[C] if isinstance(C, str) else C; n = len(C); col = C[np.clip((v * n).astype(int), 0, n - 1)]
        i = m.copy(); i[1:] &= m[:-1]; i[:-1] &= m[1:]; i[:, 1:] &= m[:, :-1]; i[:, :-1] &= m[:, 1:]; e = m & ~i
        s.c[m] = col[m]; s.c[e] = s.c[e] * edge + INK * (1 - edge) * .6; s.a[m] = 255
    def flat(s, m, c, al=1.): s.c[m] = s.c[m] * (1 - al) + np.array(c, float) * al; s.a[m] = np.maximum(s.a[m], 255 * al)
    # --- круглая башня: кладка обходит её по кругу
    def tower(s, cx, by, r, h, C='stone', seed=1, top='flat', roof='slate', rh=0, lean=1., win=(), snow=0, brick=(6, 10)):
        ry = r * .36; t = by - h; Y, X = s.Y, s.X; k = np.clip((Y - t) / h, 0, 1); R = r * (lean + (1 - lean) * k) + np.where(k > .84, (k - .84) * r * .9, 0); u = np.clip((X - cx) / R, -1, 1); q = np.sqrt(1 - u * u)
        m = (np.abs(X - cx) <= R) & (Y <= by + q * ry) & (Y >= t - q * ry * .2); an = np.arcsin(u); yy = Y - q * ry; row = np.floor(yy / brick[0]); col = np.floor(an * r / brick[1] + (row % 2) * .5); mort = (yy % brick[0] < 1) | (((an * r / brick[1] + (row % 2) * .5) % 1) < 1 / brick[1])
        v = .16 + .62 * np.clip(np.cos(an + .72), 0, 1) + (h_(row, col, seed) - .5) * .20 - mort * .13 - np.clip((Y - by + h * .22) / h, 0, 1) * .5; s.stamp(m, v, C)
        for a, y, w, hh in win: x = cx + math.sin(a) * r; s.window(x, t + y + math.cos(a) * ry, max(2, w * math.cos(a)), hh)
        if top == 'cone': s.cone(cx, t + 1, r * 1.34, rh or r * 2.4, roof, seed, snow)
        elif top == 'flat':
            R2 = r * 1.16; m = ((X - cx) / R2) ** 2 + ((Y - t) / (R2 * .36)) ** 2 <= 1; col = (np.abs(X - cx) <= R2) & (Y >= t - 1) & (Y <= t + 5 + np.sqrt(np.clip(1 - ((X - cx) / R2) ** 2, 0, 1)) * R2 * .36); uu = np.clip((X - cx) / R2, -1, 1); s.stamp(col, .22 + .6 * np.clip(np.cos(np.arcsin(uu) + .7), 0, 1), C); s.stamp(m, np.full(m.shape, .14), C)
            n = max(7, int(r * .62)); L = sorted(((math.cos(q), math.sin(q)) for q in (math.tau * i / n + .2 for i in range(n)))); [s.block(cx + b * R2 * .92, t + a * R2 * .33 + 2, r * .30 + 1.5, r * .34 + 3, C, .30 + .5 * max(0, math.cos(math.asin(max(-1, min(1, b))) + .7)), snow) for a, b in L]
        elif top == 'ruin':
            for i in range(9): x = cx - r + i * r / 4; s.block(x, t + 3 + abs(i - 4) % 3, r * .28, 4 + h_(i, seed) * r * .7, C, .62 - i * .04)
    def cone(s, cx, y, R, rh, C, seed=1, snow=0, tip='horn'):
        Y, X = s.Y, s.X; t = np.clip((Y - y + rh) / rh, 0, 1); w = R * t ** 1.12; u = np.clip((X - cx) / np.maximum(w, .6), -1, 1); q = np.sqrt(1 - u * u); m = (np.abs(X - cx) <= w + .4) & (Y >= y - rh) & (Y <= y + q * R * .34); an = np.arcsin(u)
        yy = Y - q * w * .34; row = np.floor(yy / 5); mort = yy % 5 < 1; col = np.floor(an * 5.5 + (row % 2) * .5); v = .13 + .66 * np.clip(np.cos(an + .72), 0, 1) + (h_(row, col, seed) - .5) * .22 - mort * .15; s.stamp(m, v, C)
        if snow: z = m & (t < .34 + .10 * np.sin(X * .9) + .05 * np.sin(X * 2.1)); s.stamp(z, .45 + .5 * np.clip(np.cos(an + .72), 0, 1), 'snow', .8)
        if tip == 'horn': b = Body(s.w, s.h, 3); b.rod([(cx, y - rh + 3), (cx + 1, y - rh - 5), (cx + 4, y - rh - 11)], 2.2, .6); s.over(b.draw(soot=.1))
        elif tip: s.flat((np.abs(X - cx) < 1) & (Y < y - rh + 2) & (Y > y - rh - 6), P['gold'][5])
    def block(s, x, y, w, h, C='stone', v=.6, snow=0):
        """камень: лицевая сторона и светлый верх"""
        m = (np.abs(s.X - x) <= w / 2) & (s.Y <= y) & (s.Y >= y - h); s.stamp(m, np.full(m.shape, v) + (h_(np.floor(s.X / 3), np.floor(s.Y / 3)) - .5) * .1, C); t = m & (s.Y < y - h + 2.4); s.flat(t, P['snow'][5] if snow else P[C][min(6, int(v * 7) + 1)])
    # --- плоскость в пространстве: угол p, две стороны; tex(U, V) даёт рисунок
    def face(s, p, pu, pv, C, v0, tex='brick', seed=1, clip=None, sz=(10, 6), edge=.42):
        d = pu[0] * pv[1] - pu[1] * pv[0]; x, y = s.X - p[0], s.Y - p[1]; u = (x * pv[1] - y * pv[0]) / d; v = (y * pu[0] - x * pu[1]) / d; m = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
        if clip: m &= clip(u, v)
        U, V = u * math.hypot(*pu), v * math.hypot(*pv); a, b = sz; row = np.floor(V / b); w = U / a + (row % 2) * .5 * (tex != 'plank'); g = h_(np.floor(w), row, seed)
        if tex == 'brick': q = (g - .5) * .20 - ((V % b < 1) | (w % 1 < 1 / a)) * .13
        elif tex == 'tile': q = (g - .5) * .22 - (V % b < 1) * .16 - (w % 1 < 1 / a) * .05
        elif tex == 'plank': k = np.floor(U / a); q = (h_(k, seed) - .5) * .18 - (U % a < 1) * .2 + (h_(k, np.floor(V / 9), seed) - .5) * .07
        elif tex == 'fur': q = (h_(np.floor(U / 2), np.floor((V + 3 * np.sin(U)) / 5), seed) - .5) * .26 - (((V + 2.4 * np.sin(U * .7 + seed)) % 9) < 1.2) * .16
        else: q = (h_(np.floor(U / 3), np.floor(V / 3), seed) - .5) * .12
        s.stamp(m, v0 + q - np.clip(.16 - v, 0, 1) * .5, C, edge); return u, v, m
    def window(s, x, y, w, h):
        a = lambda g: (np.abs(s.X - x) <= w / 2 + g) & (s.Y <= y + g * .6) & (s.Y >= y - h + np.abs(s.X - x) * 1.1 - g); s.flat(a(1.5), P['black'][1]); s.flat(a(0), (226, 124, 46)); s.flat(a(-.9) & (s.Y > y - h * .7), (255, 214, 120)); s.glow.append((x, y - h / 2, 7 + h, .5))
    def door(s, x, y, w, h, C='wood', lit=False, bars=False, frame='stone'):
        a = lambda g: (np.abs(s.X - x) <= w / 2 + g) & (s.Y <= y) & (s.Y >= y - h - g + (np.abs(s.X - x) / (w / 2 + g)) ** 2.4 * w * .42)
        an = np.arctan2(s.Y - y + h * .55, s.X - x); s.stamp(a(max(3.4, w * .16)), .66 - (s.X - x) / w * .24 - ((an * 7) % 1 < .12) * .22, frame); s.flat(a(1), INK)
        if lit: q = np.hypot((s.X - x) / (w * .56), (s.Y - y) / (h * .95)); m = a(0); s.flat(m, (62, 24, 26)); s.flat(m & (q < .92), (140, 58, 32)); s.flat(m & (q < .68), (220, 118, 44)); s.flat(m & (q < .42), (255, 204, 108)); s.glow.append((x, y - h * .3, w * 1.7, 1))
        elif not bars: k = np.floor((s.X - x) / (w / 6)); s.stamp(a(0), .50 + (h_(k, 2) - .5) * .22 - (((s.X - x) % (w / 6)) < 1) * .2, C, .7); [s.flat(a(-1) & (np.abs(s.Y - y + h * q) < 1.6), P['iron'][4]) for q in (.22, .58)]
        if bars: s.flat(a(0), (20, 16, 24)); s.flat(a(0) & (((s.X - x) % 6 < 2) | ((s.Y - y) % 9 < 1.6)), P['iron'][4])
    # --- дом: торец к зрителю, бок уходит вправо вверх
    def house(s, x, y, w, d, h, rh, wall='stone', roof='fur', tex='tile', seed=1, wtex='brick', over=5, sd=(.74, -.42)):
        sx, sy = d * sd[0], d * sd[1]; ap = (x + w / 2, y - h - rh)
        s.face((x + w, y), (sx, sy), (0, -h), wall, .34, wtex, seed); s.face((x, y), (w, 0), (0, -h - rh), wall, .62, wtex, seed, lambda u, v: v * (h + rh) <= h + (1 - np.abs(2 * u - 1)) * rh)
        k = over / (w / 2); rx, ry = ap[0] + (w / 2) * (1 + k), ap[1] + rh * (1 + k); lx = ap[0] - (w / 2) * (1 + k); f = over * .5
        s.face((ap[0] - f, ap[1] - f * sd[1] * -1 + 0), (sx + f * 2, sy), (rx - ap[0], ry - ap[1]), roof, .46, tex, seed, sz=(9, 6))
        t = 4.6      # торцевые доски
        for (qx, vv) in ((lx, .74), (rx, .5)): s.face((ap[0] - f, ap[1] - t * .4), (qx - ap[0], ry - ap[1]), (0, t), 'wood', vv, 'plank', seed, sz=(14, 6))
        return ap
    def over(s, a, dx=0, dy=0, flip=False):
        a = np.asarray(a, float); a = a[:, ::-1] if flip else a; H, W = a.shape[:2]; dx, dy = int(round(dx)), int(round(dy)); x0, y0 = max(0, dx), max(0, dy); x1, y1 = min(s.w, dx + W), min(s.h, dy + H)
        if x1 > x0 and y1 > y0: q = a[y0 - dy:y1 - dy, x0 - dx:x1 - dx]; k = q[..., 3:] / 255; s.c[y0:y1, x0:x1] = s.c[y0:y1, x0:x1] * (1 - k) + q[..., :3] * k; s.a[y0:y1, x0:x1] = np.maximum(s.a[y0:y1, x0:x1], q[..., 3])
    def body(s, f, C=BONE, soot=.25, seed=2): b = Body(s.w, s.h, seed); f(b); s.over(b.draw(C if not isinstance(C, str) else P[C], soot=soot))
    def plate(s, cx, cy, rx, ry, snow=0, C='stone'):
        """клочок земли под постройкой, тень вправо, по краю камни"""
        X, Y = s.X, s.Y
        for g, al in ((1.24, .16), (1.16, .2), (1.08, .24)): s.flat((((X - cx - rx * .12) / (rx * g)) ** 2 + ((Y - cy - 3) / (ry * g)) ** 2 <= 1), (8, 9, 16), al)
        e = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + (h_(np.floor(X / 5), np.floor(Y / 3)) - .5) * .1; g = h_(np.floor(X / 3), np.floor(Y / 2), 7); s.stamp(e <= 1, .34 + g * .2 - (e > .84) * .1, 'snow' if snow else pal('1e1a1c 2c2726 3c3530 4e453c 62574a 766a58 8a7e68'), .7)
        for i in range(26): q = i / 26 * math.tau; r = 1.5 + h_(i, rx) * 3; x, y = cx + math.cos(q) * rx * .96, cy + math.sin(q) * ry * .96; m = ((X - x) / (r * 1.3)) ** 2 + ((Y - y) / r) ** 2 <= 1; s.stamp(m, .5 - (Y - y + X - x) / r * .16, C, .5)
    def fire(s, x, y, w, h, core=1):
        for k, c in ((1, (150, 40, 24)), (.76, (226, 92, 30)), (.5, (255, 172, 60)), (.24, (255, 240, 176))): t = np.clip((y - s.Y) / (h * k + .01), 0, 1); m = (s.Y <= y) & (s.Y >= y - h * k) & (np.abs(s.X - x - np.sin(t * 5 + x) * w * .16 * t) <= w * k * .5 * (1 - t) ** .7 * (1 + .25 * np.sin(t * 9 + x))); s.flat(m, c)
        s.glow.append((x, y - h * .4, w * 2.4 + h, 1))
    def brazier(s, x, y, h=16, sz=1.):
        s.stamp((np.abs(s.X - x) <= 1.6 * sz) & (s.Y <= y) & (s.Y >= y - h), np.full(s.X.shape, .5), 'iron'); s.stamp((((s.X - x) / (6 * sz)) ** 2 + ((s.Y - y + h) / (3.4 * sz)) ** 2 <= 1) & (s.Y >= y - h - 1), .6 - (s.X - x) * .04, 'iron'); s.fire(x, y - h, 9 * sz, 14 * sz)
    def banner(s, x, y, w, h, C='red', seed=0):
        u = (s.X - x) / w; b = h - 5 * np.abs(np.sin(u * 9 + seed)); m = (u >= 0) & (u <= 1) & (s.Y >= y) & (s.Y <= y + b); s.stamp(m, .52 + .16 * np.sin(u * 7 + seed) - (s.Y - y) / h * .14, C); s.flat((s.Y >= y - 1.6) & (s.Y < y + .6) & (u > -.12) & (u < 1.12), P['wood'][4])
        cx, cy = x + w / 2, y + h * .42; k = w * .3; s.flat(((s.X - cx) ** 2 + (s.Y - cy) ** 2 < k * k) | ((np.abs(s.X - cx) < k * .55) & (np.abs(s.Y - cy - k) < k * .6)), BONE[7]); [s.flat((s.X - cx - q * k * .42) ** 2 + (s.Y - cy - k * .1) ** 2 < (k * .28) ** 2, INK) for q in (-1, 1)]
    def pole(s, x0, y0, x1, y1, r=2.2, C='wood'): s.body(lambda b: b.rod([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1)], r, r * .8), C, .1)
    def steps(s, cx, y, w, n, C='stone', hh=5, k=.86):
        for i in range(n): q = w * k ** i; m = (np.abs(s.X - cx) <= q / 2) & (s.Y <= y - i * hh) & (s.Y >= y - i * hh - hh); t = m & (s.Y <= y - i * hh - hh + 2); s.stamp(m, .44 - (s.X - cx) / q * .2 - ((s.X - cx + i * 7) % 17 < 1) * .14, C); s.flat(t, P[C][5])
    def image(s):
        m = s.a > 200; o = np.zeros_like(m); o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]; o &= ~m; c = s.c.copy(); c[o] = INK; a = s.a.copy(); a[o] = np.maximum(a[o], 235); return Image.fromarray(np.dstack([np.clip(c, 0, 255), a]).astype('uint8'), 'RGBA')


def frontskull(b, x, y, k, horns=0, z=0):
    """череп великана лицом к зрителю"""
    if horns: [b.rod([(x + q * 9 * k, y - 6 * k), (x + q * 19 * k, y - 9 * k), (x + q * 24 * k, y - 20 * k), (x + q * 19 * k, y - 29 * k)], 4.4 * k, .8, z - 4) for q in (-1, 1)]
    b.egg(x, y - 3 * k, 12 * k, 11 * k, 11 * k, z); b.egg(x, y + 7 * k, 7.6 * k, 6 * k, 9 * k, z)
    for q in (-1, 1): b.egg(x + q * 7.4 * k, y + 3 * k, 4 * k, 3.4 * k, 9 * k, z); b.rod([(x + q * 1.6 * k, y - 3.4 * k), (x + q * 9 * k, y - 4.6 * k)], 2 * k, 1.8 * k, z + 8 * k)
    for q in (-3.6, -1.2, 1.2, 3.6): b.rod([(x + q * k, y + 11 * k), (x + q * k, y + 14.6 * k)], 1.2 * k, .9 * k, z + 6 * k, -.05)
    for q in (-1, 1): b.hole(x + q * 4.7 * k, y + .6 * k, 3 * k, 2.8 * k, q * .2)
    b.hole(x, y + 5.4 * k, 1.5 * k, 2 * k); b.crack(x + 4 * k, y - 11 * k, 1.8, int(7 * k))


# ================================================================ места. Каждое отдаёт (картинка, точка опоры x, y, огни)
def gates():
    """Врата великанов: две башни, стена, железные створы в рунах, над ними рогатый череп"""
    s = B(250, 210); g = 178; s.plate(125, g, 116, 24)
    for k in (-1, 1): s.tower(125 + k * 84, g - 14, 17, 92, 'basalt', 4 + k, 'cone', 'slate', 40, win=((-.3 * k, 30, 5, 10),), snow=1)
    s.face((52, g + 2), (146, 0), (0, -84), 'basalt', .54, 'brick', 3, sz=(15, 9))
    for i in range(9): s.block(60 + i * 16.4, g - 80, 11, 11, 'basalt', .6, 1)
    s.door(125, g + 3, 60, 66, 'iron', frame='stone'); X, Y = s.X, s.Y
    s.flat((np.abs(X - 125) < 1.2) & (Y < g + 2) & (Y > g - 62), INK); [s.flat((np.hypot(X - 125 - k * 15, (Y - g + 26 + j * 17)) < 5.4) & (np.hypot(X - 125 - k * 15, (Y - g + 26 + j * 17)) > 3.6), (110, 226, 236)) for k in (-1, 1) for j in (0, 1)]; s.glow.append((125, g - 32, 52, -.8))
    for k in (-1, 1): s.tower(125 + k * 58, g + 6, 20, 104, 'basalt', 8 + k, 'flat', win=((-.5 * k, 26, 6, 12), (.35 * k, 56, 6, 12)), snow=1, brick=(8, 13)); s.banner(125 + k * 58 - 8, g - 58, 16, 34, 'red', k)
    s.body(lambda b: frontskull(b, 125, g - 78, 2., 1), soot=.2); s.glow += [(116, g - 77, 13, 1), (134, g - 77, 13, 1)]; [s.flat(np.hypot(X - x, Y - g + 76) < 2.3, (255, 150, 60)) for x in (116, 135)]
    for k in (-1, 1): s.brazier(125 + k * 40, g + 15, 18, 1.2); s.body(lambda b: b.rod([(125 + k * 92, g + 14), (125 + k * 104, g - 12), (125 + k * 98, g - 38), (125 + k * 84, g - 52)], 5.6, 1.4), soot=.3)
    return s, 125, g + 8
def castle(kind=0):
    """крепость: 0 — чёрный замок с красными крышами, 1 — ледяная"""
    C, R, rc = (('basalt', 'red', 1), ('ice', 'slate', 1))[kind]; s = B(250, 290); g = 246; s.plate(125, g, 112, 32, kind)
    s.tower(125, g - 40, 30, 120, C, 5, 'cone', R, 62, win=((-.6, 24, 7, 14), (.1, 24, 7, 14), (.7, 24, 7, 14), (-.2, 58, 7, 14)), snow=1, brick=(8, 13))
    for k, h in ((-1, 104), (1, 88)): s.tower(125 + k * 44, g - 30, 17, h, C, 7 + k, 'cone', R, 46, win=((-.3, 22, 5, 11), (.5, 46, 5, 11)), snow=1)
    s.face((70, g - 4), (110, 0), (0, -58), C, .56, 'brick', 3, sz=(14, 8)); [s.block(76 + i * 15, g - 60, 9, 9, C, .62, 1) for i in range(8)]
    s.face((44, g - 24), (40, 22), (0, -50), C, .62, 'brick', 4, sz=(14, 8)); s.face((166, g - 2), (42, -22), (0, -50), C, .36, 'brick', 5, sz=(14, 8)); [s.block(49 + i * 12, g - 72 + i * 6.6, 8, 8, C, .66, 1) for i in range(4)]; [s.block(172 + i * 11, g - 54 - i * 5.6, 8, 8, C, .44, 1) for i in range(4)]
    for k, h in ((-1, 82), (1, 76)): s.tower(125 + k * 84, g - 16, 19, h, C, 12 + k, 'cone' if k < 0 else 'flat', R, 44, win=((-.4, 24, 6, 11), (.5, 24, 6, 11)), snow=1)
    s.house(98, g + 8, 54, 26, 40, 24, C, R, seed=6, over=5); s.door(125, g + 9, 30, 40, bars=True, frame='stone'); s.body(lambda b: frontskull(b, 125, g - 42, .95, 1), soot=.15)
    for k in (-1, 1): s.tower(125 + k * 44, g + 6, 14, 58, C, 15 + k, 'flat', win=((-.4, 20, 5, 10), (.6, 20, 5, 10)), snow=1); s.brazier(125 + k * 24, g + 18, 15); s.banner(125 + k * 44 - 6, g - 26, 12, 24, 'red' if not kind else 'slate', k)
    if kind: s.body(lambda b: [b.rod([(x, g + 18), (x + d, g + 18 - h)], r, .8) for x, d, h, r in ((26, -6, 40, 6), (36, 4, 26, 5), (220, 8, 44, 6), (208, -3, 28, 5), (232, 5, 22, 4))], 'ice', .1)
    return s, 125, g + 14
def throne():
    """Трон Вожака: крыльцо в скале, рёбра-арка, каменный трон с рогатым черепом"""
    s = B(270, 260); g = 214; s.plate(135, g, 124, 30, 1); X, Y = s.X, s.Y
    for x, w, h, sd in ((52, 66, 120, 1), (218, 68, 128, 2), (92, 60, 158, 3), (176, 62, 166, 4), (134, 84, 190, 5)):      # скалы за троном
        t = np.clip((Y - g + h + 12) / h, 0, 1); e = w * .5 * t ** .8 * (1 + .10 * h_(np.floor(Y / 6), sd)); m = (np.abs(X - x + 2 * np.sin(Y * .12 + sd)) <= e) & (Y <= g - 8) & (Y >= g - h - 12); u = (X - x) / np.maximum(e, 1); q = np.floor((X + Y * .6) / 9); v = .58 - u * .26 + (h_(q, np.floor(Y / 13), sd) - .5) * .24; s.stamp(m, v, 'basalt'); s.stamp(m & (u < .35) & (t < .5 + .12 * np.sin(X * .6)) & (h_(q, sd) > .34), v + .3, 'snow', .8)
    s.steps(135, g + 14, 190, 6, 'stone', 7, .88); b = g - 28
    for k in (-1, 1): s.tower(135 + k * 72, b + 12, 13, 74, 'basalt', 20 + k, 'flat', snow=1); s.fire(135 + k * 72, b - 62, 20, 30); s.banner(135 + k * 72 - 8, b - 46, 16, 46, 'red', k)
    s.body(lambda q: [q.rod([(135 + k * (46 - i * 4), b + 4), (135 + k * (58 - i * 5), b - 44 - i * 6), (135 + k * (40 - i * 5), b - 88 - i * 9), (135 + k * 12, b - 108 - i * 9)], 5.4, 1.4, -i * 3, i * .12) for k in (-1, 1) for i in (1, 0)], soot=.3)
    s.face((104, b), (62, 0), (0, -92), 'stone', .60, 'brick', 9, lambda u, v: v < .72 + .28 * (1 - np.abs(2 * u - 1) ** 1.5), sz=(16, 10)); s.face((114, b - 26), (42, 0), (0, -54), 'black', .42, 'fur', 2, lambda u, v: v < .8 + .2 * (1 - np.abs(2 * u - 1) ** 2))
    for k in (-1, 1): s.face((135 + k * 26 - 9, b + 2), (18, 0), (0, -36), 'stone', .66 - k * .1, 'brick', 11, sz=(12, 9)); s.body(lambda q: frontskull(q, 135 + k * 26, b - 36, .8), soot=.1)
    s.face((118, b + 1), (34, 0), (0, -26), 'red', .56, 'fur', 5); s.body(lambda q: frontskull(q, 135, b - 96, 1.9, 1), soot=.12); s.glow += [(126, b - 95, 14, 1), (144, b - 95, 14, 1)]; [s.flat(np.hypot(X - x, Y - b + 94) < 2.2, (255, 150, 60)) for x in (126, 144)]
    for k in (-1, 1): s.brazier(135 + k * 100, g + 14, 22, 1.4)
    return s, 135, g + 18
def forge():
    """Кузня титанов: горн в башне, труба с пламенем, наковальня больше человека"""
    s = B(210, 190); g = 152; s.plate(105, g, 94, 26)
    s.tower(152, g - 22, 15, 104, 'iron', 3, 'flat', brick=(9, 14)); s.fire(152, g - 122, 22, 26)
    s.house(30, g - 2, 88, 58, 44, 38, 'basalt', 'iron', 'tile', 4, over=8); s.door(74, g - 1, 46, 50, lit=True); s.fire(74, g - 2, 30, 28); s.body(lambda b: frontskull(b, 74, g - 64, .8), 'iron', .1); [s.window(x, g - 14, 7, 13) for x in (132, 146)]
    s.face((16, g + 8), (30, 0), (0, -7), 'iron', .5, 'x', 2); s.face((22, g + 1), (18, 0), (0, -9), 'iron', .4, 'x', 2); s.body(lambda b: (b.rod([(4, g - 14), (16, g - 13), (46, g - 13)], 2.4, 5), b.rod([(18, g - 11), (46, g - 11)], 5, 5)), 'iron', .1); s.flat((np.abs(s.X - 34) < 7) & (np.abs(s.Y - g + 18) < 1.6), (255, 160, 60)); s.glow.append((34, g - 18, 18, 1))
    s.pole(176, g + 14, 162, g - 36, 2.6); s.face((146, g - 30), (30, -6), (0, -15), 'iron', .6, 'x', 3); [s.face((178 + i * 3, g + 10 - i * 5), (24 - i * 6, 0), (0, -5), 'rust', .6, 'x', i) for i in range(3)]
    return s, 105, g + 10
def longhouse(big=1, seed=1, roof='fur', wall='wood'):
    """дом великана: сруб на камнях, крыша из шкур, бивни вместо коньков"""
    k = 1 if big else .72; w, d, h, r = 58 * k, 56 * k, 32 * k, 40 * k; s = B(int(130 * k + 26), int(130 * k + 24)); g = s.h - 28; x = 20 * k; s.plate(s.w / 2 - 2, g - 2, s.w / 2 - 9, 19 * k)
    s.face((x + w, g), (d * .74, d * -.42), (0, -8 * k), 'stone', .4, 'brick', 2); ap = s.house(x, g, w, d, h, r, wall, roof, 'fur', seed, 'plank', 7 * k); s.face((x, g), (w, 0), (0, -8 * k), 'stone', .62, 'brick', 3); s.door(x + w / 2, g + 1, 20 * k, 28 * k, lit=True, frame='wood'); [s.window(x + w + d * .74 * t, g - 12 * k - d * .42 * t, 6 * k, 10 * k) for t in (.35, .72)]
    s.body(lambda b: (b.rod([(ap[0], ap[1] + 5), (ap[0] - 13 * k, ap[1] - 8 * k), (ap[0] - 11 * k, ap[1] - 24 * k)], 3.6 * k, .8), b.rod([(ap[0], ap[1] + 5), (ap[0] + 13 * k, ap[1] - 10 * k), (ap[0] + 14 * k, ap[1] - 26 * k)], 3.6 * k, .8), frontskull(b, x + w / 2, g - 45 * k, .74 * k) if big else None), soot=.1)
    return s, s.w // 2, g + 6
def tower_(kind=0):
    """0 — сторожевая башня, 1 — башня звездочёта"""
    s = B(110, 200); g = 170; s.plate(55, g, 46, 17, kind); C = ('stone', 'basalt')[kind]
    s.tower(55, g - 2, 21, 104, C, 6, 'flat' if not kind else 'cone', 'purple', 52, .86, win=((-.4, 24, 6, 13), (.4, 52, 6, 13), (-.2, 78, 6, 13)), snow=1, brick=(8, 12)); s.door(55, g + 6, 20, 26, frame='stone')
    if not kind: s.fire(55, g - 108, 26, 34); [s.pole(55 + k * 17, g - 104, 55 + k * 19, g - 128, 1.8) for k in (-1, 1)]; s.banner(47, g - 72, 15, 32)
    else: s.house(66, g + 2, 26, 16, 20, 14, C, 'purple', seed=3, over=4)
    [s.brazier(55 + k * 26, g + 10, 14) for k in (-1, 1)]; return s, 55, g + 8
def kettle():
    """Великий котёл: таверна под открытым небом"""
    s = B(170, 150); g = 116; s.plate(85, g, 76, 24); X, Y = s.X, s.Y
    for k in (-1, 1): s.house(85 + k * 46 - 18, g - 18, 30, 26, 18, 18, 'wood', 'red' if k > 0 else 'fur', 'fur', 3 + k, 'plank', 5)
    [s.pole(85 + k * 38, g + 8, 85 - k * 3, g - 78, 3) for k in (-1, 1)]; s.flat((np.abs(X - 85) < 1.3) & (Y < g - 38) & (Y > g - 76), P['iron'][4]); [s.fire(85 + x, g + 8, 18, h) for x, h in ((-15, 22), (0, 30), (15, 22))]
    u = (X - 85) / 30; m = (np.abs(u) <= 1) & (Y >= g - 38) & (Y <= g - 38 + 34 * np.sqrt(np.clip(1 - u * u, 0, 1))); s.stamp(m, .60 - u * .3 - (Y - g + 38) / 60, 'iron'); s.stamp((u / 1.08) ** 2 + ((Y - g + 38) / 9) ** 2 <= 1, .7 - u * .2, 'iron'); s.flat((u / .92) ** 2 + ((Y - g + 38) / 6.6) ** 2 <= 1, (92, 128, 40)); s.flat(((X - 80) / 14) ** 2 + ((Y - g + 39) / 3) ** 2 <= 1, (170, 200, 74)); s.glow.append((85, g - 40, 26, .4))
    for x in (28, 128): s.face((x - 14, g + 12), (30, 0), (0, -4), 'wood', .66, 'plank', 2, sz=(12, 6)); [s.face((x - 11 + i * 20, g + 17), (4, 0), (0, -6), 'wood', .4, 'plank', 2) for i in (0, 1)]
    return s, 85, g + 14
def quarry():
    """Каменоломня: вырубленная в скале стена, ворот, тёсаные глыбы, вход в штольню"""
    s = B(200, 160); g = 126; s.plate(100, g, 90, 25)
    for i, (x, w, h) in enumerate(((16, 60, 72), (66, 74, 94), (128, 56, 64))): s.face((x, g - 6), (w, 0), (0, -h), 'stone', .56 - i * .05, 'brick', 30 + i, lambda u, v, i=i: v < .86 + .14 * h_(np.floor(u * 6), i), sz=(19, 13))
    s.door(100, g - 5, 30, 38, lit=True, frame='wood'); s.pole(44, g + 6, 44, g - 84, 3.2); s.pole(44, g - 80, 4 + 80, g - 96, 3); s.pole(44, g - 48, 66, g - 88, 2.2); s.flat((np.abs(s.X - 82) < 1) & (s.Y > g - 94) & (s.Y < g - 58), P['fur'][5])
    s.face((68, g - 38), (24, 0), (0, -20), 'stone', .7, 'x', 3); s.face((92, g - 38), (9, -5), (0, -20), 'stone', .38, 'x', 3)
    for x, y, w, h in ((140, 8, 26, 18), (158, 14, 22, 15), (146, -9, 20, 15), (20, 12, 24, 16)): s.face((x, g + y), (w, 0), (0, -h), 'stone', .66, 'x', x); s.face((x + w, g + y), (8, -5), (0, -h), 'stone', .38, 'x', x); s.face((x, g + y - h), (w, 0), (8, -5), 'stone', .84, 'x', x)
    return s, 100, g + 12
def circle():
    """Круг шаманов: стоячие камни с рунами вокруг костра духов"""
    s = B(170, 140); g = 100; s.plate(85, g, 78, 32); X, Y = s.X, s.Y; L = sorted(((math.sin(q), math.cos(q), i) for i, q in enumerate(math.tau * k / 9 + .35 for k in range(9))))
    def st(v, u, i):
        x, y, h = 85 + u * 62, g + v * 23 - (22 if v > .2 and abs(u) < .3 else 0), 42 + i * 7 % 15; s.face((x - 8, y), (15, 0), (0, -h), 'basalt', .62, 'x', i, lambda a, b: b < .84 + .16 * a); s.face((x + 7, y), (6, -4), (0, -h * .98), 'basalt', .32, 'x', i); [s.flat((np.abs(X - x - np.sin(Y * .8 + i) * 2.4) < 1.1) & (Y < y - h * .25) & (Y > y - h * .74), (110, 232, 226))]; s.glow.append((x, y - h * .5, 20, -.5))
    [st(*q) for q in L if q[0] < .2 or abs(q[1]) < .3]
    for i in range(9): q = i / 9 * math.tau; s.block(85 + math.cos(q) * 15, g + 6 + math.sin(q) * 6, 6, 4, 'stone', .6)
    for k, c in ((1, (24, 92, 104)), (.72, (54, 178, 180)), (.44, (176, 250, 236))): t = np.clip((g + 6 - Y) / (34 * k), 0, 1); s.flat((Y <= g + 6) & (Y >= g + 6 - 34 * k) & (np.abs(X - 85 - np.sin(t * 6) * 3) <= 10 * k * (1 - t) ** .7), c)
    s.glow.append((85, g - 6, 60, -1)); [st(*q) for q in L if q[0] >= .2 and abs(q[1]) >= .3]; s.body(lambda b: [frontskull(b, x, g + 24, .5) for x in (58, 112)], soot=.1); return s, 85, g + 26
def fallen():
    """Поле павших: хребет дракона, его череп и воткнутые мечи"""
    s = B(230, 130); g = 100; s.plate(115, g, 104, 24); r = np.asarray(Image.fromarray(ribs()[0].clip(0, 255).astype('uint8')).resize((132, 101), Image.NEAREST)); s.over(r, 84, g - 86); s.over(dragonskull()[0], -8, g - 78)
    for x, h, q in ((120, 40, -7), (168, 48, 6), (206, 36, -5), (150, 30, 9)): s.pole(x, g + 14, x + q, g + 14 - h, 2.1, 'iron'); s.pole(x + q * .7 - 6, g + 14 - h * .74, x + q * .7 + 6, g + 14 - h * .74 - 1, 1.6, 'gold')
    s.body(lambda b: [frontskull(b, x, y, .5) for x, y in ((140, g + 12), (188, g + 8))], soot=.2); s.banner(204, g - 44, 14, 26, 'red', 1); return s, 115, g + 14
def pen():
    """Загон мамонтов: частокол из брёвен и бивней, навес с сеном"""
    s = B(200, 130); g = 94; s.plate(100, g, 90, 30)
    for i in range(17): q = math.pi + i / 16 * math.pi; x, y = 100 + math.cos(q) * 82, g - 2 + math.sin(q) * 24; s.pole(x, y + 2, x + (i * 5 % 3 - 1), y - 25 - i * 7 % 6, 3)
    s.house(108, g - 6, 40, 32, 22, 20, 'wood', 'fur', 'fur', 6, 'plank', 6); s.face((114, g - 6), (28, 0), (0, -17), pal('2a1a0c 4a3214 70501e 987030 bc9440 dcb85c f0d888'), .56, 'fur', 5)
    s.mammoth(66, g + 6, 1.) if hasattr(s, 'mammoth') else mammoth(s, 66, g + 8)
    for i in range(13): q = i / 12 * math.pi; x, y = 100 + math.cos(q) * 84, g + 1 + math.sin(q) * 25; i in (5, 6, 7) or s.pole(x, y + 2, x + (i * 5 % 3 - 1), y - 20 - i * 7 % 5, 3)
    s.body(lambda b: [b.rod([(100 + k * 22, g + 27), (100 + k * 32, g + 2), (100 + k * 24, g - 22), (100 + k * 9, g - 32)], 4, 1) for k in (-1, 1)], soot=.2); return s, 100, g + 26
def mammoth(s, x, g, k=1.):
    """только знак места: сам боец-мамонт ещё не нарисован"""
    F = pal('140c0c 281814 40261c 5a3826 785034 98704a b89468')
    s.body(lambda b: [b.rod([(x + q * k, g - 16 * k), (x + q * k, g)], 5 * k, 4.6 * k, -4, .12) for q in (-14, 4)], F, .2)
    s.body(lambda b: (b.egg(x - 3 * k, g - 26 * k, 24 * k, 16 * k), b.egg(x + 8 * k, g - 36 * k, 13 * k, 11 * k, 13 * k, 3), [b.rod([(x + q * k, g - 16 * k), (x + q * k, g + 2)], 5.4 * k, 5 * k, 6) for q in (-20, 11)], b.egg(x + 22 * k, g - 34 * k, 11 * k, 12 * k, 12 * k, 8), b.egg(x + 21 * k, g - 45 * k, 7 * k, 5 * k, 8, 8), b.rod([(x + 29 * k, g - 30 * k), (x + 33 * k, g - 14 * k), (x + 30 * k, g - 2), (x + 35 * k, g - 1)], 4.4 * k, 2 * k, 10), b.egg(x + 13 * k, g - 33 * k, 5 * k, 7 * k, 4, 17, 0, .1), b.hole(x + 25 * k, g - 36 * k, 1.5 * k, 1.5 * k)), F, .2)
    s.body(lambda b: [b.rod([(x + a * k, g - 25 * k), (x + (a + 7) * k, g - 12 * k), (x + (a + 18) * k, g - 13 * k), (x + (a + 21) * k, g - 25 * k)], 2.5 * k, .7) for a in (22, 28)], soot=.05)
def cave():
    """Логово людоеда: пасть пещеры, внутри горит огонь, вокруг кости"""
    s = B(180, 150); g = 118; s.plate(90, g, 82, 22); X, Y = s.X, s.Y
    for x, w, h, sd in ((44, 72, 70, 1), (138, 66, 62, 2), (90, 112, 98, 3)): t = np.clip((Y - g + h) / h, 0, 1); e = w * .5 * t ** .5 * (1 + .1 * np.sin(Y * .3 + sd)); m = (np.abs(X - x) <= e) & (Y <= g + 2) & (Y >= g - h); u = (X - x) / np.maximum(e, 1); q = np.floor((X + Y * .5) / 10); s.stamp(m, .58 - u * .26 + (h_(q, np.floor(Y / 11), sd) - .5) * .24, 'basalt')
    a = lambda k: ((X - 90) / (30 * k)) ** 2 + ((Y - g - 2) / (46 * k)) ** 2 <= 1; [s.flat(a(k) & (Y <= g + 3), c) for k, c in ((1.08, (18, 14, 22)), (.9, (40, 20, 26)), (.7, (92, 40, 30)), (.48, (168, 80, 36)))]; s.fire(90, g + 3, 22, 22)
    s.body(lambda b: [b.rod([(90 + x, g - 46 + abs(x) * .5), (90 + x * .96, g - 46 + abs(x) * .5 + h)], 4, .7) for x, h in ((-22, 20), (-12, 15), (0, 19), (12, 14), (22, 21))] + [b.rod([(90 + x, g + 5), (90 + x * .96, g + 5 - h)], 4, .7, 2) for x, h in ((-27, 19), (27, 18))], soot=.1)
    s.body(lambda b: (frontskull(b, 32, g + 6, .7), frontskull(b, 146, g + 7, .6), b.rod([(50, g + 12), (68, g + 9)], 2, 2)), soot=.2); return s, 90, g + 12
def barrow():
    """Курганы предков: насыпь, каменный ход, свечи духов"""
    s = B(190, 130); g = 98; s.plate(95, g, 86, 24); X, Y = s.X, s.Y
    for x, w, h in ((40, 50, 34), (152, 46, 32), (95, 72, 58)): u = (X - x) / w * 1.2; m = (np.abs(u) <= 1) & (Y <= g + 2) & (Y >= g - h * np.sqrt(np.clip(1 - u * u, 0, 1))); s.stamp(m, .56 - u * .24 + (h_(np.floor(X / 3), np.floor(Y / 3)) - .5) * .16 - np.clip((Y - g + 12) / 40, 0, 1), 'moss')
    for x, k in ((95, 1), (40, .6), (152, .56)): s.door(x, g + 3, 24 * k, 30 * k, frame='stone'); s.face((x - 21 * k, g - 28 * k), (42 * k, 0), (0, -8 * k), 'stone', .72, 'x', 3)
    s.body(lambda b: frontskull(b, 95, g - 42, .8, 1), soot=.1)
    for x in (66, 124, 20, 172): s.face((x - 5, g + 8), (10, 0), (0, -26), 'stone', .62, 'x', x, lambda a, b: b < .8 + .2 * (1 - np.abs(2 * a - 1) ** 2)); s.flat(np.hypot(X - x, (Y - g + 22) * .7) < 2.4, (150, 250, 200)); s.glow.append((x, g - 22, 18, -.6))
    return s, 95, g + 12
def arena():
    """Арена великанов: круглая яма с трибунами, две башенки у входа"""
    s = B(230, 160); g = 108; s.plate(115, g, 106, 42); X, Y = s.X, s.Y
    for i in range(4): R, r, y = 98 - i * 12, 38 - i * 5.4, g - 22 + i * 6; e = ((X - 115) / R) ** 2 + ((Y - y) / r) ** 2; a = np.arctan2(Y - y, X - 115); s.stamp(e <= 1, .60 - (X - 115) / R * .16 - (np.abs(a * R / 13) % 1 < .09) * .16 + (e > .86) * .12, 'stone')
    e = ((X - 115) / 54) ** 2 + ((Y - g + 2) / 19) ** 2; s.stamp(e <= 1, .52 + (h_(np.floor(X / 4), np.floor(Y / 2)) - .5) * .12, 'fur'); m = (((X - 115) / 98) ** 2 + ((Y - g + 22) / 38) ** 2 <= 1) & (Y > g - 22); L = np.sqrt(np.clip(1 - ((X - 115) / 98) ** 2, 0, 1)) * 38; w = (np.abs(X - 115) <= 98) & (Y > g - 22 + L - 8) & (Y < g - 22 + L + 20); row = np.floor((Y - L) / 8); s.stamp(w, .56 - (X - 115) / 98 * .24 - (((Y - L) % 8 < 1) | (((X / 15 + row % 2 * .5) % 1) < .07)) * .14, 'stone')
    s.door(115, g + 37, 30, 30, bars=True)
    for k in (-1, 1): s.tower(115 + k * 26, g + 36, 11, 50, 'stone', 3 + k, 'flat'); s.fire(115 + k * 26, g - 14, 16, 20); s.banner(115 + k * 70 - 7, g - 8, 14, 26, 'red', k)
    [s.block(115 + math.cos(q) * 95, g - 24 + math.sin(q) * 36, 8, 8, 'stone', .62) for q in (math.pi + .1 + i * .29 for i in range(11))]; s.body(lambda b: frontskull(b, 115, g + 2, .8, 1), soot=.1); return s, 115, g + 40
def market():
    """Торг: шатры из шкур, лотки, тюки"""
    s = B(200, 130); g = 98; s.plate(100, g, 90, 26); X, Y = s.X, s.Y
    for x, y, R, h, c in ((48, -14, 36, 62, 'fur'), (146, -16, 38, 66, 'purple'), (98, -2, 34, 60, 'red')):
        t = np.clip((Y - g - y + h) / (h - 16), 0, 1); w = R * t ** 1.4; u = np.clip((X - x) / np.maximum(w, .7), -1, 1); wall = (np.abs(X - x) <= R * .8) & (Y <= g + y + 5 * np.sqrt(np.clip(1 - ((X - x) / R) ** 2, 0, 1))) & (Y >= g + y - 18); s.stamp(wall, .52 - (X - x) / R * .24 + .1 * np.sin(X * .7), 'fur'); s.door(x, g + y + 4, 14, 17, lit=True, frame='fur')
        q = np.floor((u + 1) * 4.5); m = (np.abs(X - x) <= w + .4) & (Y >= g + y - h) & (Y <= g + y - 16 + 3 * np.abs(np.sin((u + 1) * 14))); s.stamp(m & (q % 2 == 0), .66 - u * .3, c); s.stamp(m & (q % 2 == 1), .74 - u * .3, pal('241a1a 40322c 64523f 8c7658 b09a74 d0be98 ecdfbe')); s.pole(x, g + y - h + 3, x + 1, g + y - h - 9, 1.4)
    for x, c in ((18, 'red'), (152, 'gold'), (72, 'moss')): s.face((x, g + 16), (28, 0), (0, -9), 'wood', .6, 'plank', x); s.face((x - 1, g + 7), (30, 0), (3, -6), 'wood', .8, 'plank', x); [s.block(x + 5 + i * 8, g + 5, 6, 5, c, .66 - i * .08) for i in range(3)]
    return s, 100, g + 18
def nest():
    """Гнездо каменного орла: скальный столп, на нём гнездо из целых ёлок и яйца"""
    s = B(130, 180); g = 150; s.plate(65, g, 54, 18); X, Y = s.X, s.Y
    for x, w, h, sd in ((40, 34, 52, 1), (94, 32, 44, 2), (66, 50, 104, 3)): t = np.clip((Y - g + h) / h, 0, 1); e = w * .5 * (.72 + .28 * t ** 2) * (1 + .12 * np.sin(Y * .28 + sd)); m = (np.abs(X - x) <= e) & (Y <= g + 4) & (Y >= g - h); u = (X - x) / np.maximum(e, 1); s.stamp(m, .60 - u * .28 + (h_(np.floor((X + Y * .2) / 8), np.floor(Y / 13), sd) - .5) * .26, 'stone')
    s.body(lambda b: [b.rod([(65 + math.cos(i * 1.7) * 27 - 11, g - 103 + math.sin(i * 1.7) * 7), (65 + math.cos(i * 1.7) * 27 + 13, g - 107 + math.sin(i * 1.7) * 7 + i % 3)], 2.3, 1.2, i * .3, (i % 4) * .06) for i in range(24)], 'wood', .2); s.flat(((X - 65) / 20) ** 2 + ((Y - g + 108) / 5) ** 2 <= 1, (30, 20, 20)); s.body(lambda b: [b.egg(65 + x, g - 113 + abs(x) * .2, 7, 9, 7, x * .1) for x in (-10, 10, 0)], 'snow', .1); s.body(lambda b: frontskull(b, 34, g + 6, .55), soot=.2); return s, 65, g + 8
def lodge():
    """Лесопилка-зимовье у озера: сруб, причал, сети"""
    s, x, y = longhouse(0, 5, 'moss'); return s, x, y
def bridge(L=96, W=40):
    s = B(W + 60, L + 96); cx = s.w / 2; X, Y = s.X, s.Y; t = 54; k = (Y - t) / L; sag = 0; s.face((cx - W / 2, t + L), (W, 0), (0, -L), 'stone', .60, 'brick', 4, sz=(14, 10)); m = (np.abs(X - cx) < W / 2 - 6) & (Y > t) & (Y < t + L); s.c[m] *= .86
    for q in (-1, 1):
        s.face((cx + q * W / 2 - 4, t + L), (8, 0), (0, -L), 'stone', .74 if q < 0 else .5, 'brick', 5, sz=(9, 9))
        for y in (t + 6, t + L + 8): s.tower(cx + q * (W / 2 + 6), y, 9, 34, 'stone', int(y), 'flat', snow=0); s.fire(cx + q * (W / 2 + 6), y - 34, 12, 16)
    return s, int(cx), t + L // 2
PLACES = dict(gates=gates, castle=lambda: castle(0), icecastle=lambda: castle(1), throne=throne, forge=forge, house=lambda: longhouse(1, 1), house2=lambda: longhouse(0, 2), house3=lambda: longhouse(0, 7, 'red'), watch=lambda: tower_(0), stars=lambda: tower_(1), kettle=kettle, quarry=quarry, circle=circle, fallen=fallen, pen=pen, cave=cave, barrow=barrow, arena=arena, market=market, nest=nest, lodge=lodge, bridge=bridge)
if __name__ == '__main__':
    S = Image.new('RGB', (1120, 1000), (54, 60, 56)); x = y = h = 0
    for n, f in PLACES.items():
        if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
        im = f()[0].image()
        if x + im.width > S.width: x = 0; y += h; h = 0
        S.paste(im, (x, y), im); x += im.width; h = max(h, im.height)
    S = S.crop((0, 0, S.width, y + h)); S.resize((S.width * 2, S.height * 2), 0).save(sys.argv[1]); print(S.size)
