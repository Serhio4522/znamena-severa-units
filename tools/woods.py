"""Деревья карты в духе «Времён раздора»: тёмные ели, старые узловатые дубы, сухостой. Берёт land.py.
Посмотреть отдельно: python -B woods.py out.png"""
import math
import numpy as np
from mount import hx, INK, smooth
FIR = [hx('091215 10222a 18353a 28504a 487060'), hx('0a130f 13251c 1f3b2a 345636 5c7a4a'), hx('0c1118 162430 223a48 365662 5a7c80')]
FIRS = [hx('0e1a26 1c3242 34546a 7c9aac c6d6dc')]
OAK = [hx('0d140e 192716 2a3c1e 42552a 6a783c'), hx('0f130c 20260f 363c19 525426 7c7a3c'), hx('0b1513 152a24 234236 3a5f48 5f8460')]
RUST = [hx('1a0d0d 38191a 5e2c1e 7c4024 a46a34'), hx('1a100c 3c2414 684018 84582a a88038'), hx('180b10 3a1420 621f26 7c342a a05636')]
PALE = [hx('16222e 2c4252 54727f 86a2ae c8d8de')]
BARK = hx('120d10 241a1a 3c2c28 5c4638 86705a')
def blank(w, h): return np.zeros((h, w, 4), np.uint8)
def shade(a, cx, by, rx, ry):
    H, W = a.shape[:2]; y, x = np.ogrid[:H, :W]; m = ((x - cx - rx * .28) / rx) ** 2 + ((y - by) / ry) ** 2 <= 1; m = m & (a[..., 3] == 0); a[m] = (6, 12, 14, 125)
def rim(a):
    """тёмный край силуэта: деревья в чаще не сливаются в кашу"""
    A = a[..., 3] == 255; q = np.zeros_like(A); q[:, 1:] |= A[:, :-1]; q[:, :-1] |= A[:, 1:]; q[:-1] |= A[1:]; q[1:] |= A[:-1]; a[q & ~A] = (*INK, 255); return a


def fir(seed, C, h=48, w=23, snow=False, bare=.0):
    """ель: лапы свисают ярусами, верхние поверх нижних, свет слева"""
    r = np.random.default_rng(seed); W = w + 14; a = blank(W, h + 8); cx = W // 2 - 1; by = h + 3; lean = (r.random() - .5) * 3
    for y in range(int(h * .5), h + 3): a[y, cx - 1:cx + 2] = [(*BARK[k], 255) for k in (3, 2, 0)]
    n = int(h / 4.4); X = lambda y: cx + lean * (1 - y / h)
    for i in range(n, -1, -1):
        y0 = 3 + (h - 11) * i / n; R = (1.6 + (w / 2 - 1.6) * (i / n) ** .86) * (.80 + r.random() * .34)
        for s in ([-1, 1, 0, -.55, .55] if i else [0, -.6, .6]):
            if r.random() < bare: continue
            L = R * (abs(s) if s else .3) * (.86 + r.random() * .28); d = 1 if s > 0 else -1; m = max(2, int(L))
            for k in range(m + 1):
                f = k / m; x = X(y0) + d * k * (1 if s else .8 if r.random() < .5 else -.8); y = y0 + 1.5 + f * f * (3.2 + R * .20) + (2 if s in (0, -.55, .55) else 0); hang = int(1.6 + (1 - f) * 3 + r.random() * 2.2)
                for z in range(hang):
                    v = 2.55 - (x - cx) / max(3, w * .5) * 1.25 - z * .62 + (r.random() - .5) * .9 - (.5 if f < .2 and s else 0); c = C[int(np.clip(v, 0, 3))]
                    if z == 0 and r.random() < .30 and x < cx + 2: c = C[4 if not snow else 3]
                    if snow and z < 2 and (r.random() < .66 - f * .1 - z * .35): c = C[4] if x < cx + w * .16 else C[3]
                    yy, xx = int(y + z), int(round(x))
                    if 0 <= yy < h + 2 and 0 <= xx < W: a[yy, xx] = (*c, 255)
    a[1:4, int(X(0))] = (*C[4 if snow else 2], 255); rim(a); shade(a, cx, by, w * .5, 3.4); return a, cx, by


def limb(a, x, y, an, w, ln, r, C, tips, lev=0, most=3):
    """ветка: гнётся, тоньше к концу, делится"""
    k = 0
    while k < ln:
        q = max(.5, w * (1 - k / ln * .55))
        for s in np.arange(-q, q + .1, .5):
            X, Y = int(round(x - math.sin(an) * s)), int(round(y + math.cos(an) * s))
            if 0 <= X < a.shape[1] and 0 <= Y < a.shape[0]: a[Y, X] = (*C[int(np.clip(2.4 - s / q * (1.6 if math.sin(an) < 0 else -1.6) + (r.random() - .5), 0, 4))], 255)
        x += math.cos(an) * .5; y += math.sin(an) * .5; k += .5; an += (r.random() - .5) * .22
        if y > a.shape[0] - 6: break
    tips.append((x, y))
    if lev < most:
        n = 2 + (r.random() < .45)
        for i in range(n): limb(a, x, y, an + (i - (n - 1) / 2) * (.85 + r.random() * .4) - (an + 1.57) * .12, max(.5, w * .58), ln * (.60 + r.random() * .22), r, C, tips, lev + 1, most)


def oak(seed, C, w=36, h=38, snow=False):
    """старый дуб: кривой ствол, корни, крона из рваных куп листвы с провалами"""
    r = np.random.default_rng(seed); W = w + 16; a = blank(W, h + 10); cx = W // 2 - 1; by = h + 5; T = []; an = -1.57 + (r.random() - .5) * .35
    for d in (-1, 1): limb(a, cx, by - 3, 1.57 - d * 1.15, 1.6, 5, r, BARK, [], 9)
    limb(a, cx, by - 1, an, 2.6, h * .34, r, BARK, T, 0, 2); B = []
    for i in range(int(w * .62)):
        q = r.random() * 6.283; m = r.random() ** .55; B.append((cx + math.cos(q) * m * w * .40, h * .37 + 2 + math.sin(q) * m * h * .29, 3.0 + r.random() * 2.7))
    B.sort(key=lambda b: b[1]); n = smooth(h + 10, W, 3, seed); nn = smooth(h + 10, W, 6, seed + 1); H, WW = a.shape[:2]; y, x = np.mgrid[:H, :WW]
    for bx, byy, q in B:
        d = np.hypot((x - bx), (y - byy) * 1.12) / q + n * .30; m = d < 1; g = ((x - bx) * .55 + (y - byy) * .85) / q; glob = (bx - cx) / (w * .4) * .45 + (byy - h * .37) / (h * .3) * .35
        v = 2.35 - g * 1.25 - glob * 1.1 + nn * .8 + n * .5; c = C[np.clip(v, 0, 3.99).astype(int)]; a[m, :3] = c[m]; a[m, 3] = 255; e = (d >= .80) & m & (g > .1); a[e, :3] = C[0]
        k = m & (g < -.45) & (n > .10); a[k, :3] = C[4]
        if snow: k = m & (g < -.28) & (n > -.35); a[k, :3] = C[4]
    rim(a); shade(a, cx, by, w * .44, 4); return a, cx, by


def dead(seed, h=36, snow=False):
    """сухое дерево: голые кривые ветви"""
    r = np.random.default_rng(seed); W = 52; a = blank(W, h + 10); cx = W // 2; by = h + 5
    for d in (-1, 1): limb(a, cx, by - 3, 1.57 - d * 1.2, 1.5, 6, r, BARK, [], 9)
    limb(a, cx, by - 1, -1.57 + (r.random() - .5) * .4, 2.3, h * .36, r, BARK, [], 0, 3)
    if snow:
        A = a[..., 3] == 255
        for y in range(1, a.shape[0] - 8):
            for x in range(W):
                if A[y, x] and not A[y - 1, x] and r.random() < .7: a[y, x] = (*PALE[0][4 if r.random() < .6 else 3], 255)
    rim(a); shade(a, cx, by, 10, 3); return a, cx, by


def everything():
    P = {}
    for i in range(9):
        h = (40, 48, 54, 36, 50, 44, 58, 32, 46)[i]; w = (21, 23, 24, 20, 20, 25, 26, 17, 24)[i]; P[f'pine{i}'] = fir(i + 1, FIR[i % 3], h, w, bare=.18 if i in (4, 8) else 0); P[f'spine{i}'] = fir(i + 31, FIRS[0], h, w, True, .1 if i in (4, 8) else 0)
    for i in range(6):
        w = (34, 40, 30, 37, 44, 27)[i]; h = (36, 42, 32, 41, 44, 29)[i]; P[f'leaf{i}'] = oak(i + 1, OAK[i % 3], w, h); P[f'fall{i}'] = oak(i + 21, RUST[i % 3], w, h)
    for i in range(3): P[f'sleaf{i}'] = oak(i + 41, PALE[0], (32, 38, 28)[i], (34, 38, 31)[i], True)
    for i in range(4): P[f'dead{i}'] = dead(i + 1, (34, 40, 30, 37)[i]); P[f'sdead{i}'] = dead(i + 11, (34, 40, 30, 37)[i], True)
    return P


if __name__ == '__main__':
    import sys
    from PIL import Image
    o = Image.new('RGB', (560, 330), (74, 88, 44)); x = 4; y = 60
    for k, (a, cx, by) in everything().items():
        if x + a.shape[1] > 556: x = 4; y += 64
        q = Image.fromarray(a); o.paste(q, (x, y - by), q); x += a.shape[1] - 4
    o.resize((o.width * 3, o.height * 3), 0).save(sys.argv[1])
