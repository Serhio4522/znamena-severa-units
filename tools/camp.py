"""Лагерь наёмников на карте мира. Берёт land.py. Посмотреть: python -B camp.py out.png"""
import math
import numpy as np
from PIL import Image, ImageDraw
W, H, CX, CY = 128, 104, 64, 84
INK = (20, 15, 26)
def pal(s): return [tuple(int(q[i:i + 2], 16) for i in (0, 2, 4)) for q in s.split()]
WINE = pal('2e1018 4c1a24 6c2630 8c3638 a94c44 c46a58'); BONE = pal('3c332e 5c4e42 7d6c58 9c8a6e b8a686 d2c29e'); SLATE = pal('161d28 26323e 384a56 4e6470 6a8288 8aa0a0')
DUN = pal('241c1c 3e3029 5a4638 78604a 967c5e b49a76'); WOOD = pal('1e1416 38241e 553828 745038 95704c b8946a'); STEEL = pal('242a36 454f5e 707d8c a3b0ba d8e0e2')


def noise(seed, size=5.):
    r = np.random.default_rng(seed); g = r.random((int(H / size) + 3, int(W / size) + 3)); Y, X = np.mgrid[:H, :W] / size; y = Y.astype(int); x = X.astype(int); fy, fx = Y - y, X - x
    return (g[y, x] * (1 - fx) + g[y, x + 1] * fx) * (1 - fy) + (g[y + 1, x] * (1 - fx) + g[y + 1, x + 1] * fx) * fy - .5


class Pen:
    def __init__(s): s.a = np.zeros((H, W, 4), np.uint8)
    def part(s):  # каждый предмет рисуется отдельно и обводится чернилами
        s.b = np.zeros((H, W, 4), np.uint8); return s
    def poly(s, pts, P, f, seed=0, rough=.16):
        m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(round(x), round(y)) for x, y in pts], fill=1); n = noise(seed)
        for y, x in zip(*np.nonzero(np.array(m))): s.b[y, x] = (*P[int(np.clip((f(x, y) + n[y, x] * rough) * len(P), 0, len(P) - 1))], 255)
    def line(s, x0, y0, x1, y1, c, w=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(n + 1):
            x, y = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)
            for i in range(w):
                q = c[min(len(c) - 1, i)] if isinstance(c, list) else c
                xx, yy = (x + i, y) if abs(y1 - y0) >= abs(x1 - x0) else (x, y + i)
                if 0 <= xx < W and 0 <= yy < H: s.b[yy, xx] = (*q, 255)
    def dot(s, x, y, c): s.b[int(y), int(x)] = (*c, 255)
    def put(s, ink=True):
        m = s.b[..., 3] > 0
        if ink:
            q = np.zeros_like(m); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; q &= ~m; s.a[q] = (*INK, 255)
        s.a[m] = s.b[m]


def shade(a, cx, cy, rx, ry, c, al):
    Y, X = np.mgrid[:H, :W]; e = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + noise(9, 4.) * .35
    for k, q in ((1., .45), (.8, .75), (.6, 1.)):
        m = e < k; a[m] = (*c, int(al * q))


def palisade(p):
    r = np.random.default_rng(4)
    for i, x in enumerate(range(22, 108, 6)):
        if i in (5, 6, 7, 8): continue  # за большим шатром не видно
        q = abs(x - 64) / 43; b = 49 + q * q * 11; h = 17 + r.random() * 5; lean = (r.random() - .5) * 3; p.part()
        if i == 13: h *= .55  # сломанный кол
        for k in range(int(h)):
            w = 4 if k < h - 4 or i == 13 else max(1, int(h - k)); c = x + lean * k / h; x0 = round(c - w / 2)
            for j in range(w): p.dot(x0 + j, b - k, WOOD[[4, 3, 2, 1][j] if w == 4 else 4 - min(j, 2)])
        p.put()
    for s in ((20, 50), (76, 109)):
        p.part()
        for x in range(*s): q = abs(x - 64) / 43; y = 39 + q * q * 11; p.dot(x, y, WOOD[3]); p.dot(x, y + 1, WOOD[1])
        p.put(False)


def pavilion(p):
    """большой шатёр: стенки, провисшая полосатая крыша, фестоны, вход со светом"""
    cx, top, eave, by = 64, 15, 47, 68
    p.part()
    for x in range(cx - 23, cx + 24):  # стенки
        u = (x - cx) / 23; b = by - int(3 * u * u); P = WINE if int((u + 1) * 4.5) % 2 else BONE
        for y in range(eave - 2, b): t = .62 - u * .26 + math.sin((u + 1) * 14) * .07 - (.22 if y < eave + 6 else 0) - (.14 if y > b - 4 else 0); p.dot(x, y, P[int(np.clip(t * 6, 0, 5))])
    p.put(); p.part()
    for y in range(eave, by):  # вход: темнота, внутри горит лампа
        w = 3 + (y - eave) * .27
        for x in range(round(cx - w), round(cx + w) + 1):
            g = math.hypot((x - cx - 1) / 5, (y - by + 5) / 8); p.dot(x, y, (232, 158, 72) if g < .42 else (150, 78, 44) if g < .85 else (74, 38, 38) if g < 1.3 else (26, 17, 26))
    p.put(False); p.part()
    for y in range(eave, by):  # откинутые полы
        w = 3 + (y - eave) * .27; q = 2 + (y - eave) * .12 if y < by - 7 else 4.4
        for k in range(int(q)): p.dot(cx - w - k, y, BONE[5 if k == 0 else 4]); p.dot(cx + w + k, y, BONE[3 if k == 0 else 2])
    p.put(); p.part(); n = noise(21)
    for y in range(top, eave + 1):  # крыша прогибается под своим весом
        f = (y - top) / (eave - top); w = 1.5 + 27 * f ** 1.45
        for x in range(round(cx - w), round(cx + w) + 1):
            u = (x - cx) / max(w, 1); st = int((u + 1) * 4.5); P = WINE if st % 2 else BONE; v = (u + 1) * 4.5 % 1
            t = .63 - u * .30 + n[y, x] * .22 - (.12 if v < .16 else 0) - (.10 if f > .9 else 0); p.dot(x, y, P[int(np.clip(t * 6, 0, 5))])
    for i in range(9):  # фестоны
        x0 = cx - 28 + i * 6.33; P = WINE if i % 2 else BONE
        for x in range(round(x0), round(x0 + 6.3)):
            d = 3 + round(2.4 * math.sin((x - x0) / 6.3 * math.pi)) - (2 if i == 6 else 0)
            for y in range(eave + 1, eave + 1 + d): p.dot(x, y, P[int(np.clip((.55 - (x - cx) / 28 * .24 - (y - eave) * .03) * 6, 0, 5))])
    for x, y, w, h in ((72, 33, 5, 4), (54, 39, 4, 4)):  # заплаты
        for j in range(h):
            for i in range(w): p.dot(x + i, y + j, DUN[3 if j else 4])
        p.dot(x - 1, y + 1, INK); p.dot(x + w, y + 2, INK); p.dot(x + 1, y + h, INK)
    p.put(); p.part(); p.line(cx, 1, cx, top, [WOOD[4], WOOD[2]], 2); p.put(); p.part()
    for x in range(cx + 2, cx + 20):  # знамя: два белых клинка крест-накрест
        k = x - cx - 2; y0 = 2 + round(math.sin(k * .42) * 1.4); h = 10 if k < 13 else 10 - (k - 12) * (1 if k % 2 else 2) // 2
        for j in range(max(2, h)): p.dot(x, y0 + j, (44, 24, 34) if math.cos(k * .42) > -.2 else (30, 18, 28))
        if 3 <= k <= 9:
            p.dot(x, y0 + 1 + k - 2, BONE[5]); p.dot(x, y0 + 8 - k + 2, BONE[5])
    p.put()


def ridge(p, x, y, s, C, seed):
    """двускатная походная палатка: торец с входом и длинный скат, уходящий вглубь. s — куда скат"""
    X = lambda q: x + s * q
    h = 23; ap = (X(0), y - h); L, R = (X(-12), y), (X(11), y - 1); bp = (X(17), y - h - 4); br = (X(27), y - 7)
    p.part(); lit = .12 if s < 0 else -.06
    p.poly([ap, bp, br, R], C, lambda u, v: .52 + lit + (y - v) / h * .22 + math.sin(abs(u - x) * .55 + (y - v) * .12) * .05 - (.10 if v < y - h + 1 else 0), seed, .3)
    k = (X(14), y - 17)
    for i in range(5):
        for j in range(5): p.dot(k[0] + s * i, k[1] + j - i // 3, BONE[3 if j else 4])
    p.dot(k[0] - s, k[1] + 2, INK); p.dot(k[0] + s * 5, k[1] + 1, INK)
    p.poly([ap, R, L], C, lambda u, v: .66 - s * (u - x) / 40 + (y - v) / h * .08, seed + 1, .22); p.line(*ap, *bp, C[5]); p.put()
    p.part(); p.poly([(X(-1), y - h + 6), (X(5), y - 1), (X(-6), y)], pal('17111c 1f1622 2a1c28'), lambda u, v: (v - y + h) / h * .8, seed); p.put(False)
    p.part(); p.line(X(-1), y - h + 6, X(-7), y, C[5]); p.line(X(0), y - h + 6, X(6), y - 1, C[1]); p.put(False)
    p.part(); p.line(X(0), y - h - 4, X(0), y - h + 1, WOOD[4]); p.line(X(17), y - h - 7, X(17), y - h - 4, WOOD[3]); p.put()
    p.part(); p.line(X(0), y - h, X(-17), y + 2, BONE[2]); p.line(X(-17), y, X(-18), y + 3, WOOD[4]); p.put(False)


def fire(p):
    x, y = 61, 86; p.part()
    for k in range(9): t = k / 9 * 6.283; u, v = x + math.cos(t) * 8, y + math.sin(t) * 3.2; [p.dot(u + i, v + j, pal('343440 50515c 74747a')[2 - j if i == 0 else 1 - min(j, 1)]) for i in (0, 1) for j in (0, 1)]
    p.put(); p.part()
    for dx, h, c in ((-4, 5, 0), (-2, 9, 1), (0, 7, 2), (1, 11, 1), (3, 7, 1), (5, 4, 0)):
        for k in range(h): p.dot(x + dx + (1 if k > h * .6 else 0), y - k, pal('b8431f e8842a f9cf62')[min(2, c + (k < h * .45))])
    p.put(False); p.part(); p.line(x - 11, y + 2, x, y - 19, WOOD[4]); p.line(x + 11, y + 2, x, y - 19, WOOD[2]); p.line(x, y - 18, x, y - 14, STEEL[1])
    for j, w in enumerate((5, 4, 4, 3)): [p.dot(x + i, y - 14 + j, STEEL[1] if i < -1 else STEEL[0]) for i in range(-w, w + 1)]
    p.line(x - 5, y - 14, x + 5, y - 14, STEEL[2]); p.put()


def rack(p):
    x, y = 86, 88; p.part()
    for u in (x - 9, x + 9): p.line(u, y, u, y - 14, [WOOD[4], WOOD[2]], 2)
    p.line(x - 11, y - 11, x + 12, y - 11, [WOOD[4], WOOD[2]], 2); p.put()
    for u, h, k in ((x - 6, 22, 'spear'), (x - 1, 16, 'sword'), (x + 5, 21, 'axe')):
        p.part()
        if k == 'sword': p.line(u, y - 1, u + 1, y - h + 5, [STEEL[4], STEEL[2]], 2); p.line(u - 2, y - h + 4, u + 4, y - h + 4, (190, 140, 64)); p.line(u + 1, y - h, u + 1, y - h + 3, WOOD[2])
        else: p.line(u, y, u + 2, y - h, WOOD[4])
        if k == 'spear': [p.line(u + 2 - w, y - h - q, u + 2 + w, y - h - q, STEEL[4 if q > 2 else 3]) for q, w in enumerate((0, 1, 1, 1, 0, 0))]
        if k == 'axe': [p.line(u + 2, y - h + q + 1, u + 5 + min(q, 4 - q), y - h + q + 1, STEEL[4 - q // 2]) for q in range(5)]
        p.put()
    p.part(); sx, sy = x + 15, y - 4  # круглый щит прислонён к стойке
    for j in range(-6, 7):
        for i in range(-5, 6):
            e = (i / 5.4) ** 2 + (j / 6.4) ** 2
            if e <= 1: p.dot(sx + i, sy + j, STEEL[3 if i + j < 0 else 1] if e > .68 else STEEL[4] if e < .06 else (WINE if (i < 0) == (j < 0) else BONE)[4 if i + j < 0 else 3])
    p.put()


def stores(p):
    for x, y, s in ((27, 85, 9), (38, 88, 8)):
        p.part(); p.poly([(x - s / 2, y - s), (x + s / 2, y - s), (x + s / 2, y), (x - s / 2, y)], WOOD, lambda u, v: .72 - (u - x) / s * .2, x, .2)
        p.line(x - s / 2, y - s + 1, x + s / 2, y - s + 1, WOOD[5]); p.line(x - s / 2, y - s // 2, x + s / 2, y - s // 2, WOOD[1]); p.line(x - s / 2 + 1, y - 1, x + s / 2 - 1, y - s + 2, WOOD[2]); p.put()


def camp():
    p = Pen(); shade(p.a, 66, 76, 52, 20, (12, 14, 18), 130); shade(p.a, 64, 77, 45, 15, (66, 50, 38), 235)
    palisade(p); ridge(p, 37, 71, -1, SLATE, 3); ridge(p, 91, 72, 1, DUN, 7); pavilion(p); stores(p); fire(p); rack(p)
    return p.a, CX, CY
if __name__ == '__main__':
    import sys
    a, x, y = camp(); im = Image.fromarray(a); o = Image.new('RGBA', (W * 7, H * 6), (62, 78, 44, 255)); o.alpha_composite(im.resize((W * 5, H * 5), 0), (10, 10)); o.alpha_composite(im, (W * 5 + 60, 60)); o.save(sys.argv[1])
