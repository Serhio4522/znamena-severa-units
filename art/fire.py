"""Живой огонь на бойцах: корона, подол, жаровня, огонёк в ладони. Тот же приём, что в ../../znamena-severa-game/tools/flame.py: толстые кривые языки разной высоты гнутся волной снизу вверх, общий жар у основания,
ступени цвета от тёмной кромки к светлой середине. Не ряд столбиков. ph — место в петле от 0 до 1, на 1 картинка та же, что на 0."""
import math
from functools import lru_cache
import numpy as np
from kit import M, N
TAU = math.tau
FIRE = ['3a0e1a', '7e1c22', 'c93a22', 'f07a26', 'ffc244', 'fff2bc']


def rnd(*k): v = math.sin(sum((i + 1) * 12.9898 * q for i, q in enumerate(k)) + 4.1) * 43758.5453; return v - math.floor(v)
def palette(mat):
    if mat == 'flame': return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in FIRE]
    r = M[mat]; return [tuple(int(v * .5) for v in r[0]), *r]


@lru_cache(None)
def heat(w, h, k, seed, arch, cup=False):
    """ступени цвета 0–6 на кадре k из 48. w, h — ширина и высота пламени, arch — насколько края ниже середины. Опора: низ, середина"""
    t = k / 48; W = w + 10; H = h + 8; y, x = np.mgrid[0:H, 0:W]; X, Y = x + .5, y + .5; cx = W / 2; g = H - 3; F = np.zeros((H, W)) - 1; Q = np.ones((H, W))
    m = max(1, round(w / 9)); m += m > 1 and m % 2 == 0 and w > 20; gap = w / m                                                    # языков в ряд: немного, толстые и разные
    for i in range(m):
        big = 1 if m == 1 else (1.12, .74)[(i + (m > 3)) % 2] * (.9 + .25 * rnd(i, seed, 4)); u = (i - (m - 1) / 2) * gap * .94 + (rnd(i, seed, 6) - .5) * gap * .3 * (m > 1); z = rnd(i, seed, 8)
        T = max(4, h * (1 - arch * min(1, abs(2 * u / w)) ** 2) * min(1.05, big) * (1 + .09 * math.sin(TAU * (t + z)))); R = max(1.9, min(gap * .66 * big ** .5, T * .46)); q = (g - Y) / T; c = np.clip(q, 0, 1)
        bend = R * c * (.95 * np.sin(TAU * (t + z) - c * 3.0) + .35 * (1 if u < 0 else -1)); r = R * np.maximum(1e-3, (1 - c) ** .72 * (1 + .35 * np.sin(c * 3.14) * (c < .6)))      # язык гнётся волной снизу вверх
        f = np.where((q > -.2) & (q < 1), 1 - np.abs(X - cx - u - bend) / r, -1); Q = np.where(f > F, np.clip(q, 0, 1), Q); F = np.maximum(F, f)
    if m > 1: q = (g - Y) / (h * .30); f = 1 - np.sqrt(((X - cx) / (w * .5)) ** 4 + np.clip(q, 0, 9) ** 2); Q = np.where(f > F, np.clip((g - Y) / h, 0, 1), Q); F = np.maximum(F, f)      # общий жар у основания
    if cup:                                                                                                                        # огонь в воздухе или на теле: снизу круглый, а не срезан по линейке
        ry = min(w * (.6 if cup == 2 else .42), h * (.45 if cup == 2 else .34)); z = g - ry; F = np.where((Y > z) & (((X - cx) / (w * .5 + .5)) ** 2 + ((Y - z) / (ry + .4)) ** 2 > 1), -1, F)
    v = F * .72 + .34 * (1 - Q) ** 1.3 - .06; lv = np.zeros((H, W), int); on = (F > .02) & (Y < g + .6)
    for i, z in enumerate((-9, .20, .40, .60, .80)): lv[on & (v > z)] = i + 2
    if arch < .2:                                                                                                                  # подол: тлеющая кромка вместо ровной светлой полосы
        for k_, top_ in ((0, 3), (1, 4), (2, 5)): z = (np.floor(g - Y + .6) == k_); lv[z] = np.minimum(lv[z], top_)
    for i in range(1 + (w > 16)):                                                                                                  # искры и оторвавшиеся клочки
        p = (t + i / 2 + rnd(i, seed, 9)) % 1; xx = int(cx + (rnd(i, seed, 10) - .5) * w * .6 + 2 * math.sin(TAU * p)); yy = int(g - h * (.62 + .5 * p))
        if h > 9 and .1 < p < .8 and 1 < yy < H - 2 and 1 < xx < W - 2 and not lv[yy - 1:yy + 2, xx - 1:xx + 2].any(): lv[yy, xx] = 5 if p < .45 else 4
    b = lv > 0; n = sum(np.roll(b, d, a).astype(int) for d, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))); lv[b & (n < 1) & (Y > g - 2)] = 0; b = n > 0; b &= lv > 0
    e = np.zeros_like(b); e[1:] |= b[:-1]; e[:-1] |= b[1:]; e[:, 1:] |= b[:, :-1]; e[:, :-1] |= b[:, 1:]; lv[e & ~b & (Y < g + (1.6 if cup == 2 else .6))] = 1; return lv      # cup=2 — огонёк парит сам по себе: контур и снизу


def fire(a, x, y, w, h, ph=0, mat='flame', seed=0, arch=.45, inside=False, cup=False):
    """пламя шириной w и высотой h, низ в точке x, y. Всегда тянется вверх, даже если рука с ним наклонилась. inside — только поверх уже нарисованного"""
    w, h = max(4, round(w)), max(5, round(h)); lv = heat(w, h, round((ph % 1) * 48) % 48, seed, arch, cup); px, py = a.tr(x, y); x0 = round(px - lv.shape[1] / 2); y0 = round(py) - lv.shape[0] + 3; pal = palette(mat)
    for r in range(lv.shape[0]):
        v = y0 + r
        if not 0 <= v < N: continue
        c0 = max(0, -x0); c1 = min(lv.shape[1], N - x0)
        if c1 <= c0: continue
        row = lv[r, c0:c1]; dst = a.img[v, x0 + c0:x0 + c1]; on = (row > 0) & ((dst[:, 3] > 0) | (not inside))
        for i in range(1, 7): dst[on & (row == i)] = (*pal[i - 1], 255)
