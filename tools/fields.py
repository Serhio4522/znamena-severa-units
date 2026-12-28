"""Поля боя: полы (art/floor_*.png, бесшовные 512x512) и предметы (art/field.png + data/field.json).
python -B fields.py [полы|предметы]. Манера старых полей 6.2.0, но точка в точку с бойцами."""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import land, relief, palace, bones, bridge
from land import hx, blank, ell
OUT = Path(__file__).resolve().parent.parent
N = 512
INK = (16, 14, 32)


# ================================================================ шум и палитры
def noise(size, seed):
    """бесшовный шум 0..1, size — размер пятен в точках"""
    r = np.random.default_rng(seed); w = np.fft.fft2(r.standard_normal((N, N))); f = np.fft.fftfreq(N)
    g = np.exp(-(f[:, None] ** 2 + f[None] ** 2) * (size * 2.2) ** 2); a = np.fft.ifft2(w * g).real
    return np.clip(.5 + (a - a.mean()) / a.std() * .2, 0, 1)


def pal(s): return np.array(hx(s.replace(' ', '')), float)
def paint(t, P, seed, jit=.55):
    """число 0..1 -> цвет палитры, границы между цветами рваные"""
    r = np.random.default_rng(seed); q = t * len(P) - .5 + (r.random(t.shape) - .5) * jit
    return P[np.clip(np.round(q), 0, len(P) - 1).astype(int)].copy()
def dot(a, x, y, c): a[int(y) % N, int(x) % N, :3] = c


# ================================================================ полы
def stones(P, seed, hs=(22, 30), ws=(34, 64), moss=None, amount=.5):
    """кладка: ряды камней разной ширины, фаска, швы, трещины, мох в швах"""
    r = np.random.default_rng(seed); Y, X = np.mgrid[:N, :N].astype(float)
    wob = noise(5, seed + 1) - .5; wob2 = noise(5, seed + 2) - .5; x = (X + wob * 9) % N; y = (Y + wob2 * 9) % N
    rows = [0]
    while rows[-1] < N - hs[1]: rows.append(rows[-1] + int(r.integers(*hs)))
    if N - rows[-1] < hs[0] * .7: rows.pop()
    rows.append(N); rows = np.array(rows); ri = np.clip(np.searchsorted(rows, y, 'right') - 1, 0, len(rows) - 2)
    d = np.zeros((N, N)); up = np.zeros((N, N)); tone = np.zeros((N, N)); lf = np.zeros((N, N))
    for k in range(len(rows) - 1):
        m = ri == k; cs = [0]; h = rows[k + 1] - rows[k]
        while cs[-1] < N - ws[1]: cs.append(cs[-1] + int(r.integers(*ws)))
        if N - cs[-1] < ws[0] * .7: cs.pop()
        cs.append(N); cs = np.array(cs); xx = (x[m] + r.integers(0, N)) % N; ci = np.clip(np.searchsorted(cs, xx, 'right') - 1, 0, len(cs) - 2)
        u = xx - cs[ci]; w = (cs[1:] - cs[:-1])[ci]; v = y[m] - rows[k]; T = r.random(len(cs)); eu = np.minimum(u, w - u); ev = np.minimum(v, h - v)
        dd = np.minimum(eu, ev); co = (eu < 5) & (ev < 5); dd[co] = np.maximum(0, 5 - np.hypot(5 - eu[co], 5 - ev[co])); d[m] = dd; up[m] = np.minimum(v, u + 1); lf[m] = np.minimum(h - v, w - u + 1); tone[m] = T[ci]
    t = .34 + tone * .26 + (noise(26, seed + 3) - .5) * .5 + (noise(3, seed + 4) - .5) * .22
    t += np.where(up < 3.4, .17, 0) - np.where(lf < 4, .16, 0); t = np.where(d < 1.7, .02 + noise(3, seed + 5) * .12, t)
    a = paint(np.clip(t, 0, 1), P, seed + 6)
    for _ in range(46):  # трещины и сколы
        cx, cy = r.integers(0, N, 2); q = r.random() * 6.28
        for i in range(int(r.integers(8, 26))): dot(a, cx, cy, P[0] * .9 + P[1] * .1); dot(a, cx + 1, cy + 1, P[-2]) if i % 3 == 0 else 0; q += (r.random() - .5) * 1.1; cx += math.cos(q); cy += math.sin(q) * .8
    for _ in range(500): x0, y0 = r.integers(0, N, 2); dot(a, x0, y0, P[int(r.integers(1, len(P)))])
    if moss is not None:
        g = noise(34, seed + 8) + np.where(d < 3.2, .13, 0) + (noise(3, seed + 9) - .5) * .5; m = g > 1.02 - amount * .5; b = paint(np.clip((g - .5) * 1.1 + (noise(4, seed + 10) - .5) * .7, 0, 1), moss, seed + 11); a[m] = b[m]
        ys, xs = np.nonzero(m); k = r.choice(len(ys), min(len(ys) // 26, 2200), replace=False)
        for i in k: blade(a, xs[i], ys[i], moss, r, 2)
    return a


def blade(a, x, y, P, r, h=4):
    n = int(r.integers(2, h + 2)); s = (r.random() - .5) * .9; c = P[int(r.integers(len(P) - 3, len(P)))]; dot(a, x + 1, y + 1, P[0])
    for i in range(n): dot(a, x + s * i, y - i, P[max(1, len(P) - 4)] if i == 0 else c)


def grass(P, seed, n=7600, bloom=260, cols='f4f0dc f6d768 e8a0b4 bcd4f4'):
    r = np.random.default_rng(seed); t = .5 + (noise(70, seed) - .5) * .7 + (noise(16, seed + 1) - .5) * .5 + (noise(3, seed + 2) - .5) * .35; a = paint(np.clip(t - .06, 0, 1), P, seed + 3)
    k = noise(22, seed + 4)
    for _ in range(n):
        x, y = r.integers(0, N, 2)
        if k[y, x] + r.random() * .5 > .58: blade(a, x, y, P, r, 5)
    for _ in range(420):  # клевер и листики
        x, y = r.integers(0, N, 2); c = P[int(r.integers(2, len(P)))]; [dot(a, x + i, y + j, c) for i, j in ((0, 0), (2, 0), (1, -1))]; dot(a, x + 1, y + 1, P[0])
    C = pal(cols)
    for _ in range(bloom):
        x, y = r.integers(0, N, 2)
        if k[(y + 200) % N, x] < .5: continue
        c = C[int(r.integers(len(C)))]; [dot(a, x + i, y + j, c) for i, j in ((0, 0), (1, 0), (0, -1), (1, -1))]; dot(a, x, y - 1, c * .4 + 153); dot(a, x + 1, y + 1, P[0])
    return a


def dirt(P, seed, pebbles=520, big=14):
    r = np.random.default_rng(seed); t = .5 + (noise(50, seed) - .5) * .7 + (noise(9, seed + 1) - .5) * .5 + (noise(2.4, seed + 2) - .5) * .4; a = paint(np.clip(t, 0, 1), P, seed + 3)
    for i in range(pebbles):
        x, y = r.integers(0, N, 2); w = r.integers(2, 5) if i > big else r.integers(6, 11); h = max(2, int(w * .7)); G = pal('4a4650 6e6a70 928e8e b8b4ac')
        for j in range(h + 1):
            for q in range(w + 1):
                u = (q - w / 2) / (w / 2 + .01); v = (j - h / 2) / (h / 2 + .01)
                if u * u + v * v <= 1.15: dot(a, x + q, y + j, G[int(np.clip(1.7 - (u + v) * 1.3 + r.random() * .6, 0, 3))])
        for q in range(w): dot(a, x + q + 1, y + h + 1, P[0])
    for _ in range(26):
        cx, cy = r.integers(0, N, 2); q = r.random() * 6.28
        for i in range(int(r.integers(10, 30))): dot(a, cx, cy, P[0]); q += (r.random() - .5) * .9; cx += math.cos(q); cy += math.sin(q) * .7
    return a


def snow(seed):
    r = np.random.default_rng(seed); P = pal('6d8ba0 86a4b4 9dbac6 b4ccd4 c8dce0 dceaec eef6f6'); h = noise(40, seed) * .7 + noise(13, seed + 1) * .3
    sl = h - np.roll(h, (3, 3), (0, 1)); t = .58 + sl * 5.5 + (h - .5) * .35 + (noise(2.5, seed + 2) - .5) * .16; a = paint(np.clip(t, 0, 1), P, seed + 3, .4)
    for _ in range(700): x, y = r.integers(0, N, 2); dot(a, x, y, (255, 255, 255))
    G = pal('3f5a50 5a7a5c 7f9a68 a8b880')
    for _ in range(240): x, y = r.integers(0, N, 2); [blade(a, x + int(r.integers(-3, 4)), y, G, r, 3) for _ in range(3)]
    return a


def basalt(seed):
    """застывшая лава: глыбы и трещины. Где светится — альфа меньше 255"""
    r = np.random.default_rng(seed); p = r.random((150, 2)) * N; Y, X = np.mgrid[:N, :N].astype(float); X = X + (noise(7, seed) - .5) * 14; Y = Y + (noise(7, seed + 1) - .5) * 14; f1 = np.full((N, N), 1e9); f2 = f1.copy(); who = np.zeros((N, N), int)
    for i, (px, py) in enumerate(p):
        dx = np.abs(X - px); dy = np.abs(Y - py); dx = np.minimum(dx, N - dx); dy = np.minimum(dy, N - dy) * 1.25; q = np.hypot(dx, dy); m = q < f1; f2 = np.where(m, f1, np.minimum(f2, q)); who[m] = i; f1 = np.where(m, q, f1)
    e = f2 - f1; T = r.random(len(p))[who]; P = pal('120e18 1e1822 2c222c 3a2d36 4a3a40 5e4a4c'); t = .3 + T * .26 + (noise(9, seed + 2) - .5) * .6 + np.where(e < 7, -.12, 0) + np.where((e > 7) & (e < 10), .1, 0); a = paint(np.clip(t, 0, 1), P, seed + 3)
    hot = noise(44, seed + 5); G = pal('7a1f1c c23a1c f0701e ffae34 ffe27a'); g = (hot - .46) * 9; m = (e < 1.5 + np.clip(g, 0, 3.4)) & (g > 0); c = np.clip((g + 2.4 - e * 1.1) / 5, 0, 1); b = paint(c, G, seed + 6, .4); a[(e < 2) & ~m] = P[0] * .7; a[m] = b[m]
    A = np.full((N, N), 255.); A[m] = 200; halo = (e < 9) & (hot > .55) & ~m; a[halo] = a[halo] * .75 + np.array([120, 34, 14]) * .35
    return np.dstack([a, A])


def planks(seed):
    r = np.random.default_rng(seed); P = pal('2a1a1c 4a2e26 66402c 815438 9c6a44 b98656 d4a570'); a = np.zeros((N, N, 3)); y = 0
    while y < N:
        h = 16; x = -int(r.integers(0, 90)); n0 = noise(3, seed + y)[:h]
        while x < N:
            w = int(r.integers(90, 170)); T = r.random() * .2
            for j in range(h):
                for i in range(max(0, x), min(N, x + w)):
                    v = .45 + T + (n0[j, i // 5 % N] - .5) * .5 + (.2 if j == 1 else -.18 if j == h - 2 else 0); a[(y + j) % N, i] = P[0] if j == h - 1 or i == x + w - 1 else P[int(np.clip(v * 7, 1, 6))]
            for i in (x + 4, x + w - 6):
                if 0 <= i < N: dot(a, i, y + 7, (24, 22, 40)); dot(a, i, y + 6, (150, 160, 180))
            x += w
        y += h
    return a


def tiles(seed):
    """полированные плиты зала в шахматном порядке"""
    A, B = pal('2c2a38 454253 5c596a 757180 918c94 b4aeac'), pal('1c1c2a 2c2d40 3c3f54 4e5268 666b7e 888d9a'); r = np.random.default_rng(seed); a = np.zeros((N, N, 3)); n = noise(16, seed); n2 = noise(4, seed + 1); q = 32
    for y in range(N):
        for x in range(N):
            i, j = x // q, y // q; P = A if (i + j) % 2 else B; u, v = x % q, y % q; t = .42 + ((i * 7 + j * 13) % 5) * .02 + (n[y, x] - .5) * .35 + (n2[y, x] - .5) * .22 + (.14 if u == 1 or v == 1 else -.12 if u == q - 2 or v == q - 2 else 0) + (.10 if abs(u - v + 6) < 3 and (i * 3 + j) % 4 == 0 else 0); a[y, x] = P[0] * .8 if u in (0, q - 1) or v in (0, q - 1) else P[int(np.clip(t * 6 + (r.random() - .5) * .4, 1, 5))]
    return a


def floors():
    MOSS = pal('16302a 1e4230 2c5634 40703a 5c8c44'); W = pal('24262e 3b3e44 505354 666762 7b796d 928e7c aaa58e')
    def save(n, a): a = np.clip(a, 0, 255).astype(np.uint8); Image.fromarray(a if a.shape[2] == 4 else np.dstack([a, np.full((N, N), 255, np.uint8)])).save(OUT / 'art' / f'floor_{n}.png'); print('пол', n)
    save('court', stones(W, 11, moss=MOSS, amount=.36))
    save('crypt', stones(pal('0e101c 1a1d2e 262b40 343b54 434c68 56617e 6e7a94'), 31, (34, 46), (44, 78), pal('10282c 183a38 245244 387454 5c9c68'), .16))
    save('ruin', stones(pal('1c222c 2e3840 3e4a50 50605f 66756c 7e8a7c'), 47, (20, 28), (30, 54), MOSS, .62))
    save('grass', grass(pal('1c3d2c 285234 36663a 477a3e 5f9044 7fa84e a2c05c'), 61))
    save('forest', grass(pal('12302c 1a4032 245238 32663c 467c42 60944a'), 71, bloom=130, cols='ffe88a c8e8ff f4f0dc'))
    save('dirt', dirt(pal('4a3428 624634 7a5a40 926f4e a8865f bf9f74'), 81))
    save('rock', dirt(pal('2e3036 40434a 54565c 6a6a6c 807f7c 989488'), 91, 700, 40))
    save('snow', snow(101)); save('lava', basalt(111)); save('planks', planks(121)); save('hall', tiles(131)); lair_floors()


def lair_floors():  # логова хозяев: лёд и гнилая топь
    import lairs; lairs.floors(lambda n, a: (Image.fromarray(np.dstack([np.clip(a, 0, 255).astype(np.uint8), np.full((N, N), 255, np.uint8)])).save(OUT / 'art' / f'floor_{n}.png'), print('пол', n)))


# ================================================================ предметы
def outline(a, w=1, col=INK):
    """чернильный контур вокруг непрозрачного"""
    for _ in range(w):
        m = a[..., 3] > 200; q = np.zeros_like(m); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; q &= ~m; a[q] = (*col, 255)
    return a


def wall_tex(w, h, P, seed, bh=9, bw=(12, 22), moss=.12):
    """кирпич для стен: w x h"""
    r = np.random.default_rng(seed); a = np.zeros((h, w, 3)); y = 0; k = 0; M = pal('1e4230 2c5634 40703a 6a9a4c')
    while y < h:
        x = -int(r.integers(0, bw[1]))
        while x < w:
            q = int(r.integers(*bw)); T = .42 + r.random() * .26
            for j in range(bh):
                for i in range(q):
                    if 0 <= y + j < h and 0 <= x + i < w:
                        v = 0 if j == bh - 1 or i == q - 1 else T + (.16 if j == 0 or i == 0 else -.12 if j == bh - 2 or i == q - 2 else 0) + (r.random() - .5) * .12
                        a[y + j, x + i] = P[0] if v == 0 else P[int(np.clip(v * len(P), 1, len(P) - 1))]
            if r.random() < moss: [a.__setitem__((min(h - 1, y + bh - 1 - int(r.random() * 3)), int(np.clip(x + r.random() * q, 0, w - 1))), M[int(r.integers(4))]) for _ in range(9)]
            x += q
        y += bh; k += 1
    return a


STONE = pal('23262f 3a3f49 525862 6b717a 868b90 a3a6a4 c2c2b8')
DARKS = pal('0e101c 1c2032 2a3048 3a425e 4e5876 68748e 8a96aa')
SNOWS = pal('5d7486 86a0b0 a9c1cb c8dbe0 e4eff0 fbffff')
WOODS = pal('2a1a1c 4a2e26 6a432e 8a5c3a a87a4a c89a62 e4c08a')


def solid(a, x, y, t):
    """положить текстуру t (h, w, 3) в a"""
    h, w = t.shape[:2]; a[y:y + h, x:x + w, :3] = np.clip(t, 0, 255); a[y:y + h, x:x + w, 3] = 255


def crenel(P, w, seed, h=13, tooth=12, gap=7, cap=None):
    """зубцы стены: w x h"""
    a = blank(w, h); t = wall_tex(w, h, P, seed, 7)
    for x in range(w):
        z = x % (tooth + gap) < tooth; y0 = 0 if z else h - 4; a[y0:, x, :3] = t[y0:, x]; a[y0:, x, 3] = 255; a[y0, x, :3] = P[-1]; a[y0 + 1, x, :3] = P[-2]
        e = x % (tooth + gap)
        if z and e in (0, tooth - 1): a[y0:h - 4, x, :3] = P[0 if e else -2]
        if cap is not None: a[y0:y0 + 3, x, :3] = cap[-1 - (x * 7 % 3 == 0)]
    return a


def wall(P, seed, w=76, h=64, cap=None):
    """кусок стены спереди, стыкуется сам с собой"""
    a = blank(w, h + 13); solid(a, 0, 13, wall_tex(w, h, P, seed)); a[:13] = crenel(P, w, seed, cap=cap); a[13:15, :, :3] = P[0]; a[15:19, :, :3] = P[-2]; a[15, :, :3] = P[-1]; a[19:21, :, :3] = P[1]
    f = np.linspace(1.06, .62, h)[:, None, None]; a[13:, :, :3] = np.clip(a[13:, :, :3] * f, 0, 255); a[-3:, :, :3] = P[0]; return a, 0, h + 13


def turret(P, seed, w=46, h=92, roof=None, cap=None):
    """круглая башня: зубцы или острая крыша"""
    H = h + (46 if roof is not None else 10) + 8; W = w + 14; a = blank(W, H); x0 = 7; y0 = H - h - 4; t = wall_tex(w, h, P, seed); u = (np.arange(w) + .5) / w; sh = 1.16 - 1.0 * np.abs(u - .3) ** 1.25; t = t * sh[None, :, None]
    ell(a, W / 2 + 5, H - 6, w * .56, 7, (8, 12, 24), 110)
    for i in range(w): q = int(4 * math.sin(math.pi * u[i])); a[y0:H - 7 + q, x0 + i, :3] = np.clip(np.vstack([t[:, i], np.repeat(t[-1:, i], 9, 0)])[:H - 7 + q - y0], 0, 255); a[y0:H - 7 + q, x0 + i, 3] = 255
    b = crenel(P, w + 8, seed + 1, 15, 9, 5, cap); b[..., :3] = np.clip(b[..., :3] * np.interp(np.arange(w + 8), np.arange(w) * (w + 8) / w, sh)[None, :, None], 0, 255); s = b[..., 3] > 0; a[y0 - 6:y0 + 9, x0 - 4:x0 + w + 4][s] = b[s]; a[y0 + 9:y0 + 11, x0:x0 + w, :3] = P[0]
    for wx, wy in ((w // 2 - 3, 26), (w // 2 - 3, 56)):
        if y0 + wy + 14 < H - 8: a[y0 + wy - 1:y0 + wy + 13, x0 + wx - 1:x0 + wx + 8, :3] = P[-1]; a[y0 + wy:y0 + wy + 13, x0 + wx:x0 + wx + 7, :3] = (18, 14, 30); a[y0 + wy + 3:y0 + wy + 12, x0 + wx + 1:x0 + wx + 6, :3] = (255, 178, 70); a[y0 + wy + 3:y0 + wy + 7, x0 + wx + 2:x0 + wx + 5, :3] = (255, 226, 130)
    if roof is not None:
        cx = W / 2 - .5; top = 3; bot = y0 + 2
        for y in range(top, bot):
            k = (y - top) / (bot - top); q = k * (w / 2 + 7)
            for x in range(int(cx - q), int(cx + q) + 1):
                f = (x - cx) / max(1, q); v = 3.4 - f * 2.2 + (1 if (y % 6) == 0 else 0) - (1.4 if (y % 6) == 5 else 0) - (.9 if (x + (y // 6) * 4) % 8 == 0 else 0); a[y, x] = (*roof[int(np.clip(v, 0, len(roof) - 1))], 255)
        a[top - 3:top + 1, int(cx):int(cx) + 2] = (255, 214, 100, 255)
    return outline(a), W // 2, H - 8


def lowwall(P, seed, cap=None, w=58, broken=False):
    """низкая стенка-укрытие: стоит у нижнего края клетки"""
    h = 20; a = blank(w + 8, h + 12); t = wall_tex(w, h, P, seed, 7, (9, 16), .4); r = np.random.default_rng(seed); ell(a, w / 2 + 6, h + 7, w * .52, 5, (6, 12, 20), 110); y0 = 6
    for x in range(w):
        k = x // 10; cut = [0, 5, 0, 6, 1, 0][(k + seed) % 6] if not broken else [0, 7, 11, 4, 0, 9][(k + seed) % 6]; e = min(x, w - 1 - x); cut += 5 if e < 3 else 0; a[y0 + cut:y0 + h, x + 4, :3] = t[cut:, x]; a[y0 + cut:y0 + h, x + 4, 3] = 255; C = P if cap is None else cap; a[y0 + cut:y0 + cut + 2, x + 4, :3] = C[-1]; a[y0 + cut + 2:y0 + cut + 4, x + 4, :3] = C[-2]; a[y0 + h - 3:y0 + h, x + 4, :3] *= 1; a[y0 + h - 2:y0 + h, x + 4, :3] = P[0]
    return outline(a), w // 2 + 4, h - 2


def over(a, b, x, y):
    """наложить картинку b на a"""
    h, w = b.shape[:2]; X0, Y0 = max(0, x), max(0, y); X1, Y1 = min(a.shape[1], x + w), min(a.shape[0], y + h); s = b[Y0 - y:Y1 - y, X0 - x:X1 - x]; q = a[Y0:Y1, X0:X1]; A = s[..., 3:] / 255.; al = q[..., 3:] / 255.; o = A + al * (1 - A)
    q[..., :3] = np.where(o > 0, (s[..., :3] * A + q[..., :3] * al * (1 - A)) / np.maximum(o, 1e-6), 0); q[..., 3:] = o * 255; return a


def tree(kind, C, seed, k=2.3, sn=False):
    r = np.random.default_rng(seed)
    if kind == 'leaf': a, cx, by = land.leaf(r, C, k, sn); return a, cx, by
    h = int(76 * k / 2.3); w = int(44 * k / 2.3); W = w + 16; a = blank(W, h + 14); cx = W // 2; by = h + 6; ell(a, cx + 5, by, w * .5, 6, (8, 26, 30), 100); a[by - 9:by + 1, cx - 2:cx + 3] = (*hx('4a2c24')[0], 255); a[by - 9:by, cx - 2] = (*hx('8a5a3a')[0], 255); T = 6
    for tier in range(T):
        y0 = int(h * tier / T * .86); hh = int(h * .30); q0 = (.2 + .8 * (tier + 1) / T) * w / 2
        for j in range(hh):
            q = q0 * (j / hh) ** .8 + 1
            for x in range(-int(q) - 1, int(q) + 2):
                e = abs(x) / (q + .5) + r.random() * .16 + (.12 if (x + tier * 3) % 5 < 2 and j > hh - 4 else 0)
                if e > 1.05 or y0 + j + 2 >= by - 3: continue
                v = 1.9 - x / q * 1.2 - j / hh * 1.5 + (r.random() - .5) * 1.0; c = C[int(np.clip(round(v + .3), 0, 3))]
                if sn and j < hh * .55 and x < q * .6 and r.random() < .85: c = C[3]
                a[y0 + j + 2, cx + x] = (*c, 255)
    return a, cx, by


def oak(C, seed, k=1.0, sn=False):
    """большое дерево: толстый ствол с корнями, крона из шаров, листья точками"""
    r = np.random.default_rng(seed); w = int(66 * k); h = int(74 * k); a = blank(w + 18, h + 12); cx = w // 2 + 6; by = h + 5; B = hx('38201e 5a3426 7e4e34 a87248 c89464'.replace(' ', '')); ell(a, cx + 6, by, w * .46, 8, (8, 26, 26), 110); tw = 4.2 * k
    for y in range(int(h * .5), by + 2):
        q = tw + max(0, y - by + 9) ** 1.5 * .32
        for x in range(int(-q), int(q) + 1): a[y, cx + x] = (*B[int(np.clip(2.6 - x / q * 1.8 + (r.random() - .5) * 1.2, 0, 4))], 255)
    L = []; cy = h * .37
    for i in range(int(26 * k)): q = r.random() * 6.283; m = r.random() ** .5; L.append((cx + math.cos(q) * m * w * .33, cy + math.sin(q) * m * h * .25, (6.4 + r.random() * 4.2) * k))
    L.sort(key=lambda b: b[1] - b[0] * .12)
    for x, y, q in L: ell(a, x + 1, y + 2.4, q + 1.4, q + 1.2, C[0])
    for x, y, q in L:
        ell(a, x, y, q, q * .92, C[1]); ell(a, x - .8, y - 1, q * .84, q * .76, C[2]); ell(a, x - q * .26, y - q * .32, q * .52, q * .44, C[3])
        for _ in range(int(q * 3.4)):
            z = r.random() * 6.283; m = r.random() ** .5; u = x + math.cos(z) * m * q; v = y + math.sin(z) * m * q * .9; t = -(u - x) / q - (v - y) / q; c = C[4 if t > .75 else 3 if t > .2 else 2 if t > -.5 else 0]; a[max(0, int(v)), max(0, int(u)):int(u) + 2] = (*c, 255)
        if sn:
            for _ in range(int(q * 3)): a[max(0, int(y - q * .75 + r.random() * q * .4)), int(x + (r.random() - .5) * q * 1.5)] = (*C[4], 255)
    return outline(a, 1, tuple(int(v * .55) for v in C[0])), cx, by - 1


def statue(P=STONE):
    """каменный рыцарь на постаменте: из стойки Паладина"""
    im = Image.open(OUT.parent / 'znamena-severa-units' / 'art' / 'hero' / 'idle64' / 'hero_paladin.png').convert('RGBA'); im = im.crop(im.getbbox()); s = np.array(im).astype(float); L = (s[..., :3] @ [.3, .55, .15]) / 255; g = np.zeros(s.shape, np.uint8); g[..., :3] = P[np.clip((L * .95 + .04) * len(P), 0, len(P) - 1).astype(int)]; g[..., 3] = np.where(s[..., 3] > 120, 255, 0)
    h, w = g.shape[:2]; W = max(w, 56) + 14; a = blank(W, h + 30); ell(a, W / 2 + 5, h + 22, 31, 6, (8, 14, 26), 110); x = (W - 50) // 2; solid(a, x, h + 2, wall_tex(50, 20, P, 5, 10, (16, 25), .3)); a[h + 1:h + 5, x - 3:x + 53, :3] = P[-2]; a[h + 1:h + 5, x - 3:x + 53, 3] = 255; a[h + 1, x - 3:x + 53, :3] = P[-1]; a[h + 5, x:x + 50, :3] = P[0]; outline(a); over(a, g, (W - w) // 2, 4); return a, W // 2, h + 12


def column(P, seed, h=78, broken=False):
    w = 26; H = h + 22; a = blank(w + 22, H); cx = (w + 20) // 2; ell(a, cx + 5, H - 7, 20, 6, (6, 10, 24), 120); r = np.random.default_rng(seed); top = 9 if not broken else 38 + seed % 3 * 6
    for x in range(w):
        u = (x + .5) / w; sh = .82 - abs(u - .3) * .85 - (.16 if x % 5 == 0 else 0)
        for y in range(top + (int(r.random() * 5 + 5 * math.sin(x * .6)) if broken else 0), H - 12): a[y, x + cx - w // 2] = (*P[int(np.clip((sh + (r.random() - .5) * .1) * len(P), 1, len(P) - 1))], 255)
    for y0, hh in ((H - 14, 8), (3, 8)):
        if y0 == 3 and broken: continue
        for x in range(-18, 18):
            for y in range(hh): a[y0 + y, cx + x] = (*P[int(np.clip((.8 - (x + 18) / 36 * .55 + (.2 if y < 2 else -.2 if y > hh - 3 else 0)) * len(P), 1, len(P) - 1))], 255)
    return outline(a), cx, H - 14


def brazier(P=DARKS):
    """жаровня: огонь поверх рисует игра"""
    a = blank(34, 44); ell(a, 19, 39, 13, 4, (6, 10, 24), 120)
    for y in range(12, 24):
        q = 14 - max(0, y - 14) * .75
        for x in range(int(-q), int(q)): a[y, 16 + x] = (*P[int(np.clip((.75 - (x + 14) / 28 * .6 + (.2 if y < 14 else 0)) * 7, 1, 6))], 255)
    for y in range(24, 39): a[y, 14:19] = (*P[3], 255); a[y, 14] = (*P[5], 255); a[y, 18] = (*P[1], 255)
    a[36:40, 8:25] = (*P[3], 255); a[36, 8:25] = (*P[5], 255); a[12:14, 5:28] = (*P[5], 255); a[10:12, 8:25] = (255, 150, 50, 255); a[9:11, 11:22] = (255, 214, 110, 255); return outline(a), 16, 37


def art(f, w=160):
    """предмет кистью бойцов (kit.Art)"""
    sys.path.insert(0, str(OUT.parent / 'znamena-severa-units' / 'art' / 'folk')); import folk; from kit import Art, OX, OY
    a = Art(); a.layers.clear(); a.order.clear(); a.use('body')
    with a.at(80 - OX, 80 - OY): f(a)
    im = a.compose(); return np.array(im)


def shadowed(a, rx, ry=6):
    b = blank(160, 160); ell(b, 84, 81, rx, ry, (6, 12, 22), 115); over(b, a, 0, 0); return b, 80, 78


def barrels():
    def f(a):
        for x, y, s in ((-13, -30, 1), (13, -28, 1), (0, -10, 1.12)):
            with a.at(x, y, 0, s): a.S('wood', -11, -12, 11, -12, 14, 0, 11, 13, -11, 13, -14, 0, vol=4); [a.L('iron', 3, -12.6, q, 12.6, q, vol=1) for q in (-6.5, 7)]; a.E('leath', 0, -12, 11, 3.6, vol=1); a.l('leath', 0, 1, -4, -8, -4, 10); a.l('leath', 0, 1, 4, -8, 4, 10)
    return shadowed(art(f), 32, 8)
def crates():
    def f(a):
        for x, y, s in ((-12, -13, 14), (14, -12, 13), (2, -37, 13)):
            a.R('wood', x - s, y - s, 2 * s, 2 * s, vol=2); a.R('leath', x - s, y - s, 2 * s, 5, vol=1); a.R('leath', x - s, y + s - 5, 2 * s, 5, vol=1); a.L('leath', 4, x - s + 3, y - s + 6, x + s - 3, y + s - 6, vol=1); [a.E('gold', x + i * (s - 3), y + j * (s - 3), 1.4, 1.4, vol=0, ink=False) for i in (-1, 1) for j in (-1, 1)]
    return shadowed(art(f), 32, 8)
def hay():
    def f(a):
        a.S('gold', -27, 0, -26, -22, -14, -38, 6, -42, 22, -30, 28, -10, 26, 2, 0, 5, vol=9); [a.l('gold', t, 1.4, x, y, x + dx, y + 12) for t, x, y, dx in ((0, -18, -20, -4), (4, -8, -34, -5), (0, 2, -30, 1), (4, 12, -24, 4), (0, 18, -14, 3), (4, -14, -8, -3), (4, 4, -14, 1), (0, -2, -10, -2), (0, 10, -36, 5))]
        # вилы воткнуты зубьями в стог, наружу торчит черенок
        X, Y, dx, dy = 15, -41, .64, -.77; a.L('wood', 3, X, Y, X + dx * 27, Y + dy * 27, vol=1)
        for q in (-5, 0, 5): a.L('steel', 1.8, X - dy * q, Y + dx * q, X - dy * q - dx * 11, Y + dx * q - dy * 11, vol=0)
        a.L('steel', 2.4, X + dy * 6, Y - dx * 6, X - dy * 6, Y + dx * 6, vol=0)
        a.S('gold', -2, -33, 6, -36, 14, -33, 22, -27, 20, -20, 8, -22, 0, -26, vol=3, ink=False); [a.l('gold', t, 1.4, x, y, x + q, y + 9) for t, x, y, q in ((4, 5, -35, -3), (0, 12, -33, 2), (4, 18, -29, 3), (0, 1, -31, -4))]
    return shadowed(art(f), 32, 8)
def cart():
    def f(a):
        a.S('gold', -20, -30, -8, -38, 10, -36, 22, -28, vol=4); a.P('wood', -30, -28, 28, -28, 24, -10, -26, -10, vol=3); [a.l('leath', 0, 1.2, -28, y, 26, y) for y in (-22, -16)]; a.L('wood', 4, 26, -16, 40, -4, vol=1)
        for x in (-14, 12): a.E('leath', x, -4, 10, 10, vol=1); a.E('wood', x, -4, 7, 7, vol=1); [a.l('leath', 0, 1.4, x - 7 * math.cos(q), -4 - 7 * math.sin(q), x + 7 * math.cos(q), -4 + 7 * math.sin(q)) for q in (0, .8, 1.57, 2.36)]; a.E('gold', x, -4, 2, 2, vol=0)
    return shadowed(art(f), 36, 7)
def well():
    """колодец: ворот с верёвкой и ручкой, окованное ведро, тёсовая крыша, кладка из отдельных камней, вода внизу блестит"""
    sys.path.insert(0, str(OUT.parent / 'znamena-severa-units' / 'art' / 'folk')); import folk; from kit import M, ramp; [M.setdefault(n, ramp(*q)) for n, q in dict(wst0=('1a1c26', '3c4150', '5e6573', '848b95', 'b4b9bc'), wst1=('1a1c26', '343846', '515664', '737985', '9da2a8'), wst2=('1c1d22', '45464a', '6b6a68', '918e86', 'bdb9ac'), wtile=('2a1018', '5c1f26', '8c3230', 'b64e3c', 'dc7e58'), wtile2=('260e18', '4c1a24', '76282a', '9c4034', 'c4684a'), wmoss=('16241a', '2c4426', '4a6a30', '72923e', 'a4bc5c'), wwat=('0a1424', '14304a', '1f5272', '3f86a2', 'a8e0ea')).items()]
    r = np.random.default_rng(6); bow = lambda x, k=7.5: k * math.sqrt(max(0., 1 - (x / 24.5) ** 2))
    def f(a):
        a.E('coal', 0, -17, 24, 8.4, vol=1)
        # кладка: три ряда камней по кругу, к краям камни уже
        for row in range(3):
            y0, A = -16 + row * 7.4, [math.asin(max(-1, min(1, q))) for q in (-1, 1)]; n = 7; o = (row % 2) * .5
            for i in range(-1, n + 1):
                a0, a1 = [min(math.pi / 2, max(-math.pi / 2, (-.5 + (i + o + e) / n) * math.pi)) for e in (0, 1)]
                if a1 - a0 < .1: continue
                x0, x1 = 24 * math.sin(a0), 24 * math.sin(a1); a.P(f'wst{(i * 2 + row + (i % 3 == 1)) % 3}', x0, y0 + bow(x0), x1, y0 + bow(x1), x1, y0 + bow(x1) + 7.2, x0, y0 + bow(x0) + 7.2, vol=2)
        for x, y, w in ((-17, 0, 6), (12, 8, 7), (-4, 11, 5)): a.S('wmoss', x - w, y + 2, x - w * .4, y - 2.4, x + w * .5, y - 2, x + w, y + 1.6, x, y + 3.4, vol=2, ink=False)
        # венец из плит и вода внутри
        a.E('wst0', 0, -18.5, 26, 9.6, vol=2)
        for k in range(14): q = k / 14 * math.tau + .2; a.l('wst0', 0, 1.2, 17.6 * math.cos(q), -18.5 + 5.8 * math.sin(q), 25 * math.cos(q), -18.5 + 9 * math.sin(q))
        a.E('coal', 0, -18.5, 17.6, 5.9, vol=0); a.E('wwat', 0, -16.8, 14.5, 3.8, vol=1, ink=False); a.l('wwat', 4, 1.2, -9, -16.6, -3, -15.6); a.l('wwat', 3, 1.2, 3, -17.8, 9, -17.2)
        # столбы с укосинами, ворот с верёвкой, ручка
        for s in (-1, 1):
            a.L('wood', 5.6, s * 20.5, -14, s * 20.5, -50, vol=2); a.l('wood', 4, 1, s * 20.5 - 1.5, -18, s * 20.5 - 1.5, -44); a.L('wood', 3, s * 20.5, -38, s * 12, -47, vol=1); a.R('iron', s * 20.5 - 3.6, -20, 7.2, 3.4, vol=1); a.R('iron', s * 20.5 - 3.6, -39.4, 7.2, 3, vol=1)
        a.L('wood', 6, -18, -37.5, 18, -37.5, vol=2); a.R('linen', -7, -41.4, 14, 7.8, vol=2); [a.l('leath', 1, 1.1, x, -41, x + 1.4, -34) for x in (-4.5, -1.7, 1.1, 3.9)]
        a.L('iron', 2.6, 23, -37.5, 29.5, -37.5, vol=1); a.L('iron', 2.6, 29.5, -37.5, 29.5, -28, vol=1); a.L('wood', 3.8, 27.5, -27.4, 34.5, -27.4, vol=1)
        # ведро на верёвке
        a.L('linen', 1.8, 2.5, -34, 2.5, -29, vol=0); a.l('iron', 3, 1.2, -4, -24.6, 2.5, -29.6); a.l('iron', 3, 1.2, 9, -24.6, 2.5, -29.6); a.P('wood', -5, -25.4, 10, -25.4, 8.4, -13.4, -3.4, -13.4, vol=3); a.E('wwat', 2.5, -25.2, 6.6, 1.9, vol=0); [a.l('leath', 0, 1, x, -23, x + d, -14) for x, d in ((-.6, .3), (2.6, 0), (5.8, -.3))]; a.l('iron', 3, 1.6, -4.4, -21.6, 9.4, -21.6); a.l('iron', 2, 1.6, -3.8, -16.4, 8.8, -16.4)
        # крыша: конёк, три ряда черепицы, причелины
        a.P('wood', -33, -47, 33, -47, 31, -43, -31, -43, vol=1)
        for row in range(3):
            y = -51.5 - row * 6.2; w = 33 - row * 3.4; n = 9 - row
            for i in range(n): x0 = -w + 2 * w * i / n; W = 2 * w / n; a.S(('wtile', 'wtile2')[(i + row + (i * row) % 3) % 2], x0 + .2, y - 4.4, x0 + W - .2, y - 4.4, x0 + W - .4, y + 3, x0 + W / 2, y + 6.2, x0 + .4, y + 3, vol=2)
        a.L('wood', 4.6, -25.5, -69.5, 25.5, -69.5, vol=2); [a.E('gold', s * 27, -69.5, 2.6, 2.6, vol=1) for s in (-1, 1)]; a.S('wmoss', -29, -47, -26, -51, -20, -50.6, -17, -47, -22, -45.4, vol=1, ink=False); a.S('wmoss', 15, -65, 19, -67, 23, -65.4, 20, -62.6, vol=1, ink=False)
        # у подножия: второе ведро, трава, камешки
        a.P('wood', -38, -5, -26, -5, -27.6, 6, -36.4, 6, vol=3); a.E('coal', -32, -5, 6, 2, vol=0); a.l('iron', 3, 1.6, -37.4, -1.6, -26.6, -1.6); a.l('iron', 2, 1.6, -36.8, 3, -27.2, 3); a.l('iron', 3, 1.2, -38, -5, -32, -11); a.l('iron', 3, 1.2, -26, -5, -32, -11)
        for x, y, h in ((-22, 9, 6), (-19, 10, 8), (20, 8, 8), (23, 7, 6), (26, 5, 5), (5, 14, 5)): a.l('wmoss', 3, 1.4, x, y, x + (x % 3 - 1), y - h); a.l('wmoss', 2, 1.4, x + 2, y, x + 3, y - h * .7)
        a.E('wst2', 28, 9, 3.4, 2.2, vol=1); a.E('wst0', -14, 13, 2.8, 1.8, vol=1)
    return shadowed(art(f), 33, 9)
def hedge(C, seed, sn=False):
    r = np.random.default_rng(seed); a = blank(74, 40); ell(a, 38, 32, 34, 6, (8, 20, 22), 110)
    for x, k in ((2, .86), (42, .84), (20, 1.0)): b, cx, by = land.leaf(r, C, k, sn); b = b[:by - 5]; b[b[..., 3] < 200] = 0; over(a, b, int(x), 30 - b.shape[0] + int(4 * k))
    return outline(a), 37, 27
def coffin(P=DARKS):
    def f(a): a.P('steel', -30, -10, 26, -10, 31, -4, -25, -4, vol=1); a.R('iron', -28, -5, 56, 13, vol=2); a.R('steel', -31, -13, 60, 7, vol=2); a.L('gold', 2, -16, -9.5, 14, -9.5, vol=0); a.S('bone', -5, 6, -4, -1, 4, -1, 5, 6, vol=1); a.E('coal', -1.8, 2, 1.2, 1.4, vol=0, ink=False); a.E('coal', 2, 2, 1.2, 1.4, vol=0, ink=False)
    return shadowed(art(f), 34, 6)[0], 80, 78
def crystals(mat, seed=0):
    def f(a):
        for x, h, w, q in ((-17, 30, 8, -18), (17, 34, 8, 16), (-7, 50, 10, -6), (9, 44, 9, 7), (1, 24, 9, 0)):
            with a.at(x, 3, q): a.P(mat, -w, 0, -w * .8, -h * .7, 0, -h, w * .8, -h * .7, w, 0, vol=4); a.l('white', 4, 1.6, -w * .35, -h * .62, -w * .4, -8)
    return shadowed(art(f), 30, 7)
def logs(i=0):
    """поваленные брёвна: три разные кучи"""
    def ring(a, x, y, k=1.): a.E('linen', x, y, 5 * k, 6.5 * k, vol=1); a.E('wood', x, y, 2.4 * k, 3.4 * k, vol=0, ink=False)
    def f(a):
        if i == 0: a.L('wood', 13, -26, 0, 24, 0, vol=4); ring(a, 27, 0); [a.l('leath', 0, 1.2, x, -3 + k * 3, x + 13, -3 + k * 3) for k, x in enumerate((-22, -4, 5))]; a.L('wood', 10, -18, -11, 16, -12, vol=3); ring(a, 19, -12, .8); a.S('green', -30, 7, -24, 0, -16, 5, vol=2)
        elif i == 1: a.L('wood', 14, -24, 1, 25, -3, vol=4); ring(a, -27, 1, 1.05); [a.l('leath', 0, 1.2, x, -3 + k * 3, x + 11, -4 + k * 3) for k, x in enumerate((-12, 3, -6))]; a.L('wood', 6, 6, -6, 14, -21, vol=2); a.L('wood', 5, -10, -5, -16, -14, vol=2); a.S('green', 12, 7, 18, -1, 27, 4, vol=2); a.S('lime', -8, -5, 0, -9, 7, -5, vol=1)
        else: a.L('wood', 11, -28, 2, -2, -1, vol=3); ring(a, 1, -1, .85); a.L('wood', 12, 4, 3, 28, 0, vol=4); ring(a, 30, 0, .9); a.L('wood', 10, -14, -9, 14, -13, vol=3); ring(a, -17, -9, .8); a.S('green', -30, 7, -25, 1, -19, 5, vol=2)
    return shadowed(art(f), 34, 6)[0], 80, 78
def rlogs(i=0):
    """сгнившее дерево: дуплистое полено, трухлявый пень, развалившийся ствол"""
    from kit import M, ramp; M.setdefault('rot', ramp('15121c', '2b2529', '463b38', '65574a', '857660')); M.setdefault('moss', ramp('141f1c', '26372a', '3f5534', '5f7540', '8a9a58'))
    def cap(a, x, y, k=1.): a.L('obone', 2 * k, x, y, x, y - 4 * k, vol=1); a.S('rust', x - 4 * k, y - 4 * k, x, y - 8 * k, x + 4 * k, y - 4 * k, vol=2)
    def hollow(a, x, y, k=1.): a.S('rot', x - 5 * k, y - 6 * k, x + 2 * k, y - 8 * k, x + 6 * k, y - 2 * k, x + 4 * k, y + 7 * k, x - 4 * k, y + 6 * k, vol=1); a.E('coal', x + .6 * k, y, 3.4 * k, 4.8 * k, vol=0, ink=False, lift=-1)
    def f(a):
        if i == 0:
            a.S('rot', -29, 3, -31, -5, -20, -9, -4, -7, 10, -10, 26, -8, 28, 6, 8, 7, -8, 6, -20, 8, vol=4); hollow(a, 27, -1); [a.l('rot', 0, 1.2, x, y, x + 12, y - 1) for x, y in ((-22, -2), (-6, 2), (6, -4))]; a.P('rot', -12, -7, -17, -17, -13, -15, -11, -19, -6, -8, vol=2)
            a.S('moss', -24, -6, -16, -11, -2, -9, 6, -8, 2, -3, -8, -5, -14, -1, -20, -3, vol=2); cap(a, 10, -8); cap(a, 15, -8, .7)
        elif i == 1:
            a.S('rot', -24, 8, -14, 2, -13, -12, 12, -13, 14, 1, 26, 7, 14, 9, 5, 6, -4, 10, -12, 7, vol=4); a.P('rot', -13, -11, -14, -24, -9, -18, -6, -28, -1, -17, 3, -21, 6, -14, 12, -18, 12, -10, vol=3); a.E('coal', 0, -11, 9, 3.4, vol=0, ink=False, lift=-1); a.S('coal', -4, 3, -3, -5, 2, -6, 4, 2, 0, 5, vol=0, ink=False, lift=-1)
            [a.l('rot', 0, 1.2, x, -8, x + k, 3) for x, k in ((-9, -2), (8, 2))]; a.S('moss', 6, 6, 7, -8, 13, -10, 15, 0, 22, 6, 13, 8, vol=2); cap(a, -14, 6, .9); cap(a, -19, 8, .65)
        else:
            a.S('rot', -30, 4, -29, -5, -14, -7, -4, -9, -7, -3, -3, 0, -8, 6, -20, 7, vol=4); a.S('rot', 5, 2, 9, -3, 6, -8, 20, -11, 29, -7, 30, 4, 18, 8, 8, 7, vol=4); hollow(a, -28, 0, .85); [a.l('rot', 0, 1.2, x, y, x + 9, y - 1) for x, y in ((-20, -1), (13, -4), (14, 2))]; [a.L('rot', 2, x, 5, x + 4, 3, vol=1) for x in (-2, 2)]
            a.S('moss', 14, -8, 21, -12, 28, -8, 24, -3, 18, -4, vol=2); a.S('moss', -22, -5, -14, -8, -9, -6, -15, -2, vol=1); cap(a, 1, 7, .7)
    return shadowed(art(f), 34, 6)[0], 80, 78
def ribs():
    def f(a): [a.L('bone', 4.4, x, 3, x - 7, -16 - h, x + 3, -28 - h, x + 10, -30 - h, vol=2) for x, h in ((-20, 0), (-6, 7), (8, 4), (21, -4))]; a.L('bone', 5, -28, 3, 30, 3, vol=2)
    return shadowed(art(f), 33, 6)
def stalag(P, seed):
    r = np.random.default_rng(seed); a = blank(68, 74); ell(a, 38, 66, 29, 7, (6, 6, 16), 130)
    for cx, w, h in ((16, 16, 36), (52, 15, 30), (33, 24, 60)):
        for y in range(h):
            q = (y / h) ** 1.25 * w / 2 + 1 + math.sin(y * .7 + cx) * .8
            for x in range(-int(q), int(q) + 1): a[66 - h + y, cx + x] = (*P[int(np.clip((.72 - (x / q + 1) * .3 + (.12 if y % 7 == 0 else 0) + (r.random() - .5) * .12) * len(P), 1, len(P) - 1))], 255)
    return outline(a), 34, 64
def banner(C):
    a = blank(24, 58); a[2:5, 1:23] = (*hx('a87a4a')[0], 255); a[2, 1:23] = (*hx('e4c08a')[0], 255)
    for x in range(4, 20):
        z = 52 - abs(x - 11.5) * .9
        for y in range(5, int(z)): a[y, x] = (*C[int(np.clip(3 + (x % 5 == 0) - (x % 5 == 3) * 1.4 - (y > 40) * .6, 0, 5))], 255)
        a[int(z) - 2:int(z), x] = (255, 206, 96, 255)
    for q in ((0, -6), (-4, -2), (4, -2), (0, 5)): a[24 + q[1] - 1:24 + q[1] + 3, 12 + q[0] - 2:12 + q[0] + 1] = (255, 214, 110, 255)
    a[20:32, 11:13] = (255, 214, 110, 255); return outline(a), 12, 2
def torch(): a = blank(12, 26); a[8:24, 5:8] = (*hx('8a5c3a')[0], 255); a[8:24, 5] = (*hx('c89a62')[0], 255); a[8:12, 3:10] = (*hx('6b717a')[0], 255); a[8, 3:10] = (*hx('c2c2b8')[0], 255); return outline(a), 6, 10
def wheat(seed):
    r = np.random.default_rng(seed); a = blank(74, 46); C = pal('6a4a24 9a6e2c c8983c e8c058 ffe08a')
    for _ in range(150):
        x = r.random() * 68 + 3; y = 22 + r.random() * 22; h = 13 + r.random() * 7; s = (r.random() - .4) * .25
        for j in range(int(h)): X = int(np.clip(x + s * j, 0, 73)); a[int(y - j), X] = (*C[1 if j < 4 else 2 if j < h - 5 else 3 if j < h - 2 else 4], 255)
        X = int(np.clip(x + s * h + 1, 0, 73)); a[int(y - h + 1):int(y - h + 5), X] = (*C[3], 255)
    return a, 37, 42
def rockwall(P, seed, cap=None):
    """скала спереди: столбы с гранями и уступами, кусок 96x92 стыкуется сам с собой"""
    r = np.random.default_rng(seed); w, h = 96, 92; a = blank(w, h); Q = []
    for tier, (n, y0, base) in enumerate(((6, 6, 0), (7, 30, 5), (8, 54, 10))):
        for i in range(n): Q.append(((i + r.random() * .6) * w / n, y0 + r.random() * 13, base + r.random() * 5, .5 + r.random() * .5, .5 + r.random() * .6, (r.random() - .5) * .12))
    Z = np.full((h, w), -99.); I = np.full((h, w), -1); D = np.zeros((h, w))
    for i, (X, y0, b, sl, sr, tilt) in enumerate(Q):
        for x in range(w):
            for y in range(h):
                d = (x - X - tilt * (y - 40) + w / 2) % w - w / 2; top = y0 + abs(d) * .55
                if y < top: continue
                z = b - (sl if d < 0 else sr) * abs(d) - (3 if y - top < 5 else 0)
                if z > Z[y, x]: Z[y, x] = z; I[y, x] = i * 2 + (d > 0); D[y, x] = y - top
    for y in range(h):
        for x in range(w):
            i = I[y, x]
            if i < 0: continue
            t = .60 - (.24 if i % 2 else 0) + (.24 if D[y, x] < 4 else 0) - y / h * .26 + (i // 2 * 37 % 10) * .012 + (r.random() - .5) * .07; c = P[int(np.clip(t * len(P), 1, len(P) - 1))]
            if I[y, (x - 1) % w] != i: c = c * .72
            if D[y, x] < 1.2: c = P[-1]
            if cap is not None and D[y, x] < 8 + (i % 3) * 2: c = cap[int(np.clip((.82 - (i % 2) * .2 - D[y, x] * .03 + (r.random() - .5) * .14) * len(cap), 1, len(cap) - 1))]
            a[y, x] = (*np.clip(c, 0, 255).astype(int), 255)
    up = np.zeros((h, w), bool); m = a[..., 3] > 0; up[:-1] = m[1:] & ~m[:-1]; a[up] = (*INK, 255); return a, 0, h


def gate(P, ground, seed, back, stairs=False, cap=None):
    """ворота в стене: башенки, арка, за аркой видна дорога (или лестница наверх)"""
    w, h = 118, 104; a = blank(w, h + 16); solid(a, 6, 30, wall_tex(w - 12, h - 18, P, seed)); b = crenel(P, w - 12, seed + 1, 13, 10, 6, cap); m = b[..., 3] > 0; a[18:31, 6:w - 6][m] = b[m]; a[31:33, 6:w - 6, :3] = P[0]; a[33:36, 6:w - 6, :3] = P[-2]
    f = np.linspace(1.08, .72, h - 18)[:, None, None]; a[30:30 + h - 18, 6:w - 6, :3] = np.clip(a[30:30 + h - 18, 6:w - 6, :3] * f, 0, 255); by = h + 12; cx = w // 2; q = 27; top = 48; r = np.random.default_rng(seed)
    for y in range(top - 5, by):
        for x in range(cx - q - 5, cx + q + 6):
            u = x - cx + .5; arch = top + q - math.sqrt(max(0, q * q - u * u)) if abs(u) <= q else 1e9; out = top + q - math.sqrt(max(0, (q + 5) ** 2 - u * u)) if abs(u) <= q + 5 else 1e9
            if y >= arch and abs(u) <= q:
                d = (y - top) / (by - top)
                if stairs: k = int((by - y) // 7); t = (by - y) % 7; c = np.array(P[min(len(P) - 1, 3 + k // 3)]) * (1.15 if t > 4 else .62 if t < 1 else .9) if abs(u) < q - k * .9 else np.array(P[1]); c = c + np.array([70, 48, 16]) * min(1, k / 9)
                elif y < by - 34: c = np.array(back[int(np.clip(1.2 + 2.2 * r.random() * (.4 + d), 0, 3))]) * (.8 + .3 * r.random())
                else: c = ground[(y * 2) % N, (x + 90) % N, :3] * (1.12 if abs(u) < q - 6 else .7)
                if y - arch < 5: c = c * .42
                if abs(u) > q - 3: c = c * .5
                a[y, x] = (*np.clip(c, 0, 255), 255)
                if not stairs and y - arch < 15 and int(u + 100) % 7 < 2 and y < arch + 11 + (int(u + 100) // 7 % 2) * 3: a[y, x, :3] = (52, 58, 82) if int(u + 100) % 7 else (120, 130, 160)
            elif y >= out: th = math.degrees(math.atan2(y - top - q, u)) if y < top + q else y * 3.2; a[y, x] = (*P[0 if int(th + 720) % 21 < 3 else -1 if u < 0 else -3], 255)
    for sx in (0, w - 26):  # столбы по бокам
        t = wall_tex(26, h - 8, P, seed + 3 + sx, 9, (10, 16)) * np.linspace(1.18, .62, 26)[None, :, None]; solid(a, sx, 24, t); c = crenel(P, 26, seed + 5, 12, 6, 4, cap); m = c[..., 3] > 0; a[12:24, sx:sx + 26][m] = c[m]; a[24:26, sx:sx + 26, :3] = P[0]; a[h + 13:h + 16, sx:sx + 26, :3] = P[0]; a[60:73, sx + 10:sx + 16, :3] = (18, 14, 30); a[62:72, sx + 11:sx + 15, :3] = (255, 178, 70)
    return outline(a), cx, by


def leaf_(flip, P=WOODS):
    """створка ворот замка, распахнута наружу, от нас: доски, железные полосы, кольцо"""
    w, h = 20, 58; a = blank(w + 4, h + 6); r = np.random.default_rng(77)
    for x in range(w):
        y0 = 2 + int(x * .22); y1 = h - 8 + int(x * .30)
        for y in range(y0, y1):
            k = (y - y0) / (y1 - y0); iron = .14 < k < .22 or .74 < k < .82; t = .60 - x / w * .30 - (.26 if x % 5 == 4 else 0) + (r.random() - .5) * .12 - k * .12
            c = STONE[int(np.clip((.52 - x / w * .3 + (.2 if (x % 5 == 2) else 0)) * 7, 0, 6))] if iron else P[int(np.clip(t * 7, 0, 6))]; a[y + 2, x + 2] = (*c, 255)
    for q in range(12): z = q / 12 * 6.283; a[int(h * .52 + math.sin(z) * 3.4), int(w - 5 + math.cos(z) * 2.2)] = (*STONE[5 if z > 3 else 3], 255)
    a = outline(a); return (a[:, ::-1] if flip else a), (w + 2 if flip else 1), h - 6


def portal():
    """деревянная крепь над проходом в скале"""
    def f(a): [a.L('wood', 10, x, 6, x, -62, vol=3) for x in (-34, 34)]; a.L('wood', 12, -46, -64, 46, -64, vol=3); [a.L('wood', 6, x, -40, x * .45, -60, vol=1) for x in (-32, 32)]; [a.E('iron', x, -64, 3, 3, vol=0, ink=False) for x in (-34, 34)]; a.l('leath', 0, 1.4, -30, -65, 28, -63)
    return art(f), 80, 84


def props():
    P = {}; r = np.random.default_rng(3); fl = {n: np.array(Image.open(OUT / 'art' / f'floor_{n}.png').convert('RGB')) for n in ('court', 'grass', 'rock', 'snow', 'crypt', 'planks', 'ruin', 'lava', 'dirt', 'forest')}
    ROOFB = hx('16204a24387a3458a84a7cc878a8e8'); ROOFR = hx('4a162a7a2430a83c3cd0604ef09a78')
    for i in range(2): P[f'wall{i}'] = wall(STONE, 20 + i); P[f'swall{i}'] = wall(STONE, 24 + i, cap=SNOWS); P[f'cwall{i}'] = wall(DARKS, 28 + i, h=70)
    P['turret'] = turret(STONE, 5); P['turretb'] = turret(STONE, 6, roof=ROOFB); P['turretr'] = turret(STONE, 7, roof=ROOFR); P['sturret'] = turret(STONE, 8, cap=SNOWS); P['cturret'] = turret(DARKS, 9); P['post'] = turret(STONE, 10, w=26, h=74); P['spost'] = turret(STONE, 11, w=26, h=74, cap=SNOWS); P['cpost'] = turret(DARKS, 12, w=26, h=78)
    for i in range(2): P[f'low{i}'] = lowwall(STONE, 40 + i); P[f'slow{i}'] = lowwall(STONE, 42 + i, SNOWS); P[f'clow{i}'] = lowwall(DARKS, 44 + i, broken=True); P[f'rlow{i}'] = lowwall(pal('1c222c 2e3840 3e4a50 50605f 66756c 7e8a7c a0a890'), 46 + i, broken=True)
    for i in range(4): P[f'oak{i}'] = oak(land.LEAF[i % 3], 50 + i, .92 + i * .07); P[f'fir{i}'] = tree('fir', land.PINE[i % 3], 60 + i, 2.0 + i * .18); P[f'sfir{i}'] = tree('fir', land.SNOW[0], 70 + i, 2.0 + i * .18, True)
    for i in range(3): P[f'maple{i}'] = oak(land.FALL[i % 2], 80 + i, .92 + i * .08); P[f'soak{i}'] = oak(land.WHITE[0], 90 + i, .92 + i * .08, True)
    for i in range(3): P[f'hedge{i}'] = hedge(land.LEAF[i], 140 + i); P[f'shedge{i}'] = hedge(land.WHITE[0], 150 + i, True)
    P['hedgef'] = hedge(land.FALL[0], 160); P['statue'] = statue(); P['column'] = column(DARKS, 1); P['columnb'] = column(DARKS, 2, broken=True); P['rcolumn'] = column(STONE, 3); P['rcolumnb'] = column(STONE, 4, broken=True); P['brazier'] = brazier()
    P['barrels'] = barrels(); P['crates'] = crates(); P['hay'] = hay(); P['cart'] = cart(); P['well'] = well(); P['coffin'] = coffin(); P['crystal'] = crystals('ice'); P['crystalp'] = crystals('purp'); [P.__setitem__(f'logs{i}', logs(i)) for i in range(3)]; [P.__setitem__(f'rlogs{i}', rlogs(i)) for i in range(3)]; P['ribs'] = ribs(); P['stalag'] = stalag(DARKS, 1); P['bstalag'] = stalag(pal('120e18 1e1822 30242e 443640 5c4a50 7c6668'), 2)
    for n, C in (('red', '3c1230 6e1a36 9e2638 c4363e e45c50 ff9678'), ('blue', '161c42 203064 2a4a92 3a6abe 629ce6 aad6fa')): P['banner_' + n] = banner(pal(C))
    G4 = hx('12302c1f4a35356a40649a4e'); P['gate'] = gate(STONE, fl['dirt'], 200, G4); P['sgate'] = gate(STONE, fl['dirt'], 201, hx('4a6478 7a98a8 b4ccd4 eef6f6'.replace(' ', '')), cap=SNOWS); P['cgate'] = gate(DARKS, fl['court'], 202, G4, True); P['portal'] = portal()
    P['leafl'] = leaf_(0); P['leafr'] = leaf_(1)
    P['torch'] = torch(); P['wheat0'] = wheat(1); P['wheat1'] = wheat(2)
    for i in range(2): P[f'rockwall{i}'] = rockwall(pal('23222c 34343e 484850 5e5e64 777678 929088 b0ac9c'), 170 + i); P[f'srockwall{i}'] = rockwall(pal('2a3442 3e4a58 54626e 6e7c86 8c9aa0 b0bcc0'), 172 + i, SNOWS); P[f'brockwall{i}'] = rockwall(pal('0e0a14 181220 261c28 362a34 4a3a42 64504e'), 174 + i); P[f'crockwall{i}'] = rockwall(DARKS, 176 + i)
    relief.add(P, fl); palace.add(P); bridge.add(P); bones.add(P); import lairs; lairs.add(P); import siege; siege.add(P, STONE, SNOWS, WOODS); L = {}
    s = np.array(Image.open(Path(__file__).resolve().parent / 'statue.png').convert('RGBA')); P['statue'] = s, 30, 72      # статуя сохранена как есть: её рыцарь в играх уже другой
    for k, (a, cx, cy) in P.items():
        a = np.clip(a, 0, 255).astype(np.uint8); ys, xs = np.nonzero(a[..., 3] > 8); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; L[k] = (a[y0:y1, x0:x1], int(cx - x0), int(cy - y0))
    W = 1024; x = y = h = 0; J = {}
    for k in sorted(L, key=lambda k: -L[k][0].shape[0]):
        a, cx, cy = L[k]; q, w = a.shape[:2]
        if x + w + 2 > W: x = 0; y += h; h = 0
        J[k] = [x + 1, y + 1, w, q, cx, cy]; x += w + 2; h = max(h, q + 2)
    S = np.zeros((y + h, W, 4), np.uint8)
    for k, (a, _, _) in L.items(): x, y, w, q = J[k][:4]; S[y:y + q, x:x + w] = a
    Image.fromarray(S).save(OUT / 'art' / 'field.png'); (OUT / 'data' / 'field.json').write_text(json.dumps(J), encoding='utf8'); print('предметы', len(L), S.shape)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else ''
    if w == 'зал': Image.fromarray(np.clip(np.dstack([tiles(131), np.full((N, N), 255)]), 0, 255).astype(np.uint8)).save(OUT / 'art' / 'floor_hall.png'); sys.exit()
    if w == 'логова': lair_floors(); sys.exit()
    if w != 'предметы': floors()
    if w != 'полы': props()
