"""Поля боя хозяев места: ледяное логово дракона и гнилая топь гидры. Полы ice и bog, ледяные глыбы, помосты, коряги, кочки, кладка гидры.
Берёт fields.py: python -B fields.py логова (только эти два пола), предметы попадают в общий лист. Посмотреть: python -B lairs.py out.png"""
import math
import numpy as np
import relief, drake
from relief import pal, outline, blank, ell, over
from fields import noise, paint, blade, dot, N
ICE = pal('0b1626 143049 1d4a6a 306d8e 5a98b2 9accd8 e0f6f8')
BOG = pal('121a15 1e2a1d 2c3a25 3c4d2c 526336 6c7a40 8e9650')
MUDP = pal('1a1815 282419 383224 4a412e 60553a 7a6e4c')
WOOD = pal('0e0b10 1e191c 332a2a 4c3f39 6b5b4b 8d7b62 b0a080')
relief.MAT.update(ice=dict(floor='ice', P=pal('10223a 1c3a58 2c587a 4a7f9e 7cb0c4 b4dce4 f0fcfc'), kind='hill', green=pal('9cc4d4 c0dee6 dcf0f4 f0fafa ffffff'), lum=1.4),
                  bog=dict(floor='bog', P=pal('12120f 201f18 322f22 484330 605a3e 7c7650 9c966c'), kind='hill', green=pal('16241a 28401f 40602a 60843a 90ac54'), lum=1.75))


def cells(seed, n, sq=1.25, wob=14):
    """трещины по случайным плитам: расстояние до трещины и номер плиты, без шва"""
    r = np.random.default_rng(seed); p = r.random((n, 2)) * N; Y, X = np.mgrid[:N, :N].astype(float); X = X + (noise(7, seed) - .5) * wob; Y = Y + (noise(7, seed + 1) - .5) * wob; f1 = np.full((N, N), 1e9); f2 = f1.copy(); who = np.zeros((N, N), int)
    for i, (px, py) in enumerate(p):
        dx = np.abs(X - px); dy = np.abs(Y - py); dx = np.minimum(dx, N - dx); dy = np.minimum(dy, N - dy) * sq; q = np.hypot(dx, dy); m = q < f1; f2 = np.where(m, f1, np.minimum(f2, q)); who[m] = i; f1 = np.where(m, q, f1)
    return f2 - f1, r.random(n)[who], r


def ice(seed):
    """старый лёд: тёмный на просвет, прямые трещины вглубь, кое-где намело инея. Спокойный, чтобы бойцов было видно"""
    e, T, r = cells(seed, 64, wob=5); e2, _, _ = cells(seed + 40, 210, wob=3); big = noise(50, seed + 5); mid = noise(13, seed + 6); fine = noise(3, seed + 7)
    t = .27 + T * .10 + (big - .5) * .34 + (mid - .5) * .20 + (fine - .5) * .08; a = paint(np.clip(t, 0, .66), ICE, seed + 3, .5)
    for k, q in ((4, .16), (8, .10)): m = np.roll(e < 1.2, (k, k // 2), (0, 1)) & (big > .44); a[m] = a[m] * (1 - q) + ICE[5] * q  # грань трещины видна в толще
    m = e < .8 + 1.1 * np.clip(mid - .42, 0, 1) * 3; a[m] = a[m] * .35 + ICE[5] * .65; m = (e2 < .8) & (mid > .56); a[m] = a[m] * .72 + ICE[4] * .28
    S = pal('4f7a90 6a94a8 88aebe a6c6d0 c2dbe2'); h = noise(30, seed + 9) * .7 + noise(6, seed + 10) * .3; sn = h + (r.random((N, N)) - .5) * .16; b = paint(np.clip((h - .56) * 3.4 + .1 + (fine - .5) * .3, 0, 1), S, seed + 11, .6); m = sn > .645; a[m] = b[m]; m = (sn > .60) & (sn <= .645); a[m] = a[m] * .6 + S[1] * .4
    for _ in range(150): x, y = r.integers(0, N, 2); dot(a, x, y, (206, 232, 240))
    for _ in range(22):  # пузыри воздуха подо льдом
        x, y = r.integers(0, N, 2); [dot(a, x + int(r.integers(-9, 10)), y + int(r.integers(-6, 7)), ICE[4] * .85) for _ in range(7)]
    return a


def shards(i):
    """ледяные клинки: гранёные, выперло из-под пола"""
    r = np.random.default_rng(50 + i); a = blank(76, 84); ell(a, 42, 74, 31, 7, (6, 12, 26), 140); P = pal('10243c 1c4364 2f688a 5094b0 86c0d2 c0e4ec f4feff')
    L = [[(20, 28, 7, -.42), (57, 32, 7, .40), (30, 50, 8, -.16), (49, 44, 8, .18), (39, 64, 10, .02), (27, 18, 6, -.2), (52, 17, 6, .25)], [(16, 22, 6, -.5), (26, 42, 8, -.24), (56, 52, 9, .22), (41, 58, 9, -.04), (62, 26, 6, .5), (34, 22, 7, -.1), (50, 20, 7, .15)]][i]
    for x, h, w, t in L:
        for y in range(h):
            f = y / h; q = w * (min(1, (1 - f) * 2.6) if f > .62 else 1) * (.86 + .14 * f if f < .62 else 1); cx = x + t * y
            for u in range(int(-q), int(q) + 1):
                X, Y = int(cx + u), 72 - y
                if not (0 <= X < 76 and 0 <= Y < 84): continue
                s = u / max(q, .6); v = 4.6 if s < -.35 else 3.4 if s < .25 else 1.6; v += f * .9 - (1 - f) ** 3 * 1.6 + (.9 if abs(s + .35) < .16 else 0) + (r.random() - .5) * .5; c = P[int(np.clip(v, 0, 6))]
                if (Y * 2 + X + int(x)) % 23 < 2 and s < .2: c = P[6]
                a[Y, X] = (*c, 255)
        A = a[..., 3] > 200; top = (72 - h, x + t * h)
        for y in range(h):  # тёмная грань, чтобы клинки не слились
            f = y / h; q = w * (min(1, (1 - f) * 2.6) if f > .62 else 1); X = int(x + t * y + q) + 1; Y = 72 - y
            if 0 <= X < 76: a[Y, X] = (*P[0], 255)
    for _ in range(60):  # крошево и иней у основания
        x = 38 + (r.random() - .5) * 60; y = 72 + r.random() * 4 - abs(x - 38) * .04; w = int(r.integers(2, 6)); a[int(y), int(x):int(x) + w] = (*P[int(r.integers(4, 7))], 255)
    return outline(a), 38, 70


def bog(seed):
    """гнилая топь: торф, тёмный мох, сырые проплешины, прелые листья"""
    r = np.random.default_rng(seed); big = noise(52, seed); mid = noise(13, seed + 1); fine = noise(2.6, seed + 2); t = .42 + (big - .5) * .46 + (mid - .5) * .36 + (fine - .5) * .22; a = paint(np.clip(t, 0, .92), BOG, seed + 3)
    mud = noise(30, seed + 4) * .7 + noise(6, seed + 5) * .3; m = mud > .56; b = paint(np.clip(.34 + (mid - .5) * .5 + (fine - .5) * .5, 0, 1), MUDP, seed + 6); a[m] = b[m]; ed = (mud > .545) & (mud <= .56); a[ed] = a[ed] * .55
    wet = noise(20, seed + 7) * .65 + noise(5, seed + 8) * .35; m = wet > .66; W = pal('070d0c 0c1614 142420 21382e'); b = paint(np.clip(.3 + (mid - .4) * .8, 0, 1), W, seed + 9, .3); a[m] = b[m]; rim = m & ~np.roll(m, 1, 0); a[rim] = W[0] * .8
    for y, x in zip(*np.nonzero(m & (r.random((N, N)) < .012))): [dot(a, x + i, y, W[3] * 1.35) for i in range(int(r.integers(2, 6))) if m[y, (x + i) % N]]
    for _ in range(6200):
        x, y = r.integers(0, N, 2)
        if not m[y, x] and mud[y, x] < .57 and mid[y, x] + r.random() * .5 > .60: blade(a, x, y, BOG, r, 5)
    for _ in range(300):  # прелые листья, ряска
        x, y = r.integers(0, N, 2); c = pal('5a4020 7a5a2a 4c6a26 86a03a')[int(r.integers(4))]; [dot(a, x + i, y + j, c) for i, j in ((0, 0), (1, 0), (0, 1))]; dot(a, x + 1, y + 2, BOG[0])
    return a


def floors(save): save('ice', ice(211)); save('bog', bog(221))


def tubes(W, H, L, ramp, moss=None, seed=1, sh=(26, 6)):
    """предмет из гнутых трубок с тенью и контуром. L: (точки, затемнение)"""
    C = drake.Cam(W, H, 1.); [drake.tube(C, [(x - 3, y, q, z) for x, y, q, z in P], ramp, d, .20, n=18) for P, d in L]; a = blank(W, H); A = C.a[:H, :W]; c = C.rgb.copy()
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): p = np.roll(C.part, s, ax); z = np.roll(C.z, s, ax); m = C.a & (p != C.part) & (z > C.z + 1.2) & (z > -1e8); c[m] = c[m] * .45
    a[A, :3] = c[:H, :W][A]; a[A, 3] = 255; r = np.random.default_rng(seed)
    if moss is not None:
        top = A.copy(); top[1:] &= ~A[:-1]
        for y, x in zip(*np.nonzero(top)):
            if r.random() < .62:
                for k in range(int(r.integers(1, 5))):
                    if y + k < H and A[y + k, x]: a[y + k, x, :3] = moss[max(1, 4 - k)]
    outline(a); b = blank(W, H); ell(b, W / 2 + 4, H - 9, *sh, (6, 10, 12), 130); over(b, a, 0, 0); return b, W // 2, H - 12


def driftwood(i):
    """коряга: вывороченный корень, торчит из топи"""
    G = pal('1a2a1a 2c451f 466a2a 6a8e3a 98b254')
    L = [[([(18, 52, 6.5, 0), (30, 44, 7.5, 1), (44, 45, 7, 1), (58, 52, 5, 0)], 0), ([(30, 44, 5, 3), (24, 30, 4, 3), (12, 24, 2.4, 3), (6, 14, 1, 3)], 0), ([(40, 44, 5.4, 4), (42, 28, 4, 4), (52, 18, 2.6, 4), (50, 6, .9, 4)], -.05), ([(46, 26, 2.4, 5), (58, 26, 1.8, 5), (66, 18, .8, 5)], 0), ([(24, 32, 2.2, 5), (30, 20, 1.5, 5), (28, 10, .7, 5)], 0), ([(52, 48, 4, 3), (64, 42, 2.8, 3), (70, 48, 1.4, 3)], .05), ([(20, 50, 4, 3), (10, 46, 2.6, 3), (4, 52, 1.2, 3)], .05)],
         [([(10, 50, 5, 0), (26, 46, 7, 1), (46, 48, 8, 1), (66, 52, 5.5, 0)], 0), ([(24, 46, 4.6, 3), (18, 32, 3.4, 3), (24, 20, 2.2, 3), (18, 10, .9, 3)], 0), ([(50, 46, 6, 4), (58, 32, 4.4, 4), (52, 20, 2.8, 4), (60, 8, 1, 4)], -.05), ([(56, 30, 2.6, 5), (68, 28, 1.6, 5), (72, 20, .7, 5)], .04), ([(38, 47, 4, 5), (36, 36, 2.6, 5), (42, 28, 1.0, 5)], 0), ([(12, 50, 3.4, 3), (4, 44, 1.8, 3), (2, 38, .8, 3)], .06)]][i]
    return tubes(76, 66, L, WOOD, G, 30 + i, (31, 6))


def tussock(i):
    """кочка с осокой: по пояс, за ней можно пригнуться"""
    r = np.random.default_rng(70 + i); a = blank(70, 48); ell(a, 38, 40, 29, 6, (6, 10, 12), 120); G = pal('101a14 1c2c1a 2f4622 4c6a2c 728e3c a0b456'); E = pal('4a4020 7a6c30 a89848 cabc68')
    for y in range(26, 43):
        q = 25 * math.sqrt(max(0, 1 - ((y - 40) / 15) ** 2)) + math.sin(y * 1.3 + i) * 1.4 if y < 41 else 25 - (y - 40) * 5
        for x in range(int(-q), int(q) + 1): v = 2.1 - x / 25 * 1.2 - (y - 33) * .12 + (r.random() - .5) * 1.1; a[y, 35 + x] = (*(MUDP[int(np.clip(v, 0, 4))] if y > 38 - 2 * math.sin(x * .5) else G[int(np.clip(v, 0, 4))]), 255)
    for _ in range(120):
        x = 35 + (r.random() - .5) * 44; y = 39 - r.random() * 10; h = 10 + r.random() * 13; s = (x - 35) / 34 + (r.random() - .5) * .5; C = E if r.random() < .20 else G[1:]
        for z in range(int(h)):
            f = z / h; X, Y = int(x + s * h * .55 * f * f), int(y - z)
            if 0 <= X < 70 and 0 <= Y < 48: a[Y, X] = (*C[min(len(C) - 1, int(f * len(C)))], 255)
    if i == 1:
        for x, h in ((24, 24), (43, 27), (50, 20)): [a.__setitem__((38 - z, x), (*G[2], 255)) for z in range(h)]; a[38 - h - 6:38 - h + 1, x - 1:x + 2] = (*pal('5c3a22')[0], 255); a[38 - h - 6:38 - h + 1, x - 1] = (*pal('8e6038')[0], 255); a[38 - h - 9:38 - h - 6, x] = (*E[1], 255)
    return outline(a), 35, 38


def eggs():
    """кладка гидры в гнезде из корней: внутри что-то светится"""
    a = blank(74, 50); ell(a, 40, 41, 32, 6, (6, 10, 12), 130); P = pal('140c1c 281a36 46305a 6c5084 9a80ac cdb8d6'); r = np.random.default_rng(9)
    for x, y, w, h, k in ((22, 26, 9, 12, 0), (50, 25, 9, 12, .3), (36, 20, 10, 14, .1), (29, 34, 9, 11, .2), (45, 34, 9.5, 11.5, 0)):
        for v in np.arange(-h, h + 1):
            for u in np.arange(-w, w + 1):
                q = (u / w) ** 2 + ((v + (0 if v > 0 else 0)) / h) ** 2
                if q > 1: continue
                nz = math.sqrt(1 - q); t = .24 + .5 * max(0, -.5 * u / w - .5 * v / h + .6 * nz) - k * .15; c = P[int(np.clip(t * 6 + (r.random() - .5) * .5, 0, 5))]; g = max(0, 1 - math.hypot(u - 2, (v - 3) * .8) / 7); c = c * (1 - g * .5) + np.array((130, 210, 70)) * g * .55; a[int(y + v), int(x + u)] = (*c, 255)
        for _ in range(5): u, v = (r.random() - .5) * w * 1.1, (r.random() - .5) * h * 1.1; a[int(y + v), int(x + u)] = (150, 200, 80, 255)
    outline(a); b, _, _ = tubes(74, 50, [([(4, 38, 2, 6), (16, 44, 4, 6), (36, 46, 4.6, 6), (58, 44, 4, 6), (71, 36, 1.6, 6)], 0), ([(8, 44, 2.6, 8), (24, 40, 2.4, 8), (40, 44, 3, 8), (56, 39, 2.2, 8), (68, 44, 1.6, 8)], -.05), ([(6, 40, 2, 5), (3, 30, 1.4, 5), (8, 22, .7, 5)], .05), ([(68, 40, 2, 5), (71, 29, 1.4, 5), (65, 22, .7, 5)], .05)], WOOD, pal('1a2a1a 2c451f 466a2a 6a8e3a 98b254'), 5, (1, 1)); b[b[..., 3] < 200] = 0; over(a, b, 0, 0); return a, 37, 40


def bones_ice(P):
    """те же рёбра и кости, но в инее"""
    for n in ('ribs', 'bones', 'bones1', 'skull', 'bigskull'):
        a, x, y = P[n]; a = np.array(a).astype(float); L = a[..., :3] @ (.3, .55, .15) / 255; R = pal('12202e 2a4258 547488 8caab6 c4d8dc f2fafa'); m = a[..., 3] > 200; b = a.copy(); b[m, :3] = R[np.clip(L[m] * 6.4, 0, 5).astype(int)]; b[..., :3][m] = b[..., :3][m] * .72 + a[..., :3][m] * np.array((.26, .28, .32)); top = m.copy(); top[1:] &= ~m[:-1]; top[1:] |= np.roll(top, 1, 0)[1:] & m[1:]; lit = top & (L > .22); b[lit, :3] = (232, 246, 250); P['i' + n] = np.clip(b, 0, 255).astype(np.uint8), x, y


def add(P):
    import pathlib
    from PIL import Image
    O = pathlib.Path(__file__).resolve().parent.parent / 'art'
    for n in ('ice', 'bog'):
        f = np.array(Image.open(O / f'floor_{n}.png').convert('RGB'))
        for s in relief.SPAN:
            for i in range(2 if s == '' else 1): P[f'high_{n}{s}{i}'] = relief.mound(n, s, 11 + i * 7 + len(n) * 3, f)
    for i in range(2): P[f'iledge{i}'] = relief.ledge(pal('0a1424 14283e 224462 386a8a 6096b0 9cc8d6 e8f8fa'), 920 + i); P[f'driftwood{i}'] = driftwood(i); P[f'tussock{i}'] = tussock(i); P[f'ishard{i}'] = shards(i)
    P['eggs'] = eggs(); bones_ice(P)


if __name__ == '__main__':
    import sys, fields
    from PIL import Image
    P = {}; import bones; bones.add(P); add(P); O = fields.OUT / 'art'; W = 760; F = {n: Image.open(O / f'floor_{n}.png').convert('RGB') for n in ('ice', 'bog')}; S = Image.new('RGB', (W, 700)); S.paste(F['bog'].resize((512, 512)), (0, 0)); S.paste(F['bog'], (512, 0)); S.paste(F['ice'], (0, 260)); S.paste(F['ice'], (512, 260)); x = 4; y = {'i': 270, 'b': 4}; X = {'i': 4, 'b': 4}; H = {'i': 0, 'b': 0}
    for k, (a, _, _) in P.items():
        g = 'i' if k[0] == 'i' or 'ice' in k else 'b'
        if g == 'b' and k in ('ribs', 'bones', 'bones1', 'skull', 'skull1', 'bigskull'): continue
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im = im.crop(im.getbbox())
        if X[g] + im.width > W: X[g] = 4; y[g] += H[g] + 4; H[g] = 0
        S.paste(im, (X[g], y[g]), im); X[g] += im.width + 6; H[g] = max(H[g], im.height)
    S.resize((W * 2, 1400), 0).save(sys.argv[1])
