"""Критические удары: росчерки, когти, пасть капкана, вихрь, валун, осколки, волна по земле. Кадры для fx.png, собирает tools/flame.py в игре.
Посмотреть: python -B crit.py out.png. Всё смотрит вправо, без сглаживания, тёмная кромка в пиксель, как у бойцов."""
import sys, math
import numpy as np
from PIL import Image
HEX = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
PAL = {k: [HEX(c) for c in v.split()] for k, v in dict(steel='16182c 42486b 7d8bb8 bcd0ee ffffff', gold='2a1420 8a4a1c d98a26 ffd45a fffbe0', red='22081a 7a1430 d02a3a ff7a5a ffe6c8', aqua='0a2230 14606e 26a8a8 7df0dc f2fffa',
    dust='241a1e 5c4636 8e7050 c6a878 f0dcb0', green='0e2018 1f5a34 3c9a48 9ade6a f4ffd0', bone='221a22 6e5a54 a89478 dcc8a0 fffbe8', stone='181824 3c4058 666e8c 9aa6c0 dbe4f4', fire='2a0c18 8a2020 e2551f ffb33c fff4c4',
    viol='1c0c30 5a1c8c a044e0 e09cff fbeaff', ice='0e2444 2c5c9c 58a8e0 b4e8ff ffffff', soul='0a2a28 14604a 34b07c 9cf4b8 f4ffe8').items()}
rnd = lambda *k: (lambda v: v - math.floor(v))(math.sin(sum((i + 1) * 12.9898 * q for i, q in enumerate(k)) + 4.1) * 43758.5453)
TAU = math.tau
def grid(w, h): y, x = np.mgrid[0:h, 0:w]; return x + .5, y + .5
def grow(m): g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; return g
def paint(lv, pal):
    """lv 0 пусто, 1..4 ступени; кромка добавляется сама"""
    m = lv > 0; e = grow(m) & ~m; a = np.zeros((*lv.shape, 4), np.uint8); a[e] = (*pal[0], 255)
    for i in range(1, 5): a[lv == i] = (*pal[i], 255)
    return a
def put(lv, m, v): lv[m] = np.maximum(lv[m], v) if np.isscalar(v) else np.maximum(lv[m], v[m])
def seg(X, Y, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0; L = max(1e-6, dx * dx + dy * dy); t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L, 0, 1); return np.hypot(X - x0 - t * dx, Y - y0 - t * dy), t
def blade(lv, X, Y, x0, y0, x1, y1, w, fade=0., bend=0.):
    """росчерк: тонкие концы, толстая середина; fade съедает его с хвоста"""
    n = 18
    for i in range(n):
        a, b = i / n, (i + 1) / n
        if b < fade: continue
        L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L; q = lambda t: (x0 + (x1 - x0) * t + nx * bend * math.sin(math.pi * t), y0 + (y1 - y0) * t + ny * bend * math.sin(math.pi * t))
        d, _ = seg(X, Y, *q(a), *q(b)); r = w * math.sin(math.pi * (.06 + .88 * (a + b) / 2)) * (1 - fade * .5); put(lv, d < r, 2); put(lv, d < r * .7, 3); put(lv, d < r * .38, 4)


def slash(f, w=104, h=104, R=44, a0=-150, a1=80, th=21):
    """огромный полумесяц: разворачивается за 3 кадра и тает с хвоста"""
    X, Y = grid(w, h); cx, cy = w * .42, h / 2; A = np.degrees(np.arctan2(Y - cy, X - cx)); r = np.hypot(X - cx, Y - cy); lv = np.zeros((h, w), int)
    head = (.45, .85, 1, 1, 1, 1)[f]; tail = (0, 0, .08, .34, .62, .84)[f]; u = (A - a0) / (a1 - a0) / head; v = np.clip((u * head - tail) / max(.01, head - tail), 0, 1); on = (u >= 0) & (u <= 1) & (u * head >= tail)
    t = th * np.sin(np.pi * np.clip(v, 0, 1)) ** .8 * (.35 + .65 * v) * (1 - .10 * f); d = R - r + 1.5
    m = on & (d > 0) & (d < t); lv[m] = 1; lv[m & (d < t * .75)] = 2; lv[m & (d < t * .5)] = 3; lv[m & (d < t * .24)] = 4
    for i in range(5):
        if f >= 2: q = math.radians(a0 + (a1 - a0) * (.35 + .15 * i)); k = R + 2 + (f - 1) * (2 + 3 * rnd(i, 7)); x, y = int(cx + k * math.cos(q)), int(cy + k * math.sin(q));  lv[max(0, y):max(0, y + 2), max(0, x):max(0, x + 2)] = 4 if f < 4 else 3
    return lv
def cross(f, w=92, h=92):
    """два росчерка крест-накрест, второй через кадр после первого"""
    X, Y = grid(w, h); lv = np.zeros((h, w), int); fd = (0, 0, 0, .25, .55, .8)
    blade(lv, X, Y, 12, 14, w - 12, h - 14, 7, fd[min(5, f + 1)] if f else 0, 9)
    if f: blade(lv, X, Y, w - 12, 12, 12, h - 12, 7.6, fd[f], -9)
    if 1 <= f <= 3: star_(lv, X, Y, w / 2, h / 2, 12 - 2 * abs(f - 2), 8)
    return lv
def star_(lv, X, Y, cx, cy, R, n, turn=0., thin=.30):
    A = np.arctan2(Y - cy, X - cx) + turn; r = np.hypot(X - cx, Y - cy); k = np.abs(((A / TAU * n) % 1) - .5) * 2; e = R * (thin + (1 - thin) * k ** 2.4)
    put(lv, r < e, 2); put(lv, r < e * .74, 3); put(lv, r < e * .46, 4)
def star(f, w=88, h=88):
    X, Y = grid(w, h); lv = np.zeros((h, w), int); R = (16, 34, 41, 40, 34, 26)[f]; c = w / 2
    if f < 4: star_(lv, X, Y, c, c, R, 8, .2, (.55, .38, .26, .16)[f])
    r = np.hypot(X - c, Y - c)
    if f >= 2: ring = np.abs(r - (18, 28, 36, 41)[f - 2]) < (3.4, 2.6, 1.8, 1.1)[f - 2]; lv[ring & (lv == 0)] = 3 if f < 4 else 2
    for i in range(10):
        if f >= 2: q = i / 10 * TAU + .3; k = 14 + (f - 1) * 6.4 * (.7 + .5 * rnd(i)); x, y = int(c + k * math.cos(q)), int(c + k * math.sin(q)); lv[y:y + 3 - f // 4, x:x + 3 - f // 4] = 4 if f < 5 else 2
    return lv
def claws(f, w=76, h=76, n=3):
    X, Y = grid(w, h); lv = np.zeros((h, w), int)
    for i in range(n):
        o = (i - (n - 1) / 2) * 16; g = (.4, .85, 1, 1, 1, 1)[f]; x0, y0, x1, y1 = 54 + o * .8, 8 + o * .35, 18 + o * .8, 66 + o * .35; blade(lv, X, Y, x0, y0, x0 + (x1 - x0) * g, y0 + (y1 - y0) * g, 4.6, (0, 0, 0, .3, .6, .82)[f], 7)
    return lv
def jaws(f, w=100, h=84, s=1.):
    """пасть капкана: из земли встают две зубастые дуги и захлопываются на кадре 2"""
    X, Y = grid(w, h); lv = np.zeros((h, w), int); c = w / 2; g = h - 14; op = (1.15, .72, .05, 0, 0, .02, .05)[f]; up = (.35, .9, 1, 1, 1, .8, .45)[f]
    for k in (-1, 1):
        px, py = c + k * 2, g; R = 40 * s * up; pts = []
        for i in range(15):
            q = i / 14; a = math.pi * q; x = (R * .62 * math.sin(a) + 2) * k; y = -R * 1.5 * q if False else -R * (1 - math.cos(a)) * .86; t = k * op * .95; pts.append((px + x * math.cos(t) - y * math.sin(t), py + (x * math.sin(t) + y * math.cos(t)) * 1))
        for i in range(14): d, _ = seg(X, Y, *pts[i], *pts[i + 1]); put(lv, d < 4.2 * s, 2); put(lv, d < 2.6 * s, 3); put(lv, (d < 1.2 * s), 4)
        for i in range(2, 13, 2):
            x, y = pts[i]; u, v = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]; L = math.hypot(u, v) or 1; nx, ny = (v / L, -u / L) if k > 0 else (-v / L, u / L); nx, ny = -nx * -1, -ny * -1
            if (c - x) * nx < 0: nx, ny = -nx, -ny
            for j in range(9): q = j / 8; d = np.hypot(X - x - nx * 11 * s * q, Y - y - ny * 11 * s * q); put(lv, d < 3.2 * s * (1 - q) + .5, 3 if q < .4 else 4)
    e = ((X - c) / (30 * s)) ** 2 + ((Y - g) / 6) ** 2 < 1; lv[e & (lv == 0)] = 1
    lv[int(g + 5):, :] = 0
    if f in (2, 3): star_(lv, X, Y, c, g - 38 * s, 13 - 3 * (f - 2), 6)
    return lv
def twist(f, w=72, h=104, N=8):
    """вихрь: ленты бегут вокруг воронки"""
    X, Y = grid(w, h); lv = np.zeros((h, w), int); g = h - 8
    for i in range(9):
        q = i / 8; y = g - 4 - q * (h - 22); r = 7 + 22 * q ** .8; cx = w / 2 + 4 * math.sin(q * 5 + f / N * TAU); ph = f / N * TAU + i * .9; A = np.arctan2((Y - y) / .34, X - cx); d = np.abs(np.hypot(X - cx, (Y - y) / .34) - r); u = ((A + ph) / TAU) % 1
        m = (d < 4.4 + 1.5 * q) & (u < .72); front = Y > y; put(lv, m & front, np.where(u < .16, 4, np.where(u < .42, 3, 2))); lv[m & ~front & (lv == 0) & (d < 3)] = 1
    for i in range(8): a = i / 8 * TAU + f / N * TAU; q = rnd(i, 3); x, y = int(w / 2 + (14 + 18 * q) * math.cos(a)), int(g - 6 - q * (h - 24) + 5 * math.sin(a)); lv[max(0, y):max(0, y + 2), max(0, x):max(0, x + 2)] = 4
    return lv
def rock(f, w=46, h=46, R=19):
    X, Y = grid(w, h); c = w / 2; t = f / 4 * TAU / 4; A = np.arctan2(Y - c, X - c); r = np.hypot(X - c, Y - c); e = R + 1.6 * np.sin((A - t) * 3 + 1) + 1.2 * np.sin((A - t) * 5); L = ((X - c) * -.55 + (Y - c) * -.8) / R; lv = np.where(r < e, np.where(L > .52, 4, np.where(L > .1, 3, np.where(L > -.42, 2, 1))), 0)
    for i in range(3): a = t + i * 2.1; x, y = c + 9 * math.cos(a), c + 9 * math.sin(a); d, _ = seg(X, Y, x, y, x + 7 * math.cos(a + 1.2), y + 7 * math.sin(a + 1.2)); lv[(d < 1) & (r < e - 2)] = 1
    return lv
def shards(f, w=100, h=84, n=12):
    X, Y = grid(w, h); lv = np.zeros((h, w), int); c, g = w / 2, h * .56
    for i in range(n):
        a = i / n * TAU + rnd(i) * .4; v = 26 + 18 * rnd(i, 2); u = (f + .6) / 6; x, y = c + v * u * 1.15 * math.cos(a), g + v * u * math.sin(a) * .8 - 16 * u + 30 * u * u; s = (6.5 - 3 * rnd(i, 4)) * (1 - .5 * u); q = a + f * .9
        d = np.maximum(np.abs((X - x) * math.cos(q) + (Y - y) * math.sin(q)) * .8, np.abs(-(X - x) * math.sin(q) + (Y - y) * math.cos(q)) * 1.3); put(lv, d < s, 2); put(lv, (d < s * .8) & (Y < y), 3); put(lv, (d < s * .4) & (Y < y - s * .3), 4)
    return lv
def wave(f, w=150, h=62):
    """кольцо пыли по земле"""
    X, Y = grid(w, h); c, g = w / 2, h * .6; R = (16, 32, 46, 58, 66, 70)[f]; r = np.hypot(X - c, (Y - g) / .36); lv = np.zeros((h, w), int); th = (9, 11, 10, 8, 5, 3)[f]; n = 3 * np.sin(np.arctan2(Y - g, X - c) * 9 + f); d = np.abs(r - R) + n * .6
    lv[d < th] = 2; lv[d < th * .6] = 3; lv[(d < th * .28) & (f < 4)] = 4
    for i in range(12): a = i / 12 * TAU; x, y = int(c + R * math.cos(a)), int(g + R * .36 * math.sin(a) - (3, 8, 11, 10, 6, 2)[f] * (.5 + rnd(i))); lv[max(0, y):max(0, y + 3), max(0, x):max(0, x + 3)] = 3
    return lv
def shaft(f, w=16, h=62):
    """стрела падает отвесно"""
    X, Y = grid(w, h); lv = np.zeros((h, w), int); c = w / 2; put(lv, (np.abs(X - c) < 1.6) & (Y > 8) & (Y < h - 12), 2); put(lv, (np.abs(X - c + .5) < .6) & (Y > 8) & (Y < h - 12), 3); put(lv, (Y > h - 14) & (np.abs(X - c) < (h - 2 - Y) * .42), 4); put(lv, (Y < 14) & (Y > 2) & (np.abs(X - c) < 4.4 - abs(0) - (Y - 2) * .2), 3); return lv
def pike(f, w=40, h=118):
    """костяное копьё титаноборца"""
    X, Y = grid(w, h); lv = np.zeros((h, w), int); c = w / 2; put(lv, (np.abs(X - c) < 2.8) & (Y < h - 34), 2); put(lv, (np.abs(X - c + 1) < 1) & (Y < h - 34), 3); k = np.clip((h - 3 - Y) / 36, 0, 1); put(lv, (Y > h - 40) & (np.abs(X - c) < 13 * k * np.where(Y < h - 34, .7, 1)), 3); put(lv, (Y > h - 38) & (X < c) & (X > c - 9 * k), 4); put(lv, (Y > h - 38) & (X > c + 4 * k) & (np.abs(X - c) < 12 * k), 2)
    for y in (12, 26, 40): put(lv, (np.abs(Y - y) < 2) & (np.abs(X - c) < 4), 4)
    return lv


def clock(f, w=112, h=112, N=10):
    """огромные часы над целью: стрелки несутся назад, потом стекло лопается"""
    X, Y = grid(w, h); c = w / 2; lv = np.zeros((h, w), int); r = np.hypot(X - c, Y - c); R = (22, 38, 46, 46, 46, 46, 47, 49, 52, 54)[f]; A = np.arctan2(Y - c, X - c); broken = f >= 7
    gap = np.zeros((h, w), bool)
    if broken:
        for i in range(9): gap |= np.abs(((A / TAU * 9 + .3 * rnd(i)) % 1) - .5) > .5 - .12 * (f - 6)
    for q, t, v in ((R, 3.4, 3), (R - 1, 1.4, 4), (R * .78, 1.2, 2)): m = (np.abs(r - q) < t) & ~gap; lv[m] = v
    for i in range(12):
        a = i / 12 * TAU; d, _ = seg(X, Y, c + R * .84 * math.cos(a), c + R * .84 * math.sin(a), c + R * .95 * math.cos(a), c + R * .95 * math.sin(a)); lv[(d < (2.2 if i % 3 == 0 else 1.1)) & ~gap] = 4
    if f < 8:
        for L, t, sp in ((.46, 2.8, 14), (.72, 1.9, 74)): a = -math.pi / 2 - math.radians(sp * f); d, _ = seg(X, Y, c, c, c + R * L * math.cos(a), c + R * L * math.sin(a)); lv[d < t] = 3; lv[d < t * .5] = 4
        lv[r < 4] = 4
    if broken:
        for i in range(12): a = i / 12 * TAU + .2; k = R * .5 + (f - 6) * 9 * (.6 + .6 * rnd(i, 5)); x, y = c + k * math.cos(a), c + k * math.sin(a); d = np.abs((X - x) * math.cos(a * 3) + (Y - y) * math.sin(a * 3)) * 1.6 + np.abs(-(X - x) * math.sin(a * 3) + (Y - y) * math.cos(a * 3)); put(lv, d < 6 - (f - 6), 3); put(lv, d < 3, 4)
    return lv


def sheets():
    P = lambda fn, n, pal, **k: [paint(fn(f, **k), PAL[pal]) for f in range(n)]; out = {}
    for p in ('steel', 'gold', 'red', 'aqua', 'dust', 'green'): out['slash_' + p] = (P(slash, 6, p), (44, 52), 18)
    for p in ('steel', 'red', 'gold', 'bone'): out['cross_' + p] = (P(cross, 6, p), (46, 46), 15)
    for p in ('gold', 'steel', 'fire', 'aqua'): out['star_' + p] = (P(star, 6, p), (44, 44), 16)
    for p in ('red', 'bone', 'aqua', 'gold'): out['claws_' + p] = (P(claws, 6, p), (38, 38), 16)
    out['jaws'] = (P(jaws, 7, 'steel'), (50, 70), 11); out['jaws_big'] = (P(jaws, 7, 'bone', w=130, h=112, s=1.32), (65, 98), 11); out['jaws_old'] = (P(jaws, 7, 'dust', w=84, h=70, s=.82), (42, 56), 11)
    for p in ('aqua', 'dust', 'fire'): out['twist_' + p] = (P(twist, 8, p), (36, 96), 15)
    for p in ('stone', 'gold', 'fire'): out['rock_' + p] = (P(rock, 4, p), (23, 23), 12)
    out['rock_big'] = (P(rock, 4, 'stone', w=74, h=74, R=32), (37, 37), 12)
    for p in ('stone', 'gold', 'fire'): out['shards_' + p] = (P(shards, 6, p), (50, 47), 14)
    for p in ('dust', 'gold'): out['wave_' + p] = (P(wave, 6, p), (75, 37), 14)
    for p in ('viol', 'ice', 'soul', 'red'): out['star_' + p] = (P(star, 6, p), (44, 44), 16)          # для обликов героев
    for p in ('viol', 'ice', 'soul'): out['slash_' + p] = (P(slash, 6, p), (44, 52), 18); out['wave_' + p] = (P(wave, 6, p), (75, 37), 14)
    for p in ('viol', 'soul'): out['twist_' + p] = (P(twist, 8, p), (36, 96), 15)
    for p in ('ice', 'bone', 'viol'): out['shards_' + p] = (P(shards, 6, p), (50, 47), 14)
    out['clock'] = (P(clock, 10, 'aqua'), (56, 56), 12)
    import holy; out.update(holy.sheets())      # чудеса Церкви
    out['shaft'] = (P(shaft, 1, 'bone'), (8, 60), 1); out['pike'] = (P(pike, 1, 'bone'), (20, 115), 1)
    return out


if __name__ == '__main__':
    S = sheets(); L = [k for k in S if k.split('_')[-1] in ('steel', 'stone', 'aqua', 'big', 'red') or k in ('jaws', 'clock', 'star_viol', 'star_soul', 'shards_ice', 'wave_viol', 'wave_dust', 'shaft', 'pike')]; W = 8 * 152; y = 0; im = Image.new('RGBA', (W, 3000), (58, 74, 58, 255))
    for n in L:
        l = S[n][0]; x = 0
        for a in l: im.alpha_composite(Image.fromarray(np.ascontiguousarray(a), 'RGBA'), (x, y)); x += a.shape[1] + 4
        y += l[0].shape[0] + 3
    im = im.crop((0, 0, W, y)); im.save(sys.argv[1]); print(im.size, L)
