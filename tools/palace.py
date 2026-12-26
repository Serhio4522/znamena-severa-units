"""Стены дворца изнутри для поля «Зал дворца»: обои с узором, деревянные панели, колонны, высокие витражи, галерея, трон и боковые двери.
Зубцов и кирпича тут нет: это комната, а не крепость.   python -B palace.py out.png — посмотреть. В игру попадает через fields.py предметы"""
import math, sys
import numpy as np
from PIL import Image
from relief import pal, blank, ell, outline, INK
MARB = pal('12131e 1e2130 2e3344 434a5e 5f687c 838c9c acb3bc')
WINE = pal('16080f 260c18 3a1020 52162a 6e2036 903248')
WOOD = pal('100a0e 1e1216 301c1c 462a24 603c2c 7e5438')
GOLD = pal('2c1c12 5a3c1c 8c6428 bc9040 e4c068 fbe8a4')
H = 116


def px(P, v): return P[int(np.clip(round(v), 0, len(P) - 1))]


def damask(x, y):
    """узор обоев: ромбы с цветком внутри, повтор 19 x 26"""
    row = y // 13; u = (x + (row % 2) * 9.5) % 19 - 9.5; v = y % 13 - 6.5; m = abs(u) / 9.5 + abs(v) / 6.5
    if abs(m - 1) < .13: return 2
    if abs(u) < 1.2 and abs(v) < 1.2: return 4
    return 3 if .30 < m < .56 and abs(abs(u) * .7 - abs(v)) > .9 else 1


def wall(seed, w=76):
    r = np.random.default_rng(seed); a = blank(w, H)
    for y in range(H):
        for x in range(w):
            n = (r.random() - .5) * .35
            if y < 2: c = px(GOLD, 3 - y + n)
            elif y < 12:  # карниз с мелкими брусками
                k = y - 2; c = px(MARB, 5 - k * .35 + n) if k < 4 else px(MARB, (4.4 if x % 6 < 4 else 1) - (k == 8) + n) if k < 9 else px(GOLD, 3 + (x % 3 == 0))
            elif y < 15: c = px(WINE, 0)
            elif y < 72: d = damask(x, y); c = px(GOLD, 1.7 + n) if d == 4 else px(WINE, {1: 1.6, 2: 3.1, 3: 2.5}[d] + n)
            elif y < 76: c = px(GOLD, [4, 3, 2, 0][y - 72] + n)
            elif y < 104:  # деревянные панели
                u = x % 38; v = y - 76; e = min(u - 4, 33 - u, v - 4, 23 - v)
                c = px(WOOD, 3 + n + (.6 if v == 0 else 0)) if e < 0 else px(WOOD, 0 if u - 4 == e or v - 4 == e else 5) if e == 0 else px(WOOD, 1.6 + n) if e < 4 else px(WOOD, 4 if u - 4 == e or v - 4 == e else 1) if e == 4 else px(WOOD, 2.6 + n * 1.6 + (.5 if (y * 3 + x // 9) % 7 == 0 else 0))
            elif y < 106: c = px(GOLD, 2 - (y - 104))
            else: c = px(MARB, 4.6 - (y - 106) * .36 + n)
            a[y, x] = (*np.clip(np.array(c, float) * (.74 + .42 * math.sin(math.pi * min(1, y / H * .9 + .08))), 0, 255), 255)
    a[-2:, :, :3] = INK; return a, 0, H


def column(w=20, h=H + 8, seed=1):
    """полуколонна: тёмный мрамор с прожилками, золотая шапка и основание"""
    r = np.random.default_rng(seed); W = w + 14; a = blank(W, h + 8); cx = W / 2 - .5; by = h + 3; ell(a, cx + 3, by - 1, w * .72, 4, (6, 6, 14), 130)
    def ring(y0, y1, q, P, v0, wave=None):
        for y in range(y0, y1):
            for x in range(int(cx - q + .5), int(cx + q + .5) + 1):
                f = (x - cx) / q; v = v0 + 1.3 - abs(f + .35) ** 1.3 * 3.0 - (.8 if y == y1 - 1 else 0) + (.7 if y == y0 else 0) + (r.random() - .5) * .4
                if wave: v += wave(x, y)
                a[y, x] = (*px(P, v), 255)
    vein = [(r.random() * w, r.random() * 6.28, .10 + r.random() * .1) for _ in range(3)]
    q = w / 2 - 1
    ring(18, by - 13, q, MARB, 3.0, lambda x, y: (-.7 if (x - int(cx)) % 4 == 0 else 0) + (1.1 if any(abs((x - cx) + q - (b + 3 * math.sin(y * k + s)) % w) < .6 for b, s, k in vein) else 0))
    ring(3, 7, w / 2 + 4, MARB, 4.4); ring(7, 9, w / 2 + 3, GOLD, 3.2)
    ring(9, 17, w / 2 + 1.4, GOLD, 2.4, lambda x, y: -1.5 if (x - int(cx) + (y > 12) * 2) % 5 == 0 else .7 if (x - int(cx)) % 5 == 2 else 0); ring(17, 19, q + 1, GOLD, 3.4)
    ring(by - 14, by - 12, q + 1, GOLD, 3.2); ring(by - 12, by - 7, w / 2 + 2, MARB, 3.8); ring(by - 7, by, w / 2 + 4, MARB, 3.4)
    return outline(a), W // 2, by


def window():
    """высокий витраж: свинцовые переплёты, холодный свет, внизу тёмно-красное стекло"""
    w, h = 34, 74; a = blank(w, h); C = [pal('142444 1e3c66 2e5c8c 5890b8 a4d0e0'), pal('2a1034 48205a 6c3a86 9a68b4 d0a8e0'), pal('3a0c1c 641828 962c34 cc5844 f4a070')]; cx = w / 2 - .5
    for y in range(h):
        for x in range(w):
            u = (x - cx) / 15.5
            if abs(u) > 1: continue
            top = 1 + 20 * (1 - (1 - abs(u)) ** .62)
            if y < top: continue
            e = min((1 - abs(u)) * 15.5, y - top, h - 1 - y)
            if e < 1.4: c = px(GOLD, 3.6 - u * 1.2)
            elif e < 3.4: c = px(MARB, 4.4 - u * 1.6)
            elif e < 4.4: c = INK
            else:
                gx, gy = int(x - cx + 40) // 6, y // 9; rose = math.hypot(x - cx, y - 25); lead = int(x - cx + 40) % 6 == 0 or y % 9 == 0
                if rose < 9.5: lead = abs(rose - 9) < .7 or abs(rose - 4) < .6 or rose > 4 and int(math.degrees(math.atan2(y - 25, x - cx)) + 382) % 45 < 7; k = 2 if rose < 4 else 1 if int(math.degrees(math.atan2(y - 25, x - cx)) + 382) // 45 % 2 else 0
                else: k = 2 if y > h - 20 else (gx + gy) % 2 if (gx * 3 + gy) % 4 else 0
                c = (20, 16, 28) if lead else px(C[k], 2.2 + ((gx * 5 + gy * 3) % 5 - 2) * .4 + (.8 if (x + y) % 6 == 0 else 0) - (y - 20) / 60)
            a[y, x] = (*c, 255)
    return outline(a), w // 2, h - 1


def tapestry(P):
    """гобелен с гербом: корона над мечом"""
    w, h = 34, 66; a = blank(w, h + 6); cx = w / 2 - .5
    for x in range(1, w - 1): a[2:5, x] = [(*px(GOLD, 4), 255), (*px(GOLD, 3), 255), (*px(GOLD, 1), 255)]
    for x in range(3, w - 3):
        bot = h - 4 - int(9 * abs(x - cx) / (w / 2))
        for y in range(5, bot):
            f = 2.6 + .9 * math.sin(x * .55 + 1) - (.9 if y < 8 else 0); e = min(x - 3, w - 4 - x); c = px(GOLD, 2.6) if e == 2 or bot - y in (4, 5) else px(P, f)
            X, Y = abs(x - cx), y - 14
            if 4 <= Y <= 10 and X < 8 and (Y >= 8 or X % 5 < 1.6 + (Y - 4) * .5): c = px(GOLD, 4 - X * .2)
            if 14 <= Y <= 36 and X < (1.2 if Y < 33 else 1.2 - (Y - 33) * .3) or 17 <= Y <= 18 and X < 5.6: c = px(GOLD, 4.2 - (x > cx))
            a[y, x] = (*c, 255)
        if x % 2: a[bot:bot + 4, x] = (*px(GOLD, 3), 255)
    return outline(a), w // 2, h


def gallery(seed, w=76, h=112):
    """верхний ярус над стеной: галерея с арками и перилами, в глубине темно и тлеют свечи"""
    r = np.random.default_rng(40 + seed); a = blank(w, h); q = w / 2
    for y in range(h):
        for x in range(w):
            n = (r.random() - .5) * .4; u = (x % q) - q / 2 + .5; k = .50 + .50 * y / h; R = 13.5; top = 26
            arch = top + R - math.sqrt(max(0, R * R - u * u)) if abs(u) < R else 1e9; out = top + R - math.sqrt(max(0, (R + 3) ** 2 - u * u)) if abs(u) < R + 3 else 1e9
            if y >= h - 6: c = px(GOLD, 3 - (y - h + 6) * .4 + n) if y < h - 3 else px(MARB, 3.4 + n)
            elif y >= h - 32 and y < h - 27: c = px(MARB, 4.6 - (y - h + 32) * .5 + n)  # поручень
            elif y >= h - 27: v = abs((x % 9.5) - 4.75); m = 1.5 + 1.6 * math.sin((y - h + 27) / 21 * math.pi) ** 2; c = px(MARB, 3.9 - v * .7 + n) if v < m else px(WINE, .4)
            elif y >= arch: g = max(0, 1 - math.hypot(u + 3, (y - 62) * .8) / 15) * (seed % 2 == int(x // q)); c = np.array([15, 11, 22]) + np.array([120, 66, 22]) * g
            elif y >= out: c = px(GOLD, 3.0 - u * .06 + n)
            elif y < 12: c = px(MARB, 2.2 + (y % 6 == 0) * 1.4 + n)
            else: c = px(MARB, 2.7 - (y % 14 == 0) * 1.3 - abs(u) * .02 + n)
            if y >= arch and 60 <= y < 70 and abs(u + 3) < 1 and seed % 2 == int(x // q): c = (250, 206, 120) if y < 63 else (206, 196, 170); k = 1
            a[y, x] = (*np.clip(np.array(c, float) * k, 0, 255), 255)
    return a, 0, h


def throne():
    """трон на ступенях под балдахином, ковёр поднимается к нему"""
    w, h = 132, 178; a = blank(w, h); cx = w / 2 - .5; by = h - 3; r = np.random.default_rng(11); RED = pal('2a0a14 4a101e 701a28 8e2632 a83a3c c85a50')
    st = [(62, 11), (53, 10), (44, 10)]; y1 = by
    for y in range(16, by - 30):  # занавес за троном
        t = (y - 16) / (by - 46); q = 40 + 10 * t ** 2
        for x in range(int(cx - q), int(cx + q) + 1): f = (x - cx) / q; a[y, x] = (*px(WINE, 2.2 + 1.5 * math.sin(f * 15 + math.sin(t * 3) * .6) - (abs(f) > .95) - (1 - t) * .4), 255)
    for s in (-1, 1):  # боковые полотнища, подхвачены шнуром
        for y in range(16, by - 22):
            t = (y - 16) / (by - 38); wd = 17 - 9 * math.exp(-((t - .62) / .16) ** 2)
            for k in range(int(wd) + 1): x = int(cx + s * (54 - k)); a[y, x] = (*(px(GOLD, 4) if abs(t - .62) < .018 or y > by - 26 else px(RED, 2.4 + 1.5 * math.sin(k * 1.1 + t * 2) - (k < 1))), 255)
    for y in range(6, 24):  # балдахин с фестонами
        for x in range(int(cx) - 57, int(cx) + 59):
            z = (x - int(cx) + 57) % 13; e = 17 + 4 * math.sin(z / 12 * math.pi)
            if y < e + 2: a[y, x] = (*(px(GOLD, 4.2 - (y - 6) * .4) if y < 10 else px(GOLD, 3) if y > e else px(RED, 3.2 - (z in (0, 12)) * 1.6 - (y > 14) * .5)), 255)
    def plate(x0, x1, y0, y2, P, v): 
        for y in range(y0, y2):
            for x in range(x0, x1): e = x == x0 or y == y0; o = x == x1 - 1 or y == y2 - 1; a[y, x] = (*px(P, v + e * 1.2 - o * 1.4 + (r.random() - .5) * .4 - (x - x0) / max(1, x1 - x0) * .8), 255)
    c0 = int(cx) + 1; T = by - 31
    IRON = pal('0c0c16 1a1a28 2a2b3e 40425a 5e617c 8a8ea6')
    for y in range(34, T - 14):  # спинка: стрельчатая, с золотым краем
        t = (y - 34) / 24; q = 19 if t > 1 else 19 * math.sin(t * math.pi / 2) ** .8 + .5
        for x in range(int(c0 - q), int(c0 + q)):
            e = min(x - (c0 - q), c0 + q - 1 - x, (y - 34) * .8); a[y, x] = (*(px(GOLD, 4 - (x > c0)) if e < 2 else px(IRON, 3.6 - (x > c0)) if e < 5 else px(RED, 3 + (1.1 if ((x - c0) + y) % 10 == 0 or ((x - c0) - y) % 10 == 0 else 0) - abs(x - c0) * .06)), 255)
    for s in (-21, 17): plate(c0 + s, c0 + s + 5, 48, T - 6, IRON, 3.2); [a.__setitem__((slice(40 + i, 41 + i), slice(c0 + s + 2 - i // 4, c0 + s + 3 + i // 4)), (*px(GOLD, 4 - i * .2), 255)) for i in range(9)]
    for y in range(20, 36):  # корона над спинкой
        for x in range(c0 - 9, c0 + 9):
            X = abs(x - c0 + .5); 
            if y > 29 or X % 6 < 1.4 + (y - 20) * .28: a[y, x] = (*(px(RED, 4.5) if y in (31, 32) and int(X) % 6 < 2 else px(GOLD, 4.8 - X * .2 - (y > 32))), 255)
    plate(c0 - 21, c0 + 21, T - 24, T - 14, RED, 3.6); plate(c0 - 22, c0 + 22, T - 14, T, IRON, 3); plate(c0 - 18, c0 + 18, T - 11, T - 3, GOLD, 2)
    for s in (-27, 19): plate(c0 + s, c0 + s + 8, T - 36, T - 31, GOLD, 3.4); plate(c0 + s + 1, c0 + s + 7, T - 31, T, IRON, 3.4); a[T - 29:T - 26, c0 + s + 3:c0 + s + 5, :3] = (214, 64, 54)
    y1 = by
    for q, hh in st:  # ступени
        for y in range(y1 - hh - 2, y1):
            for x in range(int(cx - q), int(cx + q) + 1):
                tr = y < y1 - hh + 3; X = abs(x - cx); v = (4.6 if tr else 2.8) + (r.random() - .5) * .5 - (x - cx) / q * .6 - (y == y1 - 1) * 1.6; c = px(MARB, v)
                if X < 19: c = px(GOLD, 3.6 - (not tr)) if X > 16.4 else px(RED, (4 if tr else 2.3) + (r.random() - .5) * .4)
                elif y == y1 - hh + 3: c = px(GOLD, 2.6)
                if not (y < y1 - hh and a[y, x, 3] and q > 45 and False): a[y, x] = (*c, 255)
        y1 -= hh
    for s in (-1, 1):  # свечи по краям ступеней
        for k, (dx, hh) in enumerate(((57, 20), (51, 27))): X = int(cx + s * dx); Y = by - 11 - k * 10; a[Y - hh:Y, X] = (*px(GOLD, 3), 255); a[Y - 2:Y, X - 2:X + 3] = (*px(GOLD, 2), 255); a[Y - hh - 6:Y - hh, X - 1:X + 1] = (226, 216, 186, 255); a[Y - hh - 9:Y - hh - 6, X - 1:X + 1] = (255, 206, 104, 255)
    return outline(a), w // 2, by


def exit_():
    """боковая дверь зала: видно, куда идти дальше"""
    w, h = 46, 86; a = blank(w, h); cx = w / 2 - .5; r = np.random.default_rng(9)
    for y in range(h - 1):
        for x in range(w):
            u = x - cx; q = 15; top = 8; arch = top + q - math.sqrt(max(0, q * q - u * u)) if abs(u) <= q else 1e9; R = 20; out = top + q - math.sqrt(max(0, R * R - u * u)) if abs(u) <= R else 1e9; n = (r.random() - .5) * .4
            if y >= arch:
                if u > 5: c = np.array(px(WOOD, 3.4 + n - (y % 20 < 2) * 1.6 + (int(u) % 4 == 0) * -.9))
                else: d = (h - y) / h; k = int((h - y) // 6); c = np.array(px(MARB, 1.6 + k * .24 + ((h - y) % 6 > 3) * 1.1)) * .8 + np.array([86, 52, 18]) * d if d < .62 else np.array([120, 76, 34]) * (1.35 - d * .7)
                if y - arch < 3 or q - abs(u) < 2: c = c * .4
                a[y, x] = (*np.clip(c, 0, 255), 255)
            elif y >= out: a[y, x] = (*(px(GOLD, 3.4) if R - abs(u) < 1.6 or y - out < 1.2 else px(MARB, 4.4 - (u > 0) * 1.1 + n - (y % 10 == 0) * 1.4)), 255)
    return outline(a), w // 2, h - 2


def sidewall(flip, w=44, h=57):
    """боковая стена изнутри: плинтус, панель и складки занавеса, уходит в темноту"""
    r = np.random.default_rng(6); a = blank(w, h)
    for y in range(h):
        for x in range(w):
            n = (r.random() - .5) * .4
            c = px(MARB, 4.4 - x * .5 + n) if x < 4 else px(GOLD, 3.6 - (y % 19 == 0) * 2) if x < 6 else px(WOOD, (4 if y % 19 in (3, 16) or x in (8, 14) else 1 if y % 19 == 0 else 2.6) + n) if x < 16 else px(GOLD, 2.6) if x < 18 else px(WINE, {1: 1.5, 2: 2.8, 3: 2.2, 4: 3.4}[damask(y * 26 // 57 * 1 + 0, x)] + n)
            a[y, x] = (*np.array(c, float) * (1 - max(0, x - 6) / w * .75), 255)
    a[:, 0] = (*INK, 255); return (a if flip else a[:, ::-1]), (0 if flip else w), h


def stair(w, carpet, seed, top=False, h=16):
    """ступень широкой лестницы вниз, к зрителю: светлая проступь, золотая кромка, тёмный подступенок"""
    r = np.random.default_rng(60 + seed); a = blank(w, h); RED = pal('2a0a14 4a101e 701a28 8e2632 a83a3c')
    for y in range(h):
        for x in range(w):
            n = (r.random() - .5) * .45; tread = y < 10; e = min(x, w - 1 - x)
            if carpet: c = px(GOLD, 3.7 if tread else 2.2) if e in (1, 2) else px(GOLD, 1) if e == 0 else px(RED, (3.1 - (y == 0) * .9 - (y < 3) * .5 if tread else 1.3) + n * .8 + (.5 if tread and (x + y * 2) % 4 == 0 else 0))
            else: c = px(GOLD, 3.2 - (x % 13 == 0)) if y == 9 else px(MARB, 3.5 - (y == 0) * 1.6 - (y < 3) * .7 - ((x + seed * 31) % 38 == 0) * 1.5 + n) if tread else px(MARB, 1.7 - (y - 10) * .16 - ((x + seed * 31 + 19) % 38 == 0) + n)
            a[y, x] = (*c, 255)
    return a, (w // 2 if carpet else 0), h


def rail(seed, w=76, h=36):
    """балюстрада у края зала: мраморный поручень с золотом, точёные столбики, цоколь. Стыкуется сама с собой"""
    r = np.random.default_rng(70 + seed); a = blank(w, h)
    for y in range(h):
        for x in range(w):
            n = (r.random() - .5) * .4; v = (x % 9.5) - 4.75
            if y < 6: c = px(MARB, [5.6, 5.0, 4.4, 3.6, 2.8, 1.2][y] + n * .7)
            elif y == 6: c = px(GOLD, 3.2)
            elif y >= h - 7: c = px(MARB, [5.0, 4.2, 3.6, 3.2, 2.8, 2.2, 0][y - h + 7] + n - ((x + seed * 19) % 38 == 0) * 1.4)
            else:
                k = (y - 7) / (h - 15); m = 1.3 + 1.9 * math.sin(min(1, k * 1.15) * math.pi) ** 2 + (k > .9) * .8
                if abs(v) > m: continue
                c = px(MARB, 4.6 - (v + m) / (2 * m) * 2.6 + n)
            a[y, x] = (*c, 255)
    a[0, :, :3] = np.clip(a[0, :, :3] * 1.1, 0, 255); return a, 0, h - 1
def railpost():
    """тумба по сторонам прохода: на ней чаша с огнём"""
    w, h = 24, 52; a = blank(w, h); r = np.random.default_rng(75); cx = w / 2 - .5
    for y in range(4, h - 2):
        q = 9.5 if y < 9 else 7.5 if y < 12 else 6.5 if y < h - 10 else 8.5 if y < h - 6 else 10
        for x in range(int(cx - q + .5), int(cx + q + .5) + 1):
            f = (x - cx) / q; v = 3.5 - f * 1.5 + (r.random() - .5) * .4 + (1.0 if y in (4, 9, 12, h - 10, h - 6) else 0) - (y in (8, 11)) * 1.2; a[y, x] = (*(px(GOLD, 3.6 - f) if y in (12, 13, h - 11) else px(MARB, v)), 255)
    for i, y in enumerate(range(20, 32)): z = 3 - abs(i - 5.5) * .5; a[y, int(cx - z + .5):int(cx + z + .5) + 1] = (*px(GOLD, 3.4 - i * .12), 255)
    return outline(a), w // 2, h - 3


def add(P):
    for i in range(2): P[f'prail{i}'] = rail(i)
    P['prailp'] = railpost()
    for i in range(2): P[f'pstep{i}'] = stair(76, 0, i)
    P['pstepc'] = stair(60, 1, 2)
    d = blank(76, 63); d[...] = (13, 9, 17, 255); P['pdark0'] = P['pdark1'] = (d, 0, 63)
    for i in range(2): P[f'pwall{i}'] = wall(i); P[f'pgal{i}'] = gallery(i)
    P['psidel'] = sidewall(0); P['psider'] = sidewall(1); P['pcol'] = column(); P['pcolb'] = column(28, H + 16, 4); P['pwindow'] = window(); P['pthrone'] = throne(); P['pexit'] = exit_()
    P['tapr'] = tapestry(pal('2a0a16 48101e 6c1a2a 8e2a36 b04844')); P['tapb'] = tapestry(pal('0c1028 161c40 22305c 34487e 5470a4'))


if __name__ == '__main__':
    P = {}; add(P); S = Image.new('RGBA', (800, 190), (70, 74, 90, 255)); x = 6
    for n, (a, cx, cy) in P.items():
        if n[-1] == '1': continue
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); S.alpha_composite(im, (x, 4)); x += im.width + 8
    S.resize((1600, 380), 0).save(sys.argv[1])
