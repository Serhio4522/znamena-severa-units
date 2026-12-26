"""Большой старый мост поля «Переправа»: доски поперёк, балка сбоку, сваи в воде, перила, тень. bridge4 и bridge5 — на сколько рядов поля"""
import math
import numpy as np

HX = lambda s: [tuple(int(q[i:i + 2], 16) for i in (0, 2, 4)) for q in s.split()]
WOOD = HX('1a1214 2a1f1b 3c2d23 503d2d 665138 7c6848 94815e')
INK = (14, 11, 16); W = 221; MX, MT, MB = 34, 54, 46  # поля картинки вокруг настила


def bridge(rows, seed):
    r = np.random.default_rng(seed); H = rows * 54 + 46; a = np.zeros((H + MT + MB, W + MX * 2, 4), float); n0 = r.random((80, 80)); g = r.random(a.shape[:2])
    def ns(x, y, s): x, y = x / s, y / s; i, j = int(x) % 79, int(y) % 79; u, v = x % 1, y % 1; return (n0[j, i] * (1 - u) + n0[j, i + 1] * u) * (1 - v) + (n0[j + 1, i] * (1 - u) + n0[j + 1, i + 1] * u) * v
    def put(x, y, c, al=255):
        x, y = int(x) + MX, int(y) + MT
        if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]: a[y, x] = (*c[:3], al)
    def tone(v): return WOOD[int(max(0, min(6, v)))]
    # тень на воде: правее настила, край рваный
    for y in range(26, H - 22):
        for x in range(-6, W + 24):
            if x < W + 15 + 6 * ns(x + 9, y, 9) - 3 * (y % 2): put(x, y + 6, (3, 8, 14), 150 if x < W + 13 else 95)
    step = (H - 36) / rows; posts = [int(12 + i * step) for i in range(rows + 1)]
    # сваи: торчат из-под настила наружу и вниз, у воды мокрые, вокруг пена
    for i, py in enumerate(posts):
        if not 20 < py < H - 40: continue
        for sx in (-1, 1):
            cx = -9 if sx < 0 else W + 8; q = 7; deep = 40 + int(r.integers(0, 5))
            for y in range(0, deep + 1):
                for x in range(-q, q + 1):
                    if y == deep and abs(x) > q - 3: continue
                    v = 4.6 - (x + q) / 14 * 3.2 + (ns(x * 3 + i * 31, y * .5, 2.2) - .5) * 1.8 - (1.8 if y < 12 else 0) - (1.6 if y > deep - 8 else 0); c = INK if abs(x) == q else tone(v)
                    if deep - 12 < y < deep - 5 and ns(x + i * 9, y, 3) > .52 and abs(x) < q: c = (52, 66, 44)
                    put(cx + x, py + y, c)
            for x in range(-q - 7, q + 8):
                y = py + deep - 1 + (2 if abs(x) < q - 1 else 1 if abs(x) < q + 3 else -1)
                if r.random() < .74: put(cx + x, y, (112, 130, 124))
                if r.random() < .45: put(cx + x, y + 1, (70, 94, 98))
                if r.random() < .5 and abs(x) < q + 3: put(cx + x + 2, y + 5, (54, 80, 88))
    # продольные балки сбоку под досками
    for sx in (-1, 1):
        for y in range(10, H - 8):
            for k in range(8):
                x = -1 - k if sx < 0 else W + k; v = (3.6 if sx < 0 else 2.4) - k * .22 + (ns(k * 5, y * .4, 3) - .5) * 1.6; put(x, y + 5, INK if k == 7 or y == H - 9 else tone(v))
    # доски: разной ширины, кривые, с щелями; одни посветлее, другие гнилые
    y0 = 0; k = 0
    while y0 < H:
        h = int(r.integers(11, 17)); h = H - y0 if H - y0 - h < 9 else h; base = 2.7 + r.random() * 1.5; lo, hi = -int(r.integers(0, 6)), W + int(r.integers(0, 6)); warp = r.normal(0, 1.1); joint = int(r.integers(50, W - 50)) if r.random() < .6 else -99; rot = r.random() < .16; off = r.random() * 900
        bite = (int(r.integers(8, 22)), r.random() < .5) if r.random() < .22 and 40 < y0 < H - 50 else (0, 0)
        for x in range(lo, hi):
            top = y0 + round(warp * math.sin(x / W * math.pi)); edge = min(x - lo, hi - 1 - x)
            cut = bite[0] and ((x - lo if bite[1] else hi - 1 - x) + 5 * ns(x, y0, 3) < bite[0])
            for z in range(h):
                y = top + z
                if y < 0: continue
                if cut and z > 2 + 3 * ns(x, 5, 3): put(x, y, (6, 11, 17), 215); continue
                if z >= h - 2 or edge == 0: c = INK if z == h - 1 or edge == 0 else WOOD[0]
                else:
                    fib = ns(x + off, z * 6 + off, 1) * .3 + ns((x + off) * .10, z * 2.3 + off, 1) * .7; v = base + (fib - .5) * 3.0 + (1.0 if z == 0 else 0) - (1.0 if z == h - 3 else 0) + (ns(x, y, 46) - .5) * 1.6 - (1.0 if rot else 0) - (.8 if edge < 3 else 0)
                    u = (x + 110) % 74 - 37  # тёмные жилы и сучки
                    if ((x - off * 7) % 61 - 30) ** 2 / 9 + (z - h / 2) ** 2 / 3 < 1.3 and off % 1 > .4: v -= 1.7
                    if abs(x - joint) < 1: v = 0
                    c = tone(v)
                    if min(abs(x - 9), abs(x - W + 10), abs(x - W // 2), abs(x - joint - 4)) == 0 and z in (3, h - 5): c = INK
                    elif ns(x, y, 13) * .7 + g[y % g.shape[0], x % g.shape[1]] * .3 > (.70 if rot else .77): c = (58, 68, 42) if g[y % g.shape[0], (x + 3) % g.shape[1]] > .4 else (44, 54, 36)
                    # по середине натоптано: грязь и светлые потёртости
                    elif abs(x - W / 2 - 12 * math.sin(y / 60)) < 34 + 12 * ns(x, y, 9) and ns(x + 40, y, 7) + g[y % g.shape[0], x % g.shape[1]] * .4 > .98: c = (84, 68, 48)
                put(x, y, c)
        y0 += h; k += 1
    # концы лежат на берегу: занесены землёй, края настила рваные
    for y in range(-16, H + 18):
        for x in range(-22, W + 22):
            e = min(y, H - 1 - y); q = ns(x, y, 8) * .6 + ns(x + 30, y, 3) * .25 + g[(y + 5) % g.shape[0], (x + 40) % g.shape[1]] * .15; mid = 1 - min(1, abs(x - W / 2) / 90)
            side = max(0, -x, x - W + 1)
            if e < q * 9 and side < 9: a[y + MT, x + MX] = 0
            if e > -17 and e < q * (30 + 16 * mid) - 9 - side and q > .34 + max(0, -e) * .022 + side * .02: put(x, y, [(48, 38, 28), (64, 51, 36), (82, 66, 46), (98, 81, 57)][int(max(0, min(3, q * 5 - .6)))])
    # перила: столбы, жердь от столба к столбу, верёвка
    tops = {}
    for sx in (-1, 1):
        cx = 1 if sx < 0 else W - 2; tops = [(cx + int(r.integers(-2, 3)), py - 32 - int(r.integers(0, 6))) for py in posts]
        for i in range(len(posts) - 1):
            (x0, t0), (x1, t1) = tops[i], tops[i + 1]; t0 += 9; t1 += 9; gone = i == (1 if sx > 0 else rows - 2)
            for y in range(t0, t1 + 1):
                u = (y - t0) / (t1 - t0); x = x0 + (x1 - x0) * u + sx * (0 if not gone else 6 * math.sin(math.pi * u))
                if gone:  # жердь пропала, вместо неё верёвка
                    for z in range(-2, 2): put(x + z, y + 4, INK if z in (-2, 1) else (126, 112, 80) if (y // 2 + z) % 2 else (82, 70, 50))
                else:
                    for z in range(-4, 5): put(x + z, y, INK if abs(z) == 4 else tone(5.4 - (z + 4) * .5 + (ns(z * 4, y * .35, 1.4) - .5) * 2))
        for i, py in enumerate(posts):
            x0, t = tops[i]; big = i in (0, len(posts) - 1); q = 8 if big else 6; t -= 8 if big else 0; ln = cx - x0
            for y in range(t, py + 5):
                sh = round(ln * (y - t) / (py - t))
                for x in range(-q, q + 1):
                    if y in (t, py + 4) and abs(x) > q - 2: continue
                    rim = abs(x) == q or y in (t, py + 4); cap = y < t + 6; v = (5.8 if cap else 4.6) - (x + q) / (2 * q) * (1.2 if cap else 3.2) + (ns(x * 3 + i * 17, y * .4, 1.8) - .5) * 1.9 - (1.4 if y > py - 5 else 0) - (1.5 if y == t + 6 else 0); c = INK if rim else tone(v)
                    if t + 12 <= y < t + 19 and not rim: c = [(58, 49, 36), (100, 88, 62), (128, 114, 82)][(y + x // 3) % 3]  # верёвка
                    put(x0 + sh + x, y, c)
    return a, MX, MT


def add(P):
    for i in (4, 5): P[f'bridge{i}'] = bridge(i, 70 + i)


if __name__ == '__main__':
    import sys
    from PIL import Image
    Image.fromarray(np.hstack([np.pad(bridge(i, 70 + i)[0], ((0, (5 - i) * 54), (0, 0), (0, 0))) for i in (4, 5)]).astype(np.uint8)).save(sys.argv[1])
