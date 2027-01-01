"""Постройки «Долины великанов»: башни, дома, стены, кости. Объём считается по свету сверху слева, как у замков игры.
Посмотреть все: python -B vale_kit.py out.png"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.append(str(Path(__file__).resolve().parents[2] / 'znamena-severa-game' / 'tools'))
from bones import Body, BONE, dragonskull, ribs
import mount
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
        C = P[C] if isinstance(C, str) else C; n = len(C); v = np.broadcast_to(v, m.shape); col = C[np.clip((v * n).astype(int), 0, n - 1)]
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
        """утоптанный двор: рваный край сходит на нет точками, тень вправо, по краям пара камней и трава"""
        X, Y = s.X, s.Y; h, w = X.shape; B4 = np.tile(mount.BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]; n = mount.smooth(h, w, 13, int(rx) + 3) * .15 + mount.smooth(h, w, 5, int(ry)) * .09
        e = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2) + n; sh = np.sqrt(((X - cx - rx * .14) / (rx * 1.02)) ** 2 + ((Y - cy - 1) / (ry * .92)) ** 2) + n * .4; s.flat(sh + B4 * .20 < .93, (8, 10, 18), .5)
        C2 = pal('4a5a70 60728a 7a8ea4 93a7ba acbdcc c2d0da d6e0e6') if snow else pal('1e1a1a 2a2422 383029 473c31 564a3b 655846 766752'); g = h_(np.floor(X / 3), np.floor(Y / 2), 7); m = e + B4 * .16 < .90; v = .52 + mount.smooth(h, w, 9, 5) * .16 + (g - .5) * .16 - np.clip(e - .55, 0, 1) * .5 + B4 * .12
        s.c[m] = C2[np.clip((v * 7).astype(int), 0, 6)][m]; s.a[m] = 255; q = np.random.default_rng(int(rx * 7 + ry))
        for i in range(9):
            a = q.random() * math.tau; r = 1.6 + q.random() * 3.2; x, y = cx + math.cos(a) * rx * (.80 + q.random() * .12), cy + math.sin(a) * ry * (.80 + q.random() * .12); k = ((X - x) / (r * 1.3)) ** 2 + ((Y - y) / r) ** 2 <= 1; s.flat(((X - x - 1.5) / (r * 1.4)) ** 2 + ((Y - y - r * .6) / (r * .7)) ** 2 <= 1, (8, 10, 16), .5); s.stamp(k, .52 - (Y - y + X - x) / r * .17, C, .45)
        for i in range(22):
            a = q.random() * math.tau; x, y = int(cx + math.cos(a) * rx * .86), int(cy + math.sin(a) * ry * .84)
            for d, l in ((0, 4), (2, 3), (-2, 3)): s.flat((np.abs(X - x - d) < .6) & (Y <= y) & (Y > y - l), (150, 170, 186) if snow else ((74, 84, 46) if d else (98, 106, 58)))
    def rock(s, cx, by, w, h, seed, snow=None, moss=.34, tops=None, C=None):
        """настоящая скала: тот же рельеф, что у гор карты"""
        H, N, _ = mount.relief(seed, w, h, tops=tops); a, x, y, _ = mount.paint(H, N, mount.ROCK if C is None else C, snow=snow, seed=seed, moss=moss); a = mount.stones(a, seed, snow=bool(snow)); b = np.nonzero((a[..., 3] == 255).any(1))[0].max(); s.over(a, cx - x, by - b)
    def beam(s, x0, y0, x1, y1, t=5, v=.62):
        """тёсаный брус"""
        L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L * t, (x1 - x0) / L * t; s.face((x0 - nx / 2, y0 - ny / 2), (x1 - x0, y1 - y0), (nx, ny), 'wood', v, 'x', int(x0), edge=.4)
    def shed(s, x, y, w, h, rh, C='slate', tex='tile', back=.10, dep=20, seed=3):
        """навес на столбах: тёмная глубина, скат крыши к зрителю"""
        s.face((x + 5, y - dep * .5), (w - 10, 0), (0, -h + 4), 'wood', back + .12, 'plank', seed, sz=(8, 6)); return lambda: (s.face((x - 7, y - h + 5), (w + 14, 0), (9, -rh), C, .56, tex, seed, sz=(9, 6), clip=lambda u, v: (u > v * .02) & (u < 1 - v * .10)), s.beam(x - 7, y - h + 6, x + w + 7, y - h + 6, 4, .74), [s.beam(q, y + 2, q, y - h + 5, 6, .66 - k * .08) for k, q in enumerate((x, x + w))])
    def crate(s, x, y, w, h, C='wood'): s.face((x, y), (w, 0), (0, -h), C, .60, 'plank', int(x), sz=(max(3, w / 3), 6)); s.face((x + w, y), (5, -3), (0, -h), C, .36, 'x', 2); s.face((x, y - h), (w, 0), (5, -3), C, .80, 'x', 3)
    def barrel(s, x, y, r=6, h=14, C='wood', full=None):
        s.tower(x, y, r, h, C, int(x), None, brick=(99, 3)); [s.flat((np.abs(s.X - x) <= r) & (np.abs(s.Y - y + h * k - np.sqrt(np.clip(1 - ((s.X - x) / r) ** 2, 0, 1)) * r * .36) < .9), P['iron'][4]) for k in (.2, .78)]; s.stamp(((s.X - x) / r) ** 2 + ((s.Y - y + h) / (r * .38)) ** 2 <= 1, np.full(s.X.shape, .7), C)
        if full: s.flat(((s.X - x) / (r - 1.4)) ** 2 + ((s.Y - y + h) / (r * .26)) ** 2 <= 1, full)
    def smoke(s, x, y, n=5, k=1.):
        for i in range(n): r = (3 + i * 1.7) * k; s.flat((np.hypot(s.X - x - i * 3.2 * k - math.sin(i * 2) * 2, s.Y - y + i * 7 * k) + (h_(np.floor(s.X / 2), np.floor(s.Y / 2)) - .5) * 3 < r) & (s.a < 40), (70 + i * 9, 70 + i * 9, 80 + i * 9), .62 - i * .10)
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
    """череп великана лицом к зрителю. Левая и правая половины — точное отражение, зубы нарезаны по целым пикселям"""
    x = round(x); q2 = (-1, 1)
    if horns: [b.rod([(x + q * 9 * k, y - 6 * k), (x + q * 19 * k, y - 9 * k), (x + q * 24 * k, y - 20 * k), (x + q * 19 * k, y - 29 * k)], 4.4 * k, .8, z - 4) for q in q2]
    b.egg(x, y - 3 * k, 12 * k, 11 * k, 11 * k, z); b.egg(x, y + 7 * k, 6.8 * k, 5.4 * k, 9 * k, z)
    for q in q2: b.egg(x + q * 7.6 * k, y + 3.4 * k, 3.8 * k, 2.9 * k, 9 * k, z + .4); b.rod([(x + q * 1.6 * k, y - 3. * k), (x + q * 5.4 * k, y - 4.8 * k), (x + q * 9.4 * k, y - 3.6 * k)], 1.9 * k, 1.5 * k, z + 8 * k)
    w = max(1, round(2.05 * k)); h = max(2, round(4.2 * k)); t = round(y + 10.6 * k); a = (4 * w + 3) / 2; X, Y = b.X - x, b.Y; one = np.ones_like(X)      # четыре одинаковых зуба, между ними тёмный зазор
    gum = (np.abs(X) < a) & (Y >= t - 1) & (Y < t + h - 1); b.put(z + 13 * k * one, 0 * X, .5 * one, .8 * one, gum); b.dark[gum & (b.z == z + 13 * k)] = .93
    for i in range(4):
        u = X - (-a + .5 + i * (w + 1)) - (w - 1) / 2; m = (np.abs(u) < w / 2) & (Y >= t - 1) & (Y < t + h); m &= ~((np.abs(u) > w / 2 - 1) & (Y > t + h - 1.5)) | (w < 3); v = np.clip(u / (w * .5 + .6), -1, 1); b.dark[m] = 0; b.put(z + 14 * k * one, v * .8, (Y - t) / h * .5 - .2, np.sqrt(1 - .64 * v * v), m, -.06)
    for q in q2: b.hole(x + q * 4.8 * k, y + .4 * k, 3.1 * k, 2.7 * k, q * .28); b.hole(x + q * 11.2 * k, y - .4 * k, 1.6 * k, 3 * k, 0, .30)
    if k >= .9: [b.hole(x + q * 1.1 * k, y + 5.3 * k, .8 * k, 1.9 * k, q * -.34) for q in q2]; b.crack(x + 5 * k, y - 12 * k, 1.8, int(6 * k))
    else: b.hole(x, y + 5.2 * k, 1.3 * k, 1.7 * k)
def longbone(b, x0, y0, x1, y1, r=1.8, z=0):
    """кость с двумя головками на каждом конце, посередине тоньше"""
    L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; b.rod([(x0, y0), (mx, my)], r * 1.05, r * .74, z); b.rod([(mx, my), (x1, y1)], r * .74, r * 1.05, z)
    for x, y, d in ((x0, y0, -1), (x1, y1, 1)): [b.egg(x + q * nx * r * .95 + d * (x1 - x0) / L * r * .4, y + q * ny * r * .95 + d * (y1 - y0) / L * r * .4, r * 1.2, r * 1.15, None, z + .5) for q in (-1, 1)]


# ================================================================ места. Каждое отдаёт (картинка, точка опоры x, y, огни)
def gates(open_=0):
    """Врата великанов: две башни, стена, железные створы в рунах, над ними рогатый череп. open_: створы распахнуты, сквозь арку видно дорогу"""
    s = B(250, 210); g = 178; s.plate(125, g, 118, 26, 1)
    for k in (-1, 1): s.tower(125 + k * 84, g - 14, 17, 92, 'basalt', 4 + k, 'cone', 'slate', 40, win=((-.3 * k, 30, 5, 10),), snow=1)
    s.face((52, g + 2), (146, 0), (0, -84), 'basalt', .54, 'brick', 3, sz=(15, 9))
    for i in range(9): s.block(60 + i * 16.4, g - 80, 11, 11, 'basalt', .6, 1)
    s.door(125, g + 3, 60, 66, 'iron', frame='stone'); X, Y = s.X, s.Y
    if not open_:
        s.flat((np.abs(X - 125) < 1.2) & (Y < g + 2) & (Y > g - 62), INK); [s.flat((np.hypot(X - 125 - k * 15, (Y - g + 26 + j * 17)) < 5.4) & (np.hypot(X - 125 - k * 15, (Y - g + 26 + j * 17)) > 3.6), (110, 226, 236)) for k in (-1, 1) for j in (0, 1)]; s.glow.append((125, g - 32, 52, -.8))
    for k in (-1, 1): s.tower(125 + k * 58, g + 6, 20, 104, 'basalt', 8 + k, 'flat', win=((-.5 * k, 26, 6, 12), (.35 * k, 56, 6, 12)), snow=1, brick=(8, 13)); s.banner(125 + k * 58 - 8, g - 58, 16, 34, 'red', k)
    s.body(lambda b: frontskull(b, 125, g - 78, 2., 1), soot=.2); s.glow += [(115, g - 77, 13, 1), (135, g - 77, 13, 1)]; [s.flat(np.hypot(X - x, Y - g + 77) < 2.3, (255, 150, 60)) for x in (115, 135)]
    if open_:
        u = np.abs(X - 125); arch = (u < 29) & (Y <= g + 3) & (Y >= g + 3 - 66 + (u / 30) ** 2.4 * 25); teeth = s.a * 0; hole = arch & (Y > g - 47 + (u > 13) * -9) & (u < 29); inn = hole & (u < 20)
        for k in (-1, 1):      # створы ушли внутрь
            m = hole & (np.sign(X - 125) == k) & (u >= 18); s.stamp(m, .40 - k * .14 - (np.floor(Y / 11) % 2) * .06 - (u < 20) * .2, 'iron')
        s.a[inn] = 0; m = hole & (u < 18) & (Y < g - 38); s.flat(m, (16, 14, 24)); s.flat(hole & (u < 18) & (Y >= g - 38) & (Y < g - 31) & ((X.astype(int) + Y.astype(int)) % 2 == 0), (16, 14, 24)); s.glow.append((125, g - 24, 34, .6))
    for k in (-1, 1): s.brazier(125 + k * 40, g + 15, 18, 1.2); s.body(lambda b: b.rod([(125 + k * 92, g + 14), (125 + k * 104, g - 12), (125 + k * 98, g - 38), (125 + k * 84, g - 52)], 5.6, 1.4), soot=.3)
    return s, 125, g + 8
def gates_side(k=1, open_=0, part='all'):
    """Те же врата вполоборота: дорога идёт сквозь них вбок. k=1 — лицом влево, k=-1 — лицом вправо.
    part: back — дальняя башня и створы (за героем), front — ближняя башня со сводом (перед героем)"""
    s = B(330, 340); cx, g = 165, 238; F = (cx - k * 68, g - 46); N = (cx + k * 68, g + 46); pu = (N[0] - F[0], N[1] - F[1]); H = 88; X, Y = s.X, s.Y; lit = .60 if k > 0 else .44
    back, front = part != 'front', part != 'back'; on = lambda u: (F[0] + pu[0] * u, F[1] + pu[1] * u); hole = lambda u, v, g_=0: (np.abs(u - .5) < .235 + g_) & (v * H < 66 + g_ * 90 - (np.abs(u - .5) / .235) ** 2.4 * 22)
    if back:
        s.plate(cx, g, 104, 52, 1); q = on(-.38); s.face(q, (F[0] - q[0], F[1] - q[1]), (0, -62), 'basalt', lit, 'brick', 8, sz=(15, 9)); s.tower(q[0], q[1], 16, 92, 'basalt', 5, 'cone', 'slate', 40, win=((-.3, 30, 5, 10), (.5, 54, 5, 10)), snow=1)
        s.face(F, pu, (0, -H), 'basalt', lit, 'brick', 3, lambda u, v: (u < .5) & ~hole(u, v), (15, 9)); a = on(.265)      # дальняя половина стены и косяк
        if open_:
            s.face((a[0], a[1]), (k * 34, -3), (0, -58), 'stone', lit - .22, 'brick', 4, sz=(10, 8)); s.face((a[0] + k * 5, a[1] + 4), (k * 30, 2), (0, -52), 'iron', .52, 'plank', 5, sz=(8, 9))
            for j in (.25, .7): s.flat((np.abs(Y - (a[1] + 4 - 52 * j + (X - a[0] - k * 5) * k * .07)) < 1.5) & ((X - a[0]) * k > 5) & ((X - a[0]) * k < 34), P['iron'][5])
            s.glow.append((cx + k * 8, g - 26, 34, .6))
        else:
            u, v, m = s.face(F, pu, (0, -H), 'iron', .46, 'plank', 6, lambda u, v: hole(u, v), (9, 9)); s.flat(m & (np.abs(u - .5) < .012), INK)
            for w in (.37, .63):
                for h in (.24, .48): r = np.hypot((u - w) * math.hypot(*pu) * .92, (v - h) * H); s.flat(m & (r < 5.4) & (r > 3.5), (110, 226, 236))
            s.glow.append((cx, g - 32, 52, -.8))
        for i in range(5): q = on(.03 + i * .105); s.block(q[0], q[1] - H + 3, 11, 11, 'basalt', lit + .06, 1)
        s.tower(F[0], F[1], 20, 106, 'basalt', 9, 'flat', win=((-.5 * k, 28, 6, 12), (.3 * k, 58, 6, 12)), snow=1, brick=(8, 13)); s.banner(F[0] - 8, F[1] - 60, 16, 34, 'red', 1); q = on(.2); s.brazier(q[0] - k * 26, q[1] + 14, 17, 1.2)
    if front:
        s.face(F, pu, (0, -H), 'basalt', lit, 'brick', 3, lambda u, v: ((u >= .5) | (v * H > 40)) & (u > .2) & ~hole(u, v), (15, 9)); u, v, m = s.face(F, pu, (0, -H), 'stone', lit + .08, 'stone', 3, lambda u, v: hole(u, v, .045) & ~hole(u, v) & ((u > .5) | (v * H > 38)))
        for i in range(4, 10): q = on(.03 + i * .105); s.block(q[0], q[1] - H + 3, 11, 11, 'basalt', lit + .06, 1)
        s.body(lambda z: frontskull(z, cx, g - 100, 1.5, 1), soot=.2); [s.flat(np.hypot(X - cx - q * 7, Y - g + 99) < 1.9, (255, 150, 60)) for q in (-1, 1)]; s.glow += [(cx - 8, g - 96, 12, 1), (cx + 8, g - 96, 12, 1)]
        q = on(1.36); s.face(N, (q[0] - N[0], q[1] - N[1]), (0, -62), 'basalt', lit, 'brick', 8, sz=(15, 9)); s.tower(q[0], q[1] - 2, 16, 88, 'basalt', 3, 'cone', 'slate', 38, win=((-.5, 30, 5, 10), (.3, 52, 5, 10)), snow=1)
        s.tower(N[0], N[1], 21, 110, 'basalt', 7, 'flat', win=((-.5 * k, 28, 6, 12), (.35 * k, 62, 6, 12)), snow=1, brick=(8, 13)); s.banner(N[0] - 8, N[1] - 62, 16, 36, 'red', -1); q = on(.79); s.brazier(q[0] - k * 28, q[1] + 12, 17, 1.2)
    return s, cx, g + (50 if part == "front" else 8)
def castle(kind=0):
    """крепость: 0 — чёрный замок с красными крышами, 1 — ледяная"""
    C, R, rc = (('basalt', 'red', 1), ('ice', 'slate', 1), ('stone', 'purple', 1))[kind]; hue = kind; kind = int(kind == 1); s = B(250, 290); g = 246; s.plate(125, g, 112, 32, kind)
    s.tower(125, g - 40, 30, 120, C, 5, 'cone', R, 62, win=((-.6, 24, 7, 14), (.1, 24, 7, 14), (.7, 24, 7, 14), (-.2, 58, 7, 14)), snow=1, brick=(8, 13))
    for k, h in ((-1, 104), (1, 88)): s.tower(125 + k * 44, g - 30, 17, h, C, 7 + k, 'cone', R, 46, win=((-.3, 22, 5, 11), (.5, 46, 5, 11)), snow=1)
    s.face((70, g - 4), (110, 0), (0, -58), C, .56, 'brick', 3, sz=(14, 8)); [s.block(76 + i * 15, g - 60, 9, 9, C, .62, 1) for i in range(8)]
    s.face((44, g - 24), (40, 22), (0, -50), C, .62, 'brick', 4, sz=(14, 8)); s.face((166, g - 2), (42, -22), (0, -50), C, .36, 'brick', 5, sz=(14, 8)); [s.block(49 + i * 12, g - 72 + i * 6.6, 8, 8, C, .66, 1) for i in range(4)]; [s.block(172 + i * 11, g - 54 - i * 5.6, 8, 8, C, .44, 1) for i in range(4)]
    for k, h in ((-1, 82), (1, 76)): s.tower(125 + k * 84, g - 16, 19, h, C, 12 + k, 'cone' if k < 0 else 'flat', R, 44, win=((-.4, 24, 6, 11), (.5, 24, 6, 11)), snow=1)
    s.face((98, g + 8), (54, 0), (0, -58), C, .60, 'brick', 6, sz=(13, 8)); [s.block(102 + i * 11.5, g - 47, 8, 8, C, .66, 1) for i in range(5)]; s.door(125, g + 9, 30, 40, bars=True, frame='stone'); s.body(lambda b: frontskull(b, 125, g - 41, .95, 1), soot=.15)
    for k in (-1, 1): s.tower(125 + k * 44, g + 6, 14, 58, C, 15 + k, 'flat', win=((-.4, 20, 5, 10), (.6, 20, 5, 10)), snow=1); s.brazier(125 + k * 24, g + 18, 15); s.banner(125 + k * 44 - 6, g - 26, 12, 24, ('red', 'slate', 'purple')[hue], k)
    if kind: s.body(lambda b: [b.rod([(x, g + 18), (x + d, g + 18 - h)], r, .8) for x, d, h, r in ((26, -6, 40, 6), (36, 4, 26, 5), (220, 8, 44, 6), (208, -3, 28, 5), (232, 5, 22, 4))], 'ice', .1)
    return s, 125, g + 14
def throne(open_=0):
    """Трон Вожака: крыльцо в скале, рёбра-арка, каменный трон с рогатым черепом"""
    s = B(270, 260); g = 214; s.plate(135, g, 124, 30, 1); X, Y = s.X, s.Y
    s.rock(135, g + 2, 206, 150, 41, .42, 0, ((-.36, .0, .56), (-.16, -.06, .86), (.04, -.08, 1.), (.2, -.03, .82), (.37, .02, .52)))      # скала за троном
    for x, w, h, sd in ():
        t = np.clip((Y - g + h + 12) / h, 0, 1); e = w * .5 * t ** .8 * (1 + .10 * h_(np.floor(Y / 6), sd)); m = (np.abs(X - x + 2 * np.sin(Y * .12 + sd)) <= e) & (Y <= g - 8) & (Y >= g - h - 12); u = (X - x) / np.maximum(e, 1); q = np.floor((X + Y * .6) / 9); v = .58 - u * .26 + (h_(q, np.floor(Y / 13), sd) - .5) * .24; s.stamp(m, v, 'basalt'); s.stamp(m & (u < .35) & (t < .5 + .12 * np.sin(X * .6)) & (h_(q, sd) > .34), v + .3, 'snow', .8)
    s.steps(135, g + 14, 190, 6, 'stone', 7, .88); b = g - 28
    for k in (-1, 1): s.tower(135 + k * 72, b + 12, 13, 74, 'basalt', 20 + k, 'flat', snow=1); s.fire(135 + k * 72, b - 62, 20, 30); s.banner(135 + k * 72 - 8, b - 46, 16, 46, 'red', k)
    s.body(lambda q: [q.rod([(135 + k * (46 - i * 4), b + 4), (135 + k * (58 - i * 5), b - 44 - i * 6), (135 + k * (40 - i * 5), b - 88 - i * 9), (135 + k * 12, b - 108 - i * 9)], 5.4, 1.4, -i * 3, i * .12) for k in (-1, 1) for i in (1, 0)], soot=.3)
    s.face((104, b), (62, 0), (0, -92), 'stone', .60, 'brick', 9, lambda u, v: v < .72 + .28 * (1 - np.abs(2 * u - 1) ** 1.5), sz=(16, 10)); s.face((114, b - 26), (42, 0), (0, -54), 'black', .42, 'fur', 2, lambda u, v: v < .8 + .2 * (1 - np.abs(2 * u - 1) ** 2))
    for k in (-1, 1): s.face((135 + k * 26 - 9, b + 2), (18, 0), (0, -36), 'stone', .66 - k * .1, 'brick', 11, sz=(12, 9)); s.body(lambda q: frontskull(q, 135 + k * 26, b - 36, .8), soot=.1)
    s.face((118, b + 1), (34, 0), (0, -26), 'red', .56, 'fur', 5); s.body(lambda q: frontskull(q, 135, b - 96, 1.9, 1), soot=.12); s.glow += [(126, b - 95, 14, 1), (144, b - 95, 14, 1)]; [s.flat(np.hypot(X - x, Y - b + 94) < 2.2, (255, 150, 60)) for x in (126, 144)]
    for k in (-1, 1): s.brazier(135 + k * 100, g + 14, 22, 1.4)
    if open_:      # Вожак повержен: трон раскололся, за ним сквозной проход через гору, видно свет с той стороны
        u = np.abs(X - 135); arch = (u < 25) & (Y < b + 2) & (Y > b - 70 + (u / 25) ** 2.2 * 24); hole = (u < 17) & (Y < b + 2) & (Y > b - 58 + (u / 17) ** 2.2 * 18)
        s.stamp(arch, .30 + h_(np.floor(X / 5), np.floor(Y / 6), 3) * .22 - (X - 135) * .006, 'basalt'); s.a[hole] = 0; s.glow.append((135, b - 26, 30, 0))
        for x, y, w, h, q in ((92, g + 6, 17, 13, 4), (108, g + 14, 11, 8, 5), (172, g + 10, 19, 12, 6), (160, g + 17, 9, 7, 7)): s.block(x, y - h, w, h, 'stone', .62, 1)      # обломки трона
        for k in (-1, 1):      # порванные цепи
            for i in range(5): r = np.hypot(X - 135 - k * (30 + i * 6), (Y - g - 4 - i * 2.4 + (i % 2)) * 1.5); s.flat((r < 3.8) & (r > 1.9), P['iron'][5 - i % 2])
    return s, 135, g + 18
def olymp():
    """Лестница на Олимп: мраморные ступени уходят в облака, по сторонам колонны с огнём, верх лестницы не виден"""
    s = B(230, 260); g = 222; cx = 115; s.plate(cx, g, 100, 24, 1); X, Y = s.X, s.Y
    M = pal('1e2434 3c4458 626c84 8c96aa b0b8c4 d0d4d6 ece8dc'); P['marble'] = M
    n = 22
    for i in range(n):
        q = 112 * .955 ** i; y = g + 10 - i * 6.6 + i * i * .035; m = (np.abs(X - cx) <= q / 2) & (Y <= y) & (Y >= y - 7); lit = i / n
        s.stamp(m, .40 + lit * .28 - (X - cx) / q * .22 - ((X - cx + i * 11) % 23 < 1) * .1, 'marble'); s.flat(m & (Y <= y - 4.6), M[6] if lit > .4 else M[5]); s.flat(m & (np.abs(X - cx) < q * .17), (150 + lit * 40, 116 + lit * 40, 44 + lit * 20), .55)
    for k in (-1, 1):
        for j, (dx, by, h, r) in enumerate(((46, g - 62, 74, 6), (64, g + 4, 96, 9))):
            x = cx + k * dx; s.tower(x, by, r, h, 'marble', 5 + j, None, brick=(99, 3)); s.face((x - r - 3, by - h + 2), (2 * r + 6, 0), (0, -6), 'marble', .72, 'x', 1); s.face((x - r - 4, by + 5), (2 * r + 8, 0), (0, -6), 'marble', .60, 'x', 1)
            s.stamp((((X - x) / (r + 2)) ** 2 + ((Y - by + h + 7) / 4) ** 2 <= 1), np.full(X.shape, .6), 'gold'); s.fire(x, by - h - 7, r * 1.9, r * 2.6)
    C2 = ((115, 60, 24), (84, 66, 20), (146, 66, 20), (58, 78, 17), (172, 78, 17), (38, 90, 12), (192, 90, 12), (115, 80, 17), (76, 88, 13), (154, 88, 13), (97, 90, 12), (133, 90, 12))      # облака закрывают верх лестницы
    s.body(lambda b: [b.egg(x, y, r * 1.12, r * .86, r, i * .9 - r * .2) for i, (x, y, r) in enumerate(C2)], pal('6a7e98 8ca2b8 a8bcce bfd0de d2e0ea e2ecf2 eef6f8 fafefe'), .22)
    s.glow += [(cx, 58, 46, 1)]; return s, cx, g + 14
def forge():
    """Кузня титанов: каменный горн с трубой, под навесом наковальня в рост человека, молот, готовые мечи и щит"""
    s = B(236, 216); g = 184; s.plate(116, g - 2, 104, 26); X, Y = s.X, s.Y
    roof = s.shed(104, g - 8, 98, 52, 30, 'slate', 'tile', .06, 26, 5)
    for i, (x, h) in enumerate(((132, 26), (146, 30), (160, 26))): s.flat((np.abs(X - x) < 2.2) & (Y < g - 26) & (Y > g - 26 - h), P['iron'][5]); s.flat((np.abs(X - x + .8) < .8) & (Y < g - 27) & (Y > g - 24 - h), P['iron'][6]); s.flat((np.abs(X - x) < 5.4) & (np.abs(Y - g + 28 + 0) < 1.6), P['gold'][4]); s.flat((np.abs(X - x) < 1.3) & (Y < g - 21) & (Y > g - 28), P['wood'][4])
    s.stamp(np.hypot(X - 182, Y - g + 36) < 12, .62 - (X - 182 + Y - g + 36) * .018, 'red'); s.flat((np.hypot(X - 182, Y - g + 36) < 12) & (np.hypot(X - 182, Y - g + 36) > 9.6), P['iron'][4]); s.flat(np.hypot(X - 181, Y - g + 35) < 3.4, P['iron'][5])
    roof()
    # горн: широкое основание, сужается к трубе
    s.face((22, g + 1), (68, 0), (0, -62), 'basalt', .60, 'brick', 4, sz=(14, 9)); s.face((90, g + 1), (18, -10), (0, -62), 'basalt', .32, 'brick', 5, sz=(12, 9)); s.face((18, g - 60), (76, 0), (0, -7), 'stone', .74, 'brick', 6, sz=(16, 7)); s.face((94, g - 60), (20, -11), (0, -7), 'stone', .40, 'x', 6); s.face((18, g - 67), (76, 0), (20, -11), 'stone', .84, 'x', 7)
    s.face((24, g - 67), (66, 0), (0, -30), 'basalt', .56, 'brick', 7, clip=lambda u, v: np.abs(u - .5) < .5 - v * .20, sz=(13, 8)); s.face((36, g - 95), (40, 0), (0, -54), 'basalt', .58, 'brick', 8, sz=(12, 8)); s.face((76, g - 95), (12, -7), (0, -54), 'basalt', .30, 'brick', 9, sz=(10, 8)); s.face((32, g - 147), (48, 0), (0, -8), 'stone', .72, 'brick', 3, sz=(12, 8)); s.face((80, g - 147), (14, -8), (0, -8), 'stone', .40, 'x', 3); s.face((32, g - 155), (48, 0), (14, -8), 'stone', .86, 'x', 4); s.face((41, g - 156.5), (36, 0), (8, -5), 'black', .12, 'x', 4); s.fire(62, g - 157, 26, 22)
    s.door(56, g + 2, 44, 46, lit=True); s.fire(56, g + 1, 30, 30); s.body(lambda b: frontskull(b, 56, g - 62, .72, 1), 'iron', .1)
    # наковальня на пне, на ней раскалённый клинок, рядом молот
    s.tower(136, g + 14, 13, 13, 'wood', 6, None, brick=(99, 4)); s.stamp(((X - 136) / 13) ** 2 + ((Y - g - 1) / 4.6) ** 2 <= 1, .78 - np.hypot(X - 136, (Y - g - 1) * 2.6) % 4 * .07, 'wood')
    s.face((127, g + 1), (18, 0), (0, -5), 'iron', .40, 'x', 1); s.face((131, g - 4), (10, 0), (0, -6), 'iron', .34, 'x', 1); s.face((120, g - 9), (34, 0), (0, -9), 'iron', .58, 'x', 1); s.face((120, g - 18), (34, 0), (3, -3), 'iron', .86, 'x', 1); s.stamp((X < 120) & (X > 104) & (np.abs(Y - g + 15 - (120 - X) * -.12) < (X - 104) / 16 * 4.2), .74 - (Y - g + 18) * .05, 'iron')
    s.flat((np.abs(Y - g + 22) < 1.6) & (X > 122) & (X < 152), (255, 150, 60)); s.flat((np.abs(Y - g + 22.6) < .8) & (X > 124) & (X < 144), (255, 226, 150)); s.glow.append((138, g - 20, 20, 1))
    s.beam(170, g + 14, 178, g - 20, 4, .7); s.face((165, g - 18), (27, 5), (2, -14), 'iron', .66, 'x', 4); s.face((192, g - 13), (5, -3), (2, -14), 'iron', .34, 'x', 4)
    s.barrel(204, g + 8, 9, 19, 'wood', (62, 104, 128)); s.smoke(64, g - 172, 4, 1.); return s, 116, g + 10
def longhouse(big=1, seed=1, roof='fur', wall='wood'):
    """дом великана: сруб на камнях, крыша из шкур, бивни вместо коньков"""
    k = 1 if big else .72; w, d, h, r = 58 * k, 56 * k, 32 * k, 40 * k; s = B(int(130 * k + 26), int(130 * k + 24)); g = s.h - 28; x = 20 * k; s.plate(s.w / 2 - 2, g - 2, s.w / 2 - 9, 19 * k)
    s.face((x + w, g), (d * .74, d * -.42), (0, -8 * k), 'stone', .4, 'brick', 2); ap = s.house(x, g, w, d, h, r, wall, roof, 'fur', seed, 'plank', 7 * k); s.face((x, g), (w, 0), (0, -8 * k), 'stone', .62, 'brick', 3); s.door(x + w / 2, g + 1, 20 * k, 28 * k, lit=True, frame='wood'); [s.window(x + w + d * .74 * t, g - 12 * k - d * .42 * t, 6 * k, 10 * k) for t in (.35, .72)]
    s.body(lambda b: (b.rod([(ap[0], ap[1] + 5), (ap[0] - 13 * k, ap[1] - 8 * k), (ap[0] - 11 * k, ap[1] - 24 * k)], 3.6 * k, .8), b.rod([(ap[0], ap[1] + 5), (ap[0] + 13 * k, ap[1] - 10 * k), (ap[0] + 14 * k, ap[1] - 26 * k)], 3.6 * k, .8), frontskull(b, x + w / 2, g - 45 * k, .74 * k) if big else None), soot=.1)
    return s, s.w // 2, g + 6
def tower_(kind=0):
    """0 — сторожевая башня: наверху сигнальный огонь под крышей на столбах; 1 — башня звездочёта: купол с прорезью и медная труба"""
    s = B(138, 236); g = 204; s.plate(62, g, 54, 18, kind); C = ('stone', 'basalt')[kind]; X, Y = s.X, s.Y; t = g - 108
    s.tower(62, g - 2, 21, 104, C, 6, 'flat', None, 0, .86, win=((-.4, 24, 6, 13), (.4, 52, 6, 13)), snow=1, brick=(8, 12)); s.door(62, g + 6, 20, 26, frame='stone')
    if not kind: [s.beam(62 + k * 15, t - 4, 62 + k * 15, t - 34, 4, .6) for k in (-1, 1)]; s.fire(62, t - 2, 26, 32); [s.beam(62 + k * 22, t + 6, 62 + k * 20, t - 32, 4.6, .7) for k in (-1, 1)]; s.cone(62, t - 30, 32, 28, 'red', 4, 1); s.banner(54, g - 72, 16, 34); s.crate(88, g + 8, 13, 10); s.barrel(30, g + 8, 7, 14)
    else:
        u = (X - 62) / 27; q = np.sqrt(np.clip(1 - u * u, 0, 1)); m = (np.abs(u) <= 1) & (Y <= t + 3 + q * 7) & (Y >= t - q * 35); an = np.arcsin(np.clip(u, -1, 1)); s.stamp(m, .18 + .6 * np.clip(np.cos(an + .7), 0, 1) + (t - Y) / 160 - (np.abs((an * 3.2) % 1) < .08) * .16, 'purple'); s.flat(m & (np.abs(Y - t - 4 - q * 7) < 1.8), P['gold'][4])
        slit = lambda w: (np.abs(X - 66 - (t - 2 - Y) * .10) < w) & (Y < t - 3) & (Y > t - 33); s.stamp(m & slit(11.5), .72 - (X - 66) * .02, 'gold', .5); s.flat(m & slit(9), (17, 13, 28))      # створки купола раздвинуты
        [s.flat((np.abs(X - x) < .9) & (np.abs(Y - y) < 3.2) | (np.abs(Y - y) < .9) & (np.abs(X - x) < 3.2), (240, 214, 130)) for x, y in ((46, t - 14), (84, t - 5), (52, t - 25))]
        c = math.sqrt(.5); al = (X - 64) * c - (Y - t + 12) * c; ac = (X - 64) * c + (Y - t + 12) * c      # вдоль трубы и поперёк
        def tube(a0, a1, r0, C='gold', r1=None): rr = r0 + ((r1 or r0) - r0) * np.clip((al - a0) / (a1 - a0), 0, 1); v = ac / rr; s.stamp((al >= a0) & (al <= a1) & (np.abs(v) <= 1), .16 + .66 * np.clip(np.cos(np.arcsin(np.clip(v, -1, 1)) + .6), 0, 1), C)
        tube(-3, 24, 5.4); tube(22, 26, 7, 'iron'); tube(26, 46, 6.6); tube(44, 48, 8.2, 'iron'); tube(48, 58, 7.6, 'gold', 9.4); tube(57, 60, 10.2)
        e = (ac / 8.6) ** 2 + ((al - 60) / 3.4) ** 2; s.stamp((ac / 10.2) ** 2 + ((al - 60) / 4.4) ** 2 <= 1, .78 - ac * .03, 'gold'); s.flat(e <= 1, (36, 70, 118)); s.flat((e <= 1) & (ac < 1), (78, 140, 190)); s.flat(((ac + 3.4) / 2.6) ** 2 + ((al - 60) / 1.5) ** 2 <= 1, (214, 242, 250))
        s.beam(70, t + 2, 78, t - 22, 3, .6)
        s.house(74, g + 2, 28, 18, 22, 16, C, 'purple', seed=3, over=4); s.window(88, g - 6, 7, 10)
    s.brazier(36 + kind * 0, g + 11, 14); return s, 62, g + 8
def kettle():
    """Великий котёл: харчевня великанов. Позади дом с кружкой на вывеске, впереди пузатый котёл на камнях, черпак, столы"""
    s = B(214, 186); g = 150; s.plate(106, g - 2, 98, 28); X, Y = s.X, s.Y
    s.house(26, g - 20, 64, 74, 38, 40, 'wood', 'fur', 'fur', 4, 'plank', 9); s.face((26, g - 20), (64, 0), (0, -8), 'stone', .60, 'brick', 3); s.face((90, g - 20), (55, -31), (0, -8), 'stone', .36, 'brick', 2); s.door(46, g - 19, 22, 32, lit=True, frame='wood'); [s.window(x, g - 38 - (x - 100) * .42, 8, 13) for x in (106, 128)]; s.window(74, g - 34, 9, 12)
    s.body(lambda b: [b.rod([(58, g - 96), (58 + q * 13, g - 110), (58 + q * 13, g - 128)], 3.6, .8) for q in (-1, 1)], soot=.1); s.face((108, g - 82), (13, 0), (0, -34), 'stone', .62, 'brick', 4, sz=(8, 6)); s.face((121, g - 82), (7, -4), (0, -34), 'stone', .36, 'brick', 4, sz=(8, 6)); s.face((106, g - 115), (17, 0), (0, -4), 'stone', .76, 'x', 4); s.face((123, g - 115), (8, -5), (0, -4), 'stone', .42, 'x', 4); s.face((106, g - 119), (17, 0), (8, -5), 'black', .3, 'x', 4); s.smoke(118, g - 126, 4, .8)
    s.beam(16, g + 6, 16, g - 58, 5, .66); s.beam(14, g - 55, 40, g - 55, 4, .7); s.face((20, g - 33), (20, 0), (0, -18), 'wood', .5, 'plank', 2); s.flat((np.abs(X - 28.5) < 4.5) & (np.abs(Y - g + 41) < 5.5), P['gold'][4]); s.flat((np.abs(X - 28.5) < 4.5) & (np.abs(Y - g + 46) < 2), (240, 232, 206)); s.flat((np.hypot(X - 34, Y - g + 41) < 4) & (np.hypot(X - 34, Y - g + 41) > 2.2) & (X > 33), P['gold'][4])      # вывеска: кружка
    # котёл
    cx, cy = 142, g - 24; [s.fire(cx + x, g + 9, 20, h) for x, h in ((-18, 24), (0, 30), (18, 24))]
    for x in (-27, 27, 0): s.tower(cx + x, g + 11 - (8 if not x else 0), 7, 15, 'stone', int(x) + 40, None, brick=(7, 8)) if x else None
    s.beam(cx - 20, g + 10, cx + 16, g + 5, 5, .5); s.beam(cx - 14, g + 5, cx + 22, g + 10, 5, .6)
    u = (X - cx) / 36; w = (Y - cy) / 24; an = np.arcsin(np.clip(u, -1, 1)); m = (u ** 2 + (w * np.where(w < 0, 1.15, 1)) ** 2 <= 1) & (Y > cy - 20); s.stamp(m, .20 + .56 * np.clip(np.cos(an + .75), 0, 1) - np.clip(w, 0, 1) * .16 + (np.abs(w + .1) < .05) * .16, 'iron'); [s.flat(np.hypot(X - cx - x, Y - cy + 2) < 1.6, P['iron'][5]) for x in (-28, -15, 0, 15, 28)]
    s.stamp((u / .92) ** 2 + ((Y - cy + 20) / 9.5) ** 2 <= 1, .84 - u * .26, 'iron'); s.flat((u / .82) ** 2 + ((Y - cy + 20) / 7) ** 2 <= 1, (30, 40, 24)); s.stamp((u / .80) ** 2 + ((Y - cy + 21) / 6) ** 2 <= 1, .56 + mount.smooth(*X.shape, 5, 3) * .22, pal('3c4a1c 566a22 728a2c 90a83a b0c450 cede74 e6f0a0'))
    for x, r in ((-12, 3), (6, 4), (17, 2.4)): s.flat(np.hypot(X - cx - x, (Y - cy + 22) * 1.3) < r, (206, 222, 116)); s.flat(np.hypot(X - cx - x + 1, (Y - cy + 23) * 1.3) < r * .4, (244, 250, 190))
    s.body(lambda b: (b.rod([(cx - 6, cy - 20), (cx - 10, cy - 34)], 2.6, 2.4), b.egg(cx - 12, cy - 36, 3.6, 3), b.egg(cx - 8, cy - 37, 3.6, 3)), soot=.1); s.beam(cx + 10, cy - 22, cx + 32, cy - 62, 4, .74)      # кость и черпак в вареве
    for q in (-1, 1): s.flat((np.hypot(X - cx - q * 37, Y - cy + 6) < 7) & (np.hypot(X - cx - q * 37, Y - cy + 6) > 4.4), P['iron'][5])
    s.glow.append((cx, g + 2, 24, 1)); s.smoke(cx - 4, cy - 32, 5, .9)
    s.crate(48, g + 12, 42, 5); s.crate(50, g + 14, 5, 7); s.crate(80, g + 14, 5, 7); [s.barrel(x, g + 4, 3.4, 7, 'gold') for x in (60, 72)]; s.barrel(196, g + 2, 8, 17); s.barrel(186, g + 9, 8, 17); return s, 106, g + 12
def quarry():
    """Каменоломня: гора с вырубленными уступами, ворот с глыбой, штольня с рельсами и тележкой"""
    s = B(236, 190); g = 154; s.plate(118, g - 2, 106, 26); X, Y = s.X, s.Y; s.rock(114, g + 2, 178, 100, 33, .72, .3, ((-.34, .0, .62), (-.12, -.05, 1.), (.10, -.04, .84), (.32, .02, .60)))
    C = pal('33343c 484a50 62635f 7e7d74 9a978a b5b0a0 d0cab6')      # свежий скол светлее старой скалы
    for x, y, w, h in ((128, -44, 56, 22), (120, -22, 78, 22), (112, 2, 98, 24)):
        s.face((x, g + y), (w, 0), (0, -h), C, .58, 'brick', int(x), sz=(17, 11), clip=lambda u, v, x=x: v < 1 - .16 * (h_(np.floor(u * 7), x) > .7)); s.face((x, g + y - h), (w, 0), (8, -6), C, .86, 'x', int(x) + 1)
    s.door(68, g + 3, 34, 38, lit=False, frame='wood'); s.flat((np.abs(X - 68) < 16) & (Y <= g + 3) & (Y > g - 31 + ((X - 68) / 17) ** 2 * 12), (14, 10, 16)); s.beam(49, g + 4, 49, g - 36, 7, .7); s.beam(87, g + 4, 87, g - 36, 7, .56); s.beam(43, g - 38, 93, g - 38, 8, .76); s.flat(np.hypot(X - 68, Y - g + 24) < 2.4, (255, 190, 90)); s.glow.append((68, g - 22, 26, 1))
    for q in (-1, 1): s.beam(68 + q * 7, g - 2, 68 + q * 12, g + 20, 2, .5)
    for i in range(4): s.beam(56 - i, g + 2 + i * 5.4, 80 + i, g + 2 + i * 5.4, 2.6, .5)
    s.crate(56, g + 12, 24, 12); [s.block(60 + i * 7, g + 3, 8, 7 + i % 2 * 3, 'stone', .7) for i in range(3)]; [s.flat(np.hypot(X - x, Y - g - 13) < 3.4, P['iron'][3]) for x in (60, 77)]
    s.beam(204, g + 8, 204, g - 92, 7, .64); s.beam(210, g - 86, 146, g - 104, 6, .74); s.beam(203, g - 52, 176, g - 92, 4, .52); s.flat((np.abs(X - 152) < 1.1) & (Y > g - 101) & (Y < g - 74), P['fur'][6]); s.face((140, g - 54), (24, 0), (0, -20), C, .74, 'x', 3); s.face((164, g - 54), (8, -5), (0, -20), C, .40, 'x', 3); s.face((140, g - 74), (24, 0), (8, -5), C, .92, 'x', 3)
    for x, y, w, h in ((118, 14, 26, 16), (148, 17, 22, 14), (126, 0, 22, 14), (182, 15, 20, 13)): s.face((x, g + y), (w, 0), (0, -h), C, .64, 'x', x); s.face((x + w, g + y), (8, -5), (0, -h), C, .34, 'x', x); s.face((x, g + y - h), (w, 0), (8, -5), C, .86, 'x', x)
    return s, 118, g + 12
def circle():
    """Круг шаманов: врытые камни-великаны, на двух лежит перекладина, посередине чаша с голубым огнём"""
    s = B(200, 170); g = 118; s.plate(100, g, 92, 36); X, Y = s.X, s.Y; C = mount.ROCK[1:]
    def st(x, y, w, h, i, tip=0.):
        t = np.clip((y - Y) / h, 0, 1); n = mount.smooth(*X.shape, 7, i + 5); e = w * .5 * (1.06 - .22 * t + n * .13); c = x + t * tip + np.sin(t * 4 + i) * 1.2; u = (X - c) / np.maximum(e, 1); m = (np.abs(u) <= 1) & (Y <= y) & (Y >= y - h + n * 4 + np.abs(u) ** 3 * 5); s.flat(((X - x - w * .5) / (w * .9)) ** 2 + ((Y - y) / 4.5) ** 2 <= 1, (8, 10, 18), .5)
        s.stamp(m, .60 - u * .30 + n * .10 + mount.smooth(*X.shape, 3, i) * .06 - (u > .45) * .14 - np.clip(.16 - t, 0, 1) * .9, C); s.flat(m & (t < .2 + n * .12) & (u < .6), (62, 78, 44), .55)
        for k, z in enumerate((.36, .54, .72)):      # знаки выбиты в камне и светятся
            a, b = c - w * .06, y - h * z; q = [(np.abs(X - a) < .9) & (np.abs(Y - b) < 4), (np.abs(Y - b - (X - a) * (1 if (i + k) % 2 else -1)) < 1) & (np.abs(X - a) < 4)][(i + k) % 2] | (np.hypot(X - a - 2, Y - b + 2) < 1.4); s.flat(m & q, (112, 226, 224))
        s.glow.append((x, y - h * .54, 18, -.5))
    st(66, g - 20, 17, 58, 1); st(112, g - 22, 17, 58, 2); s.rock(89, g - 70, 74, 16, 9, None, .2) if 0 else None; n = mount.smooth(*X.shape, 6, 8); m = (np.abs(X - 89) < 37 + n * 2) & (np.abs(Y - g + 82) < 6.5 + n * 1.6); s.stamp(m, .66 - (Y - g + 82) * .045 + n * .10 - (X - 89) * .003, C)
    st(28, g - 6, 16, 48, 3, -3); st(158, g - 10, 16, 52, 4, 3)
    s.stamp((np.abs(X - 98) < 9 + (Y - g) * .3) & (Y <= g + 12) & (Y > g - 2), .56 - (X - 98) * .03, 'basalt'); s.stamp(((X - 98) / 17) ** 2 + ((Y - g + 3) / 7) ** 2 <= 1, .66 - (X - 98) * .018, 'basalt'); s.flat(((X - 98) / 14) ** 2 + ((Y - g + 5) / 4) ** 2 <= 1, (18, 58, 70))
    for k, c in ((1, (24, 92, 104)), (.72, (54, 178, 180)), (.44, (176, 250, 236))): t = np.clip((g - 3 - Y) / (38 * k), 0, 1); s.flat((Y <= g - 3) & (Y >= g - 3 - 38 * k) & (np.abs(X - 98 - np.sin(t * 6) * 3) <= 12 * k * (1 - t) ** .7), c)
    s.glow.append((98, g - 14, 60, -1)); st(44, g + 20, 17, 42, 5, -2); st(150, g + 18, 17, 46, 6, 2); s.body(lambda b: [frontskull(b, x, g + 25, .5) for x in (80, 118)], soot=.1); return s, 100, g + 28
def fallen():
    """Поле павших: хребет дракона, его череп и воткнутые мечи"""
    s = B(230, 130); g = 100; s.plate(115, g, 104, 24); s.over(ribs(1.7)[0], 84, g - 86); s.over(dragonskull()[0], -8, g - 78)
    for x, h, q in ((120, 40, -7), (168, 48, 6), (206, 36, -5), (150, 30, 9)): s.pole(x, g + 14, x + q, g + 14 - h, 2.1, 'iron'); s.pole(x + q * .7 - 6, g + 14 - h * .74, x + q * .7 + 6, g + 14 - h * .74 - 1, 1.6, 'gold')
    s.body(lambda b: [frontskull(b, x, y, .5) for x, y in ((140, g + 12), (188, g + 8))], soot=.2); s.banner(204, g - 44, 14, 26, 'red', 1); return s, 115, g + 14
def pen():
    """Загон мамонтов: изгородь из жердей, внутри стоит мамонт, хлев с сеном, корыто, ворота из бивней"""
    s = B(240, 170); g = 128; s.plate(120, g, 110, 34); X, Y = s.X, s.Y
    def fence(p):
        for (ax, ay), (bx, by) in zip(p, p[1:]): [s.beam(ax, ay - h, bx, by - h, 3.4, .58 + .1 * (h > 12)) for h in (8, 17)]
        for x, y in p: s.pole(x, y + 3, x, y - 24, 3)
    q = lambda a: (120 + math.cos(a) * 104, g + math.sin(a) * 28 - 2); fence([q(math.pi + i * math.pi / 8) for i in range(9)])
    s.house(140, g - 6, 46, 40, 28, 28, 'wood', 'fur', 'fur', 6, 'plank', 7); s.face((147, g - 5), (32, 0), (0, -26), 'black', .3, 'x', 2); s.stamp((((X - 163) / 17) ** 2 + ((Y - g + 5) / 17) ** 2 <= 1) & (Y <= g - 4), .60 - (X - 163) / 60 + (h_(np.floor((X + Y) / 2), np.floor((X - Y) / 5)) - .5) * .3, pal('3a2a10 5a4214 7e6020 a4822e c4a244 dcc064 f0dc90'))
    a = Image.open(Path(__file__).with_name('mammoth') / 'idle64' / 'mamont.png').convert('RGBA'); a = a.crop(a.getchannel('A').point(lambda v: 255 * (v > 200)).getbbox()); k = 1; a = a.resize((round(a.width * k), round(a.height * k)), Image.NEAREST); s.flat(((X - 78) / 38) ** 2 + ((Y - g - 5) / 8) ** 2 <= 1, (8, 9, 14), .5); s.over(a, 70 - a.width / 2, g + 10 - a.height)
    s.crate(100, g - 6, 30, 7); s.face((102, g - 14), (30, 0), (3, -2), (P['moss'] + 0), .8, 'fur', 3)
    fence([q(math.pi - i * math.pi / 8) for i in range(5)]); fence([q(i * math.pi / 8) for i in range(3)][::-1])
    s.body(lambda b: [b.rod([(136 + k * 22, g + 30), (136 + k * 31, g + 6), (136 + k * 24, g - 16), (136 + k * 9, g - 27)], 4.2, 1.1) for k in (-1, 1)], soot=.2); return s, 120, g + 28
def mammoth(s, x, g, k=1.):
    """только знак места: сам боец-мамонт ещё не нарисован"""
    F = pal('140c0c 281814 40261c 5a3826 785034 98704a b89468')
    s.body(lambda b: [b.rod([(x + q * k, g - 16 * k), (x + q * k, g)], 5 * k, 4.6 * k, -4, .12) for q in (-14, 4)], F, .2)
    s.body(lambda b: (b.egg(x - 3 * k, g - 26 * k, 24 * k, 16 * k), b.egg(x + 8 * k, g - 36 * k, 13 * k, 11 * k, 13 * k, 3), [b.rod([(x + q * k, g - 16 * k), (x + q * k, g + 2)], 5.4 * k, 5 * k, 6) for q in (-20, 11)], b.egg(x + 22 * k, g - 34 * k, 11 * k, 12 * k, 12 * k, 8), b.egg(x + 21 * k, g - 45 * k, 7 * k, 5 * k, 8, 8), b.rod([(x + 29 * k, g - 30 * k), (x + 33 * k, g - 14 * k), (x + 30 * k, g - 2), (x + 35 * k, g - 1)], 4.4 * k, 2 * k, 10), b.egg(x + 13 * k, g - 33 * k, 5 * k, 7 * k, 4, 17, 0, .1), b.hole(x + 25 * k, g - 36 * k, 1.5 * k, 1.5 * k)), F, .2)
    s.body(lambda b: [b.rod([(x + a * k, g - 25 * k), (x + (a + 7) * k, g - 12 * k), (x + (a + 18) * k, g - 13 * k), (x + (a + 21) * k, g - 25 * k)], 2.5 * k, .7) for a in (22, 28)], soot=.05)
def cave():
    """Логово людоеда: пещера в горе, у входа клыки и кости, внутри горит огонь"""
    s = B(216, 170); g = 136; s.plate(108, g - 2, 98, 24); X, Y = s.X, s.Y; s.rock(108, g + 2, 166, 92, 27, .80, .4, ((-.34, .04, .50), (-.10, -.05, 1.), (.12, .0, .80), (.33, .04, .46)))
    n = mount.smooth(*X.shape, 7, 4) * .10; e = lambda k: np.sqrt(((X - 104) / (34 * k)) ** 2 + ((Y - g - 2) / (50 * k)) ** 2) + n < 1; low = Y <= g + 4
    s.stamp(e(1.16) & low, .44 - (X - 104) / 90 + n, mount.ROCK[1:]); [s.flat(e(k) & low, c) for k, c in ((1., (12, 9, 16)), (.80, (34, 16, 22)), (.62, (78, 32, 26)), (.42, (140, 62, 32)))]; s.fire(104, g + 2, 24, 26)
    s.body(lambda b: [b.rod([(104 + x, g - 48 + abs(x) ** 1.6 * .10), (104 + x * .97, g - 48 + abs(x) ** 1.6 * .10 + h)], 4, .7) for x, h in ((-24, 17), (-12, 15), (0, 19), (12, 15), (24, 17))] + [b.rod([(104 + x, g + 7), (104 + x * .94, g + 7 - h)], 4.4, .7, 2) for x, h in ((-30, 21), (30, 21))], soot=.1)
    s.body(lambda b: (frontskull(b, 48, g + 8, .8), frontskull(b, 62, g + 13, .5), frontskull(b, 160, g + 9, .6, 1), longbone(b, 134, g + 15, 150, g + 12, 2), longbone(b, 74, g + 16, 90, g + 14, 2)), soot=.2); s.beam(176, g + 10, 176, g - 28, 4, .6); s.body(lambda b: frontskull(b, 176, g - 32, .7), soot=.1); return s, 108, g + 12
def barrow():
    """Курганы предков: три холма под травой, каменные входы, над главным рогатый череп, стоят поминальные камни"""
    s = B(230, 156); g = 124; s.plate(115, g - 2, 106, 24); X, Y = s.X, s.Y; G = pal('141c14 1e2a1a 2c3a20 3d4c28 525f32 6a733e 868a4e'); h, w0 = X.shape; B4 = np.tile(mount.BAYER, (h // 4 + 1, w0 // 4 + 1))[:h, :w0]
    for i, (x, w, hh) in enumerate(((48, 48, 46), (184, 46, 42), (115, 76, 78))):
        n = mount.smooth(h, w0, 12, i + 3); n2 = mount.smooth(h, w0, 4, i + 9); u = (X - x) / (w * (1.12 + n * .03)); top = np.sqrt(np.clip(1 - u * u, 0, 1)) ** 1.25 * hh; m = (np.abs(u) <= 1) & (Y <= g + 2 + n2) & (Y >= g - top + n2 * 1.5); z = np.clip((g - Y) / hh, 0, 1); s.stamp(m, .30 - u * .26 + z * .30 + n * .10 + n2 * .10 + B4 * .16, G)
        for k in range(int(w * .8)): a = h_(k, i, 3) * 1.8 - .9; b = h_(k, i, 7); px, py = int(x + a * w), int(g - np.sqrt(1 - a * a) ** 1.25 * hh * b); s.flat((np.abs(X - px) < .6) & (Y <= py) & (Y > py - 3), (122, 128, 72) if k % 3 else (46, 58, 34))
    for x, k in ((115, 1), (48, .66), (184, .62)):
        s.door(x, g + 3, 28 * k, 34 * k, frame='stone'); s.flat((np.abs(X - x) < 13 * k) & (Y <= g + 3) & (Y > g - 29 * k + ((X - x) / (14 * k)) ** 2 * 10 * k), (14, 12, 18)); s.flat((np.abs(X - x) < 8 * k) & (Y <= g + 3) & (Y > g - 10 * k) & ((X.astype(int) + Y.astype(int)) % 2 == 0), (40, 110, 96)); s.glow.append((x, g - 6, 20 * k, -.7)); s.face((x - 25 * k, g - 32 * k), (50 * k, 0), (0, -10 * k), 'stone', .70, 'x', 3); [s.face((x + q * 19 * k - 5 * k, g + 4), (10 * k, 0), (0, -37 * k), 'stone', .62 - q * .1, 'brick', 4, sz=(9, 8)) for q in (-1, 1)]
    s.body(lambda b: frontskull(b, 115, g - 50, 1., 1), soot=.1)
    for i, x in enumerate((78, 152, 18, 214)): t = np.clip((g + 12 - Y) / 30, 0, 1); n = mount.smooth(h, w0, 6, i); e = 6.4 * (1.05 - .2 * t + n * .1); m = (np.abs(X - x) <= e) & (Y <= g + 12) & (Y >= g - 18 + n * 3 + ((X - x) / 6.4) ** 4 * 4); s.stamp(m, .62 - (X - x) / 6.4 * .24 + n * .1, mount.ROCK[1:]); s.flat((np.abs(X - x) < .9) & (np.abs(Y - g + 5) < 4) | (np.abs(Y - g + 7) < .9) & (np.abs(X - x) < 3), (128, 232, 190)); s.glow.append((x, g - 6, 14, -.5))
    return s, 115, g + 12
def arena():
    """Арена великанов: круглая яма с трибунами, две башенки у входа"""
    s = B(230, 160); g = 108; s.plate(115, g, 106, 42); X, Y = s.X, s.Y
    for i in range(4): R, r, y = 98 - i * 12, 38 - i * 5.4, g - 22 + i * 6; e = ((X - 115) / R) ** 2 + ((Y - y) / r) ** 2; a = np.degrees(np.arctan2(Y - y, (X - 115) * r / R)); s.stamp(e <= 1, (.60 if i % 2 else .50) - (X - 115) / R * .14 + (e > .88) * .16, 'stone'); s.stamp((e <= 1) & (np.abs((a + 6) % 30 - 6) < 2.4) & (Y < y), .36 - (X - 115) / R * .1, 'stone')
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
    """Гнездо каменного орла: скала-игла, на вершине гнездо из целых ёлок, в нём яйца, рядом перья"""
    s = B(160, 206); g = 176; s.plate(80, g - 2, 66, 20, 1); X, Y = s.X, s.Y; s.rock(80, g + 4, 98, 98, 13, .40, .1, ((-.22, .06, .46), (.0, -.04, 1.), (.20, .05, .58))); t = g - 92
    r = np.random.default_rng(4); L = [(80 + math.cos(a) * 33, t + 6 + math.sin(a) * 7, a) for a in np.linspace(0, math.tau, 40, False)]
    s.stamp((((X - 80) / 36) ** 2 + ((Y - t - 4) / 16) ** 2 <= 1) & (Y > t + 2), .36 + (h_(np.floor((X + Y) / 3), np.floor((X - Y) / 7)) - .5) * .4, 'wood'); s.flat(((X - 80) / 30) ** 2 + ((Y - t - 2) / 8) ** 2 <= 1, (24, 16, 18))
    s.body(lambda b: [b.egg(80 + x, t - 5 + abs(x) * .16, 8.5, 11.5, 8, x * .08) for x in (-14, 14, 0)], pal('4a4a52 6e6c6c 8e8a80 b0aa98 cac4ae e0dac6 f4f0e2'), .1); [s.flat(np.hypot(X - 80 - a, Y - t - b) < 1.2, (120, 104, 84)) for a, b in ((-3, -8), (4, -3), (-1, 1), (-16, -4), (12, -6), (17, 0))]
    s.body(lambda b: [b.rod([(x - 15 * math.sin(a * 3 + 1), y - 3 * math.cos(a * 5)), (x + 15 * math.sin(a * 3 + 1), y + 3 * math.cos(a * 5) - 3)], 2.1, 1.1, math.sin(a) * 9, .05 + (i % 4) * .05) for i, (x, y, a) in enumerate(L) if math.sin(a) > -.15] , 'wood', .2)
    for x, y, a in ((112, t + 2, -.9), (50, t + 4, -2.1), (118, g + 4, -.4)): q = (X - x) * math.cos(a) + (Y - y) * math.sin(a); w = -(X - x) * math.sin(a) + (Y - y) * math.cos(a); m = (q > 0) & (q < 20) & (np.abs(w) < 3.4 * np.sin(np.clip(q / 20, 0, 1) * 3.1) ** .6); s.stamp(m, .62 - w * .08 - (np.abs(w) < .7) * .3 - (q > 14) * .3, 'slate')
    s.body(lambda b: (frontskull(b, 42, g + 7, .55), longbone(b, 52, g + 12, 66, g + 9, 1.8)), soot=.2); return s, 80, g + 8
def lodge():
    """Дом рыбака: сруб под мхом, сушилка с рыбой, лодка из шкур"""
    h, x, y = longhouse(0, 5, 'moss'); s = B(170, 130); g = 100; s.plate(84, g, 76, 22); a = np.array(h.image()); a[..., 3][h.Y > 1e9] = 0; s.over(a, 24, g + 6 - y); s.glow += [(p + 24, q + g + 6 - y, r, c) for p, q, r, c in h.glow]; X, Y = s.X, s.Y
    for k in (110, 156): s.beam(k, g + 8, k, g - 30, 4, .62)
    s.beam(106, g - 28, 160, g - 28, 3.4, .74)
    for i in range(5): u = X - 116 - i * 8.6; v = Y - g + 17; m = (u / 2.8) ** 2 + (v / 7.4) ** 2 <= 1; s.stamp(m | (np.abs(u) < (v - 6) * .9) & (v > 6) & (v < 10.5), .64 - u * .1, 'slate'); s.flat(np.hypot(u + .6, v + 4.4) < .9, INK); s.flat((np.abs(u) < .6) & (v < -7) & (v > -11), P['fur'][6])
    s.stamp((((X - 40) / 27) ** 2 + ((Y - g - 5) / 10) ** 2 <= 1) & (Y > g + 4), .56 - (X - 40) / 90 - (Y - g - 5) * .02, 'fur'); s.flat(((X - 40) / 27) ** 2 + ((Y - g - 4) / 4.4) ** 2 <= 1, (26, 18, 18)); e = ((X - 40) / 27) ** 2 + ((Y - g - 4) / 4.4) ** 2; s.flat((e <= 1) & (e > .74), P['wood'][5]); s.beam(24, g + 9, 62, g - 8, 2.6, .8); return s, 84, g + 10
def bridge(L=96, W=40):
    s = B(W + 60, L + 96); cx = s.w / 2; X, Y = s.X, s.Y; t = 54; k = (Y - t) / L; sag = 0; s.face((cx - W / 2, t + L), (W, 0), (0, -L), 'stone', .60, 'brick', 4, sz=(14, 10)); m = (np.abs(X - cx) < W / 2 - 6) & (Y > t) & (Y < t + L); s.c[m] *= .86
    for q in (-1, 1):
        s.face((cx + q * W / 2 - 4, t + L), (8, 0), (0, -L), 'stone', .74 if q < 0 else .5, 'brick', 5, sz=(9, 9))
        for y in (t + 6, t + L + 8): s.tower(cx + q * (W / 2 + 6), y, 9, 34, 'stone', int(y), 'flat', snow=0); s.fire(cx + q * (W / 2 + 6), y - 34, 12, 16)
    return s, int(cx), t + L // 2
PLACES = dict(gates=gates, gates_=lambda: gates(1),
              wgates=lambda: gates_side(1, 0, 'back'), wgates_=lambda: gates_side(1, 1, 'back'), wfront=lambda: gates_side(1, 1, 'front'),
              egates=lambda: gates_side(-1, 0, 'back'), egates_=lambda: gates_side(-1, 1, 'back'), efront=lambda: gates_side(-1, 1, 'front'), castle=lambda: castle(0), icecastle=lambda: castle(1), throne=throne, throne_=lambda: throne(1), olymp=olymp, forge=forge, house=lambda: longhouse(1, 1), house2=lambda: longhouse(0, 2), house3=lambda: longhouse(0, 7, 'red'), watch=lambda: tower_(0), stars=lambda: tower_(1), kettle=kettle, quarry=quarry, circle=circle, fallen=fallen, pen=pen, cave=cave, barrow=barrow, arena=arena, market=market, nest=nest, lodge=lodge, bridge=bridge, castle2=lambda: castle(2))
if __name__ == '__main__':
    S = Image.new('RGB', (1120, 1400), (54, 60, 56)); x = y = h = 0
    for n, f in PLACES.items():
        if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
        im = f()[0].image()
        if x + im.width > S.width: x = 0; y += h; h = 0
        S.paste(im, (x, y), im); x += im.width; h = max(h, im.height)
    S = S.crop((0, 0, S.width, y + h)); S.resize((S.width * 2, S.height * 2), 0).save(sys.argv[1]); print(S.size)
