"""Дракон Драконьей горы: сидит на уступе, крылья приподняты, дышит. Объёмные трубки со светом, чешуёй и перепонками.
Берёт mount.py. Посмотреть отдельно: python -B drake.py out.png"""
import math
import numpy as np
def hx(s): s = s.replace(' ', ''); return np.array([[int(s[i + k:i + k + 2], 16) for k in (0, 2, 4)] for i in range(0, len(s), 6)], float)
INK = (9, 8, 14)
HIDE = hx('0a090e 14141a 20222a 31353c 4a5054 717873 a6a795')   # чешуя: вороная сталь
BELLY = hx('1d1012 38201c 5a3728 805638 a87e54 cda878')
SKIN = hx('12060a 230b10 3a1216 581d1d 7a3024 9c4c34')           # перепонка
BONE = hx('241c20 4a3e3c 7e6e60 b6a68a e2d8bc')
LAVA = np.array((255, 120, 40.))
FRAMES = 8
EYE = np.array(((120, 44, 8), (255, 214, 96), (255, 120, 30)), float)  # отсвет вокруг глаза, сам глаз, его край
HORN = np.array((1.,))  # во сколько раз длиннее шипы
# ледяной: синяя сталь с инеем, перепонка как лёд на просвет, гребень из ледяных шипов
KINDS = {'fire': [q.copy() for q in (HIDE, BELLY, SKIN, BONE, LAVA, EYE, HORN)],
         'ice': [hx('0b1524 14283e 1f4160 32627f 5590ab 93c1d0 dcf0f4'), hx('1c2a3e 38506a 648098 98b4c4 c6dae2 f0f8fa'), hx('0a1630 14305c 1f4f88 3278b4 5ca8d4 a4daec'), hx('2c3e54 5a7890 94b6c8 cce4ec f8feff'), np.array((110, 200, 255.)), np.array(((10, 70, 120), (222, 252, 255), (90, 196, 255)), float), np.array((1.3,))]}
def wear(kind):
    """какой дракон: меняет краски на месте, поэтому слушаются и значения по умолчанию"""
    for a, b in zip((HIDE, BELLY, SKIN, BONE, LAVA, EYE, HORN), KINDS[kind]): a[:] = b


class Cam:
    def __init__(s, w, h, k):
        s.k = k; s.w = int(w * k) + 4; s.h = int(h * k) + 4; s.rgb = np.zeros((s.h, s.w, 3)); s.a = np.zeros((s.h, s.w), bool); s.z = np.full((s.h, s.w), -1e9); s.part = np.zeros((s.h, s.w), int); s.n = 0; s.Y, s.X = np.mgrid[:s.h, :s.w] + .5; s.X = s.X - 3 * k


def spline(P, n=14):
    """плавная линия через точки (x, y, толщина, глубина)"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = Q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def tube(C, P, ramp=HIDE, dim=0., scales=0., belly=None, warm=.0, own=True, n=14):
    """изогнутая трубка: свет холодный слева сверху, снизу тёплый отсвет лавы"""
    S = spline(P, n) * np.array((C.k, C.k, C.k, C.k)); C.n += own; u = 0; last = S[0]; R0 = max(1., S[:, 2].max())
    best = np.full((C.h, C.w), -1e9); nx = np.zeros_like(best); ny = np.zeros_like(best); U = np.zeros_like(best); V = np.zeros_like(best)
    for i, (x, y, r, z) in enumerate(S):
        q = S[min(i + 1, len(S) - 1)] - S[max(0, i - 1)]; L = math.hypot(q[0], q[1]) + 1e-6; tx, ty = q[0] / L, q[1] / L; u += math.hypot(x - last[0], y - last[1]); last = (x, y); r = max(r, .55)
        o = 3 * C.k; x0, x1, y0, y1 = max(0, int(x + o - r - 1)), min(C.w, int(x + o + r + 2)), max(0, int(y - r - 1)), min(C.h, int(y + r + 2))
        if x1 <= x0 or y1 <= y0: continue
        s = np.s_[y0:y1, x0:x1]; dx = (C.X[s] - x) / r; dy = (C.Y[s] - y) / r; d = dx * dx + dy * dy; h = z + np.sqrt(np.clip(1 - d, 0, 1)) * r; m = (d < 1) & (h > best[s])
        best[s][m] = h[m]; nx[s][m] = dx[m]; ny[s][m] = dy[m]; U[s][m] = u + ((dx * tx + dy * ty) * r)[m]; V[s][m] = (dx * -ty + dy * tx)[m]
    m = best > C.z; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); lit = np.clip(-.58 * nx - .66 * ny + .42 * nz, -1, 1); t = .20 + .58 * np.clip(lit, 0, 1) + .10 * lit - dim
    if scales:  # чешуя рядами вразбежку: тёмная щель, светлый верхний край
        a = 2.7; row = np.floor(U / a); f = (U / a) % 1; g = (np.arcsin(np.clip(V, -1, 1)) * R0 / 2.4 + row * .5) % 1; t = t - scales * ((f < .34) | (g < .22)) * (nz > .25) + scales * .7 * ((f > .6) & (g > .4)) * (lit > .1)
    c = ramp[np.clip(t * len(ramp), 0, len(ramp) - 1).astype(int)]
    if belly is not None:  # брюхо пластинами, side — с какой стороны
        b = V * belly > .34; k = np.clip((.30 + .5 * np.clip(lit, 0, 1) + .16 * ny - dim - .24 * ((U / 3.4) % 1 < .3)) * len(BELLY), 0, len(BELLY) - 1).astype(int); c = np.where(b[..., None], BELLY[k], c)
    rim = np.clip(ny * .9 + nx * .35 - .52, 0, 1) * warm * 1.9; c = c + LAVA * rim[..., None] * .55; C.rgb[m] = c[m]; C.a |= m; C.z[m] = best[m]; C.part[m] = C.n


def spike(C, x, y, dx, dy, w, z, ramp=BONE, dim=0.):
    """шип, рог, коготь"""
    if HORN[0] != 1 and w >= 1.7: dx *= HORN[0]; dy *= HORN[0]
    tube(C, [(x, y, w, z), (x + dx * .55 - dy * .06, y + dy * .55 + dx * .06, w * .62, z), (x + dx, y + dy, .3, z)], ramp, dim, n=7)


def wing(C, root, elbow, wrist, tips, z, dim, seed, close):
    """крыло: плечо, предплечье, пальцы и натянутая между ними рваная перепонка"""
    k = C.k; r = np.random.default_rng(seed); W = np.array(wrist, float) * k; T = [np.array(t, float) * k for t in tips] + [np.array(close, float) * k]; C.n += 1; n = r.random((40, 40)); ang = lambda p: np.arctan2(p[1] - W[1], p[0] - W[0])
    for i in range(len(T) - 1):
        A, B = T[i], T[i + 1]; a0 = ang(A); d = (ang(B) - a0 + math.pi) % (2 * math.pi) - math.pi; X, Y = C.X - W[0], C.Y - W[1]; q = ((np.arctan2(Y, X) - a0 + math.pi) % (2 * math.pi) - math.pi) / d; R = np.hypot(X, Y)
        LA, LB = np.hypot(*(A - W)), np.hypot(*(B - W)); sag = .19 if i < len(T) - 2 else .12; edge = (LA + (LB - LA) * q) * (1 - sag * np.sin(np.clip(q, 0, 1) * math.pi) ** .8); fr = R / np.maximum(edge, 1)
        tear = n[(q * 7 + i * 5).astype(int) % 40, (seed + i) % 40] * .10; m = (q >= 0) & (q <= 1) & (fr < 1 - tear * (np.sin(np.clip(q, 0, 1) * math.pi))) & (z * k > C.z)
        fold = np.sin(np.clip(q, 0, 1) * math.pi); t = .70 - .50 * fold ** 1.3 + .20 * (q > .62) * (q - .62) / .38 * 1.4 - .10 * fr + .16 * (fr > .86) - dim  # у пальца светло, в провисе темно
        vein = np.abs(((q - .5) * (1.6 + fr) * 3.0 + np.sin(fr * 9 + i) * .16) % 1 - .5) < .07; t = t - .13 * vein * (fr > .25); t = t + (n[(R / 2.2).astype(int) % 40, (q * 23).astype(int) % 40] - .5) * .09
        c = SKIN[np.clip(t * len(SKIN), 0, len(SKIN) - 1).astype(int)]; C.rgb[m] = c[m]; C.a |= m; C.z[m] = z * k; C.part[m] = C.n
    for i, t in enumerate(tips):
        m = (wrist[0] * .5 + t[0] * .5 + (t[1] - wrist[1]) * .07, wrist[1] * .5 + t[1] * .5 - (t[0] - wrist[0]) * .07); tube(C, [(*wrist, 1.5, z + 1), (*m, 1.15, z + 1), (*t, .5, z + 1)], HIDE, dim - .06)
    tube(C, [(*root, 4.4, z + 1), (*elbow, 2.9, z + 1.5), (*wrist, 2.0, z + 1.5)], HIDE, dim, .10); spike(C, wrist[0], wrist[1], (wrist[0] - elbow[0]) * .22 - 2, (wrist[1] - elbow[1]) * .30, 1.3, z + 2, BONE, dim)


def leg(C, P, foot, z, dim, warm):
    tube(C, [(*p, z) for p in P], HIDE, dim, .12, warm=warm); x, y = foot
    for i, d in enumerate((-4.6, -1.4, 1.8)): tube(C, [(x + 1.5, y - 2.2, 1.9, z + 1), (x + d, y - .2, 1.4, z + 2)], HIDE, dim, own=i == 0); spike(C, x + d - .6, y, -2.0, 1.7, 1.0, z + 3, BONE, dim)


def dragon(f=0, k=.74, fly=False):
    """кадр f из FRAMES. Возвращает картинку и точку опоры (лапы на уступе)"""
    w = f / FRAMES * 2 * math.pi; s = math.sin(w); s2 = math.sin(w - .9); s3 = math.sin(w - 1.8); C = Cam(128, 132, k)
    # полёт: крыло машет вокруг плеча (концы отстают), лапы поджаты, хвост вытянут
    g, g2 = (.12 + .95 * math.cos(w), .12 + .95 * math.cos(w - .55)) if fly else (1, 1)
    fl = lambda r, p, k_: (p[0], r[1] + (p[1] - r[1]) * k_)
    def flap(r, a, b, t, *z): wing(C, r, fl(r, a, g), fl(r, b, (g + g2) / 2), [fl(r, q_, g2) for q_ in t], *z)
    # дальнее крыло, дальние лапы
    flap((56, 60), (48, 41 - s * .5), (43 - s * .5, 17 - s), [(22 - s * 1.2, 3 - s2 * 1.4), (4 - s * 1.1, 14 - s2 * 1.6), (3 - s * .6, 32 - s2 * 1.2), (22, 50 - s2 * .6)], -16, .13, 3, (50, 60))
    if fly: leg(C, [(56, 74, 5.0), (62, 84, 3.4), (71, 87, 2.4)], (75, 90), -7, .14, .4)
    else:
        leg(C, [(52, 72, 5.4), (45, 82, 3.6), (47, 92, 2.6)], (45, 96), -7, .14, .4); leg(C, [(84, 80, 6), (91, 89, 4), (87, 94, 2.8)], (86, 97), -9, .16, .5)
    # хвост свисает с уступа
    if fly:
        tube(C, [(80, 78, 8.4, -2), (93, 84 - s * .8, 6.2, -1), (105, 88 - s2 * 1.6, 4.6, 0), (115, 89 - s3 * 2.6, 3.2, 0), (123, 87 - s3 * 3.6, 1.6, 0)], HIDE, .02, .13, belly=1, warm=.5)
        spike(C, 121, 87 - s3 * 3.4, 5, -5, 2.2, 1, SKIN, -.2); spike(C, 121, 88 - s3 * 3.4, 5, 3, 2.0, 1, SKIN, -.1)
        for x, y, a, b in ((90, 77, 3, -5), (99, 81 - s, 3.4, -4.6), (108, 84 - s2 * 1.8, 3.4, -4)): spike(C, x, y + 1, a, b, 1.7, -1, BONE, .10)
    else:
        tube(C, [(80, 80, 8.4, -2), (93, 85, 6.2, -1), (103, 95, 4.8, 0), (105, 108, 3.7, 0), (97 - s3 * .8, 118, 2.8, 0), (86 - s3 * 1.8, 119 - s3 * .6, 1.9, 0), (80 - s3 * 2.6, 113 - s3, 1.0, 0)], HIDE, .02, .13, belly=1, warm=.55)
        spike(C, 81 - s3 * 2.5, 114 - s3, -5, -7, 2.2, 1, SKIN, -.25); spike(C, 81 - s3 * 2.5, 114 - s3, -7.5, -1.5, 2.0, 1, SKIN, -.1)
        for x, y, a, b in ((90, 77.5, 3, -5), (97.5, 82, 4, -4.4), (104.5, 89, 4.4, -3), (108, 98, 4.4, -1.4), (107, 108, 4, .6)): spike(C, x, y + 1, a, b, 1.7, -1, BONE, .10)
    # тело, шея
    br = s * .5
    tube(C, [(49, 62, 8.4 + br * .5, 0), (57, 67, 11.6 + br, 0), (68, 72, 11.4 + br * .6, 0), (79, 78, 9.6, 0)], HIDE, 0, .13, belly=1, warm=.5)
    hx_, hy = -s2 * .5, s2 * 1.3; N = [(54, 62, 9.2, 2), (46, 54, 7.4, 3), (42, 44, 6.0, 4), (35, 36.5 + hy * .5, 5.1, 5), (26 + hx_, 37 + hy * .9, 4.7, 6), (21 + hx_, 43 + hy, 4.6, 7)]; tube(C, N, HIDE, -.03, .13, belly=-1, warm=.25)
    for x, y, a, b in ((58, 56, 2.5, -6), (52.5, 51, 3.4, -5.6), (48.5, 43.5, 4.4, -4.6), (43.5, 36.5 + hy * .3, 4.2, -5), (36, 31.5 + hy * .6, 2.6, -5.6), (66, 60, 2.6, -5.6), (74, 65.5, 3, -5.2), (82, 71, 3, -5)): spike(C, x, y + 1.4, a, b, 1.9, 1, BONE, .06)
    # голова: рога, череп, морда, челюсть, глаз
    G = 1.24; h = lambda x, y: (22 + (x - 22) * 1.10 + hx_ * 1.2, 41 + (y - 41) * G + hy); q = lambda P: [(*h(x, y), r * G, z) for x, y, r, z in P]  # голова крупнее, G
    tube(C, q([(20, 39, 1.9, 5), (28, 31, 1.7, 5), (37, 27.5, 1.1, 5), (44, 28, .4, 5)]), BONE, .16); tube(C, q([(16, 58, 1.7, 7), (13, 61.5, 1.5, 7), (8.5, 64, 1.0, 7)]), HIDE, .10)
    tube(C, q([(21, 47, 3.6, 7), (15.5, 56, 2.5, 7.4), (11.5, 62.5, 1.5, 7.8)]), BELLY, .06)  # нижняя челюсть
    tube(C, q([(22, 43, 5.6, 9), (17.5, 47.5, 4.9, 10), (12, 52.5, 3.5, 10), (6.5, 57, 2.5, 10), (4.6, 59, 1.9, 10)]), HIDE, -.10, .07, warm=.12)
    for a, b, c, d, r in ((21, 38.6, 5, -9, 2.0), (24.5, 41, 6, -5.5, 1.6), (26, 45, 5.5, -1.6, 1.4), (25, 49, 4.6, 2.2, 1.3)): spike(C, *h(a, b), c * G, d * G, r * G, 9, BONE, .02)
    tube(C, q([(18, 38, 2.1, 13), (26, 29.5, 1.9, 13), (36, 24.5, 1.3, 13), (45, 25, .4, 13)]), BONE, -.06)
    tube(C, q([(20, 41.2, 1.5, 15), (15, 44.6, 1.3, 16), (11.5, 48.6, .8, 15)]), HIDE, -.20)  # надбровье
    for a, b in ((7, 60.6), (10, 57.8), (12.8, 55.2)): spike(C, *h(a, b), -.6, 3.2, .8, 14, BONE, -.1)
    # ближнее крыло и лапы
    flap((66, 62), (79, 44 - s * .5), (83 + s * .5, 17 - s), [(106 + s * 1.2, 3 - s2 * 1.4), (122 + s * 1.2, 21 - s2 * 1.6), (122 + s * .7, 43 - s2 * 1.4), (110 + s * .3, 61 - s2 * .8), (92, 67)], 13, -.02, 8, (72, 70))
    tube(C, [(80, 79, 9.8, 6), (76, 85, 7.0, 8) if fly else (74, 87, 7.0, 8)], HIDE, -.02, .13, warm=.6); (leg(C, [(76, 86, 4.4), (86, 90, 3.2), (94, 92, 2.4)], (98, 95), 10, .02, .6) if fly else leg(C, [(73, 88, 4.4), (81, 93, 3.2), (78, 95, 2.6)], (75, 98), 10, .02, .6))
    (leg(C, [(60, 74, 6.2), (62, 84, 4.2), (70, 89, 3.0)], (75, 93), 11, -.02, .5) if fly else leg(C, [(59, 72, 6.6), (54, 82, 4.5), (56, 92, 3.2)], (54, 98), 11, -.02, .5))
    # края: где одна часть закрывает другую, тёмная щель
    a = np.zeros((C.h, C.w, 4), np.uint8); c = C.rgb.copy()
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): p = np.roll(C.part, sh, ax); z = np.roll(C.z, sh, ax); m = C.a & (p != C.part) & (z > C.z + 1.5) & (z > -1e8); c[m] = c[m] * .42
    a[..., :3] = np.clip(c, 0, 255); a[C.a, 3] = 255; A = C.a; o = np.zeros_like(A); o[1:] |= A[:-1]; o[:-1] |= A[1:]; o[:, 1:] |= A[:, :-1]; o[:, :-1] |= A[:, 1:]; a[o & ~A] = (*INK, 255)
    x, y = h(15.6, 46.8); X, Y = int((x + 3) * k), int(y * k); g = np.hypot(C.X + 3 * k - X - 1, C.Y - Y - .5); a[(g < 2.6) & C.a, :3] = np.clip(a[(g < 2.6) & C.a, :3] * .6 + EYE[0], 0, 255); a[Y, X:X + 2] = (*EYE[1], 255); a[Y, X - 1] = (*EYE[2], 255)
    x, y = h(5.2, 58.4); a[int(y * k), int((x + 3) * k)] = (*INK, 255); return a, int(69 * k), int(98 * k)


if __name__ == '__main__':
    import sys
    from PIL import Image
    L = []
    for q in KINDS: wear(q); L += [dragon(0)[0], dragon(4)[0], dragon(1, fly=True)[0]]
    o = Image.new('RGB', (sum(a.shape[1] for a in L), max(a.shape[0] for a in L)), (96, 84, 76)); x = 0
    for a in L: q = Image.fromarray(a); o.paste(q, (x, 0), q); x += a.shape[1]
    o.resize((o.width * 5, o.height * 5), 0).save(sys.argv[1])
