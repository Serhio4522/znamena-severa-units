"""Огонь, яд и лёд в бою: кадры для art/fx.png и data/fx.json, те же кадры для бойцов и полигона в ../znamena-severa-units/art/fx.
Посмотреть: python -B flame.py out.png. Собрать: python -B flame.py, потом bash tools/import.sh.
Пламя — сгустки жара: рождаются у земли, поднимаются, качаются, тают. Из суммы жара берутся ступени цвета, поэтому язык толстый и рваный, а не столбик."""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent; UNITS = ROOT.parent / 'znamena-severa-units' / 'art' / 'fx'
h = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
PAL = dict(fire=['3a0e1a', '7e1c22', 'c93a22', 'f07a26', 'ffc244', 'fff2bc'], toxic=['12281c', '24542a', '3f8434', '74b63e', 'b4e25a', 'efffb4'],
           soul=['0e2a3a', '17566a', '1f9398', '4fd6c4', 'a2f5dc', 'f0fffa'], viol=['20103a', '46207a', '7a3cb8', 'b070ea', 'dcb0ff', 'fbf0ff'])
SMOKE = ['1c1822', '332d3a', '4d4654', '6a6270']
GAS = ['1b3324', '37632c', '628f34', '9cc244', 'd9ee84']
ICE = ['101a34', '2a56a0', '5f9fdc', 'a9dcf6', 'f2fdff']
Z = lambda w, H: np.zeros((H, w), float)
TAU = math.tau


def grid(w, H): y, x = np.mgrid[0:H, 0:w]; return x + .5, y + .5
def drop(X, Y, x, y, r, tall=1.45, lean=0.):
    """капля жара: снизу круглая, вверх сужается и клонится"""
    dy = Y - y; up = np.clip(-dy / r, 0, 9); dx = X - x - lean * np.clip(-dy, 0, 99); return 1 - np.sqrt((dx / r * (1 + up * .62)) ** 2 + (np.where(dy < 0, dy / tall, dy * 1.15) / r) ** 2)
def rnd(*k): v = math.sin(sum((i + 1) * 12.9898 * q for i, q in enumerate(k)) + 4.1) * 43758.5453; return v - math.floor(v)
def paint(lv, pal, alpha=255):
    a = np.zeros((*lv.shape, 4), np.uint8)
    for i, c in enumerate(pal): a[lv == i + 1] = (*h(c), alpha)
    return a
def tidy(lv, n=2):
    """убрать одинокие точки"""
    m = lv > 0; q = np.zeros(m.shape, int)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): q += np.roll(m, (dy, dx), (0, 1))
    lv[m & (q < n)] = 0; return lv
def rim(lv):
    """тёмная кромка вокруг"""
    m = lv > 0; q = np.zeros_like(m); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; lv[lv > 0] += 1; lv[q & ~m] = 1; return lv


def flame(w, H, f, N=8, n=7, R=5., top=24., seed=0, wide=.3, sparks=2):
    """кадр f из N, петля. Три неподвижных очага у земли и n сгустков, которые от них отрываются"""
    X, Y = grid(w, H); cx = w / 2; g = H - 3; F = Z(w, H) - 1; t = f / N
    for i, k in enumerate((-1, 0, 1)):
        s = 1 + .13 * math.sin(TAU * (t + i * .37 + seed * .2)); F = np.maximum(F, drop(X, Y, cx + k * w * wide * .72, g - R * .45, R * (.95 if k == 0 else .74) * s, 1.5 + (k == 0) * .5, .34 * math.sin(TAU * t + i * 2 + seed)))
    for i in range(n):
        p = (t + i / n + rnd(i, seed) * .09) % 1; x0 = (rnd(i, seed, 3) - .5) * w * wide * 1.7; sw = math.sin(TAU * (p * 1.1 + rnd(i, seed, 5))) * (1.2 + 2.6 * p) * R / 5
        r = R * (.98 - .74 * p ** 1.25) * (.8 + .35 * rnd(i, seed, 7)); y = g - R * .5 - (top - R) * p * (1 - .42 * abs(x0) / (w * wide)); F = np.maximum(F, drop(X, Y, cx + x0 * (1 - .62 * p) + sw, y, r, 1.9, .62 * math.cos(TAU * (p + i * .3))) - .10 * p)
    high = np.clip((g - Y) / top, 0, 1); q = F - .46 * high ** 1.2 + .10; lv = np.zeros((H, w), int)
    for i, v in enumerate((.16, .38, .58, .75)): lv[(F > .04) & (q > v)] = i + 2
    lv[(F > .04) & (lv == 0)] = 1; lv = tidy(lv); lv[Y > g + 1.4] = 0; lv = rim(lv)
    for i in range(sparks):
        p = (t + i / max(1, sparks) + rnd(i, seed, 11)) % 1; x = cx + (rnd(i, seed, 13) - .5) * w * .8 + 2.4 * math.sin(TAU * p + i); y = g - top * (.55 + .62 * p)
        if p < .86 and 0 <= int(y) < H and 1 <= int(x) < w - 1 and lv[int(y), int(x)] == 0: lv[int(y), int(x)] = 5 if p < .4 else 4 if p < .65 else 3; p < .3 and lv[int(y), int(x) + 1] == 0 and lv.__setitem__((int(y), int(x) + 1), 4)
    return np.minimum(lv, 6)


def ball(f, N=6, w=40, H=22):
    """огненный шар летит вправо: голова у точки опоры, хвост рвётся сзади"""
    X, Y = grid(w, H); cx, cy = w - 11.5, H / 2; F = Z(w, H) - 1; t = f / N; F = np.maximum(F, 1 - np.hypot(X - cx, (Y - cy) * 1.05) / 8.2)
    for i in range(8):
        p = (t + i / 8) % 1; r = 6.6 * (1 - p) ** .8 + .9; y = cy + math.sin(TAU * (p * .9 + i * .31)) * (1 + 3.4 * p); F = np.maximum(F, 1 - np.hypot((X - cx + 3 + 25 * p) / 1.5, Y - y) / r - .3 * p)
    lv = np.zeros((H, w), int)
    for i, v in enumerate((.04, .20, .38, .56, .74)): lv[F > v] = i + 1
    return np.minimum(rim(tidy(lv)), 6)


def burst(f, w=80, H=74, seed=1):
    """взрыв, 8 кадров: вспышка, рваный клуб огня растёт, в нём открываются тёмные дыры, остаются лохмотья и дым"""
    X, Y = grid(w, H); cx, cy = w / 2, H * .60; fire = np.zeros((H, w), int); sm = np.zeros((H, w), int); p = f / 7; an = np.arctan2((Y - cy) * 1.2, X - cx); d = np.hypot(X - cx, (Y - cy) * 1.2)
    lump = sum(k * np.sin(an * n + q) for n, q, k in ((3, 1.2, .13), (5, 4.0, .12), (8, .7, .10), (13, 2.2, .07))); R = (12, 23, 29, 32, 34, 35, 35, 35)[f] * (1 + lump)
    F = 1 - d / R; hole = Z(w, H)
    for i in range(11): t = i / 11 * TAU + rnd(i, seed) * .9; q = 24 * p ** .5 * (.35 + .75 * rnd(i, seed, 2)); hole = np.maximum(hole, np.clip(1 - np.hypot(X - cx - math.cos(t) * q * 1.1, Y - cy - math.sin(t) * q * .8 + 5 * p) / ((2 + 15 * max(0, p - .12)) * (.6 + .75 * rnd(i, seed, 4)) + .01), 0, 1))
    wave = .10 * np.sin(X * .55 + f) * np.sin(Y * .5 - f * .8) + .07 * np.sin(X * .23 - Y * .31 + 2); q = F + wave - 1.7 * hole * (p > .1) - .30 * max(0, p - .35)
    hot = q * (1.25 - .75 * p) + (.42, .22, .10, .02, -.02, -.05, -.07, -.1)[f]
    for i, v in enumerate((-9, .16, .34, .52, .72)): fire[(q > (.02 if f else 0)) & (hot > v)] = i + 1
    fire = np.minimum(rim(tidy(tidy(fire, 2), 2)), 6)
    if f == 7: fire[:] = 0
    for i in range(12):
        a = rnd(i, 21) * TAU; r = 13 + 30 * p * (.55 + .7 * rnd(i, 22)); x, y = int(cx + math.cos(a) * r * 1.1), int(cy + math.sin(a) * r * .8 + 16 * p * p - 5)
        if 0 < f < 7 and 0 < x < w - 2 and 0 <= y < H and fire[y, x] == 0: fire[y, x] = 5 if f < 3 else 4 if f < 5 else 3; fire[y, x + 1] = max(fire[y, x + 1], 4 if f < 4 else 0)
    if f > 1:
        S = Z(w, H) - 1; g = (f - 2) / 5
        for i in range(9): a = i / 9 * TAU + rnd(i, 31); S = np.maximum(S, 1 - np.hypot(X - cx - math.cos(a) * (9 + 13 * p) * (.6 + .6 * rnd(i, 33)), Y - cy - math.sin(a) * (6 + 6 * p) + 4 + 15 * g) / ((11.5 - 7.5 * g) * (.6 + .6 * rnd(i, 32))))
        S = S + wave
        for i, v in enumerate((0, .24, .52)): sm[S > v] = i + 1
        sm = tidy(sm)
    return fire, sm


def smoke(f, N=8, w=24, H=34):
    X, Y = grid(w, H); S = Z(w, H) - 1; p = f / N
    for i in range(4): q = min(1, p + i * .13); S = np.maximum(S, 1 - np.hypot(X - w / 2 - 3.4 * math.sin(q * 5 + i * 1.7), Y - (H - 7) + 22 * q) / (max(.6, (2.6 + 5 * q) * (1.12 - p) * (.72 + .3 * rnd(i, 5)))))
    lv = np.zeros((H, w), int)
    for i, v in enumerate((0, .28, .56)): lv[S > v] = i + 1
    return tidy(lv)


def scorch(f, w=54, H=30):
    """выжженная земля; f — как тлеют угли"""
    X, Y = grid(w, H); a = np.zeros((H, w, 4), np.uint8); n = np.array([[rnd(x // 2, y // 2, 3) for x in range(w)] for y in range(H)]); d = np.hypot((X - w / 2) / 26, (Y - H / 2) / 13.6) + (n - .5) * .34
    a[d < 1] = (*h('241a20'), 120); a[d < .78] = (*h('17101a'), 190); a[d < .5] = (*h('0e0a12'), 215)
    for i in range(15):
        an = rnd(i, 41) * TAU; r = .25 + .6 * rnd(i, 42); x, y = int(w / 2 + math.cos(an) * r * 23), int(H / 2 + math.sin(an) * r * 11); q = math.sin(TAU * (f / 4 + rnd(i, 43)))
        a[y, x] = (*h('ffb040' if q > .4 else 'e0502a' if q > -.4 else '7e1c22'), 255); a[y, x + 1] = (*h('c93a22' if q > 0 else '5a1620'), 255)
    return a


def disc(a, x, y, r, pal, hollow=True):
    X, Y = grid(a.shape[1], a.shape[0]); d = np.hypot(X - x, Y - y); a[d < r] = (*h(pal[0]), 255)
    if r > 1.6: a[d < r - 1] = (*h(pal[2]), 235)
    if r > 2.6: a[d < r - 1.9] = (*h(pal[3]), 225); a[(np.hypot(X - x + r * .3, Y - y + r * .32) < max(.8, r * .26))] = (*h(pal[4]), 255)
def bubble(f, w=13, H=13):
    """растёт, дрожит, лопается"""
    a = np.zeros((H, w, 4), np.uint8); P = [GAS[0], GAS[1], GAS[2], GAS[3], 'efffc0']
    if f < 5: disc(a, w / 2, H / 2, (1.5, 2.2, 3.2, 4.1, 4.6)[f], P); return a
    for i in range(6): t = i / 6 * TAU + .3; r = 4.6 if f == 5 else 5.6; x, y = int(w / 2 + math.cos(t) * r), int(H / 2 + math.sin(t) * r + (f == 6)); a[y, x] = (*h(GAS[4] if f == 5 else GAS[3]), 255); f == 5 and a.__setitem__((int(H / 2 + math.sin(t) * 3.6), int(w / 2 + math.cos(t) * 3.6)), (*h(GAS[2]), 255))
    return a
def drip(f, w=7, H=22):
    """капля яда: набухает, падает, разбивается"""
    a = np.zeros((H, w, 4), np.uint8); c = lambda i: (*h(PAL['toxic'][i]), 255)
    if f < 5:
        y = (2, 3, 5, 10, 16)[f]; L = (1, 2, 3, 4, 4)[f]
        a[y - 1:y + L, 2:5] = c(0); a[y + L - 1:y + L + 1, 1:6] = c(0); a[y + L + 1, 2:5] = c(0); a[y:y + L + 1, 3] = c(4); a[y + L - 1:y + L + 1, 2:5] = c(3); a[y + L - 1, 2] = c(5); a[y - 2 if y > 1 else 0, 3] = c(1)
    else:
        q = f - 5; a[H - 2, 1 - (q > 0):6 + (q > 0)] = c(2 if q == 0 else 1); a[H - 3, 2:5] = c(3 if q == 0 else 0); [a.__setitem__((H - 5 - q, x), c(4)) for x in ((1, 5) if q == 0 else (0, 6))]
    return a
def puddle(f, w=42, H=16):
    X, Y = grid(w, H); n = np.array([[rnd(x // 3, y // 2, 9) for x in range(w)] for y in range(H)]); d = np.hypot((X - w / 2) / 20, (Y - H / 2) / 7) + (n - .5) * .22; a = np.zeros((H, w, 4), np.uint8)
    a[d < 1] = (*h(GAS[0]), 170); a[d < .82] = (*h(GAS[1]), 190); a[d < .5] = (*h(GAS[2]), 190)
    for i in range(4):
        x, y = int(w / 2 + (rnd(i, 51) - .5) * 26), int(H / 2 + (rnd(i, 52) - .5) * 6)
        if (f + i) % 4 < 2: a[y, x:x + 2] = (*h(GAS[4]), 235)
    return a


def gas(f, N=8, w=80, H=60, seed=0):
    """ядовитое облако: круглые клубы рождаются, раздуваются, всплывают и тают, сквозь них видно поле"""
    X, Y = grid(w, H); a = np.zeros((H, w, 4), float); t = f / N; L = []
    for i in range(13):
        p = (t + rnd(i, seed, 1)) % 1; z = (i % 7 - 3) / 3 if i < 7 else (rnd(i, seed, 2) - .5) * 1.5; x = w / 2 + z * 27 + 2.5 * math.sin(TAU * p + i) + z * 4 * p; y = H * .62 + (rnd(i, seed, 3) - .5) * 17 * (1 - .4 * abs(z)) + 4 - 11 * p
        L.append((y, x, (5.5 + 7.5 * p ** .6) * (.78 + .36 * rnd(i, seed, 4)), min(1, p * 5) * min(1, (1 - p) * 2.4)))
    for y, x, r, al in sorted(L):
        lump = 1 + .07 * np.sin(np.arctan2(Y - y, X - x) * 5 + x); d = np.hypot(X - x, (Y - y) * 1.1) / r / lump; u = np.hypot(X - x + r * .3, (Y - y + r * .36) * 1.1) / r; c = np.full((H, w), -1); c[d < 1] = 1; c[(d < .86)] = 2; c[(d < .86) & (u < .60)] = 3; c[(u < .24)] = 4; c[(d < 1) & (d > .84) & (Y > y)] = 0
        for i, k in enumerate((.60, .55, .56, .62, .72)):
            m = c == i; q = k * al; a[m, 3] = a[m, 3] * (1 - q) + q * 255; b = q * 255 / np.maximum(a[m, 3], 1); a[m, :3] = a[m, :3] * (1 - b[:, None]) + np.array(h(GAS[i])) * b[:, None]
    a[a[..., 3] < 26] = 0; return a.round().astype(np.uint8)
def splash(f, w=60, H=52):
    """яд брызнул: 7 кадров"""
    X, Y = grid(w, H); F = Z(w, H) - 1; p = f / 6; cx, cy = w / 2, H * .62
    for i in range(11): t = i / 11 * TAU + rnd(i, 61) * .5; d = (4 + 21 * p ** .6) * (.55 + .6 * rnd(i, 62)); r = (4 + 6.5 * rnd(i, 63) ** 2) * (1 - p) ** .7; F = np.maximum(F, 1 - np.hypot(X - cx - math.cos(t) * d * 1.15, Y - cy - math.sin(t) * d * .72 - 16 * p * p + 11 * p) / max(.7, r))
    if f < 3: F = np.maximum(F, 1 - np.hypot(X - cx, Y - cy) / (11 - 2.6 * f))
    lv = np.zeros((H, w), int)
    for i, v in enumerate((0, .2, .42, .66)): lv[F > v] = i + 1
    return rim(tidy(lv))


def ice(f, w=54, H=58):
    """мороз схватил землю: от середины расходится узор инея, по краю низкие осколки веером наружу. 5 кадров, на последнем лежит. Вверх ничего не растёт"""
    a = np.zeros((H, w, 4), np.uint8); k = (.35, .7, .95, 1.06, 1)[f]; g = H - 9; X, Y = grid(w, H); cx = w / 2
    n = np.array([[rnd(x // 2, y // 2, 71) for x in range(w)] for y in range(H)]); d = np.hypot((X - cx) / (25 * k), (Y - g) / (8 * k)) + (n - .5) * .34
    m = d < 1; a[m] = (*h('8fc4e8'), 150); a[m & (d < .62)] = (*h('bfe6f8'), 185); a[m & (d > .86)] = (*h('e6f8ff'), 200)
    def line(x0, y0, x1, y1, c):
        L = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for q in range(L + 1):
            x, y = int(x0 + (x1 - x0) * q / L), int(y0 + (y1 - y0) * q / L)
            if 0 <= x < w and 0 <= y < H: a[y, x] = (*h(c), 255)
    for i in range(6):
        q = i * TAU / 6 + .26; u, v = math.cos(q), math.sin(q) * .32; line(cx, g, cx + u * 23 * k, g + v * 23 * k, ICE[4])
        for z in (.45, .72):
            for s in (-.8, .8): line(cx + u * 23 * k * z, g + v * 23 * k * z, cx + u * 23 * k * z + math.cos(q + s) * 6 * k, g + v * 23 * k * z + math.sin(q + s) * 2 * k, ICE[3])
    for x, y, u, L in ((-19, 1, -.8, 9), (-10, -5, -.45, 8), (11, -5, .5, 8), (20, 0, .85, 9), (-13, 6, -.7, 7), (14, 6, .7, 7)):      # осколки: короткие, наклонены от середины
        x0, y0, L = cx + x * k, g + y * k, L * k
        for t in range(int(L * 2) + 1):
            z = t / (L * 2); r = 2.6 * (1 - z); c = x0 + u * L * z; yy = int(y0 - L * .72 * z)
            for X_ in range(math.floor(c - r), math.ceil(c + r) + 1):
                if 0 <= X_ < w and 0 <= yy < H: a[yy, X_] = (*h(ICE[0] if abs(X_ - c) > r - .4 else ICE[4] if X_ < c else ICE[2]), 255)
    return a


def sheets():
    """имя: (кадры, точка опоры, кадров в секунду)"""
    P = lambda l, p='fire': [paint(q, PAL[p]) for q in l]; out = {}
    S = dict(s=[flame(16, 20, f, n=5, R=4, top=15, seed=2, wide=.2, sparks=1) for f in range(8)], m=[flame(26, 36, f, n=7, R=6.2, top=28, seed=5, wide=.24, sparks=2) for f in range(8)], n=[flame(22, 30, f, n=6, R=5.4, top=23, seed=9, wide=.22, sparks=2) for f in range(8)], l=[flame(40, 54, f, n=9, R=8.6, top=43, seed=7, wide=.25, sparks=4) for f in range(8)])
    for k, l in S.items():
        out['fire_' + k] = (P(l), (l[0].shape[1] / 2, l[0].shape[0] - 3), 11)
    for p in ('soul', 'viol'):
        for k in 'sn': out[p + '_' + k] = (P(S[k], p), out['fire_' + k][1], 10)
    B = [ball(f) for f in range(6)]; out['ball'] = (P(B), (28, 11), 14); out['venom'] = (P(B, 'toxic'), (28, 11), 14); out['spell'] = (P(B, 'viol'), (28, 11), 14)
    l = []
    for f in range(8): q, s = burst(f); a = paint(s, SMOKE, 200 if f < 6 else 140); b = paint(q, PAL['fire']); a[q > 0] = b[q > 0]; l.append(a)
    out['burst'] = (l, (40, 44), 16); out['smoke'] = ([paint(smoke(f), SMOKE, 170 - f * 10) for f in range(8)], (12, 31), 9); out['scorch'] = ([scorch(f) for f in range(4)], (27, 15), 4)
    out['bubble'] = ([bubble(f) for f in range(7)], (6, 6), 9); out['drip'] = ([drip(f) for f in range(7)], (3, 2), 9); out['puddle'] = ([puddle(f) for f in range(4)], (21, 8), 3)
    out['gas'] = ([gas(f) for f in range(8)], (40, 37), 7); out['gas2'] = ([gas(f, seed=3)[:, ::-1] for f in range(8)], (40, 37), 7); out['splash'] = ([paint(splash(f), PAL['toxic']) for f in range(7)], (30, 32), 15); out['ice'] = ([ice(f) for f in range(5)], (27, 47), 14)
    sys.path[:0] = [str(UNITS.parent)]; import angel, brand; out['angel'] = angel.sheet(); out['brand'] = brand.sheet(); out['brand_s'] = brand.small(); import crit; out.update(crit.sheets())                 # ангел Святителя
    return out


def build(out):
    W = 1280; x = y = row = 0; pos = {}; im = Image.new('RGBA', (W, 4000))
    for n, (l, o, fps) in sorted(out.items(), key=lambda q: -q[1][0][0].shape[0]):
        H, w = l[0].shape[:2]; at = []
        for a in l:
            if x + w > W: x = 0; y += row + 1; row = 0
            im.paste(Image.fromarray(np.ascontiguousarray(a), 'RGBA'), (x, y)); at.append([x, y]); x += w + 1; row = max(row, H)
        pos[n] = dict(w=w, h=H, x=o[0], y=o[1], fps=fps, at=at)
    im = im.crop((0, 0, W, y + row)); UNITS.mkdir(exist_ok=True)
    for f in (ROOT / 'art' / 'fx.png', UNITS / 'fx.png'): im.save(f)
    for f in (ROOT / 'data' / 'fx.json', UNITS / 'fx.json'): f.write_text(json.dumps(pos), encoding='utf8')
    print('fx.png', im.size, len(pos))


if __name__ == '__main__':
    S = sheets()
    if len(sys.argv) > 1:
        z = 4; L = list(S.items()); im = Image.new('RGBA', (8 * 82, sum(l[0].shape[0] + 4 for _, (l, *_r) in L)), (58, 74, 58, 255)); y = 0
        for n, (l, *_r) in L:
            for i, a in enumerate(l): im.alpha_composite(Image.fromarray(np.ascontiguousarray(a), 'RGBA'), (i * 82, y))
            y += l[0].shape[0] + 4
        im.resize((im.width * z, im.height * z), 0).save(sys.argv[1]); print(im.size)
    else: build(S)
