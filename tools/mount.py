"""Горы карты: настоящий рельеф, а не треугольники. Хребет с отрогами, уступы, осыпь, снег, тени. Берёт land.py.
Посмотреть отдельно: python -B mount.py out.png"""
import math
import numpy as np
def hx(s): s = s.replace(' ', ''); return np.array([[int(s[i + k:i + k + 2], 16) for k in (0, 2, 4)] for i in range(0, len(s), 6)], float)
INK = (14, 12, 22)
ROCK = hx('14141d 22222c 34333c 4a474c 645f5e 827b72 a39a8a c3b9a2')      # холодный серый камень
BURNT = hx('0f0b12 1c1319 2e1e24 452c2f 60403c 7f584c a07762 c09a7e')     # обожжённый
SNOW = hx('42546e 6b83a0 9ab2c6 c6d8e2 eef6f8')
MOSS = hx('121f1a 1d3022 2c4429 455a30 66743c')
TALUS = hx('1b1b20 2d2c30 454245 625d5a 827b70')
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16 - .5


def smooth(h, w, size, seed):
    """мягкий шум -1..1"""
    r = np.random.default_rng(seed); g = r.random((int(h / size) + 3, int(w / size) + 3)); Y, X = np.mgrid[:h, :w] / size; y0 = Y.astype(int); x0 = X.astype(int); fy = Y - y0; fx = X - x0; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    return ((g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy) * 2 - 1
def blur(a, n=1):
    for _ in range(n):
        p = np.pad(a, 1, mode='edge'); a = (p[1:-1, 1:-1] * 4 + (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) * 2 + p[:-2, :-2] + p[2:, 2:] + p[:-2, 2:] + p[2:, :-2]) / 16
    return a


SY = .52  # насколько сжата земля вглубь
def relief(seed, w, hgt, dep=.62, tops=None, craters=(), rough=1.0):
    """карта высот: главный гребень из вершин, от него отроги вниз, между ними лощины"""
    r = np.random.default_rng(seed); slope = max(1.3, hgt * 2.15 / w); W = w + 44; D = int(2 * hgt / slope * 1.12) + 44; J, I = np.mgrid[:D, :W].astype(float); cx = W / 2; cy = D * .46
    n1 = smooth(D, W, w * .16, seed + 1); n2 = smooth(D, W, w * .16, seed + 2); n3 = smooth(D, W, 9, seed + 3); n4 = smooth(D, W, 4.2, seed + 4); n5 = smooth(D, W, 20, seed + 5)
    X = I + n1 * w * .055 + n3 * 1.6; Y = J + n2 * w * .055 + smooth(D, W, 9, seed + 6) * 1.6
    if tops is None:
        k = 3 + int(w > 120) + int(w > 160); m = r.integers(1, k - 1) if k > 3 else 1
        tops = [(-.34 + .68 * i / (k - 1) + (r.random() - .5) * .08, (r.random() - .5) * .22, 1.0 if i == m else .42 + r.random() * .4) for i in range(k)]
    P = [(cx + a * w, cy + b * D * .6, c * hgt) for a, b, c in tops]; S = []
    for p, q in zip(P, P[1:]):  # гребень: между вершинами седловина
        mid = ((p[0] + q[0]) / 2 + (r.random() - .5) * 6, (p[1] + q[1]) / 2 + (r.random() - .5) * 8, min(p[2], q[2]) * (.72 + r.random() * .16)); S += [(p, mid), (mid, q)]
    ends = [(P[0], (cx - w * .47, cy + r.random() * D * .1, 3)), (P[-1], (cx + w * .47, cy + r.random() * D * .1, 3))]; S += ends
    for i, p in enumerate(P):  # отроги к зрителю и назад, каждый ломаный
        for an in ([1.0, 1.75, 2.35] if p[2] > hgt * .6 else [1.2, 2.0]) + [-1.2 - r.random() * .8]:
            an += (r.random() - .5) * .5; ln = min(D * .56, p[2] * (.62 + r.random() * .3) + 9) * (1 if an > 0 else .8); a = p; hh = p[2]; n = 3
            for z in range(1, n + 1):
                an += (r.random() - .5) * .7; b = (a[0] + math.cos(an) * ln / n * .95, a[1] + math.sin(an) * ln / n * 1.15, max(1.5, hh * (1 - z / n) ** 1.15 * (.9 + r.random() * .25))); S.append((a, b)); a = b
    H = np.full((D, W), -99.)
    for a, b in S:
        ux, uy = b[0] - a[0], b[1] - a[1]; L = ux * ux + uy * uy + 1e-6; t = np.clip(((X - a[0]) * ux + (Y - a[1]) * uy) / L, 0, 1); d = np.hypot(X - a[0] - t * ux, Y - a[1] - t * uy); top = a[2] + (b[2] - a[2]) * t
        h = top - d * slope * (1 + .22 * n5) - np.minimum(d, 4) * .5; H = np.maximum(H, h)
    # изрезать: мелкие рёбра и уступы, чем выше, тем резче
    up = np.clip(H / hgt, 0, 1); rid = 1 - np.abs(smooth(D, W, 13, seed + 7)) * 2; rid2 = 1 - np.abs(smooth(D, W, 7, seed + 8)) * 2
    H = H + rough * (rid * 4.2 + rid2 * 2.2) * np.clip(H / 14, 0, 1) - 3 * rough
    st = 11.0; lev = H + n1 * 7 + n5 * 3; f = (lev / st) % 1; H = H + (np.clip((f - .35) / .4, 0, 1) - f) * st * .62 * np.clip(H / 12, 0, 1)
    for x, y, R, dp in craters: d = np.hypot((I - cx - x * w) / R, (J - cy - y * D * .6) / R) + n3 * .16; H = np.where(d < 1, np.minimum(H, H - dp * (1 - d ** 3)), H)
    E = np.minimum(np.minimum(I, W - 1 - I), np.minimum(J, D - 1 - J)); H = np.minimum(H, (E - 3) * 2.2 + n3 * 3); H = np.where(H < 4, H * .5 + 1.0 + n3 * 1.4, H); H = blur(np.clip(H, 0, None), 1); H[H < .7] = 0; H[:2] = 0; H[-3:] = 0; H[:, :2] = 0; H[:, -2:] = 0; return H, (n1, n3, n4, n5), up


FIRE = ((255, 214, 110), (244, 126, 40), (168, 48, 24), (1.1, .25, .05))  # жар в трещинах: самое пекло, жар, тлеет, отсвет на камне
COLD = ((232, 252, 255), (128, 206, 240), (52, 120, 184), (.05, .35, .9))
def paint(H, N, C=ROCK, snow=None, seed=0, moss=0.0, glow=None, ice=False, hot_=FIRE):
    """рельеф в картинку: свет слева сверху, падающие тени, снег на пологом, мох снизу"""
    D, W = H.shape; n1, n3, n4, n5 = N; r = np.random.default_rng(seed + 50); G = H + n4 * .5; gx = np.zeros_like(H); gy = np.zeros_like(H); gx[:, 1:-1] = (G[:, 2:] - G[:, :-2]) / 2; gy[1:-1] = (G[2:] - G[:-2]) / 2; nz = 1 / np.sqrt(gx * gx + gy * gy + 1); nx = -gx * nz; ny = -gy * nz
    lx, ly, lz = -.66, .16, .62; lit = nx * lx + ny * ly + nz * lz
    sh = np.zeros_like(H)  # тень: идём к свету и смотрим, нет ли там чего повыше
    for s in range(2, 60, 2):
        q = np.zeros_like(H); dx = int(s * .97); dy = int(-s * .2); a = H[max(0, dy):, :]; q[:, dx:] = H[:, :-dx]; q = np.roll(q, dy, 0); sh = np.maximum(sh, np.clip((q - H - s * .78) / 4, 0, 1))
    hol = np.clip((blur(H, 14) - H) / 7, -1, 1); top = H.max(); alt = H / top
    t = .25 + lit * .66 - sh * .20 - np.clip(hol, 0, 1) * .22 + np.clip(-hol, 0, 1) * .12 + (alt - .4) * .10 + n5 * .035
    strat = np.sin((H + n1 * 9 + n3 * 1.5) * .8); t = t - (strat > .86) * .07 * (nz < .75) - .12 * np.clip(1 - H / 7, 0, 1)
    oy = int(top) + 6; a = np.zeros((int(D * SY) + oy + 10, W + 14, 4), np.uint8); wall = smooth(a.shape[0], W, 4.5, seed + 60) * .11 + smooth(a.shape[0], W, 9, seed + 61) * .13; wall[:, 1:] += np.clip((wall[:, :-1] - wall[:, 1:]) * 3, -.12, .12); ids = np.full(a.shape[:2], -1); K = len(C)
    # падающая тень на землю
    for j in range(D):
        for i in np.nonzero(H[j] > 1)[0]:
            y = int(j * SY + oy); z = int(2 + H[j, i] * .16); a[min(a.shape[0] - 1, y + 2), i:min(W + 13, i + z)] = (8, 10, 18, 120)
    sy = np.round(np.arange(D)[:, None] * SY + oy - H * .86).astype(int)
    for j in range(D - 1):
        y0 = sy[j]; y1 = np.maximum(sy[j + 1], y0 + 1); on = H[j] > .7
        for z in range(int((y1 - y0)[on].max()) if on.any() else 0):
            i = np.nonzero(on & (y0 + z < y1))[0]; y = y0[i] + z; dith = BAYER[y % 4, i % 4]; v = (t[j, i] + (wall[y, i] - .02 if z > 1 else 0)) * K + dith * .5; c = C[np.clip(v, 0, K - 1).astype(int)]
            if glow is not None: g = glow[j, i] - (.10 + wall[y, i] * 2.2) * (z > 2); hot = g > .5; c = np.where(hot[:, None], np.where((g > .8)[:, None], hot_[0], np.where((g > .65)[:, None], hot_[1], hot_[2])), c * (1 + np.clip(g, 0, .4)[:, None] * np.array(hot_[3])))
            if moss: m = (H[j, i] < top * moss * (1 + n5[j, i] * .7)) & (nz[j, i] > .60) & (n3[j, i] > -.35); c = np.where(m[:, None], MOSS[np.clip(t[j, i] * 5.4 + dith, 0, 4).astype(int)], c)
            if snow is not None:
                m = (H[j, i] > top * snow + n1[j, i] * 9 + n3[j, i] * 4) & (nz[j, i] > .36 + .10 * n3[j, i] - .16 * (alt[j, i] > .8)) & (z < 4)
                if ice: m |= (nz[j, i] > .66) & (n5[j, i] > -.5) & (z < 3)
                c = np.where(m[:, None], SNOW[np.clip(.9 + lit[j, i] * 4.0 - sh[j, i] * 1.7 - np.clip(hol[j, i], 0, 1) * 1.2 + dith * .8, 0, 4).astype(int)], c)
            a[y, i] = np.concatenate([np.clip(c, 0, 255), np.full((len(i), 1), 255)], 1); ids[y, i] = j
    # кромка гребня: где передний склон закрывает дальний, светлая грань слева и тёмная щель за ней
    A = a[..., 3] == 255; b = a.copy()
    for y in range(1, a.shape[0]):
        for x in range(1, a.shape[1]):
            if A[y, x] and A[y - 1, x]:
                g = ids[y, x] - ids[y - 1, x]
                if g > 7: b[y - 1, x, :3] = a[y - 1, x, :3] * .62; b[y, x, :3] = np.clip(a[y, x, :3] * 1.14 + 7, 0, 255) if gx[ids[y, x], min(x, W - 1)] > -.4 else a[y, x, :3]
    a = b
    q = np.zeros_like(A); q[1:] |= A[:-1]; q[:-1] |= A[1:]; q[:, 1:] |= A[:, :-1]; q[:, :-1] |= A[:, 1:]; q &= ~A; a[q] = (*INK, 255); return a, W // 2, int(D * .46 * SY + oy), sy


def stones(a, seed, C=TALUS, n=26, snow=False, green=True):
    """осыпь и камни у подножия: прячут ровный край"""
    r = np.random.default_rng(seed + 77); A = a[..., 3] == 255; Hh, W = A.shape; xs = np.nonzero(A.any(0))[0]; bot = {x: np.nonzero(A[:, x])[0].max() if A[:, x].any() else 0 for x in range(W)}
    for k in range(n * 3):
        x = int(xs[0] + r.random() * (len(xs) - 1)); y = bot[x] + int(r.integers(-5, 5)); w = [2, 3, 3, 4, 5, 7, 9][int(r.integers(0, 7 if k < n else 3))]; h = max(2, int(w * .75)); x -= w // 2
        if y + 2 >= Hh or x < 1 or x + w + 2 >= W or y - h < 1: continue
        a[y + 1, x + 1:x + w + 2] = np.where(a[y + 1, x + 1:x + w + 2, 3:] == 255, a[y + 1, x + 1:x + w + 2], np.array((8, 10, 18, 150), np.uint8))
        for v in range(-1, h + 1):
            for u in range(-1, w + 1):
                c = (v in (0, h - 1)) + (u in (0, w - 1)); rim = v in (-1, h) or u in (-1, w)
                if c == 2 or rim and (v in (-1, h) and u in (-1, 0, w - 1, w) or u in (-1, w) and v in (-1, 0, h - 1, h)): continue
                t = 2.6 - (u / max(1, w - 1) - .35) * 2.2 - (v / h - .2) * 2.2 + (r.random() - .5) * .6; col = INK if rim else (SNOW[3] if snow and v == 0 else C[int(np.clip(t + .6, 0, 4))]); a[y - h + 1 + v, x + u] = (*col, 255)
    if green:
        for x in range(xs[0], xs[-1]):
            if r.random() < .34:
                y = bot[x] + 1 + int(r.integers(-1, 2))
                for z in range(int(2 + r.random() * 3)):
                    if 0 <= y - z < Hh: a[y - z, x] = (*(SNOW[2 + z % 2] if snow else MOSS[min(4, 1 + z)]), 255)
    return a


def put(a, b, x, y):
    h, w = b.shape[:2]; m = b[..., 3] > 0; a[y:y + h, x:x + w][m] = b[m]
def bones(a, x, y, k=0):
    """череп, рёбра или кость у входа: те же, что в логове на поле боя"""
    import bones as K
    if k == 0: b = K.skull(0)[0]
    else:
        q = K.Body(26, 18, 5)
        if k == 1: q.rod([(3, 14), (22, 14)], 1.7, 1.5, 1); [q.rod([(6 + i * 5, 14), (4 + i * 5, 9), (6 + i * 5, 4 + i % 2), (9 + i * 5, 4)], 1.4, .6, 2) for i in range(4)]
        else: K.bone(q, 12, 9, -.25, 15, 1.5)
        b = q.draw(soot=.3)
    b = np.clip(b, 0, 255).astype(a.dtype); ys, xs = np.nonzero(b[..., 3]); b = b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = b.shape[:2]; y -= h - 8 if k == 0 else h - 6; x -= (w - 10) // 2 if k == 0 else 0; y, x = max(0, y), max(0, x); h, w = min(h, a.shape[0] - y), min(w, a.shape[1] - x); put(a, b[:h, :w], x, y)


SEAT = (4, 2)
THEME = {  # гора огненного и ледяного дракона: камень, жар, снег, земля вокруг, осыпь, пещера изнутри, отблеск у входа, имя картинок
    'fire': dict(C=BURNT, hot=FIRE, snow=None, ground=((52, 40, 34, 150), (38, 28, 28, 215), (28, 21, 25, 250)), talus=hx('17131a 2c2228 463238 6a4c48 947060'), cave=((30, 14, 18), (255, 220, 120), (246, 146, 46), (190, 64, 28), (100, 28, 28), (46, 16, 26), (20, 9, 19), (9, 5, 13)), shine=(190, 84, 26), pre=''),
    'ice': dict(C=hx('0d1522 182639 263b52 3a566c 557890 7e9fb0 aecbd4 dff0f2'), hot=COLD, snow=.24, ground=((150, 176, 190, 120), (176, 200, 210, 200), (206, 224, 230, 245)), talus=hx('26384c 446078 6c8ca0 9cbcc8 d8ecf0'), cave=((40, 66, 88), (236, 254, 255), (150, 220, 246), (74, 150, 204), (34, 86, 140), (20, 48, 90), (12, 24, 52), (7, 11, 26)), shine=(70, 130, 170), pre='i')}
def lair(seed=27, w=158, h=100, kind='fire'):
    """Драконья гора: массив с расколотой вершиной, пещерой и хозяином на уступе. fire: обожжена, в трещинах лава. ice: в снегу, в трещинах светится лёд"""
    M = THEME[kind]; C_ = M['C']; Q = M['cave']; pre = M['pre']
    tops = [(-.40, .06, .34), (-.24, -.06, .60), (-.03, -.10, 1.0), (.15, .0, .74), (.33, .04, .46)]  # расколотая вершина не посередине
    H, N, _ = relief(seed, w, h, tops=tops, craters=((.055, .02, 11, 26),), rough=1.15); D, W = H.shape; n1, n3, n4, n5 = N; cx, cy = W / 2, D * .46; J, I = np.mgrid[:D, :W].astype(float)
    # площадка перед пещерой: подножие подтёсано, стена отвесная
    fx, fy = cx - 4, D * .80; q = np.hypot((I - fx) / 23, (J - fy) / 26) + n3 * .10; H = np.where((q < 1) & (J > fy - 24), np.minimum(H, 2.2 + n4 * .5), H)
    # уступ для дракона
    lx, ly = cx - w * .25, cy + 6; q = np.hypot((I - lx) / 20, (J - ly) / 13) + n3 * .12 + n1 * .1; lh = np.clip(H[q < 1].mean() + 5, h * .42, h * .60); H = np.where(q < 1, lh + n4 * .6, H); H = np.where((q >= 1) & (q < 1.4) & (H > lh), lh + (H - lh) * (q - 1) / .4, H); H = np.where((q >= 1) & (q < 1.9) & (J > ly), np.maximum(H, lh * (1 - (q - 1) * .75) + n3 * 3), H)
    # жар: кратер, трещины от него и от пещеры
    v = np.abs(smooth(D, W, 25, seed + 31) + n3 * .16); crat = np.hypot(I - cx - .055 * w, J - cy - .02 * D * .6); near = np.clip(1 - crat / 62, 0, 1) ** .8; cave = np.clip(1 - np.hypot((I - fx) / 44, (J - fy + 18) / 44), 0, 1)
    g = np.maximum(near, cave * .95); glow = np.where(v < .055 * g + .004, .42 + g * .52, np.where(v < .13 * g, .40 * g, 0)) + cave * .16 + np.clip(1 - crat / 13, 0, 1) * .5; glow[H < 1.5] *= .3
    a, ax, ay, sy = paint(H, N, C=C_, seed=seed, glow=glow, hot_=M['hot'], snow=M['snow']); A = a[..., 3] == 255; hh_, ww = A.shape; y, x = np.mgrid[:hh_, :ww]
    e = np.hypot((x - cx) / (w * .56), (y - ay - 5) / (D * SY * .47)) + smooth(hh_, ww, 12, seed + 70) * .16 + smooth(hh_, ww, 4, seed + 71) * .08; d = BAYER[y % 4, x % 4]  # выжженная земля вокруг
    for lim, c in zip((1.08, .96, .84), M['ground']): a[(e + d * .14 < lim) & ~A] = c
    stones(a, seed, C=M['talus'], n=34, green=False, snow=kind == 'ice')
    r = np.random.default_rng(seed); X = int(fx); Y = int(sy[int(fy) + 3, X])
    # пещера: рваная арка, внутри темно, снизу жар, сверху каменные зубы
    hw, hh = 17, 31; L = [int(2.2 * math.sin(u * .9) + r.integers(-1, 2)) for u in range(-hw - 2, hw + 3)]
    for u in range(-hw - 2, hw + 3):
        top = hh * (1 - abs((u - 1) / (hw + 2.2)) ** 2.3) + L[u + hw + 2]
        for z in range(-2, int(top) + 3):
            y, x = Y - z, X + u; inn = z < top - 1.2 and abs(u) <= hw - (z > 12)
            if inn:
                f = z / hh; d = f * 1.25 + (abs(u - 2) / hw) ** 2 * .5 + .02 + (BAYER[y % 4, x % 4]) * .16; c = Q[0] if z < 2 + n5[5, u + 40] * 2 else Q[1] if d < .16 else Q[2] if d < .25 else Q[3] if d < .36 else Q[4] if d < .48 else Q[5] if d < .62 else Q[6] if d < .8 else Q[7]
            else: c = tuple(C_[6 if u < -3 and z > 3 else 5 if u < 4 else 3] * (.86 + r.random() * .2)) if (z > top - .6) or abs(u) > hw - (z > 12) else (12, 7, 14)
            a[y, x] = (*[int(min(255, k)) for k in c], 255)
    for u, l in ((-10, 5), (-6, 8), (-2, 5), (2, 9), (6, 5), (10, 6)):  # зубы
        t = int(hh * (1 - abs((u - 1) / (hw + 2.2)) ** 2.3)) - 1
        for z in range(l): k = max(0, int((1 - z / l) * 1.8)); a[Y - t + z, X + u - k:X + u + k + 1] = (*((C_[2] if z < l - 2 else C_[4]) if kind == 'fire' else (C_[6] if z < l - 2 else C_[7])), 255)
    for z in range(1, 11):  # отблеск на площадке
        for u in range(-hw - 6 + z // 2, hw + 7 - z // 2):
            y, x = Y + z, X + u
            if y < a.shape[0] and a[y, x, 3] == 255 and r.random() < .95 - z * .085 - abs(u) * .012: a[y, x, :3] = np.clip(a[y, x, :3] * .7 + np.array(M['shine']) * (.62 - z * .045), 0, 255)
    bones(a, X + 17, Y - 1, 0); bones(a, X - 28, Y + 1, 1); bones(a, X + 9, Y + 7, 2)
    import drake  # хозяин сидит на уступе. На карте он дышит: drake0..7 рисуются поверх пустой горы dragon_. У ледяного впереди i
    drake.wear(kind)
    up, le = 46, 14; a = np.pad(a, ((up, 0), (le, 0), (0, 0))); x, y, X, Y = int(lx) + le + SEAT[0], int(sy[int(ly) + 3, int(lx)]) + up + SEAT[1], X + le, Y + 6 + up; P = {pre + 'dragon_': (a.copy(), X, Y)}
    for i in range(drake.FRAMES): b, bx, by = drake.dragon(i); P[f'{pre}drake{i}'] = b, X - x + bx, Y - y + by; b, bx, by = drake.dragon(i, fly=True); P[f'{pre}fly{i}'] = b, X - x + bx, Y - y + by  # fly — улетает после победы
    b, bx, by = drake.dragon(0); put(a, b, x - bx, y - by); P[pre + 'dragon'] = a, X, Y; drake.wear('fire'); return P



def den(seed=5, w=112, h=58):
    """логово зверей: скальный бугор с норой, из темноты смотрят глаза"""
    H, N, _ = relief(seed, w, h, tops=[(-.32, .0, .62), (-.06, -.08, 1.0), (.18, .0, .70), (.36, .05, .40)], rough=1.1); D, W = H.shape; n1, n3, n4, n5 = N; J, I = np.mgrid[:D, :W].astype(float); fx, fy = W / 2 - 2, D * .74
    q = np.hypot((I - fx) / 17, (J - fy) / 19) + n3 * .10; H = np.where((q < 1) & (J > fy - 16), np.minimum(H, 2 + n4 * .5), H); a, ax, ay, sy = paint(H, N, seed=seed, moss=.45); stones(a, seed, n=20); r = np.random.default_rng(seed); X = int(fx); Y = int(sy[int(fy) + 2, X]); hw, hh = 12, 19
    for u in range(-hw - 2, hw + 3):
        top = hh * (1 - abs((u + 1) / (hw + 2.2)) ** 2.4) + 1.6 * math.sin(u * 1.1) + r.integers(-1, 2)
        for z in range(-1, int(top) + 3): inn = z < top - .8 and abs(u) <= hw; c = (9, 7, 14) if inn and z > 2 else (24, 20, 24) if inn else ROCK[6 if u < -3 else 5 if u < 3 else 2] * (.9 + r.random() * .15); a[Y - z, X + u] = (*[int(k) for k in c], 255)
    for x, y in ((-5, 8), (-2, 8), (4, 6), (6, 6)): a[Y - y, X + x] = (240, 190, 60, 255); a[Y - y + 1, X + x] = (130, 66, 24, 255)
    bones(a, X + 13, Y - 3, 0); bones(a, X - 24, Y - 1, 1); bones(a, X - 2, Y + 4, 2); return a, X, Y + 5


PEAKS = ((3, 122, 84), (4, 150, 92), (5, 172, 78), (6, 104, 92), (13, 90, 52), (14, 138, 66), (17, 118, 100), (19, 184, 90))
def everything():
    P = {}
    for i, (s, w, h) in enumerate(PEAKS):
        H, N, _ = relief(s, w, h); a, x, y, _ = paint(H, N, snow=.68 if h > 80 else None, seed=s, moss=.34); P[f'peak{i}'] = stones(a, s), x, y; a, x, y, _ = paint(H, N, snow=.34, seed=s, ice=True); P[f'speak{i}'] = stones(a, s, snow=True), x, y
    P.update(lair()); P.update(lair(kind='ice')); P['lair'] = den(); return P


if __name__ == '__main__':
    import sys
    from PIL import Image
    if len(sys.argv) > 2: P = lair(int(sys.argv[2]), kind=sys.argv[3]); a, x, y = P[THEME[sys.argv[3]]['pre'] + 'dragon']; o = Image.new('RGB', a.shape[1::-1], (74, 88, 44)); q = Image.fromarray(a); o.paste(q, (0, 0), q); o.resize((o.width * 5, o.height * 5), 0).save(sys.argv[1]); print(a.shape, x, y); sys.exit()
    o = Image.new('RGB', (960, 900), (74, 88, 44)); x = y = m = 0
    for a, _, _ in everything().values():
        if x + a.shape[1] > 960: x = 0; y += m; m = 0
        q = Image.fromarray(a); o.paste(q, (x, y), q); x += a.shape[1]; m = max(m, a.shape[0])
    o = o.crop((0, 0, 960, y + m)); o.resize((o.width * 2, o.height * 2), 0).save(sys.argv[1])
