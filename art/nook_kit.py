"""Потайные места: стоят в чаще без тропинок. Первые шесть для Севера, вторые шесть (giant) для Долины великанов.
Рисуются теми же приёмами, что и постройки долины. Посмотреть: python -B nook_kit.py out.png"""
import math, sys
import numpy as np
from PIL import Image
from vale_kit import B, P, pal, h_, frontskull, longbone, mount, INK, BONE

GREEN = pal('0e1a14 16281a 223a20 325026 48682e 64803a 86984c')
def chest(s, x, y, w=20, h=10, open_=1):
    """сундук: окованный, крышка откинута, внутри золото"""
    s.face((x, y), (w, 0), (0, -h), 'wood', .58, 'plank', 3, sz=(5, 6)); s.face((x + w, y), (6, -4), (0, -h), 'wood', .34, 'x', 4)
    for k in (0, w - 2.4): s.face((x + k, y), (2.4, 0), (0, -h), 'gold', .62, 'x', 1)
    if open_:
        s.face((x + 2, y - h - 3), (w, 0), (2, -8), 'wood', .44, 'plank', 5, sz=(5, 6)); m = (((s.X - x - w / 2 - 2) / (w * .5)) ** 2 + ((s.Y - y + h + 1) / 4.4) ** 2 <= 1); s.stamp(m, .62 + h_(np.floor(s.X / 2), np.floor(s.Y / 2)) * .36, 'gold', .7)
        s.glow.append((x + w / 2, y - h - 2, 14, 1))
    s.flat((np.abs(s.X - x - w / 2) < 1.8) & (np.abs(s.Y - y + h * .62) < 2), P['gold'][5])
def lantern(s, x, y, r=18):
    s.flat((np.abs(s.X - x) < .8) & (s.Y < y - 4) & (s.Y > y - 10), P['iron'][4]); s.stamp((np.abs(s.X - x) <= 3.2) & (np.abs(s.Y - y) <= 4.4), np.full(s.X.shape, .5), 'iron'); s.flat((np.abs(s.X - x) <= 2) & (np.abs(s.Y - y) <= 2.8), (255, 186, 78)); s.flat((np.abs(s.X - x) <= .8) & (np.abs(s.Y - y) <= 1.6), (255, 240, 180)); s.glow.append((x, y, r, 1))
def crown(s, blobs, C=GREEN, seed=3):
    """крона: шапки листвы, у каждой свет сверху слева"""
    n = mount.smooth(*s.X.shape, 3, seed) * .30 + mount.smooth(*s.X.shape, 6, seed + 1) * .22
    for x, y, r in blobs:
        u, v = (s.X - x) / r, (s.Y - y) / (r * .82); s.stamp(u * u + v * v + n * .9 <= 1, .46 - u * .20 - v * .30 + n * .5 + (h_(np.floor(s.X / 2), np.floor(s.Y / 2), seed) - .5) * .16, C, .5)
def shroom(s, x, y, k, c=(120, 232, 214), glow=1):
    s.stamp((np.abs(s.X - x) <= 1.5 * k) & (s.Y <= y) & (s.Y >= y - 6 * k), .8 - (s.X - x) / k * .12, BONE); m = (((s.X - x) / (4.6 * k)) ** 2 + ((s.Y - y + 6 * k) / (3.6 * k)) ** 2 <= 1) & (s.Y <= y - 5 * k); s.stamp(m, .62 - (s.X - x) / (9 * k), pal('0c2c34 134650 1c6c70 2f9a94 58c8b8 94ecd6 d4fff0') if glow else 'red')
    for a, b in ((-2, -7.4), (1.4, -8), (2.8, -6.2)): s.flat(np.hypot(s.X - x - a * k, s.Y - y - b * k) < .8 * k, c if glow else (236, 214, 190))
    if glow: s.glow.append((x, y - 6 * k, 9 * k, -.6))
def sword(s, x, y, h, tilt=0, k=1.):
    """меч, воткнутый в землю"""
    d = lambda t: (x + tilt * t, y - h * t)
    s.pole(*d(0), *d(.72), 2.4 * k, 'iron'); a = d(.72); s.pole(a[0] - 8 * k, a[1] + tilt * .1, a[0] + 8 * k, a[1] - tilt * .1, 2 * k, 'gold'); s.pole(*a, *d(.94), 1.7 * k, 'wood'); s.flat(np.hypot(s.X - d(1)[0], s.Y - d(1)[1]) < 2.6 * k, P['gold'][5])


# ================================================================ Север
def nook():
    """Лавка в корнях: огромный пень, в нём дверца, фонарь, вывеска с монетой, полки с товаром"""
    s = B(150, 124); g = 96; s.plate(75, g, 66, 20); X, Y = s.X, s.Y; C = 'wood'
    s.body(lambda b: [b.rod([(66 + q * 20, g - 16), (66 + q * 36, g - 2), (66 + q * 50, g + 7 + i * 3)], 7, 2, i) for i, q in enumerate((-1, 1, -.5, .6))], C, .2)
    s.tower(66, g + 1, 27, 50, C, 7, None, lean=.86, brick=(99, 5)); t = g - 49
    s.stamp(((X - 66) / 24) ** 2 + ((Y - t) / 8.6) ** 2 <= 1, .80 - (np.hypot(X - 66, (Y - t) * 2.8) % 5 < 1.2) * .22 - (X - 66) * .004, 'fur'); [s.block(66 + x, t + y, w, h, C, .6) for x, y, w, h in ((-21, 2, 6, 11), (-12, -5, 5, 8), (17, -3, 7, 14), (22, 4, 5, 8))]
    s.stamp((((X - 52) / 15) ** 2 + ((Y - t - 1) / 5) ** 2 <= 1), .5 + (h_(np.floor(X / 2), np.floor(Y / 2)) - .5) * .5, GREEN); s.stamp((np.abs(X - 44) < 5) & (Y > t) & (Y < t + 12 + 5 * np.sin(X * 1.3)), .44, GREEN)
    s.door(66, g + 5, 20, 29, lit=True, frame='wood'); s.window(84, g - 24, 7, 9); lantern(s, 49, g - 16)
    s.beam(92, g - 30, 116, g - 34, 3.4, .7); s.face((98, g - 15), (18, -2), (0, -13), 'wood', .66, 'plank', 2); s.flat(np.hypot(X - 107, Y - g + 22.4) < 4.2, P['gold'][3]); s.flat(np.hypot(X - 106.4, Y - g + 23) < 2.8, P['gold'][6])
    s.face((98, g + 12), (34, 0), (0, -9), 'wood', .56, 'plank', 9); s.face((96, g + 3), (38, 0), (4, -6), 'wood', .80, 'plank', 9); [s.block(102 + i * 8, g + 1, 5.4, h, c, .7) for i, (h, c) in enumerate(((8, 'red'), (6, 'ice'), (9, 'gold'), (7, 'purple')))]
    s.barrel(24, g + 10, 6, 13); shroom(s, 35, g + 13, 1., glow=0); shroom(s, 141, g + 4, .8, glow=0); return s, 75, g + 14
def den():
    """Схрон за буреломом: навес из жердей и шкур, поваленные стволы, костёр, открытый сундук"""
    s = B(160, 116); g = 88; s.plate(80, g, 70, 22); X, Y = s.X, s.Y
    for x0, y0, x1, y1, r in ((6, g - 14, 92, g - 22, 7), (60, g - 26, 152, g - 12, 6)): s.pole(x0, y0, x1, y1, r); s.stamp(((X - x0) / (r * .7)) ** 2 + ((Y - y0) / r) ** 2 <= 1, .86 - (np.hypot(X - x0, Y - y0) % 3 < 1) * .24, 'fur')
    s.face((26, g - 2), (56, -4), (0, -30), 'black', .26, 'x', 1); s.beam(26, g + 2, 30, g - 46, 4, .6); s.beam(82, g - 2, 78, g - 50, 4, .6)
    s.face((18, g - 24), (72, -6), (14, -30), 'fur', .58, 'fur', 4); s.face((18, g - 24), (72, -6), (0, 5), 'fur', .40, 'fur', 6); s.face((44, g - 30), (18, -2), (6, -14), 'red', .5, 'fur', 2); s.body(lambda b: frontskull(b, 30, g - 50, .62), soot=.15)
    for x in (38, 58): s.stamp(((X - x) / 11) ** 2 + ((Y - g + 3) / 5) ** 2 <= 1, .56 - (X - x) / 40, 'moss' if x > 40 else 'rust')
    [s.block(104 + math.cos(a) * 12, g + 8 + math.sin(a) * 5, 5, 4, 'stone', .6) for a in np.linspace(math.pi, math.tau, 6)]; s.beam(95, g + 9, 113, g + 4, 3, .44); s.beam(96, g + 4, 112, g + 10, 3, .5); s.fire(104, g + 8, 15, 23); s.smoke(106, g - 20, 4, .7); [s.block(104 + math.cos(a) * 12, g + 9 + math.sin(a) * 5, 5, 4, 'stone', .7) for a in (.3, 1.2, 2, 2.8)]
    chest(s, 122, g + 8, 22, 11); s.pole(150, g + 4, 148, g - 40, 2); s.face((148, g - 38), (-17, 3), (2, 12), 'red', .56, 'fur', 1); sword(s, 84, g + 12, 24, 5, .7); return s, 80, g + 14
def cairn():
    """Могила витязя: груда валунов, в верхнем камне стоит меч, щит, свечи, истлевшее знамя"""
    s = B(136, 124); g = 98; s.plate(68, g, 60, 19); X, Y = s.X, s.Y; C = mount.ROCK[1:]
    def st(x, y, w, h, i): n = mount.smooth(*X.shape, 5, i); u, v = (X - x) / w, (Y - y + h * .5) / (h * .56); s.stamp((np.abs(u) ** 2.6 + np.abs(v) ** 2.6 + n * .3 <= 1), .60 - u * .22 - v * .24 + n * .16, C); s.flat((np.abs(u) ** 2.6 + np.abs(v) ** 2.6 + n * .3 <= 1) & (v < -.56 + n * .5) & (u < .5), (64, 82, 46), .5)
    s.pole(104, g + 2, 110, g - 62, 2.2); s.face((110, g - 60), (-24, 4), (-3, 24), 'purple', .40, 'fur', 3, clip=lambda u, v: v < .7 + .3 * np.sin(u * 17))
    for q in ((40, g + 2, 16, 20, 1), (94, g + 1, 17, 19, 2), (67, g - 4, 21, 26, 3), (50, g - 14, 15, 17, 4), (84, g - 15, 14, 16, 5), (67, g - 24, 16, 18, 6)): st(*q)
    sword(s, 67, g - 36, 46, 2, 1.25); s.glow.append((68, g - 58, 20, -.7))
    st(54, g + 9, 12, 13, 7); st(82, g + 9, 13, 12, 8); u, v = X - 68, Y - g - 1; m = (np.abs(u) <= 10) & (v > -11) & (v < 9 - np.abs(u) ** 1.7 * .22); s.stamp(m, .58 - u * .026, 'slate'); s.flat(m & ((np.abs(u) < 1.3) | (np.abs(v + 3) < 1.3)), P['gold'][4])
    for x, h in ((24, 7), (30, 4), (110, 6), (116, 8)): s.stamp((np.abs(X - x) <= 1.6) & (Y <= g + 9) & (Y >= g + 9 - h), .9 - (X - x) * .1, BONE); s.fire(x, g + 9 - h, 4, 6)
    s.body(lambda b: (frontskull(b, 20, g + 2, .42), longbone(b, 112, g + 15, 124, g + 12, 1.7)), soot=.2); return s, 68, g + 12
def hollow():
    """Дуб с дуплом: старый дуб в три обхвата, в дупле блестит, на ветке сорока"""
    s = B(170, 176); g = 148; s.plate(84, g, 58, 18); X, Y = s.X, s.Y; C = pal('15100f 261b17 3a2a20 553e2c 74583c 957550 b6986c')
    s.body(lambda b: [b.rod([(84, g - 50), (84 + a * .55, g - 84), (84 + a, g - 106 + abs(a) * .2)], 10, 3, i) for i, a in enumerate((-46, 44, -14, 20))], C, .2); crown(s, [(38, 60, 31), (132, 58, 32), (84, 34, 36)], seed=8)
    s.body(lambda b: [b.rod([(84 + q * 10, g - 18), (84 + q * 24, g - 2), (84 + q * 38, g + 6 + i * 2)], 8, 2, i) for i, q in enumerate((-1, 1, -.45, .5))] + [b.rod([(84, g - 14), (83, g - 44), (86, g - 92)], 21, 16, 3)], C, .2)
    s.body(lambda b: [b.rod([(84 + q * 12, g - 16), (84 + q * 20, g - 2), (84 + q * 34, g + 7 - abs(q) * 3)], 8, 2, 9 + i) for i, q in enumerate((-1, 1, -.5, .5))], C, .2)
    bark = (np.abs(X - 84) < 19) & (Y < g + 2) & (Y > g - 90) & ((X + 3 * np.sin(Y * .16)) % 6 < 1.1); s.flat(bark, INK, .45)
    e = lambda k: ((X - 82) / (9.6 * k)) ** 2 + ((Y - g + 38) / (14 * k)) ** 2 <= 1; s.stamp(e(1.32), .62 - (X - 82) * .016, C); s.flat(e(1), (14, 9, 12)); s.stamp(e(.86) & (Y > g - 35 + 2 * np.sin(X)), .56 + h_(np.floor(X / 2), np.floor(Y / 2)) * .44, 'gold', .7); s.glow.append((82, g - 34, 22, 1)); s.flat((np.hypot(X - 84, Y - g + 37) < 1.8), (236, 96, 84))
    crown(s, [(22, 84, 21), (52, 80, 24), (116, 82, 25), (147, 82, 20), (70, 60, 25), (100, 60, 25), (58, 36, 25), (112, 36, 26), (84, 20, 19), (84, 74, 22)], seed=5); s.body(lambda b: (b.egg(131, 101, 5.4, 3.6), b.rod([(127, 102), (118, 106)], 1.8, .8), b.egg(136, 97.5, 2.9, 2.7)), 'black', .1); s.flat(((X - 131) / 3) ** 2 + ((Y - 102) / 1.8) ** 2 <= 1, (222, 222, 226)); s.flat((np.abs(Y - 98) < .9) & (X > 138) & (X < 142), P['gold'][5])
    return s, 84, g + 10
def hermit():
    """Келья отшельника: сруб под мхом, крест, колокол на столбе, свеча в окне, поленница и грядка"""
    s = B(146, 136); g = 108; s.plate(74, g, 64, 20); X, Y = s.X, s.Y; ap = s.house(34, g, 44, 42, 25, 30, 'wood', 'moss', 'fur', 4, 'plank', 6)
    s.face((34, g), (44, 0), (0, -6), 'stone', .6, 'brick', 3); s.door(50, g + 1, 15, 22, frame='wood'); s.window(68, g - 9, 7, 9); s.glow.append((68, g - 13, 16, 1)); s.beam(ap[0], ap[1] + 4, ap[0], ap[1] - 19, 3, .74); s.beam(ap[0] - 7, ap[1] - 11, ap[0] + 7, ap[1] - 11, 3, .8)
    s.face((90, g - 45), (9, 0), (0, -22), 'stone', .64, 'brick', 4, sz=(5, 4)); s.face((99, g - 45), (5, -3), (0, -22), 'stone', .36, 'brick', 4, sz=(5, 4)); s.face((90, g - 67), (9, 0), (5, -3), 'black', .3, 'x', 4); s.smoke(97, g - 72, 4, .7)
    s.beam(18, g + 8, 18, g - 36, 4, .66); s.beam(6, g - 33, 30, g - 33, 3.6, .74); u, v = X - 11, Y - g + 19; s.stamp((np.abs(u) < 3.4 + np.clip(v + 8, 0, 99) * .22) & (v > -9) & (v < 4), .68 - u * .06, 'gold'); s.flat(np.hypot(u, v - 5) < 1.6, P['iron'][3])
    for r in range(3): [s.stamp(np.hypot(X - 112 - i * 7 - r * 3.5, Y - g - 1 + r * 6) < 3.6, .74 - (np.hypot(X - 112 - i * 7 - r * 3.5, Y - g - 1 + r * 6) % 2 < .8) * .2, 'fur') for i in range(4 - r)]
    s.stamp((((X - 88) / 19) ** 2 + ((Y - g - 12) / 5) ** 2 <= 1), .34 + (np.floor(Y / 2) % 2) * .12, 'fur'); [crown(s, [(76 + i * 8, g + 9 + (i % 2) * 3, 4)], seed=i) for i in range(4)]; s.crate(40, g + 13, 20, 4); return s, 74, g + 14
def ring():
    """Ведьмин круг: кольцо светящихся грибов на тёмной траве, посередине плоский камень со знаком"""
    s = B(150, 92); g = 54; X, Y = s.X, s.Y; e = np.sqrt(((X - 75) / 60) ** 2 + ((Y - g) / 27) ** 2) + mount.smooth(*X.shape, 9, 4) * .12; B4 = np.tile(mount.BAYER, (X.shape[0] // 4 + 1, X.shape[1] // 4 + 1))[:X.shape[0], :X.shape[1]]
    s.flat(e + B4 * .2 < 1.02, (18, 32, 28), .78); s.flat((e + B4 * .3 < .8), (24, 62, 60), .8); s.flat((e + B4 * .3 < .48), (36, 96, 92), .8)
    L = [(75 + math.cos(a) * 55, g + math.sin(a) * 23, 1. + .5 * h_(i, 3)) for i, a in enumerate(np.linspace(0, math.tau, 17, False))]
    for x, y, k in sorted(L, key=lambda q: q[1]):
        if y < g: shroom(s, x, y, float(k))
    u, v = (X - 75) / 21, (Y - g - 1) / 9; s.stamp((u * u + v * v <= 1), .62 - u * .2, mount.ROCK[1:]); s.stamp((np.abs(u) <= 1) & (v > 0) & (Y < g + 6 + 9 * np.sqrt(np.clip(1 - u * u, 0, 1))) & (u * u + v * v > 1), .36 - u * .2, mount.ROCK[1:])
    q = np.hypot((X - 75), (Y - g - 1) * 2.1); s.flat(((q < 13) & (q > 10.6)) | ((np.abs(X - 75) < 1) & (q < 11)) | ((np.abs(np.abs(X - 75) - np.abs(Y - g - 1) * 2.1) < 1.2) & (q < 11)), (146, 250, 232)); s.glow.append((75, g, 54, -1))
    for x, y, k in sorted(L, key=lambda q: q[1]):
        if y >= g: shroom(s, x, y + 3, float(k))
    return s, 75, g + 12


# ================================================================ Долина великанов
def gnook():
    """Лавка цверга: валун с дом, внизу крошечная дверь, вывеска, прилавок из шлема великана, горшки"""
    s = B(190, 192); g = 162; s.plate(95, g, 84, 22); X, Y = s.X, s.Y; s.rock(88, g + 4, 134, 100, 19, .62, .5, ((-.28, .02, .70), (.02, -.05, 1.), (.28, .03, .66)))
    s.door(82, g + 5, 22, 30, lit=True, frame='stone'); s.window(108, g - 24, 8, 10); s.window(62, g - 40, 7, 9); s.window(92, g - 56, 7, 9); s.face((64, g - 30), (38, 0), (6, -7), 'red', .6, 'tile', 3, sz=(6, 5)); s.face((86, g - 88), (10, 0), (0, -16), 'stone', .62, 'brick', 4, sz=(6, 5)); s.smoke(92, g - 106, 5, .7)
    s.beam(128, g + 4, 128, g - 44, 4.4, .66); s.beam(126, g - 42, 152, g - 42, 3.6, .74); s.face((134, g - 23), (17, 0), (0, -15), 'wood', .62, 'plank', 2); s.flat(np.hypot(X - 142, Y - g + 31) < 4.8, P['gold'][3]); s.flat(np.hypot(X - 141.4, Y - g + 31.6) < 3.2, P['gold'][6]); lantern(s, 131, g - 14, 22)
    u = (X - 156) / 21; v = Y - g - 12; s.stamp((np.abs(u) <= 1) & (v < 0) & (v > -25 * np.sqrt(np.clip(1 - u * u, 0, 1)) - 2), .62 - u * .3 + (np.abs(u) < .08) * .2, 'iron'); s.stamp((np.abs(u) <= 1.1) & (v <= 1) & (v > -5), .72 - u * .28, 'gold'); s.body(lambda b: [b.rod([(156 + q * 17, g - 4), (156 + q * 29, g - 12), (156 + q * 27, g - 27)], 4, .9) for q in (-1, 1)], soot=.1)
    for x, h, r, c in ((30, 17, 8, 'rust'), (46, 12, 6, 'ice'), (20, 11, 6, 'purple')): s.tower(x, g + 13, r, h, c, x, None, brick=(99, 99)); s.stamp(((X - x) / (r * 1.1)) ** 2 + ((Y - g - 13 + h) / (r * .36)) ** 2 <= 1, .8 - (X - x) / r * .1, c)
    s.crate(104, g + 14, 20, 11); return s, 95, g + 16
def gden():
    """Тайник великанов: шатёр из шкур на бивнях, стойка с топорами, сундук с рост человека"""
    s = B(210, 156); g = 124; s.plate(105, g, 94, 25); X, Y = s.X, s.Y; x, R, h = 74, 56, 92; t = np.clip((Y - g + h) / h, 0, 1); w = R * t ** .92; u = np.clip((X - x) / np.maximum(w, .7), -1, 1); m = (np.abs(X - x) <= w) & (Y <= g + 6 * np.sqrt(np.clip(1 - u * u, 0, 1))) & (Y >= g - h)
    s.stamp(m, .58 - u * .30 + (h_(np.floor(u * 9), np.floor(Y / 7), 3) - .5) * .18 - ((u * 4.5 + .25 * np.sin(Y * .2)) % 1 < .07) * .22 - ((Y + 3 * np.sin(u * 20)) % 21 < 1.4) * .12, 'fur'); s.face((52, g - 46), (17, 2), (2, 19), 'rust', .5, 'fur', 2); s.face((91, g - 34), (15, 1), (3, 20), 'slate', .34, 'fur', 5)
    o = (np.abs(X - x) < 15 * np.clip((Y - g + 54) / 54, 0, 1) ** .8) & (Y <= g + 6); s.flat(o, (16, 11, 16)); s.flat(o & (np.abs(X - x) < 8 * np.clip((Y - g + 40) / 40, 0, 1)), (74, 34, 24)); s.glow.append((x, g - 14, 30, 1))
    s.body(lambda b: [b.rod([(x + q * 54, g + 4), (x + q * 34, g - 50), (x - q * 2, g - 92), (x - q * 15, g - 110)], 4.4, 1.4) for q in (-1, 1)], soot=.15); s.body(lambda b: frontskull(b, x, g - 66, 1., 1), soot=.15)
    s.beam(138, g + 2, 138, g - 46, 5, .6); s.beam(184, g - 2, 184, g - 46, 5, .5); s.beam(132, g - 42, 190, g - 44, 4.6, .74)
    for i, x2 in enumerate((149, 164, 177)): s.pole(x2, g + 2, x2 + 1, g - 56, 2.3); m = (np.abs(Y - g + 46) < 3 + (X - x2) * .8) & (X > x2) & (X < x2 + 11); s.stamp(m, .5 + (X - x2) * .04, 'iron'); s.flat(m & (X > x2 + 9), P['iron'][6])
    chest(s, 132, g + 16, 38, 20); s.brazier(28, g + 14, 20, 1.3); s.body(lambda b: (frontskull(b, 186, g + 9, .7, 1), longbone(b, 110, g + 17, 126, g + 20, 2.4)), soot=.2); return s, 105, g + 18
def gcairn():
    """Гробница первого вождя: плита с дом на четырёх камнях, под ней холодный свет, в плиту вбит топор"""
    s = B(206, 184); g = 150; s.plate(103, g, 92, 25); X, Y = s.X, s.Y; C = mount.ROCK[1:]; n = mount.smooth(*X.shape, 7, 5)
    def st(x, y, w, h, i): q = mount.smooth(*X.shape, 6, i); t = np.clip((y - Y) / h, 0, 1); e = w * .5 * (1.08 - .2 * t + q * .14); s.stamp((np.abs(X - x) <= e) & (Y <= y + 2) & (Y >= y - h), .56 - (X - x) / w * .5 + q * .16 - np.clip(.14 - t, 0, 1), C)
    st(64, g - 16, 20, 44, 1); st(142, g - 16, 20, 44, 2); s.flat((np.abs(X - 103) < 52) & (Y < g - 8) & (Y > g - 50), (12, 12, 20)); q = np.hypot((X - 103) / 1.7, Y - g + 14); s.flat((q < 24) & (Y < g - 8), (20, 62, 78)); s.flat((q < 15) & (Y < g - 8), (44, 132, 146)); s.flat((q < 7) & (Y < g - 8), (150, 240, 232)); s.glow.append((103, g - 20, 54, -1))
    st(38, g + 4, 25, 56, 3); st(168, g + 4, 25, 56, 4)
    s.face((16, g - 48), (166, 0), (0, -17), C, .58, 'x', 3, clip=lambda u, v: (v > .12 * np.sin(u * 23) + .04) & (v < 1)); s.face((16, g - 65), (166, 0), (16, -15), C, .82, 'brick', 4, sz=(43, 30), edge=.6); s.stamp((X > 20) & (X < 110) & (np.abs(Y - g + 74 + n * 4) < 3 + n * 5), .8, 'snow', .8)
    for i in range(7): x = 36 + i * 21; s.flat(((np.abs(X - x) < 1) & (np.abs(Y - g + 56) < 5)) | ((np.abs(np.abs(X - x) - (Y - g + 59) * (1 if i % 2 else -1) - 3) < 1) & (np.abs(X - x) < 5) & (np.abs(Y - g + 57) < 5)), (116, 226, 222))
    s.pole(112, g - 70, 129, g - 126, 3.2, 'wood'); a = (X - 125) * .957 + (Y - g + 112) * .29; b = -(X - 125) * .29 + (Y - g + 112) * .957; w = np.abs(a); m = (w > 2.4) & (np.abs(b) < 4.2 + (np.clip(w - 5, 0, 99) / 13) ** 1.7 * 14) & (w < 18.5 - (b / 17) ** 2 * 5); s.stamp(m, .60 - w * .012 - (a > 0) * .10 - b * .008, 'iron'); s.flat(m & (w > 16 - (b / 17) ** 2 * 5), P['iron'][6]); s.stamp((w < 3.6) & (np.abs(b) < 6), .62 - a * .05, 'gold')
    for x in (76, 130): s.brazier(x, g + 15, 17, 1.1)
    s.body(lambda b: (frontskull(b, 103, g + 10, .9, 1), frontskull(b, 24, g + 15, .5), longbone(b, 150, g + 18, 170, g + 15, 2.2)), soot=.2); return s, 103, g + 18
def ghollow():
    """Кости исполина: сидит у скалы, череп свесился на рёбра, на боку раскрытая сумка с золотом"""
    s = B(200, 186); g = 154; s.plate(100, g, 90, 24); X, Y = s.X, s.Y; s.rock(84, g - 4, 138, 104, 23, .5, .36, ((-.30, .03, .6), (-.04, -.05, 1.), (.24, .02, .74)))
    Q = (-1, 1)
    s.body(lambda b: [b.egg(84, g - 8 - i * 6.4, 5.6, 3.9, 5, -6, 0, .05) for i in range(9)] + [b.rod([(84 + q * 3, g - 60 + i * 9), (84 + q * (25 - i * 1.6), g - 58 + i * 9), (84 + q * (27 - i * 2.2), g - 48 + i * 8.4), (84 + q * 8, g - 42 + i * 8)], 2.7, 1.9, i) for i in range(5) for q in Q] + [b.rod([(84, g - 52), (84, g - 20)], 3.6, 2.4, 8)] + [b.rod([(84 + q * 3, g - 56), (84 + q * 16, g - 62), (84 + q * 29, g - 60)], 2.6, 3, 7) for q in Q], soot=.25)
    def limb(b, L, r, z):      # кость от сустава к суставу, посередине тоньше
        for (x0, y0), (x1, y1) in zip(L, L[1:]): mx, my = (x0 + x1) / 2, (y0 + y1) / 2; b.rod([(x0, y0), (mx, my)], r, r * .66, z); b.rod([(mx, my), (x1, y1)], r * .66, r, z)
        [b.egg(x, y, r * 1.45, r * 1.35, None, z + 1) for x, y in L]
    s.body(lambda b: [b.egg(84 + q * 9, g - 7, 10, 7, 6, 2, q * -.5) for q in Q] + [b.hole(84 + q * 9, g - 6, 3.4, 2.4, q * -.5, .8) for q in Q] + [limb(b, [(84 + q * 13, g - 5), (84 + q * 41, g - 24), (84 + q * 54, g + 8)], 4, 6) for q in Q] + [b.rod([(84 + q * (53 + i * 3), g + 9 + i % 2), (84 + q * (64 + i * 2), g + 9 + i * 2.6)], 2.2, 1.5, 8) for q in Q for i in range(3)] + [limb(b, [(84 + q * 29, g - 60), (84 + q * 45, g - 36), (84 + q * 31, g - 9)], 3.3, 9) for q in Q] + [b.rod([(84 + q * (31 - i * 2), g - 8), (84 + q * (29 - i * 4), g + 1)], 1.7, 1.1, 10) for q in Q for i in range(4)], soot=.25)
    s.body(lambda b: frontskull(b, 88, g - 76, 1.75, 1, 12), soot=.2); s.stamp((((X - 88) / 15) ** 2 + ((Y - g + 98) / 5) ** 2 <= 1) & (Y < g - 95), .8, 'snow', .8)
    x, y = 152, g + 8; u, v = (X - x) / 22, (Y - y + 12) / 16; s.stamp(u * u + v * v <= 1, .60 - u * .26 - v * .18 + (h_(np.floor(X / 3), np.floor(Y / 4)) - .5) * .14, 'fur'); s.flat(((X - x) / 15) ** 2 + ((Y - y + 21) / 5.4) ** 2 <= 1, (24, 15, 16)); s.stamp((((X - x) / 13) ** 2 + ((Y - y + 21) / 4.4) ** 2 <= 1) | ((((X - x - 20) / 15) ** 2 + ((Y - y - 1) / 4.6) ** 2) <= 1), .56 + h_(np.floor(X / 2), np.floor(Y / 2)) * .44, 'gold', .7); s.glow.append((x + 4, y - 14, 28, 1)); s.pole(x - 16, y - 20, 112, g - 56, 2, 'fur'); s.flat(np.hypot(X - x - 24, Y - y) < 2, (240, 90, 80)); s.flat(np.hypot(X - x + 3, Y - y + 22) < 2, (110, 220, 226))
    return s, 100, g + 16
def ghermit():
    """Пещера знахарки: вход под бивнями, связки трав, котелок с зельем, голубые огоньки свечей"""
    s = B(200, 190); g = 158; s.plate(100, g, 90, 23); X, Y = s.X, s.Y; s.rock(100, g + 2, 156, 102, 31, .46, .56, ((-.30, .03, .62), (.0, -.05, 1.), (.28, .02, .70)))
    n = mount.smooth(*X.shape, 7, 4) * .1; e = lambda k: np.sqrt(((X - 92) / (28 * k)) ** 2 + ((Y - g - 2) / (48 * k)) ** 2) + n < 1; low = Y <= g + 4; s.stamp(e(1.17) & low, .5 - (X - 92) / 90 + n, mount.ROCK[1:]); [s.flat(e(k) & low, c) for k, c in ((1., (10, 12, 18)), (.78, (16, 34, 44)), (.56, (24, 70, 80)), (.34, (60, 136, 138)))]; s.glow.append((92, g - 14, 46, -.8))
    s.body(lambda b: [b.rod([(92 + q * 37, g + 7), (92 + q * 42, g - 30), (92 + q * 24, g - 60), (92 + q * 3, g - 68)], 5.4, 1.4) for q in (-1, 1)], soot=.15); s.body(lambda b: frontskull(b, 92, g - 66, .9), soot=.15)
    s.beam(66, g - 44, 118, g - 44, 2.6, .7)
    for i in range(6): x = 70 + i * 9; s.stamp((np.abs(X - x) < 1.4 + (Y - g + 42) * .22) & (Y > g - 43) & (Y < g - 30 + i % 3 * 3), .62 - (X - x) * .06, ('moss', 'purple', 'rust')[i % 3])
    cx, cy = 148, g - 2; s.fire(cx, g + 13, 24, 16); u, v = (X - cx) / 17, (Y - cy) / 13; s.stamp((u * u + v * v <= 1) & (Y > cy - 9), .5 - u * .3, 'iron'); s.flat(((X - cx) / 15) ** 2 + ((Y - cy + 9) / 4.4) ** 2 <= 1, (20, 52, 44)); s.flat(((X - cx) / 12.6) ** 2 + ((Y - cy + 9.6) / 3.2) ** 2 <= 1, (92, 206, 142)); s.smoke(cx, cy - 16, 4, .6)
    for q in (-1, 1): s.beam(cx + q * 22, g + 14, cx + q * 3, g - 36, 3, .6)
    for x, h in ((34, 12), (42, 7), (26, 8), (52, 10)): s.stamp((np.abs(X - x) <= 2.4) & (Y <= g + 13) & (Y >= g + 13 - h), .86 - (X - x) * .08, BONE); s.flat(((X - x) / 2.2) ** 2 + ((Y - g - 9 + h) / 5) ** 2 <= 1, (72, 190, 210)); s.flat(((X - x) / 1) ** 2 + ((Y - g - 10 + h) / 3) ** 2 <= 1, (220, 255, 250)); s.glow.append((x, g + 9 - h, 12, -.7))
    s.body(lambda b: frontskull(b, 180, g + 8, .62, 1), soot=.2); return s, 100, g + 16
def gring():
    """Поляна духов: три каменных идола смотрят в круг, на земле горит знак"""
    s = B(200, 150); g = 104; X, Y = s.X, s.Y; s.plate(100, g, 92, 35); C = mount.ROCK[1:]
    q = np.hypot(X - 100, (Y - g - 4) * 2.3); s.flat(q < 62, (18, 42, 46), .55); ang = np.arctan2((Y - g - 4) * 2.3, X - 100); s.flat(((q < 60) & (q > 55)) | ((q < 42) & (q > 39)) | ((q > 42) & (q < 55) & (np.abs(np.sin(ang * 6)) < .10)) | ((q < 39) & (np.abs(np.sin(ang * 1.5)) < .05)), (96, 224, 214)); s.glow.append((100, g + 2, 70, -1))
    def idol(x, y, k, i):
        t = np.clip((y - Y) / (62 * k), 0, 1); n = mount.smooth(*X.shape, 6, i); e = 15 * k * (1.1 - .22 * t + .16 * (np.abs(t - .72) < .2) + n * .10); u = (X - x) / e; s.stamp((np.abs(u) <= 1) & (Y <= y) & (Y >= y - 62 * k + np.abs(u) ** 3 * 7), .58 - u * .32 + n * .14 - np.clip(.14 - t, 0, 1), C)
        for j in (-1, 1): s.flat((np.abs(X - x - j * 5.6 * k) < 3.4 * k) & (np.abs(Y - y + 46 * k - j * (X - x - j * 5.6 * k) * .3) < 1.7 * k), (128, 244, 232)); s.pole(x + j * 13 * k, y - 24 * k, x + j * 3 * k, y - 15 * k, 3.4 * k, C)
        s.flat((np.abs(X - x) < 1.8 * k) & (np.abs(Y - y + 39 * k) < 5 * k), INK); s.flat((np.abs(X - x) < 6 * k) & (np.abs(Y - y + 30 * k) < 2 * k), (14, 12, 18)); [s.flat((np.abs(X - x - z * k) < 1) & (np.abs(Y - y + 30 * k) < 2 * k), BONE[6]) for z in (-4, -1.4, 1.4, 4)]; s.glow.append((x, y - 46 * k, 15 * k, -.7)); s.stamp((np.abs(X - x) < 12 * k) & (np.abs(Y - y + 60 * k + n * 4) < 3), .8, 'snow', .8)
    idol(100, g - 20, 1.1, 1); idol(30, g + 8, 1.02, 2); idol(170, g + 8, 1.02, 3); s.body(lambda b: [frontskull(b, x, g + 32, .5) for x in (78, 122)], soot=.1); return s, 100, g + 28

PLACES = {f.__name__: f for f in (nook, den, cairn, hollow, hermit, ring, gnook, gden, gcairn, ghollow, ghermit, gring)}
if __name__ == '__main__':
    S = Image.new('RGB', (860, 1000), (54, 60, 50)); x = y = h = 0
    for n, f in PLACES.items():
        if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
        im = f()[0].image()
        if x + im.width > S.width: x = 0; y += h; h = 0
        S.paste(im, (x, y), im); x += im.width; h = max(h, im.height)
    S = S.crop((0, 0, S.width, y + h)); S.resize((S.width * 2, S.height * 2), 0).save(sys.argv[1]); print(S.size)
