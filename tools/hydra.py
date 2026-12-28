"""Гнилая топь: замшелое болото с логовом гидры на карте. Чёрная вода, ряска, коряги, мёртвые деревья, кости, нора под корнями.
Гидра сидит в воде и шевелит головами: hydra0..7 рисуются поверх пустой топи hydra_. Побеждённая уходит сама:
hydive0..27 — задирает головы, ныряет ими по одной, спина перекатывается, последним уходит хвост; hyswim0..13 — плывёт под водой, видно только спину. Берёт land.py. Посмотреть: python -B hydra.py out.png"""
import math
import numpy as np
import drake, mount
from drake import hx, Cam
from mount import smooth, BAYER, INK
FRAMES, DIVE, SWIM = 8, 28, 14
OFF = [0., 0.]  # сдвиг всего рисунка: нырку нужно место по сторонам
def tube(C, P, *a, **k): drake.tube(C, [(x + OFF[0], y + OFF[1], r, z) for x, y, r, z in P], *a, **k)
def spike(C, x, y, *a, **k): drake.spike(C, x + OFF[0], y + OFF[1], *a, **k)
MUD = hx('0c0d0c 151813 20251a 2e3222 414029 58543a 736b4c')
MOSS = hx('121c12 1e2e18 30451f 486127 68822f 90a644')
WATER = hx('04080a 070e0e 0b1614 11201a 1a2e22 2a4430')
WEED = hx('24401c 3c5c24 5c7c2e 84a03c')
WOOD = hx('0e0b0e 1c1719 2e2726 453b34 625647 857862')
HYDRA = [hx('0b0811 171022 281b38 3c2950 573f6e 7b6091 b39dc0'), hx('141c10 28381a 455e22 6c8a2c 9cb83c d4e46c'), hx('0e1a0c 1c3412 34581a 5a8424 90b834 d0ec60'), hx('1c2412 465424 7e8c3c b8c466 ecf4b0'), np.array((120, 200, 90.)), drake.EYE.copy(), np.array((1.,))]


def head(C, x, y, d, z, gape=0., up=0.):
    """голова на шее: d куда смотрит (-1 влево), gape пасть приоткрыта, up задрана"""
    c, s = math.cos(up), math.sin(up); q = lambda a, b: (x + d * (a * c + b * s), y - a * s + b * c); T = lambda P: [(*q(a, b), r, z + k) for a, b, r, k in P]
    for a, b, r in ((-4, -5, 7), (-6.5, -1, 6.5), (-6, 4, 5.5)):  # плавник за головой
        X, Y = q(a, b); spike(C, X, Y, -d * r * .9 * c - (a + 5) * .3, (b - 0) * 1.0 - 1.4, 2.5, z - 2, drake.SKIN, -.12)
    tube(C, T([(1, 3, 3.0, 0), (7, 4.4 + gape * 1.4, 2.2, 0), (13, 5 + gape * 3.4, 1.3, 0)]), drake.BELLY, .04)  # нижняя челюсть
    if gape > .3: X, Y = q(8, 3 + gape); tube(C, [(*q(3, 2.4), 1.6, z), (*q(10, 2.6 + gape), 1.0, z)], hx('2a0a14 5c1428 98283c'), 0)
    tube(C, T([(-3, 0, 5.0, 2), (2, -1.4, 5.0, 3), (7, 0, 3.8, 3), (12, 1.2, 2.8, 3), (15.4, 1.6, 2.1, 3)]), drake.HIDE, -.10, .06, warm=.1)
    tube(C, T([(-1, -5.4, 1.5, 6), (3.6, -4.2, 1.7, 7), (7, -2.6, .9, 6)]), drake.HIDE, -.22)  # надбровье
    for a, b in ((14.6, 3), (11.4, 3.4), (8.4, 3.2)): X, Y = q(a, b); spike(C, X, Y, -d * .4, 2.6, .8, z + 7, drake.BONE, -.1)
    X, Y = q(-3, -4); spike(C, X, Y, -d * 5 - s * 3, -5, 1.7, z + 4, drake.BONE, 0)
    return q(4.4, -2.2), q(15.8, .4)


def ease(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
# шеи: покой (как было), вскинулась и ревёт, дугой к воде, под водой. Третье число — толщина
IDLE = (((62, 84, 9), (70, 62, 7.4), (62, 42, 6.2), (60, 22, 5.4), (56, 14, 5.0)), ((74, 88, 9), (90, 70, 7.2), (94, 50, 6.0), (86, 36, 5.2), (90, 27, 4.8)), ((42, 90, 9.6), (28, 72, 7.8), (32, 54, 6.6), (30, 40, 5.6), (22, 34, 5.0)))
REAR = (((62, 84), (74, 60), (74, 38), (72, 17), (65, 6)), ((74, 88), (84, 68), (82, 46), (80, 28), (87, 18)), ((42, 90), (36, 70), (46, 50), (44, 32), (36, 24)))
ARCH = (((62, 84), (58, 52), (40, 36), (22, 50), (15, 72)), ((74, 88), (88, 58), (108, 46), (125, 60), (131, 80)), ((42, 90), (30, 62), (10, 48), (-9, 62), (-15, 82)))
DOWN = (((60, 92), (48, 74), (32, 78), (18, 100), (14, 124)), ((76, 94), (94, 76), (112, 80), (127, 104), (131, 128)), ((40, 96), (22, 78), (4, 82), (-13, 104), (-17, 128)))
def pose(u):
    """u 0..1 — где сейчас нырок. Шеи, спина, хвост, всплески"""
    N = []
    for i, (dl, up0) in enumerate(((.10, .10), (.17, .0), (.0, -.10))):
        a, b, c = ease(0, .16, u - dl * .3), ease(.22, .40, u - dl), ease(.38, .54, u - dl); P = []
        for j in range(5):
            x, y, r = IDLE[i][j]
            for k, Q in ((a, REAR), (b, ARCH), (c, DOWN)): x += (Q[i][j][0] - x) * k; y += (Q[i][j][1] - y) * k
            P.append((x, y, r))
        N.append((P, 1.0 * a * (1 - b * .75), up0 + .45 * a - (1.75 * b)))
    back = -7 * ease(.36, .56, u) + 52 * ease(.62, .84, u); tail = 74 - 74 * ease(.46, .66, u) + 82 * ease(.80, .98, u)
    return N, back, tail, ((.43, -15, 22), (.53, 15, 20), (.60, 131, 20), (.76, 60, 30), (.90, 104, 18))


def hydra(f=0, k=.80, u=None, swim=None):
    """кадр f: сидит. u — нырок, swim — плывёт под водой. Возвращает картинку и точку, где тело уходит в воду"""
    w = f / FRAMES * 2 * math.pi; S = lambda p: math.sin(w - p); eyes = []; calm = u is None and swim is None; OFF[:] = (0., 0.) if calm else (30., 8.); C = Cam(132, 112, k) if calm else Cam(196, 126, k); u0 = u; N3, back, tail, fall = pose(u or 0)
    if calm or u is not None and u < .02: back = 0; tail = 99
    for p, q in zip((drake.HIDE, drake.BELLY, drake.SKIN, drake.BONE, drake.LAVA, drake.EYE, drake.HORN), HYDRA): p[:] = q
    sea = 99.0 + OFF[1]
    if swim is not None:  # над водой только спина: горбы идут один за другим
        low = 26 * ease(.62, 1, swim) + 24 * (1 - ease(-.05, .22, swim))
        for i in range(4):
            x, h, r = 30 + i * 25, 13 - i * 1.7 + 4.5 * math.sin(w - i * 1.5) - low * (1 + i * .12), 8.4 - i * 1.4
            tube(C, [(x - 13, 108, r, -i), (x - 5, 100 - h, r, -i), (x + 5, 100.5 - h, r * .94, -i), (x + 13, 108, r * .85, -i)], drake.HIDE, 0, .13, warm=.3)
            for q in (-7, 0, 7): spike(C, x + q, 101 - h - r * .75 + abs(q) * .35, 2.6, -6.4 + i * .7, 2.3, 4 - i, drake.SKIN, -.1)
    dip = 0 if calm else 40 * ease(.30, .52, u or 0)
    # хвост петлёй из воды
    if swim is None: tube(C, [(86, 100 + dip, 7, -6), (97, 87 + S(1) + dip, 5.8, -5), (109, 88 + S(1.4) + dip, 4.6, -4), (114, 101 + dip, 3.8, -4)], drake.HIDE, .06, .13, belly=1, warm=.3)
    for x, y in ((94, 86), (102, 82), (110, 85)) if swim is None else (): spike(C, x, y + 2 + S(1.2) + dip, 2.4, -5.4, 2.2, -5, drake.SKIN, -.1)
    if tail < 74 and u is not None:  # напоследок хвост встаёт из воды во весь рост и уходит следом
        b = 9 * math.sin(u * 26); T = [(94, 112, 7.4), (99, 90, 6.2), (104 + b * .2, 68, 5.0), (111 + b * .6, 50, 3.6), (122 + b, 40, 1.8)]; tube(C, [(x, y + tail, r, -4) for x, y, r in T], drake.HIDE, .04, .13, belly=1, warm=.3)
        for i in range(4):
            for q in (.25, .75): x, y, r = [T[i][j] + (T[i + 1][j] - T[i][j]) * q for j in range(3)]; spike(C, x - r * .7, y + tail, -5.4 + i * .6, -2.4, 2.1, -4, drake.SKIN, -.1)
        spike(C, 121 + b, 41 + tail, 8, -8, 3.0, -3, drake.SKIN, -.2); spike(C, 121 + b, 41 + tail, 9, 1, 2.6, -3, drake.SKIN, -.1)
    if swim is None: tube(C, [(121, 104 + dip, 2.6, -3), (124, 93 + S(2) + dip, 2.0, -3), (120 + S(2.4) * 2, 85 + S(2.2) + dip, .8, -3)], drake.HIDE, .02); spike(C, 120 + S(2.4) * 2, 86 + S(2.2) + dip, -3, -7, 2.2, -3, drake.SKIN, -.2)
    # дальняя шея, потом спина, потом две ближние
    def neck(P, d, z, dim, ph, gape, up, L):
        N = []
        for i, (x, y, r) in enumerate(P): t = (i / (len(P) - 1)) ** 1.4; N.append((x + S(ph + i * .5) * 4.2 * t, y + S(ph + 1.2 + i * .4) * 2.4 * t + max(0, back), r, z + i * .6))
        tube(C, N, drake.HIDE, dim, .13, belly=1 if d < 0 else -1, warm=.2)
        for i in range(1, len(N)):  # гребень вдоль загривка
            for u in (.15, .62):
                if i == len(N) - 1 and u > .5: continue
                a, b = N[i - 1], N[i]; x, y, r = [a[j] + (b[j] - a[j]) * u for j in range(3)]; ex, ey = b[0] - a[0], b[1] - a[1]; n = math.hypot(ex, ey); ox, oy = (-ey / n, ex / n) if d < 0 else (ey / n, -ex / n); ox, oy = -ox, -oy; spike(C, x + ox * r * .7, y + oy * r * .7, ox * L, oy * L - 1.6, 2.0, z - 1, drake.SKIN, dim - .05)
        e, m = head(C, N[-1][0] + d * 1.5, N[-1][1], d, z + 8, gape, up + S(ph + 2) * .07); eyes.append((e[0] + OFF[0], e[1] + OFF[1])); return m
    G = (lambda i, g: g) if calm else (lambda i, g: max(g * (1 - ease(0, .1, u)), N3[i][1]))
    if swim is None: neck(N3[0][0], -1, -12, .13, 2.1, G(0, .2 + .3 * max(0, S(.4))), .10 if calm else N3[0][2], 5); tube(C, [(28, 100 + back, 11, -1), (44, 93 + S(0) * .5 + back, 15.5, 0), (62, 92 + S(0) * .7 + back, 17, 0), (80, 97 + back, 12.5, -1)], drake.HIDE, 0, .13, warm=.4)
    r = np.random.default_rng(4)
    for x, y, q in ((42, 86, 3.0), (51, 90, 2.2), (57, 82, 2.6), (68, 86, 3.2), (75, 91, 2.2), (62, 92, 1.8), (36, 92, 2.0)) if swim is None else (): tube(C, [(x, y + S(0) * .5 + back, q, 14), (x + .6, y - .5 + S(0) * .5 + back, q * .8, 15)], drake.SKIN, -.18)  # ядовитые волдыри
    if swim is None: neck(N3[1][0], 1, 6, .02, 0.6, G(1, .25 + .55 * max(0, S(2.6))), .0 if calm else N3[1][2], 5); neck(N3[2][0], -1, 16, -.04, 4.2, G(2, .15 + .75 * max(0, S(5.2))), -.10 if calm else N3[2][2], 5.4)
    a = np.zeros((C.h, C.w, 4), np.uint8); c = C.rgb.copy()
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): p = np.roll(C.part, sh, ax); z = np.roll(C.z, sh, ax); m = C.a & (p != C.part) & (z > C.z + 1.5) & (z > -1e8); c[m] = c[m] * .42
    a[..., :3] = np.clip(c, 0, 255); a[C.a, 3] = 255; A = C.a; o = np.zeros_like(A); o[1:] |= A[:-1]; o[:-1] |= A[1:]; o[:, 1:] |= A[:, :-1]; o[:, :-1] |= A[:, 1:]; a[o & ~A] = (*INK, 255)
    for ex, ey in eyes:
        if ey > sea + 4: continue
        X, Y = int((ex + 3) * k), int(ey * k); g = np.hypot(np.arange(C.w)[None] - X, np.arange(C.h)[:, None] - Y); m = (g < 2.6) & C.a; a[m, :3] = np.clip(a[m, :3] * .6 + np.array((40, 90, 10)), 0, 255); a[Y, X - (0):X + 2] = (226, 255, 120, 255); a[Y - 1, X:X + 2] = (*INK, 255)
    # вода: ниже неё тела нет, вдоль неё светлая рябь
    Y0 = int(sea * k)
    for x in range(C.w):
        y = Y0 + int(round(1.2 * math.sin(x * .5 + w) + (x - C.w * .5) ** 2 * -.0016)); on = a[max(0, y - 1), x, 3] == 255; a[y:, x] = 0
        if on:
            a[y, x] = (*WATER[5], 255)
            if (x + f) % 7 < 5: a[y + 1, x] = (*hx('5a7a54')[0], 255) if (x + f * 2) % 11 < 6 else (*WATER[4], 255)
    if True:  # круги на воде
        for i in range(C.w):
            u = (i / C.w - .5) * 2; wide = .7 * (1 - ease(.8, 1, u0)) if u0 is not None else .75 * (1 - ease(.7, 1, swim)) if swim is not None else 1
            if (i * 3 + f * 5) % 13 < 6 and abs(u) < .95 and (i // 9 + f // 2) % 3 and (calm or wide > 0 and abs(u) < wide): y = Y0 + 4 + int((1 - u * u) * 2.4 + (f % 4) * .6); a[min(C.h - 1, y), i] = (*WATER[5], 255)
    if u0 is not None: splash(a, u0, fall, k, Y0)
    if swim is not None:  # усы по воде от передней спины
        for i in range(34):
            for s in (0, 1): x, y = int((16 + OFF[0] + i * 2.6) * k), Y0 + 1 + int(i * (.26 if s else .08)); (i + f) % 5 and i < 34 * (1 - ease(.7, 1, swim)) and y < C.h and a.__setitem__((y, x), (*hx('6c8a5c')[0], 255))
    x0 = OFF[0]; OFF[:] = (0., 0.); drake.wear('fire'); return a, int((66 + x0) * k), Y0


def splash(a, u, L, k, Y0):
    """грязная вода столбом там, куда ушла голова: брызги летят дугой, по воде расходятся круги"""
    H, W = a.shape[:2]; tone = [hx(q)[0] for q in ('1a2e22', '2f4a34', '4f6e46', '7f9a5c', 'b4c882')]
    for n, (t0, x, m) in enumerate(L):
        t = (u - t0) * 2.55; X = (x + OFF[0]) * k; r = np.random.default_rng(n * 7 + 3)
        if not 0 <= t < .95: continue
        if t < .34:  # корона
            h = 15 * math.sin(min(1, t / .34) * math.pi); q = 5 + 22 * t
            for i in range(-12, 13):
                e = i / 12; z = h * (.55 + .45 * abs(e)) * (.7 + .5 * abs(math.sin(i * 2.3 + n)));
                for j in range(int(z)): px, py = int(X + e * q + e * j * .35), Y0 - j; 0 <= px < W and 0 <= py < H and (i + j) % 4 and a.__setitem__((py, px), (*tone[min(4, 1 + int(j / max(1, z) * 4))], 255))
        for _ in range(m):
            vx, vy, s = (r.random() - .5) * 62, 44 + 62 * r.random(), 1 + (r.random() < .55); px, py = X + vx * t, Y0 - vy * t + 150 * t * t
            if py < Y0 and 0 <= px < W - 2 and 0 <= py < H - 2: a[int(py):int(py) + s, int(px):int(px) + s] = (*tone[2 + int(r.random() * 3)], 255)
        for q in (0, .16):
            if t > q:
                R = 6 + 34 * (t - q)
                for i in range(int(R * 5)):
                    b = i / (R * 5) * 2 * math.pi; px, py = int(X + math.cos(b) * R), int(Y0 + 2 + math.sin(b) * R * .26)
                    if 0 <= px < W and Y0 <= py < H and i % 7 < 6 - t * 5: a[py, px] = (*tone[3], 255)


def tree(a, x, y, seed, k=1.0, flip=False):
    """мёртвое дерево с бородами мха"""
    import relief
    b, cx, by = relief.snag(seed, P=hx('0e0b10 1c181b 2c2727 40382f 5a4f40 786b54 9a8c6c'), moss=True)
    b[(b[..., 3] < 200)] = 0
    if k != 1: h, w = b.shape[:2]; yy = (np.arange(int(h * k)) / k).astype(int); xx = (np.arange(int(w * k)) / k).astype(int); b = b[yy][:, xx]; cx, by = int(cx * k), int(by * k)
    if flip: b = b[:, ::-1]; cx = b.shape[1] - 1 - cx
    relief.over(a, b.copy(), x - cx, y - by)


def swamp(seed=12):
    W, H = 250, 190; a = np.zeros((H, W, 4), np.uint8); r = np.random.default_rng(seed); Y, X = np.mgrid[:H, :W].astype(float); cx, cy = 125, 134; dth = BAYER[Y.astype(int) % 4, X.astype(int) % 4]
    n1 = smooth(H, W, 26, seed); n2 = smooth(H, W, 11, seed + 1); n3 = smooth(H, W, 4.5, seed + 2); n4 = smooth(H, W, 2.6, seed + 3)
    e = np.hypot((X - cx) / 112, (Y - cy) / 44) + n1 * .13 + n2 * .10 + n3 * .05
    for lim, al, c in ((1.06, 120, MUD[2]), (.98, 190, MUD[2]), (.90, 250, MUD[2])): a[e + dth * .16 < lim] = (*c, al)
    land = e < .92; t = .42 + n2 * .22 + n3 * .20 + n4 * .12; g = land & (n1 + n3 * .5 > -.12); a[land, :3] = MUD[np.clip(t * 7, 0, 5).astype(int)][land]; a[g, :3] = MOSS[np.clip(t * 6 + dth * .8 + .2, 0, 5).astype(int)][g]; a[land, 3] = 255
    q = np.hypot((X - cx + 2) / 88, (Y - cy - 1) / 29) + n1 * .22 + n2 * .15 + n3 * .06; isle = np.minimum(np.hypot((X - 58) / 15, (Y - 138) / 6), np.hypot((X - 184) / 17, (Y - 146) / 6)) + n3 * .16; q = np.where(isle < 1, 1.2, q)
    wet = q < .92; bank = (q >= .92) & (q < 1.02); a[bank, :3] = MUD[np.clip(1.6 + n3 * 1.4, 0, 3).astype(int)][bank]; a[bank, 3] = 255
    # чёрная вода: у берега чуть зеленее, редкие отсветы полосками, ряска островками
    v = 1.0 + np.clip((q - .45) * 4.4, 0, 2.4) + dth * .9 + n2 * .7; w = WATER[np.clip(v, 0, 4).astype(int)]; a[wet, :3] = w[wet]; a[wet, 3] = 255
    up = np.zeros_like(wet); up[4:] = ~wet[:-4]; m = wet & up; a[m, :3] = WATER[0]
    for _ in range(90):
        x, y, n = int(r.integers(30, 220)), int(r.integers(104, 166)), int(r.integers(3, 12))
        for i in range(n):
            if x + i < W and wet[y, x + i] and not m[y, x + i] and r.random() < .85: a[y, x + i, :3] = WATER[5] if n > 5 else (62, 92, 70)
    weed = wet & ~m & (n2 + n3 * .7 - n1 * .5 > .34) & (r.random((H, W)) > .24); a[weed, :3] = WEED[np.clip(1.4 + n4 * 2.4 + dth * 1.6, 0, 3).astype(int)][weed]
    # нора: замшелый бугор за водой, под корнями темно
    h, N, _ = mount.relief(seed + 20, 118, 42, tops=[(-.30, .0, .60), (-.02, -.06, 1.0), (.26, .02, .72)], rough=.8); D, w_ = h.shape; fx, fy = w_ / 2 - 6, D * .74; J, I = np.mgrid[:D, :w_].astype(float); z = np.hypot((I - fx) / 20, (J - fy) / 20) + N[1] * .1; h = np.where((z < 1) & (J > fy - 16), np.minimum(h, 2.), h)
    b, bx, by, sy = mount.paint(h, N, C=hx('090d0a 121a11 1e2a18 2e3e21 42552a 5b6e35 788748 98a464'), seed=seed, moss=1.35); sh = b[..., 3] < 200; b[sh] = 0
    mount.stones(b, seed, C=hx('151813 262a20 3c402f 5a5c42 7c7c5a'), n=14); hw, hh = 15, 19; Xc, Yc = int(fx), int(sy[int(fy) + 2, int(fx)])
    for u in range(-hw - 2, hw + 3):
        top = hh * (1 - abs((u + 1) / (hw + 2.2)) ** 2.2) + 1.6 * math.sin(u * 1.1) + r.integers(-1, 2)
        for z in range(-1, int(top) + 3):
            inn = z < top - .8 and abs(u) <= hw; c = ((5, 8, 9) if z > 4 else WATER[1]) if inn else MOSS[4 if u < -4 else 3 if u < 4 else 1]; b[Yc - z, Xc + u] = (*[int(k) for k in c], 255)
    for u, l, s in ((-13, 17, .3), (-8, 12, -.2), (-3, 8, .1), (3, 13, .25), (8, 10, -.1), (13, 16, -.3)):  # корни свисают над норой
        x = u; y0 = Yc - int(hh * (1 - abs((u + 1) / (hw + 2.2)) ** 2.2)) - 2
        for z in range(l): X_ = Xc + int(round(x)); b[y0 + z, X_] = (*WOOD[4 if z < 3 else 3], 255); b[y0 + z, X_ + 1] = (*WOOD[1], 255); x += s + (r.random() - .5) * .7
    mount.put(a, b, cx + 14 - bx, 108 - by)
    tree(a, 82, 105, 640, .60, True); tree(a, 47, 123, 615, .84); tree(a, 202, 122, 625, .86, True); tree(a, 222, 146, 605, .50)
    # коряги из воды
    def root(P, dim=0.):
        C = Cam(W, H, 1.); tube(C, [(x - 3, y, q, 0) for x, y, q in P], WOOD, dim, .18, n=16); A = C.a; o = np.zeros_like(A); o[1:] |= A[:-1]; o[:-1] |= A[1:]; o[:, 1:] |= A[:, :-1]; o[:, :-1] |= A[:, 1:]; o &= ~A; o = o[:H, :W]; A = A[:H, :W]; a[o] = (*INK, 255); a[A, :3] = C.rgb[:H, :W][A]; a[A, 3] = 255; top = A.copy(); top[1:] &= ~A[:-1]
        for y, x in zip(*np.nonzero(top)):
            if r.random() < .6: a[y, x, :3] = MOSS[4]; a[y + 1, x, :3] = MOSS[3] if r.random() < .6 else a[y + 1, x, :3]
    root([(166, 150, 3.4), (176, 140, 3.0), (188, 139, 2.6), (198, 130, 1.8), (200, 122, .8)]); root([(184, 139, 2.0), (190, 146, 1.6), (197, 150, .9)]); root([(52, 150, 3.0), (60, 141, 2.7), (70, 142, 2.2), (78, 136, 1.2)]); root([(66, 142, 1.8), (66, 133, 1.3), (61, 127, .6)]); root([(24, 142, 2.6), (32, 134, 2.2), (43, 135, 1.4), (48, 131, .7)])
    # кочки с травой и рогоз
    def tuft(x, y, n, hi, reed=False):
        for _ in range(n):
            u = x + (r.random() - .5) * n * .9; l = hi * (.6 + r.random() * .6); s = (r.random() - .5) * .5; C_ = [MOSS[k] for k in (1, 3, 4, 5)] if r.random() < .75 else list(hx('3a3418 6c602c 9c8c40 c4b05c'))
            for z in range(int(l)): X_, Y_ = int(u + s * z), int(y - z + (r.random() < .1)); (0 <= X_ < W and 0 <= Y_ < H) and a.__setitem__((Y_, X_), (*C_[min(3, int(z / l * 4))], 255))
            if reed and r.random() < .55: X_ = int(np.clip(u + s * l, 1, W - 2)); a[int(y - l) - 4:int(y - l) + 1, X_:X_ + 2] = (*hx('5c3a20')[0], 255); a[int(y - l) - 4:int(y - l) + 1, X_] = (*hx('8a5c34')[0], 255); a[int(y - l) - 6:int(y - l) - 4, X_] = (*hx('9c8c40')[0], 255)
    for x, y, n, hi, re in ((58, 142, 14, 8, 0), (184, 150, 16, 9, 1), (30, 146, 12, 12, 1), (98, 166, 14, 7, 0), (150, 170, 12, 11, 1), (222, 138, 11, 13, 1), (20, 132, 8, 8, 0), (120, 172, 9, 6, 0), (206, 158, 10, 7, 0), (74, 164, 10, 12, 1), (166, 116, 8, 7, 0)): tuft(x, y, n, hi, re)
    for x, y, k in ((86, 168, 0), (106, 173, 2), (136, 171, 1), (194, 142, 0), (52, 134, 2), (164, 164, 2)): mount.bones(a, x, y - 6, k)
    for x, y in ((92, 150), (150, 154), (76, 152), (168, 158), (110, 160), (132, 158)):  # кувшинки
        for v in range(-1, 2):
            for u in range(-3, 4):
                if abs(u) + abs(v) * 1.6 < 3.6 and not (u > 0 and v == 0 and x % 4) and wet[y + v, x + u]: a[y + v, x + u] = (*WEED[2 if v < 0 or u < -1 else 1], 255)
    return a, cx, cy, (118, 146)


def everything():
    a, cx, cy, (hx_, hy) = swamp(); Y = cy + 58  # герой подходит к топи с ближнего берега
    P = {'hydra_': (a.copy(), cx, Y)}
    for i in range(FRAMES): b, bx, by = hydra(i); P[f'hydra{i}'] = b, cx - hx_ + bx, Y - hy + by
    for i in range(DIVE): b, bx, by = hydra(i, u=i / (DIVE - 1)); P[f'hydive{i}'] = b, cx - hx_ + bx, Y - hy + by
    for i in range(SWIM): b, bx, by = hydra(i, swim=max(.04, i / SWIM)); P[f'hyswim{i}'] = b, cx - hx_ + bx, Y - hy + by
    b, bx, by = hydra(0); mount.put(a, b, hx_ - bx, hy - by); P['hydra'] = a, cx, Y; return P


if __name__ == '__main__':
    import sys
    from PIL import Image
    P = everything(); L = [P['hydra'][0], P['hydra_'][0]] + [P[f'hydra{i}'][0] for i in (0, 2, 5)]; o = Image.new('RGB', (510, 310), (74, 88, 44)); x = y = 0
    for a in L:
        q = Image.fromarray(a)
        if x + q.width > o.width: x = 0; y += 192
        o.paste(q, (x, y), q); x += q.width + 6
    o.resize((o.width * 4, o.height * 4), 0).save(sys.argv[1])
