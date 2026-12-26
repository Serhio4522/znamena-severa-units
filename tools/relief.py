"""Рельеф и новые предметы поля боя (1.9.5): возвышенности, камни, сухие деревья, надгробия, мелочь, приметные вещи.
Берёт fields.py. Посмотреть отдельно: python -B relief.py out.png"""
import math
import numpy as np
import land
from land import hx, blank, ell
N = 512
INK = (16, 14, 32)
def pal(s): return np.array(hx(s.replace(' ', '')), float)


def outline(a, w=1, col=INK):
    for _ in range(w):
        m = a[..., 3] > 200; q = np.zeros_like(m); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; q &= ~m; a[q] = (*col, 255)
    return a
def over(a, b, x, y):
    h, w = b.shape[:2]; X0, Y0 = max(0, x), max(0, y); X1, Y1 = min(a.shape[1], x + w), min(a.shape[0], y + h)
    if X1 <= X0 or Y1 <= Y0: return a
    s = b[Y0 - y:Y1 - y, X0 - x:X1 - x]; q = a[Y0:Y1, X0:X1]; A = s[..., 3:] / 255.; al = q[..., 3:] / 255.; o = A + al * (1 - A)
    q[..., :3] = np.where(o > 0, (s[..., :3] * A + q[..., :3] * al * (1 - A)) / np.maximum(o, 1e-6), 0); q[..., 3:] = o * 255; return a
def smooth(h, w, size, seed):
    """мягкий шум -1..1 на картинку"""
    r = np.random.default_rng(seed); g = r.random((int(h / size) + 3, int(w / size) + 3)); Y, X = np.mgrid[:h, :w] / size; y0 = Y.astype(int); x0 = X.astype(int); fy = Y - y0; fx = X - x0; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    return ((g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy) * 2 - 1


# ================================================================ возвышенности: рельеф, видимый сверху и спереди
MAT = {  # верх: пол; P: порода; вид
    'grass': dict(floor='grass', P=pal('2a2230 43353a 5e4a44 7c6350 9a8062 b89f7c d2bd98'), kind='hill', green=pal('1c3d2c 2f5c38 477a3e 6a9a48 98c058')),
    'rock': dict(floor='rock', P=pal('1e1e2a 33323e 4a4852 636069 7e7a7e 9d9790 c0b8a8'), kind='hill', green=None, ledge=1),
    'snow': dict(floor='snow', P=pal('26344a 3a4e68 527088 7092a6 94b4c2 bcd4da e2f0f2'), kind='hill', green=pal('8fb0c4 b4d0dc d4e8ee eef8fa ffffff')),
    'ruin': dict(floor='ruin', P=pal('1c222c 323c42 485656 63736a 80907e a2ae96 c4cab0'), kind='dais', broken=1, lum=1.2, green=pal('16302a 1e4230 2c5634 40703a 5c8c44')),
    'court': dict(floor='court', P=pal('23262f 42464e 60656c 7e8386 9a9e9c b8baae dcdac8'), kind='dais', ring=None, lum=1.24),
    'crypt': dict(floor='crypt', P=pal('0e101c 1c2032 2a3048 3a425e 4e5876 6c7896 94a2ba'), kind='dais', ring=pal('1c3448 2c7486 6accc8')),
    'wood': dict(floor='planks', P=pal('2a1a1c 4a2e26 6a432e 8a5c3a a87a4a c89a62 e4c08a'), kind='deck'),
    'lava': dict(floor='lava', P=pal('0e0a14 1a1420 2a2230 3e3440 564852 746470 9a8890'), kind='basalt'),
    'moss': dict(floor='forest', P=pal('1c2028 30343a 464a4c 5e625c 7a7c6e 989882 b8b69a'), kind='hill', green=pal('12302c 2a5a3a 44803f 68a04a 9ccc60'), lum=1.35),
}
SPAN = {'': (0, 0), 'h': (62, 0), 'r': (31, 54), 'l': (-31, 54)}  # одна клетка или две рядом


def mound(name, span, seed, floor):
    """верх рельефа. Якорь: середина первой клетки на земле"""
    M = MAT[name]; P = M['P']; kind = M['kind']; dx, dy = SPAN[span]; r = np.random.default_rng(seed); G = M.get('green')
    X0 = 46 + max(0, -dx); Y0 = 48; W = 92 + abs(dx); Hh = 90 + dy; J, I = np.mgrid[:Hh, :W].astype(float); u = I - X0; v = (J - Y0) * 1.5
    n1 = smooth(Hh, W, 13, seed); n2 = smooth(Hh, W, 5, seed + 1); n3 = smooth(Hh, W, 24, seed + 2)
    sx, sy = dx, dy * 1.5; L2 = sx * sx + sy * sy; t = np.clip((u * sx + v * sy) / L2, 0, 1) if L2 else 0 * u; du = u - t * sx; dv = v - t * sy
    if kind == 'deck': p = 5; d = (np.abs(du) ** p + np.abs(dv) ** p) ** (1 / p) / 27
    else: d = np.hypot(du, dv) / 27
    T = 15.0
    if kind == 'hill':
        d = d + n1 * .10 + n2 * .05; e = 1 + n3 * .08; H = np.where(d < e, T, 0); H = np.where((d >= e) & (d < e + .10), T - 5 - 2 * n2, H)
        low = (d >= e + .10) & (d < e + .26 + n1 * .12); H = np.where(low, 5 + n2 * 1.5, H); H = np.where(d < e, H + n1 * 1.2 - 1.6 * np.clip(d, 0, 1) ** 3, H)
    elif kind == 'dais':
        if M.get('broken'): d = d + np.clip(n1, 0, 1) * .16 * (np.abs(n2) > .1)
        H = np.where(d < .98, 15, np.where(d < 1.12, 10, np.where(d < 1.26, 5, 0))).astype(float)
        if M.get('broken'): H = np.where((n1 > .45) & (d > .8), np.maximum(H - 5, 0), H)
    elif kind == 'deck': H = np.where(d < 1.0, T, 0).astype(float)
    else:  # базальт: шестигранные столбы разной высоты
        q = 11; C = np.array([((i + (j % 2) * .5) * q + r.random() * 2, j * q * .86 + r.random() * 2, r.random()) for j in range(-1, int(Hh * 1.5 / q) + 8) for i in range(-1, W // q + 3)]); D = (I[..., None] - C[:, 0]) ** 2 + ((J * 1.5)[..., None] - C[:, 1]) ** 2; o = np.argsort(D, -1); k = o[..., 0]; cx = C[k, 0] - X0; cy = C[k, 1] - Y0 * 1.5; tt = np.clip((cx * sx + cy * sy) / L2, 0, 1) if L2 else 0; dd = np.hypot(cx - tt * sx, cy - tt * sy) / 27; hh = C[k, 2]
        H = np.where(dd < .74, 15 + (hh > .8), np.where(dd < 1.0, 8 + hh * 5, np.where(dd < 1.22, 2 + hh * 4, 0))).round(); s = np.sort(D, -1); joint = (np.sqrt(s[..., 1]) - np.sqrt(s[..., 0])) < 1.1
    # ступени спереди: видно, что сюда поднимаются
    step = np.zeros((Hh, W), bool); fx, fy = (dx, dy) if dy else (dx / 2, 0)
    if kind in ('hill', 'deck'):
        if kind == 'deck': sxx = u - fx; w = 8; q = (J - Y0) - fy - 15; on = (np.abs(sxx) < w) & (q >= 0) & (q < 12); h = np.clip(T - 4 - (q // 3) * 3.4, 1, T); H = np.where(on, h, H); step = on
        else:  # на холм ведут вросшие камни, каждый своей ширины
            for z, (o, w) in enumerate(((-9, 8), (-12, 9.5), (-7, 10.5))):
                q = np.hypot((u - fx - o) / w, (J - Y0 - fy - 17.5 - z * 5) / 3.6) + n2 * .07; on = q < 1; H = np.where(on, T - 4 - z * 4.2, H); step |= on
    a = blank(W + 10, Hh + 26); oy = 18; F = floor; gx = np.zeros_like(H); gx[:, 2:-2] = H[:, :-4] - H[:, 4:]; r2 = np.random.default_rng(seed + 9)
    # тень справа внизу
    m = H > 0
    for j in range(Hh):
        for i in range(W):
            if m[j, i]:
                for z in range(int(3 + H[j, i] * .55)):
                    y, x = j + oy + z // 2 + 1, i + z // 2 + 2
                    if y < a.shape[0] and x < a.shape[1] and a[y, x, 3] == 0: a[y, x] = (8, 12, 24, 105)
    for i in range(W):
        for j in range(Hh - 1):
            if not m[j, i]: continue
            y0 = int(round(j + oy - H[j, i])); y1 = int(round(j + 1 + oy - H[j + 1, i])); hN = H[j, i]; c = F[(j * 1 + seed * 60) % N, (i + 200 + seed * 90) % N, :3].astype(float)
            # верх
            if kind == 'hill': c = c * (1.16 if hN > 9 else .92) * M.get('lum', 1) + (8 if hN > 9 else 0)
            elif kind == 'dais':
                k = {15: 1.22, 10: 1.05, 5: .9}.get(int(hN), .95) * M.get('lum', 1); c = c * k + 6 * (hN > 12); ring = M.get('ring')
                if ring is not None and hN > 12 and .62 < d[j, i] < .76 and (math.atan2(dv[j, i], du[j, i]) * 4.5 + t[j, i] * 5 if L2 else math.atan2(dv[j, i], du[j, i]) * 4.5) % 1.4 < .95: c = ring[2 if .63 < d[j, i] < .67 else 1 if .67 <= d[j, i] < .75 else 0] * (.92 + .12 * r2.random())
            elif kind == 'deck': c = c * 1.14 + 6; c = c * (.55 if d[j, i] > .9 else 1)
            else: c = P[int(np.clip(2.2 + hN * .13 + n2[j, i] * .7, 1, 6))]; c = c * (.55 if joint[j, i] else 1)
            if step[j, i]: c = (P[5] if kind != 'deck' else P[5]) * (.96 + .1 * r2.random())
            if H[max(0, j - 1), i] > hN + 2 or H[j, max(0, i - 1)] > hN + 2: c = c * .66  # тень уступа
            if H[j, min(W - 1, i + 1)] < hN - 2 and kind != 'basalt': c = c * .82
            if H[max(0, j - 1), i] < hN - 2 or H[j, max(0, i - 1)] < hN - 2: c = c * .55 + (G[-1] if G is not None and kind == 'hill' else P[-1]) * .5  # освещённый край
            a[max(0, y0), i] = (*np.clip(c, 0, 255), 255)
            if y1 - y0 > 1:  # стенка
                g = float(np.clip(gx[j, i] * .03, -.2, .2)); D_ = y1 - y0; hang = 0
                if kind == 'hill' and G is not None and hN > 9 and not step[j, i]: hang = 2 + int(abs(n2[j, i]) * 5 + r2.random() * 2.4)
                for z in range(1, D_ + 1):
                    y = y0 + z; f = z / max(1, D_); lev = hN - z
                    if kind == 'deck':
                        post = (int(i - X0) + 200) % 13 < 4 or step[j, i]; t_ = .74 - f * .18 if z < 4 else (.56 - f * .2 + .14 * ((int(i - X0) + 200) % 13 == 0) if post else .06);
                        if step[j, i]: t_ = .42
                    elif kind == 'dais': t_ = .52 + g - f * .12 + (.12 if z == 1 else 0) - (.26 if (i + int(hN) * 3 + int(n3[j, i] * 3)) % 11 == 0 else 0) + n2[j, i] * .05
                    elif kind == 'basalt': t_ = .44 + g * 1.2 - f * .26 + (.16 if z == 1 else 0) - (.3 if joint[j, i] else 0)
                    else: b = (lev + n1[j, i] * 3 + 40) % 5; t_ = .56 + g * 1.3 - f * .22 - (.20 if b < 1 else 0) + (.10 if 1 <= b < 2 else 0) + n2[j, i] * .13 - (.18 if abs(n1[j, i] * 3 % 1 - .5) < .06 else 0)
                    if step[j, i] and kind == 'hill': t_ = .36
                    c = P[int(np.clip(t_ * len(P) + (r2.random() - .5) * .4, 0, len(P) - 1))]
                    if z <= hang: c = G[int(np.clip(3.4 - z * .8 + g * 5 + r2.random(), 0, 4))]
                    elif z == hang + 1 and hang: c = c * .6
                    if kind == 'basalt' and lev < 2 and n2[j, i] > .1: c = np.array((255, 140, 40)) if n2[j, i] > .35 else np.array((190, 60, 28))
                    if M.get('broken') and n1[j, i] > .2 and r2.random() < .5: c = G[int(r2.integers(1, 4))]
                    if 0 <= y < a.shape[0]: a[y, i] = (*np.clip(c, 0, 255), 255)
    outline(a)
    # трава и камушки у подножия прячут стык с землёй
    if kind == 'hill' or M.get('broken'):
        A = a[..., 3] > 200; tuft = G if G is not None and name != 'snow' else None
        for i in range(2, W, 1):
            c = np.nonzero(A[:, i])[0]
            if len(c) and r.random() < .42:
                y = c.max() + 1
                if tuft is not None:
                    for z in range(int(2 + r.random() * 4)): a[min(a.shape[0] - 1, y - z), i] = (*tuft[min(4, 1 + z // 2 + int(r.random() * 2))], 255)
                elif r.random() < .3:
                    w = int(2 + r.random() * 3); a[y - 2:y + 1, i:i + w] = (*P[4 if name != 'snow' else 6], 255); a[y, i:i + w] = (*P[2], 255)
    return a, X0, Y0 + oy


# ================================================================ камни
ROCKS = {
    'boulder': dict(P=pal('1c1c28 302e3a 47444e 625d64 807a7c a29b94 c8c0ae'), cap=None, green=None),
    'mboulder': dict(P=pal('1a2028 2c343a 434c4c 5e675e 7c8272 9c9f88 bebda0'), cap=pal('16302a 21482f 34663a 548844 86b058'), green=1),
    'sboulder': dict(P=pal('1e2a3e 324258 4a607a 688398 8ba5b4 b2c8d0 d8e8ea'), cap=pal('7f9fb8 a8c4d4 cfe2ea ecf6f8 ffffff'), green=None),
    'bboulder': dict(P=pal('0c0912 1a1420 2b222e 40343e 594a50 786668 a08c86'), cap=None, green=None, hot=1),
}
def crag(kind, seed, shape=0, k=1.0):
    """скальная группа: несколько глыб, сколы, трещины, мох или снег на плоском"""
    M = ROCKS[kind]; P = M['P']; r = np.random.default_rng(seed); W = int(84 * k) + 12; Hh = int(46 * k) + 8; X0 = W // 2; Y0 = int(Hh * .52); J, I = np.mgrid[:Hh, :W].astype(float); n1 = smooth(Hh, W, 9 * k + 2, seed); n2 = smooth(Hh, W, 3.4, seed + 1)
    sets = [[(-5, -4, 20, 37), (15, 5, 13, 21), (-20, 7, 10, 13), (4, 11, 9, 9)], [(5, -4, 17, 45), (-13, 2, 15, 26), (20, 8, 9, 13), (-4, 12, 8, 8)], [(0, -5, 23, 27), (-19, 4, 12, 19), (18, 5, 13, 16), (6, 12, 8, 7)], [(0, 0, 13, 15), (10, 3, 7, 8)]][shape]
    Z = np.zeros((Hh, W)); ID = np.full((Hh, W), -1); NX = np.zeros((Hh, W)); NY = np.zeros((Hh, W)); NZ = np.ones((Hh, W))
    for q, (cx, cy, R, T) in enumerate(sets):
        cx, cy, R, T = cx * k, cy * k, R * k, T * k; u = I - X0 - cx + n1 * 2.4 * k + n2 * .8; v = (J - Y0 - cy) * 1.45 + n1 * 1.5 * k; best = np.full((Hh, W), 1e9); idx = np.zeros((Hh, W), int); pl = []
        a0 = r.random() * 6.28; m = 6 + int(r.integers(0, 2))
        for i in range(m):  # крутые бока, над ними скошенные плечи
            an = a0 + i * 6.283 / m + (r.random() - .5) * .6; s = 3.2 + r.random() * 3; pl.append((math.cos(an), math.sin(an), s, s * R * (.84 + r.random() * .24)))
            an += .4; s = .8 + r.random() * .7; pl.append((math.cos(an), math.sin(an), s, T * (.86 + r.random() * .2) + s * R * .42))
        an = r.random() * 6.28; pl.append((math.cos(an), math.sin(an), .18, T)); pl.append((math.cos(an + 2.5), math.sin(an + 2.5), .4, T * 1.05))
        for i, (ax, ay, s, b) in enumerate(pl):
            h = b - s * (ax * u + ay * v); c = h < best; best[c] = h[c]; idx[c] = i
        c = best > np.maximum(Z, .5); Z[c] = best[c]; ID[c] = q * 40 + idx[c]; A = np.array([(ax * s, ay * s, 1.) for ax, ay, s, b in pl]); A /= np.linalg.norm(A, axis=1)[:, None]; NX[c] = A[idx[c], 0]; NY[c] = A[idx[c], 1]; NZ[c] = A[idx[c], 2]
    oy = int(48 * k) + 4; a = blank(W + 8, Hh + oy + 6); L = np.array([-.56, -.42, .72]); L /= np.linalg.norm(L); m = Z > 0; ell(a, X0 + 5 * k, oy + Y0 + 4 * k, 33 * k if shape != 3 else 18 * k, 14 * k if shape != 3 else 9 * k, (8, 12, 24), 110); ii = np.full(a.shape[:2], -1); cap = M['cap']; dep = np.zeros(a.shape[:2])
    for i in range(W):
        for j in range(Hh - 1):
            if not m[j, i]: continue
            y0 = int(round(j + oy - Z[j, i])); y1 = max(y0 + 1, int(round(j + 1 + oy - Z[j + 1, i]))); b = NX[j, i] * L[0] + NY[j, i] * L[1] + NZ[j, i] * L[2]; flat_ = NZ[j, i] > .62
            for y in range(max(0, y0), min(a.shape[0], y1)):
                h = max(0, j + oy - y); t = .40 + b * .46 + (.08 if NY[j, i] < 0 else 0) - .22 * (1 - min(1, h / (15 * k))) + n2[j, i] * .055 + n1[j, i] * .05 + (r.random() - .5) * .05
                e = math.sin((h + n1[j, i] * 5) * .75 / k + NX[j, i] * 2)
                if not flat_ and e > .9: t -= .11
                c = P[int(np.clip(t * len(P), 0, len(P) - 1))]
                if cap is not None and (flat_ and n1[j, i] > -.55 or not flat_ and y - y0 < 3 + n2[j, i] * 3 and NZ[j, i] > .4 and h > 5): c = cap[int(np.clip(1.6 + b * 2.4 + n2[j, i] * 1.4, 0, 4))]
                if M.get('hot') and abs(n1[j, i] * 2.2 % 1 - .5) < .045 and h < 22 * k: c = np.array((255, 150, 50)) if n2[j, i] > -.1 else np.array((200, 70, 30))
                a[y, i] = (*c, 255); ii[y, i] = ID[j, i]; dep[y, i] = j
    A = a[..., 3] > 200; b = a.copy()  # рёбра: между глыбами тёмная щель, на гранях светлая кромка
    for y in range(1, a.shape[0]):
        for x in range(1, a.shape[1]):
            if A[y, x] and A[y - 1, x] and A[y, x - 1]:
                p, q, s = ii[y, x], ii[y - 1, x], ii[y, x - 1]
                if p // 40 != q // 40 or p // 40 != s // 40: b[y, x, :3] = a[y, x, :3] * .42
                elif p != s and a[y, x, :3].sum() < a[y, x - 1, :3].sum(): b[y, x - 1, :3] = np.clip(a[y, x - 1, :3] * 1.16 + 8, 0, 255)
                elif p != q and a[y, x, :3].sum() < a[y - 1, x, :3].sum(): b[y - 1, x, :3] = np.clip(a[y - 1, x, :3] * 1.16 + 8, 0, 255)
    a = outline(b); A = a[..., 3] > 200
    if M['green'] or kind == 'boulder':
        G = pal('1c3d2c 2f5c38 4c8040 78a44c');
        for i in range(3, W):
            c = np.nonzero(A[:, i])[0]
            if len(c) and r.random() < (.5 if M['green'] else .14):
                for z in range(int(2 + r.random() * 4)): a[min(a.shape[0] - 1, c.max() + 1 - z), i] = (*G[min(3, z // 2 + int(r.random() * 2))], 255)
    return a, X0, oy + Y0 + int(5 * k)


# ================================================================ сухие деревья
BARK = pal('211a24 3a2e36 554549 71605e 907d74 b3a192 d2c4b0')
def snag(seed, P=BARK, snow=False, moss=False):
    """старое мёртвое дерево: перекрученный ствол, корни, дупло, тонкие ветки"""
    r = np.random.default_rng(seed); W, H = 110, 108; a = blank(W, H); cx, by = 54, 98; ell(a, cx + 6, by, 25, 6, (8, 12, 24), 105); Z = np.full((H, W), -9.); tips = []
    def seg(x, y, an, w, ln, lev):
        x0, bend = x, (r.random() - .5) * .05; k = 0; tot = ln
        while k < tot:
            f = k / tot; q = max(.5, w * (1 - f * (.42 if lev == 0 else .72))); nx, ny = -math.sin(an), math.cos(an)
            for s in np.arange(-q, q + .01, .45):
                X, Y = int(round(x + nx * s)), int(round(y + ny * s))
                if not (0 <= X < W and 0 <= Y < H): continue
                m = s / max(q, .6); lit = -(nx * m) * .55 - (ny * m) * .6; z = math.sqrt(max(0, 1 - m * m)) * q + (3 - lev) * .4
                if z < Z[Y, X] - .6: continue
                Z[Y, X] = z; g = math.sin(s * 2.3 + math.sin(k * .16 + seed) * 2.2 + lev) * (.12 if q > 1.6 else 0); t = .46 + lit * .5 + g + (r.random() - .5) * .08; c = P[int(np.clip(t * len(P), 0, len(P) - 1))]; a[Y, X] = (*c, 255)
            x += math.cos(an) * .6; y += math.sin(an) * .6; k += .6; an += bend * .6 + (r.random() - .5) * (.10 if lev else .06)
            if lev and an > -.15 and an < 1.5: an -= .05
        tips.append((x, y))
        if lev < 3:
            n = [3, 2, 2][lev] + (r.random() < .5)
            for i in range(n): seg(x, y, an + (i - (n - 1) / 2) * (.75 + r.random() * .35) + (r.random() - .5) * .25, max(.7, w * (.52 if lev == 0 else .42)), ln * (.62 if lev == 0 else .66) * (.75 + r.random() * .5), lev + 1)
    for an, w, ln in ((2.75, 3.2, 17), (.4, 3.4, 18), (2.1, 2.8, 9), (1.1, 2.8, 9)):  # корни
        x, y = cx, by - 5
        for k in np.arange(0, ln, .5):
            q = w * (1 - k / ln * .8)
            for s in np.arange(-q, q + .1, .5):
                X, Y = int(x), int(y + s)
                if 0 <= X < W and 0 <= Y < H: a[Y, X] = (*P[int(np.clip((.5 - s / q * .3 - (.12 if an < 1.5 else 0)) * 7, 0, 6))], 255)
            x += math.cos(an) * .5; y += math.sin(an) * .22
    seg(cx, by - 1, -1.57 + (r.random() - .5) * .3, 6.6, 34, 0)
    hx_, hy = cx - 1, by - 21  # дупло
    for y in range(-6, 7):
        for x in range(-3, 4):
            q = (x / 2.9) ** 2 + (y / 5.2) ** 2
            if q < 1: a[hy + y, hx_ + x] = (*(P[0] if q < .55 or x < 0 else P[1]), 255)
            elif q < 1.5 and a[hy + y, hx_ + x, 3] > 200: a[hy + y, hx_ + x] = (*P[5 if x < 1 else 3], 255)
    outline(a); A = a[..., 3] > 200; up = np.zeros_like(A); up[:-1] = A[:-1] & ~A[1:]; top = np.zeros_like(A); top[1:] = A[1:] & ~A[:-1]
    if snow:
        for y, x in zip(*np.nonzero(top)):
            if y + 2 < H and r.random() < .75 and y < by - 6: a[y, x] = (240, 250, 252, 255); a[y + 1, x] = (206, 226, 236, 255)
    if moss:
        G = pal('1f4a34 32663c 5c8c44')
        for y, x in zip(*np.nonzero(up)):
            if y < by - 26 and r.random() < .16:
                for z in range(int(3 + r.random() * 9)):
                    if y + z < H and a[y + z, x, 3] < 200: a[y + z, x] = (*G[min(2, z // 4)], 255)
    return a, cx, by - 3


# ================================================================ надгробия
GRAVE = pal('1c202c 313844 49535c 65706f 838d84 a5ab9a c8c9b4')
def slab(w, h, seed, form='round', carve='cross', P=GRAVE, lean=0.0):
    """каменная плита с толщиной: лицо, правый бок, сколы, резьба, мох"""
    r = np.random.default_rng(seed); W, H = w + 30, h + 14; a = blank(W, H); cx = W // 2 - 2; by = H - 5; n = smooth(H, W, 5, seed); n2 = smooth(H, W, 2.6, seed + 3)
    def inside(u, y):  # u от -1 до 1, y от 0 (верх) до h
        if form == 'round': return abs(u) < 1 and y > (1 - math.sqrt(max(0, 1 - u * u))) * w * .5
        if form == 'gothic': return abs(u) < 1 and y > abs(u) ** 1.5 * w * .62
        if form == 'broken': return abs(u) < 1 and y > h * .30 + math.sin(u * 5 + seed) * 4 + u * 7
        q = w * u / 2  # крест
        return abs(q) < 4.2 or (abs(q) < w / 2 and h * .20 < y < h * .20 + 8) or (6.5 < math.hypot(q, y - h * .2 - 4) < 9.5)
    for y in range(h):
        for x in range(-w // 2 - 2, w // 2 + 8):
            X = cx + x + math.floor((h - y) * lean + .5); Y = by - h + y
            front = inside((x + .5) / (w / 2), y); side = any(inside((x + .5 - z) / (w / 2), y + z * .5) for z in (1, 2, 3, 4))
            if front:
                e = not inside((x - .7) / (w / 2), y - 1.2); e2 = not inside((x + 2) / (w / 2), y + 0); t = .62 - (x + w / 2) / w * .16 - y / h * .14 + n[Y, X % W] * .10 + n2[Y, X % W] * .07 + (.2 if e else 0) - (.1 if e2 else 0); c = P[int(np.clip(t * 7, 1, 6))]
            elif side: c = P[1 if y > h * .4 else 2]
            else: continue
            if 0 <= X < W: a[Y, X] = (*c, 255)
    def cut(x, y):
        X = cx + x + math.floor((h - y) * lean + .5); Y = by - h + y
        a[Y, X] = (*P[1], 255);
        if tuple(a[Y + 1, X + 1, :3]) != tuple(P[1].astype(np.uint8)): a[Y + 1, X + 1] = (*P[6], 255)
    if carve == 'cross': [cut(x, y) for y in range(int(h * .26), int(h * .72)) for x in (0, -1)]; [cut(x, y) for x in range(-4, 4) for y in (int(h * .40), int(h * .40) + 1)]
    elif carve == 'text': [cut(x, y) for k, y in enumerate(range(int(h * .42), int(h * .8), 4)) for x in range(-w // 2 + 4, w // 2 - 4 - (k * 3) % 5) if (x + k) % 5]
    elif carve == 'skull':
        o = [(x, y) for y in range(7) for x in range(-4, 4) if not (y > 4 and abs(x + .5) > 2)]; [cut(x, y + int(h * .32)) for x, y in o]
        for x, y in ((-3, 2), (-2, 2), (1, 2), (2, 2), (-3, 3), (-2, 3), (1, 3), (2, 3), (-1, 5), (1, 6), (-2, 6)): X = cx + x + math.floor(h * .66 * lean + .5); a[by - h + y + int(h * .32), X] = (*P[5], 255)
    G = pal('16302a 21482f 34663a 548844')  # мох: пятнами сверху и снизу
    for y in range(H):
        for x in range(W):
            if a[y, x, 3] > 200 and (n[y, x] > .35 and y < by - h * .62 or n[y, x] > .1 and y > by - 6): a[y, x, :3] = G[int(np.clip(2 + n2[y, x] * 2, 0, 3))]
    return outline(a), cx, by
def candle(a, x, y, h=6):
    a[y - h:y, x:x + 3] = (232, 220, 190, 255); a[y - h:y, x + 2] = (170, 150, 130, 255); a[y - h - 4:y - h, x + 1] = (255, 200, 90, 255); a[y - h - 3:y - h - 1, x] = (255, 150, 50, 255); a[y - h - 2, x + 1] = (255, 250, 200, 255)
def graves(k):
    """укрытие на клетку: несколько могил, земля, трава, свечи"""
    r = np.random.default_rng(300 + k); a = blank(92, 74); by = 58; ell(a, 48, by + 1, 38, 8, (8, 12, 24), 100); E = pal('2c2024 43312c 5c4636 765c44 907454'); G = pal('16302a 21482f 34663a 548844 78a850')
    L = [[(slab(20, 34, 1, 'round', 'cross', lean=-.05), 24, -3), (slab(22, 28, 2, 'gothic', 'text', lean=.08), 66, -2), (slab(18, 24, 3, 'broken', 'none'), 46, 4)], [(slab(26, 38, 4, 'celtic', 'none'), 28, -3), (slab(24, 28, 5, 'round', 'skull', lean=.05), 62, 1)], [(slab(22, 30, 6, 'gothic', 'cross', lean=.07), 26, 0), (slab(20, 22, 7, 'broken', 'text', lean=-.08), 47, -5), (slab(20, 32, 8, 'round', 'text', lean=-.03), 67, 1)]][k]
    for (b, cx, cy), x, y in L: over(a, b, x - cx, by - 4 + y - cy)
    for x in range(8, 85):  # холмик земли с травой
        t = (x - 46) / 39; h = 7.5 * max(0, 1 - t * t) ** .5 + 1.5 * math.sin(x * .5 + k) + r.random()
        for y in range(int(max(1, h))): Y = by + 6 - y; q = h - y; a[Y, x] = (*(G[int(np.clip(4.2 - q + r.random(), 1, 4))] if q < 3 + math.sin(x * .8) * 1.4 else E[int(np.clip(3.4 - y * .1 - q * .28 + r.random(), 0, 4))]), 255)
        if r.random() < .3:
            for z in range(int(3 + r.random() * 4)): a[by + 6 - int(h) - z + 1, x] = (*G[min(4, 2 + z // 2)], 255)
    outline(a); candle(a, [40, 44, 14][k], by + 2); candle(a, [45, 49, 78][k], by + 3, 4); return a, 46, by + 1


# ================================================================ стены сбоку, если смотреть сверху
def side(P, seed, cap=None, w=32, tooth=12, gap=7):
    """боковая стена сверху: дорожка, по краям зубцы. Кусок стыкуется сам с собой по высоте"""
    h = (tooth + gap) * 3; r = np.random.default_rng(seed); a = blank(w, h); C = P if cap is None else cap
    for y in range(h):
        for x in range(w):
            row = y // 9; q = (x + row * 7) % 14; t = .40 + ((row * 5 + (x + row * 7) // 14 * 3) % 4) * .035 - (.22 if y % 9 == 8 or q == 13 else 0) + (.06 if y % 9 == 0 else 0) + (r.random() - .5) * .05; a[y, x] = (*(P[int(np.clip(t * len(P), 1, len(P) - 1))] if cap is None or (x * 7 + y * 3 + row * 5) % 23 < 5 or r.random() < .1 else C[int(np.clip(t * 4 + .4, 0, 3))]), 255)
    for x0 in (0, w - 9):
        for y in range(h):
            z = y % (tooth + gap)
            for x in range(9):
                if z < tooth - 4: c = C[-2 if x < 2 or z == 0 else -3]  # верх зубца
                elif z < tooth: c = P[2 if x < 7 else 1] * (1.05 if z == tooth - 4 else .9)  # его стенка
                else: c = (P[3] if cap is None else C[1]) * (.86 if x not in (0, 8) else .55)
                if x in (0, 8): c = np.array(INK) if z < tooth else np.array(c) * .6
                a[y, x0 + x] = (*np.clip(c, 0, 255), 255)
            if x0 == 0 and z < tooth + 3: a[y, 9:12, :3] = a[y, 9:12, :3] * .62  # тень зубца на дорожке
    a[:, 0] = a[:, -1] = (*INK, 255); return a, w // 2, h


# ================================================================ мелочь: заросли у тропы и на поле
LEAVES = dict(green=land.LEAF, fall=land.FALL, snow=land.WHITE, dead=[hx('1c2a2c2c4240425c4a5c78586f9068'), hx('2a262c423a3a5e5248786a5494866a')])
def shrub(C, seed, k=1.0, sn=False):
    """куст: плотный шар листвы без ствола"""
    r = np.random.default_rng(seed); w, h = int(38 * k), int(27 * k); a = blank(w + 8, h + 8); cx, by = w // 2 + 3, h + 3; ell(a, cx + 3, by - 1, w * .48, 4, (8, 20, 24), 105); B = sorted([(cx + (r.random() - .5) * w * .62, by - 7 * k - r.random() * h * .42, (4.6 + r.random() * 3) * k) for _ in range(12)], key=lambda q: q[1])
    for x, y, q in B: ell(a, x, y + 1.5, q + 1.2, q + 1, C[0])
    for x, y, q in B:
        ell(a, x, y, q, q * .92, C[1]); ell(a, x - .7, y - .8, q * .82, q * .74, C[2]); ell(a, x - q * .28, y - q * .34, q * .48, q * .4, C[3])
        for _ in range(int(q * 2)): z = r.random() * 6.28; m = r.random() ** .5; u, v = x + math.cos(z) * m * q, y + math.sin(z) * m * q; t = -(u - x) / q - (v - y) / q; a[max(0, int(v)), max(0, int(u)):int(u) + 2] = (*C[4 if t > .7 else 3 if t > .1 else 2 if t > -.6 else 0], 255)
        if sn: ell(a, x - q * .1, y - q * .5, q * .7, q * .36, C[4])
    return outline(a, 1, tuple(int(v * .55) for v in C[0])), cx, by - 1
def fern(seed, G=pal('12302c 1f4a34 32663c 4c8444 78a850')):
    r = np.random.default_rng(seed); a = blank(34, 24); cx, by = 17, 20
    for i in range(9):
        an = -math.pi * (i + .5 + (r.random() - .5) * .5) / 9; L = 10 + r.random() * 6; x, y = cx, by
        for k in range(int(L)): x += math.cos(an); y += math.sin(an) * .8 + k * .055; c = G[int(np.clip(1.4 + k / L * 2.6 - (math.cos(an) > .4) * .8, 0, 4))]; X, Y = int(np.clip(x, 1, 32)), int(np.clip(y, 0, 22)); a[Y, X] = (*c, 255); a[min(23, Y + 1), X] = (*(c * .7), 255); a[max(0, Y - (k % 2)), X] = (*c, 255)
    return a, cx, by
def dots(t, C):
    """мелочь из букв"""
    t = [q for q in t.split('\n') if q]; w = max(map(len, t)); a = blank(w, len(t))
    for y, q in enumerate(t):
        for x, c in enumerate(q):
            if c != '.': a[y, x] = (*hx(C[c])[0], 255)
    return a, w // 2, len(t) - 1
BN = dict(k='1c1826', a='6e6458', b='a89c84', c='d8ceb0', d='f4ecd4', r='7a2430', s='8a96a8', t='c8d2dc', g='4c8444', w='8a5a34', e='c89058', y='f0c850')
SKULL = '''
..kkkkkk..
.kcddddck.
kcdddddcck
kckkddkkbk
kckkddkkbk
kbcckkccak
.kbckkcak.
.kckckcak.
..kkkkkk..'''
BONES = '''
kk.........kk..
kdck.....kkdck.
kddckkkkkcddk..
.kkbcccccbkk...
kk.kkkkkbckkkk.
kdkk..kkcbkcdck
kddckkkcbk.kddk
.kkbbcbkk...kk.
...kkkk........'''
SWORD = '''
....kkk...
....kyk...
....kwk...
....kwk...
.kkkkykkkk
.kyyyyyyyk
.kkkktskkk
....ktsk..
....ktsk..
....ktsk..
....ktsk..
....ktsk..
...gktskg.
..ggkakkgg'''
ARROW = '''
.......kk
......kdk
..k..kddk
...kkedk.
...kekk..
..kek....
.kek.....
kek......
gkg......'''
SHIELD = '''
...kkkkkkk...
.kkrrrykkkk..
krrrryyrk.kk.
krryyyyyrkkrk
krrrryyrrrkrk
.krrrkrrrrrk.
..kkkkkkrkk..
.gg..g.kk.gg.'''
def leafpile(C, seed, n=70, w=34, h=14):
    r = np.random.default_rng(seed); a = blank(w + 4, h + 4)
    for _ in range(n): z = r.random() * 6.28; m = r.random() ** .7; x, y = int(w / 2 + 1 + math.cos(z) * m * w / 2), int(h / 2 + 1 + math.sin(z) * m * h / 2); a[y, x:x + 2] = (*C[int(r.integers(0, len(C)))], 255); a[y + 1, x:x + 2] = np.where(a[y + 1, x:x + 2, 3:] > 0, a[y + 1, x:x + 2], np.array((20, 14, 26, 120)))
    return a, w // 2, h // 2
def puddle(seed, C=pal('10222a 1c3338 2e494c 5f7a76')):
    r = np.random.default_rng(seed); a = blank(46, 22); n = smooth(22, 46, 7, seed)
    for y in range(22):
        for x in range(46):
            d = math.hypot((x - 22) / 20, (y - 10) / 8) + n[y, x] * .22
            if d < 1: a[y, x] = (*(C[0] * .8 if d > .9 else C[1] if n[y, x] < .1 else C[2]), 215)
    for x, y, w in ((14, 7, 7), (24, 11, 5), (19, 14, 4)): a[y, x:x + w] = (*C[3], 200)
    return a, 23, 11
def rubble(P, seed, n=7):
    r = np.random.default_rng(seed); a = blank(36, 20)
    for i in range(n):
        x, y = 5 + r.random() * 25, 6 + r.random() * 9; w = 2 + r.random() * 3.4; ell(a, x + 1, y + 1.6, w + .8, w * .6, (10, 12, 24), 110); ell(a, x, y, w, w * .66, P[2]); ell(a, x - .5, y - .6, w * .7, w * .42, P[4]); a[int(y - w * .4), int(x - 1):int(x + 1)] = (*P[5], 255)
    return a, 18, 10
def crack(seed, C=(18, 16, 28), hot=False):
    r = np.random.default_rng(seed); a = blank(50, 30)
    for z in range(3):
        x, y, an = 25., 15., r.random() * 6.28
        for k in range(24):
            x += math.cos(an); y += math.sin(an) * .6; an += (r.random() - .5) * .9
            if not (1 < x < 48 and 1 < y < 28): break
            a[int(y), int(x)] = (*C, 200) if not hot else (255, 170, 60, 255); a[int(y) + 1, int(x)] = (*C, 90) if not hot else (190, 60, 28, 220)
    return a, 25, 15
def shroom(seed, C, k=1.0):
    """гигантский светящийся гриб"""
    r = np.random.default_rng(seed); W, H = int(70 * k) + 8, int(96 * k); a = blank(W, H); by = H - 8; S = pal('4a4a6e 7a7a9a a8a6bc d6d0d8 f6eef0'); ell(a, W * .5 + 4, by, 22 * k, 6, (8, 12, 28), 120)
    for cx, h, q, sw in ((W * .5, 58 * k, 27 * k, 6.5 * k), (W * .22, 26 * k, 13 * k, 3.2 * k), (W * .80, 34 * k, 15 * k, 3.8 * k)):
        b = by + (3 if q < 20 * k else 0)
        for y in range(int(b - h), int(b)):
            f = (b - y) / h; w = sw * (1 + (1 - f) ** 3 * .7)
            for x in range(int(-w), int(w) + 1): a[y, int(cx + x + math.sin(f * 2.4) * 2)] = (*S[int(np.clip(3.4 - (x / w + 1) * 1.5 + (r.random() - .5) * .5, 0, 4))], 255)
        top = b - h; ell(a, cx, top + q * .30, q, q * .30, C[0]);
        for x in range(int(-q * .9), int(q * .9), 3): a[int(top + q * .26):int(top + q * .26 + q * .28 * math.sqrt(max(0, 1 - (x / q) ** 2))), int(cx + x)] = (*C[1], 255)
        for y in range(int(-q * .72), int(q * .3)):
            for x in range(int(-q), int(q) + 1):
                e = (x / q) ** 2 + ((y - q * .2) / (q * .92)) ** 2
                if e < 1 and y < q * .2 + math.cos(x / q * 1.5) * q * .06: t = .55 - x / q * .24 - y / q * .42 + (r.random() - .5) * .07; a[int(top + y), int(cx + x)] = (*C[int(np.clip(t * 6, 1, 5))], 255)
        for _ in range(5): z = r.random() * 2.6 + .3; m = .3 + r.random() * .45; ell(a, cx - math.cos(z) * m * q, top - math.sin(z) * m * q * .5, q * .13 + .6, q * .09 + .6, (255, 255, 236))
    return outline(a), W // 2, by - 3
def obelisk(P=GRAVE, C=pal('1e5a6a 3ab8b8 b8fff4')):
    """рунный камень"""
    H, W = 104, 52; a = blank(W, H); r = np.random.default_rng(5); n = smooth(H, W, 6, 5); by = 94; cx = 24; ell(a, cx + 6, by, 20, 6, (8, 12, 24), 115)
    for y in range(8, by):
        w = 9 + (y - 8) * .075 if y > 20 else (y - 8) * .75 + 1
        for x in range(int(-w), int(w) + 6):
            f = x <= w * .45; t = (.62 if f else .30) + n[y, cx + x] * .12 - (y / by) * .12 + (.16 if x == int(-w) else 0); a[y, cx + x] = (*P[int(np.clip(t * 7, 0, 6))], 255)
    for k, y in enumerate(range(28, 84, 13)):
        for dx, dy in [[(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (1, 1), (2, 2), (3, 3)], [(-2, 0), (-1, 1), (0, 2), (1, 3), (2, 4), (2, 0), (1, 1), (-1, 3), (-2, 4), (0, 5), (0, 6)], [(-2, 0), (-2, 1), (-2, 2), (-1, 3), (0, 3), (1, 3), (2, 2), (2, 1), (2, 0), (0, 4), (0, 5), (0, 6)]][k % 3]: a[y + dy, cx - 3 + dx] = (*C[2 if dy % 3 else 1], 255)
    return outline(a), cx, by - 3
def tent(C, seed=0):
    """шатёр"""
    a = blank(92, 74); r = np.random.default_rng(seed); by = 66; ell(a, 50, by, 42, 6, (8, 12, 24), 115); n = smooth(74, 92, 7, seed)
    for y in range(8, by):
        f = (y - 8) / (by - 8); q = 4 + 36 * f ** .82
        for x in range(int(-q), int(q)):
            s = (x / q + 1) * 4; st = int(s) % 2; t = .66 - x / q * .2 + math.sin(s * 3.14) * .1 - f * .1 + n[y, 44 + x] * .06; base = C if st else pal('5a4a48 8a7668 b8a488 dccaa4 f6ead0'); a[y, 44 + x] = (*base[int(np.clip(t * 5, 0, 4))], 255)
        if f > .32 and abs(q) > 6:
            w = (f - .32) * 17
            for x in range(int(-w), int(w)): a[y, 40 + x] = (24, 18, 32, 255) if abs(x) < w - 2 else (*C[4], 255)
    a[1:10, 43:45] = (138, 92, 58, 255); a[1:6, 45:55] = (*C[3], 255); a[5, 45:51] = (*C[1], 255)
    for x in range(8, 82):
        if a[by - 1, x, 3] > 200: a[by - 3:by, x, :3] = a[by - 3:by, x, :3] * .7
    return outline(a), 44, by - 2
def campfire():
    a = blank(48, 30); P = ROCKS['boulder']['P']; ell(a, 25, 20, 20, 8, (10, 10, 20), 120); ell(a, 24, 17, 13, 6, (40, 24, 26))
    for k in range(9): an = k / 9 * 6.283; x, y = 24 + math.cos(an) * 16, 17 + math.sin(an) * 7; ell(a, x, y, 4, 3.2, P[2]); ell(a, x - .6, y - .8, 2.8, 2, P[4])
    for x0, x1, y0, y1 in ((13, 34, 21, 11), (34, 14, 21, 12)):
        for k in range(24): f = k / 23; x, y = int(x0 + (x1 - x0) * f), int(y0 + (y1 - y0) * f); a[y - 1:y + 2, x] = (90, 52, 38, 255); a[y - 1, x] = (200, 120, 70, 255)
    ell(a, 24, 15, 6, 3, (255, 150, 50)); ell(a, 24, 14, 3, 2, (255, 230, 130)); return outline(a), 24, 20
def dragonskull(P=pal('3a3038 6a5c58 988878 c4b69a e6dcc0 fbf6e2')):
    """череп дракона"""
    W, H = 104, 70; a = blank(W, H); ell(a, 54, 62, 44, 7, (8, 10, 20), 120); n = smooth(H, W, 5, 3)
    def blob(cx, cy, rx, ry, d=0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                e = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if e <= 1 and 0 <= y < H and 0 <= x < W: t = .66 - (x - cx) / rx * .16 - (y - cy) / ry * .3 + n[y, x] * .1 - d; a[y, x] = (*P[int(np.clip(t * 6, 1, 5))], 255)
    for s, x0 in ((-1, 60), (1, 78)):  # рога
        for k in range(34): f = k / 34; blob(x0 + s * 2 + f * 20 + (s > 0) * 4, 26 - f * 26 + f * f * 8, 5.2 * (1 - f) + 1, 5.2 * (1 - f) + 1, .15 if k % 6 == 0 else 0)
    blob(68, 38, 24, 18); blob(38, 46, 28, 11); blob(20, 46, 14, 9); blob(46, 58, 32, 5, .12)
    for x in range(12, 68, 7): a[51:58, x:x + 3] = (*P[5], 255); a[57, x] = (*P[3], 255); a[51:56, x + 3] = (*P[1], 255)
    for cx, cy, rx, ry in ((60, 36, 7.5, 6.5), (16, 42, 3.6, 2.6)): blob(cx, cy, rx + 2, ry + 2, .22); ell(a, cx, cy, rx, ry, (22, 16, 30))
    a[35:38, 58:61] = (255, 120, 50, 255); return outline(a), 52, 60
def log_(a, x0, y0, x1, y1, w, P, r, tip=0, dark=0.):
    """бревно от комля (x0, y0) к концу; tip — длина острия, без острия конец обломан щепой"""
    n = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / n, (y1 - y0) / n; H, W = a.shape[:2]; tone = (r.random() - .5) * .7; chip = [r.random() * 4 for _ in range(12)]
    for y in range(H):
        for x in range(W):
            k = (x - x0) * ux + (y - y0) * uy; q = (x - x0) * -uy + (y - y0) * ux; e = n if tip else n - chip[int(q + 6) % 12]
            if k < 0 or k > e: continue
            t = max(0, (k - n + tip) / tip) if tip else 0; w2 = w * (1 - t) + .3
            if abs(q) > w2: continue
            v = 3.6 + tone - dark - abs(q / (w + .4) * (1 if ux >= -.01 or uy < -.5 else -1) + .4) ** 1.4 * 2.6 + (t > 0) * 1.4 * (q < .8) + (r.random() - .5) * .5 - (int(k * .9 + q * 3) % 7 == 0) * .4 - (k < 4) * .8 + (not tip and k > e - 3) * 1.6
            a[y, x] = (*P[int(np.clip(round(v), 0, 6))], 255)
def tie(a, x, y, R=pal('4a3826 7c6242 b09464')):
    for j in range(7):
        for d in range(3): 
            if a[y + j, x - 1 + (j % 2) + d, 3] > 200: a[y + j, x - 1 + (j % 2) + d, :3] = R[2 - (j % 3 == 2) - (j > 4)]
def ground_(a, by, w=33):
    H, W = a.shape[:2]
    for y in range(by - 3, min(H, by + 5)):
        for x in range(W):
            if a[y, x, 3] == 0 and ((x - W / 2) / w) ** 2 + ((y - by) / 4) ** 2 < 1: a[y, x] = (8, 10, 20, 120)
WOOD7 = pal('1c1216 35211f 553629 78503a 9c6e4a bd905e dcb67e')
def stakes(i=0):
    """баррикада из заострённых брёвен, старая: у каждого варианта свои перекосы, обломки и дыры"""
    a = blank(76, 48); by = 40; r = np.random.default_rng(12 + i); P = WOOD7
    # (x, высота, наклон верха, остриё)
    S = [[(10, 26, -1, 8), (20, 31, 1, 8), (30, 14, -1, 0), (41, 30, 2, 8), (51, 27, -2, 8), (62, 29, 3, 8)],
         [(9, 29, 1, 8), (19, 25, -2, 8), (29, 30, 0, 8), (39, 27, 2, 8), (62, 24, 6, 8)],
         [(12, 28, -4, 8), (22, 30, 1, 8), (33, 26, -1, 8), (44, 31, 1, 8), (54, 12, 1, 0), (64, 27, 2, 8)]][i]
    log_(a, *[(5, by - 11, 70, by - 9), (6, by - 9, 69, by - 13), (6, by - 12, 70, by - 9)][i], 2.4, P, r, 0, .5)
    for x, h, d, t in S: log_(a, x, by + int(r.random() * 3) - 1, x + d, by - h, 3.8, P, r, t)
    log_(a, *[(4, by - 21, 69, by - 19), (5, by - 18, 46, by - 23), (6, by - 19, 50, by - 22)][i], 2.4, P, r)
    if i == 1: log_(a, 42, by + 1, 58, by - 3, 3, P, r, 7)  # упавший кол
    if i == 2: log_(a, 46, by - 21, 66, by - 13, 2.2, P, r)  # перекладина треснула и провисла
    for x, h, d, t in S:
        if h > 20 and x < 58: tie(a, int(x + d * .6), by - [23, 23, 23][i] + int(x > 40))
    outline(a); ground_(a, by); return a, 38, by
def fence(i=0):
    """деревенская ограда: столбики и жерди, кое-где покосилась или сломана, внизу трава"""
    a = blank(78, 44); by = 36; r = np.random.default_rng(40 + i); P = WOOD7; G = pal('16302a 24502f 3c7238 62984a')
    posts = [[(10, 24, 0), (28, 22, 1), (47, 25, -1), (66, 22, 1)], [(10, 23, -2), (28, 25, 1), (47, 12, 1), (66, 23, 4)], [(11, 25, 1), (29, 21, -3), (48, 24, 0), (66, 24, -1)]][i]
    rails = [[(5, 11, 72, 10), (4, 20, 71, 19)], [(5, 10, 44, 12), (4, 19, 40, 21), (44, 14, 70, 4)], [(5, 12, 50, 9), (3, 20, 72, 21), (50, 9, 68, 2)]][i]
    for x0, y0, x1, y1 in rails: log_(a, x0, by - y0, x1, by - y1, 2.1, P, r, 0, .2)
    for x, h, d in posts: log_(a, x, by, x + d, by - h, 3.4, P, r, 5 if h > 15 else 0)
    outline(a); ground_(a, by, 34)
    for x, h, d in posts:
        for k in range(9): X = x - 6 + int(r.random() * 13); q = 3 + int(r.random() * 5); a[by + 2 - q:by + 3, X] = [(*G[min(3, 1 + (j < 2) + (j < 4))], 255) for j in range(q + 1)]
    return a, 39, by
def window(C):
    """витраж"""
    a = blank(26, 50); r = np.random.default_rng(4)
    for y in range(2, 48):
        for x in range(2, 24):
            u = (x - 12.5) / 10.5; top = 2 + 12 * u * u
            if y < top + (abs(u) > 1) * 99: continue
            e = abs(u) > .8 or y < top + 2.5 or y > 45; lead = (x - 13) % 7 == 0 or (y - 2) % 9 == 0 or abs(abs(x - 12.5) * 1.2 - abs(y - 26)) < .8; a[y, x] = (*((150, 150, 150) if e else (34, 26, 48) if lead else C[int((((x - 13) // 7) * 7 + ((y - 2) // 9) * 3 + ((x - 13) // 7) * ((y - 2) // 9)) % len(C))]), 255)
    return outline(a), 13, 48


# ================================================================ обрыв у нижнего края: земля кончается, дальше темнота
def ledge(P, seed, w=96, h=46):
    """кромка обрыва 96 точек, стыкуется сама с собой: сколотый край, под ним стенка из глыб, книзу уходит в тень. Опора: верх кромки"""
    r = np.random.default_rng(seed); a = blank(w, h); X = np.arange(w); f = lambda k, b: np.sin(X / w * 6.2832 * k + b)
    top = np.round(5 + 1.9 * f(2, seed) + 1.3 * f(5, seed * 2.) + 1.1 * f(9, seed * 3.)).astype(int)
    cut = []; x = 0
    while x < w - 7: cut.append(x); x += int(r.integers(8, 17))
    col = np.searchsorted(cut, X, 'right') - 1; n = len(cut); deep = r.integers(17, 36, n); tone = r.random(n); step = r.integers(6, 13, n)
    for x in range(w):
        k = col[x]; x0 = cut[k]; wd = (cut[k + 1] if k + 1 < n else w) - x0; u = (x - x0) / wd; y0 = top[x]
        for y in range(y0, h):
            d = y - y0; lip = d < 3; t = .80 - d * .10 if lip else .50 + tone[k] * .12 - u * .24 - d / deep[k] * .42 + (r.random() - .5) * .07
            if not lip:
                if u * wd < 1: t -= .22
                if (d + int(u * 3)) % step[k] == 0: t -= .16
                if (d + int(u * 3)) % step[k] == 1: t += .08
            if not lip and d > deep[k] * .55 and r.random() < (d - deep[k] * .55) / (deep[k] * .62): continue
            if d > deep[k] * 1.15: break
            a[y, x] = (*P[int(np.clip(t * len(P), 0, len(P) - 1))], 255)
        a[y0 - 1, x] = (*INK, 190)
    return a, 0, 5


def add(P, fl):
    """добавить всё новое к предметам fields.py"""
    for i in range(2): P[f'ledge{i}'] = ledge(pal('14141e 23232f 363643 4e4d57 6a6870 8a8683 aaa498'), 900 + i); P[f'bledge{i}'] = ledge(pal('0a070f 15101a 231a25 34272f 4a383c 65504e 86706a'), 910 + i)
    for n in MAT:
        for s in SPAN:
            for i in range(2 if s == '' else 1): P[f'high_{n}{s}{i}'] = mound(n, s, 11 + i * 7 + len(n) * 3, fl[MAT[n]['floor']])
    for n in ROCKS:
        for i in range(4): P[f'{n}{i}'] = crag(n, 400 + i * 13 + len(n), i % 3, [1.0, .94, 1.0, .86][i])
        for i in range(3): P[f'{n[:-7]}peb{i}'] = crag(n, 500 + i * 7 + len(n), 3, [.95, .8, 1.15][i])
    P.pop('deadtree', None); P.pop('graves3', None)
    for i in range(4): P[f'deadtree{i}'] = snag(610 + i * 5, moss=i % 2 == 1); P[f'sdeadtree{i}'] = snag(640 + i * 5, snow=True)
    for i in range(3): P[f'graves{i}'] = graves(i)
    STONE = pal('23262f 3a3f49 525862 6b717a 868b90 a3a6a4 c2c2b8'); DARKS = pal('0e101c 1c2032 2a3048 3a425e 4e5876 68748e 8a96aa'); SNOWS = pal('5d7486 86a0b0 a9c1cb c8dbe0 e4eff0 fbffff')
    P['side'] = side(STONE, 1); P['sside'] = side(STONE, 2, SNOWS); P['cside'] = side(DARKS, 3)
    for n, C in LEAVES.items():
        for i in range(4): P[f'bush_{n}{i}'] = shrub(C[i % len(C)], 700 + i, .8 + i * .1, n == 'snow')
    for i in range(3): P[f'fern{i}'] = fern(730 + i)
    P['skull'] = dots(SKULL, BN); P['bones'] = dots(BONES, BN); P['sword'] = dots(SWORD, BN); P['arrow'] = dots(ARROW, BN); P['shield'] = dots(SHIELD, BN)
    for i in range(2): P[f'leaves{i}'] = leafpile(hx('9e4a1cd07420f09a30ffcc64a4681e6a2c1a'), i); P[f'straw{i}'] = leafpile(hx('9a6e2cc8983ce8c058ffe08a'), 5 + i, 60); P[f'puddle{i}'] = puddle(i); P[f'crack{i}'] = crack(i); P[f'hot{i}'] = crack(4 + i, hot=True); P[f'rubble{i}'] = rubble(ROCKS['boulder']['P'], i); P[f'crubble{i}'] = rubble(DARKS, 3 + i); P[f'srubble{i}'] = rubble(ROCKS['sboulder']['P'], 5 + i); P[f'brubble{i}'] = rubble(ROCKS['bboulder']['P'], 7 + i)
    for i, C in enumerate(('10304a 1a5a7a 2a8ea8 4cc8cc 9af0dc e8fff4', '2c1648 542a82 8448b8 b878e0 e4b0f8 fff0ff', '103a38 1c6a54 34a070 70d08c b8f4a8 f4ffe0')): P[f'shroom{i}'] = shroom(800 + i, pal(C), [1, .9, .95][i])
    P['obelisk'] = obelisk(); P['tentr'] = tent(pal('4a1624 7e2430 b43c3c dc6450 f8a078'), 1); P['tentb'] = tent(pal('16244a 24427e 3a6cb4 5c98dc 98ccf8'), 2); P['campfire'] = campfire(); P['bigskull'] = dragonskull(); [P.__setitem__(f'{n}{i}', f(i)) for n, f in (('stakes', stakes), ('fence', fence)) for i in range(3)]; P['window'] = window(hx('c43c4a3a6cc4e0b04a3a9c6a8a4cb8'))


if __name__ == '__main__':
    import sys
    from pathlib import Path
    from PIL import Image
    O = Path(__file__).resolve().parent.parent / 'art'; fl = {n: np.array(Image.open(O / f'floor_{n}.png').convert('RGB')) for n in ('court', 'grass', 'rock', 'snow', 'crypt', 'planks', 'ruin', 'lava', 'dirt', 'forest')}
    P = {}; add(P, fl); W = 760; S = Image.new('RGBA', (W, 1500)); x = y = h = 0; bg = {'high_grass': 'grass', 'high_moss': 'forest', 'high_rock': 'rock', 'high_snow': 'snow', 'high_ruin': 'ruin', 'high_court': 'court', 'high_crypt': 'crypt', 'high_wood': 'dirt', 'high_lava': 'lava', 'sb': 'snow', 'sp': 'snow', 'bb': 'lava', 'bp': 'lava', 'mb': 'forest', 'mp': 'forest', 'sd': 'snow', 'de': 'ruin', 'gr': 'ruin', 'bo': 'rock', 'pe': 'rock'}
    F = Image.new('RGB', (W, 1500), (52, 70, 56))
    want = sys.argv[2].split(',') if len(sys.argv) > 2 else ['']
    for k, (a, cx, cy) in P.items():
        if not any(k.startswith(q) for q in want): continue
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im = im.crop(im.getbbox())
        if x + im.width > W: x = 0; y += h + 4; h = 0
        f = next((v for q, v in bg.items() if k.startswith(q)), None)
        if f: F.paste(Image.fromarray(fl[f]).crop((x % 300, y % 300, x % 300 + im.width + 4, y % 300 + im.height + 4)), (x, y))
        F.paste(im, (x + 2, y + 2), im); x += im.width + 4; h = max(h, im.height)
    F = F.crop((0, 0, W, y + h + 6)); F.resize((W * 2, F.height * 2), 0).save(sys.argv[1]); print(len(P), F.size)
