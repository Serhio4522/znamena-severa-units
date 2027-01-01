"""Кости логова: череп дракона, рёбра, россыпь костей и черепа. Объём считается по высоте, свет сверху слева, снизу копоть.
Посмотреть: python -B bones.py out.png. В игру попадает через fields.py предметы"""
import math, sys
import numpy as np
from PIL import Image
from relief import pal, blank, ell, outline
BONE = pal('140e14 2c2024 4a3a36 6a564a 8c765e ae9a78 cab894 e2d4b0 f2e8cc')
LIGHT = np.array([-.52, -.66, .54])


class Body:
    """куча округлых частей; видна та, что выше"""
    def __init__(s, w, h, seed=1):
        s.w, s.h = w, h; s.z = np.full((h, w), -99.); s.n = np.zeros((h, w, 3)); s.d = np.zeros((h, w)); s.Y, s.X = np.mgrid[0:h, 0:w].astype(float); s.r = np.random.default_rng(seed); s.dark = np.zeros((h, w))
    def put(s, z, nx, ny, nz, ok, shade=0):
        ok = ok & (z > s.z); s.z[ok] = z[ok]; s.n[ok] = np.dstack([nx, ny, nz])[ok]; s.d[ok] = shade
    def egg(s, cx, cy, rx, ry, rz=None, z=0, a=0, shade=0):
        rz = rz or min(rx, ry); c, q = math.cos(a), math.sin(a); u = ((s.X - cx) * c + (s.Y - cy) * q) / rx; v = (-(s.X - cx) * q + (s.Y - cy) * c) / ry; e = u * u + v * v; k = np.sqrt(np.clip(1 - e, 0, 1)); s.put(z + rz * k, u * c - v * q, u * q + v * c, k, e <= 1, shade)
    def rod(s, pts, r0, r1, z=0, shade=0, pw=1.0):
        """изогнутая кость по точкам, толщина от r0 к r1"""
        if len(pts) > 2:  # плавный изгиб
            q = [pts[0], *pts, pts[-1]]; o = []
            for i in range(1, len(q) - 2):
                for k in range(6): t = k / 6; o.append(tuple(.5 * (2 * q[i][c] + (q[i + 1][c] - q[i - 1][c]) * t + (2 * q[i - 1][c] - 5 * q[i][c] + 4 * q[i + 1][c] - q[i + 2][c]) * t * t + (3 * q[i][c] - q[i - 1][c] - 3 * q[i + 1][c] + q[i + 2][c]) * t ** 3) for c in (0, 1)))
            pts = o + [pts[-1]]
        n = len(pts) - 1; L = [math.dist(pts[i], pts[i + 1]) for i in range(n)]; T = sum(L) or 1; t = 0
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]; dx, dy = bx - ax, by - ay; k = np.clip(((s.X - ax) * dx + (s.Y - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1); r = r0 + (r1 - r0) * ((t + k * L[i]) / T) ** pw
            u = (s.X - ax - k * dx) / r; v = (s.Y - ay - k * dy) / r; e = u * u + v * v; q = np.sqrt(np.clip(1 - e, 0, 1)); s.put(z + r * q, u, v, q, e <= 1, shade); t += L[i]
    def hole(s, cx, cy, rx, ry, a=0, k=1.):
        c, q = math.cos(a), math.sin(a); u = ((s.X - cx) * c + (s.Y - cy) * q) / rx; v = (-(s.X - cx) * q + (s.Y - cy) * c) / ry; e = u * u + v * v; s.dark = np.maximum(s.dark, np.clip((1.35 - e) * 2.2, 0, 1) * k * (s.z > -90))
    def crack(s, x, y, a, n):
        for _ in range(n):
            if 0 <= int(y) < s.h and 0 <= int(x) < s.w: s.dark[int(y), int(x)] = max(s.dark[int(y), int(x)], .5)
            a += (s.r.random() - .5) * 1.1; x += math.cos(a); y += math.sin(a)
    def draw(s, P=BONE, soot=.30, base=None):
        a = blank(s.w, s.h); m = s.z > -90; Z = np.where(m, s.z, 0); B = Z.copy()
        for _ in range(3): B = (np.roll(B, 1, 0) + np.roll(B, -1, 0) + np.roll(B, 1, 1) + np.roll(B, -1, 1) + B) / 5
        lit = s.n @ LIGHT; ys = np.nonzero(m)[0]; y0, y1 = ys.min(), ys.max(); g = (s.Y - y0) / max(1, y1 - y0); cell = s.r.random((s.h // 4 + 2, s.w // 5 + 2)); patch = cell[(s.Y // 4).astype(int), (s.X // 5).astype(int)] - .5
        v = .46 + lit * .46 - np.clip(B - Z, 0, 6) * .045 + np.clip(Z - B, 0, 4) * .03 - s.d - soot * np.clip(g - .45, 0, 1) + patch * .07 + (s.r.random((s.h, s.w)) - .5) * .05; v = v * (1 - s.dark * .86)
        a[..., :3] = P[np.clip((v * len(P)).round(), 1, len(P) - 1).astype(int)]; a[s.dark > .9, :3] = (14, 9, 14); a[..., 3] = m * 255; return outline(a)


def dragonskull():
    """огромный череп дракона, наполовину в пепле; в глазнице тлеет уголёк"""
    b = Body(146, 100, 4)
    b.rod([(84, 32), (98, 16), (116, 9), (128, 12)], 7, 1, -6, .16)  # дальний рог
    b.rod([(94, 34), (114, 24), (131, 10), (134, -2)], 8.5, 1.2, 4)
    for k in range(7): t = k / 7; b.crack(98 + 33 * t, 27 - 22 * t, 1.2, 6)
    b.egg(88, 48, 23, 18, 17); b.egg(72, 40, 17, 11, 15, 1, -.1)
    b.rod([(80, 50), (52, 54), (24, 60)], 15, 8.5); b.egg(21, 58, 9, 8, 9, 1); b.rod([(74, 36), (48, 43), (26, 52)], 7, 4, 7)
    b.rod([(56, 33), (70, 28), (92, 31)], 4.5, 6, 11)  # надбровье
    b.rod([(52, 62), (74, 64), (100, 58)], 4, 6, 9)  # скула
    b.rod([(104, 60), (92, 78), (62, 86), (24, 82)], 8, 4.5, -2, .10)  # нижняя челюсть
    for p, r in (([(104, 50), (118, 50), (128, 45)], 5), ([(106, 60), (119, 64), (127, 62)], 4.5), ([(100, 72), (112, 79), (118, 78)], 4)): b.rod(p, r, .8, 2)
    for x, h, r in ((17, 13, 2.6), (24, 8, 2), (31, 15, 3), (39, 9, 2.2), (46, 12, 2.4), (54, 8, 2.1), (61, 10, 2.2), (68, 7, 1.9)): y = 64 + (x - 17) * .05; b.rod([(x, y), (x - 1, y + h * .6), (x + 1, y + h)], r, .5, 8, -.10)
    for x, h in ((20, 8), (28, 10), (36, 7), (50, 9), (58, 6)): b.rod([(x, 80), (x + 1, 80 - h)], 2, .5, 3, .02)
    b.hole(68, 43, 9.5, 6.5, .25); b.hole(43, 55, 6.5, 3.2, -.2, .95); b.hole(19, 55, 3.6, 2.4, -.5); b.hole(92, 60, 5, 3, .3, .8)
    for x, y, t, n in ((88, 34, 1.4, 15), (96, 44, 2.4, 11), (58, 50, .3, 10), (36, 60, -1, 7), (76, 82, 3, 9)): b.crack(x, y, t, n)
    a = b.draw(soot=.42); s = blank(146, 104); ell(s, 70, 92, 60, 8, (8, 6, 12), 150); al = a[..., 3:] / 255; s[:100, :, :3] = s[:100, :, :3] * (1 - al) + a[..., :3] * al; s[:100, :, 3:] = np.maximum(s[:100, :, 3:], a[..., 3:])
    for dx, dy, c in ((0, 0, (255, 170, 70)), (1, 0, (240, 110, 40)), (-1, 0, (200, 70, 30)), (0, 1, (170, 48, 26)), (1, 1, (120, 30, 24)), (0, -1, (120, 30, 24)), (2, 0, (110, 28, 24)), (-2, 0, (90, 24, 24))): s[44 + dy, 69 + dx, :3] = c
    r = np.random.default_rng(3)  # пепел у основания
    for _ in range(46): x = 12 + r.random() * 108; y = 88 + r.random() * 6; q = 3 + r.random() * 5; ell(s, x, y, q, q * .42, [(26, 20, 26), (38, 30, 34), (50, 40, 42)][int(r.integers(3))])
    return s, 70, 92


def ribs(k=1.):
    """хребет с рёбрами, вросший в пепел: укрытие. k — во сколько раз крупнее, рисуется сразу в размер"""
    W, H_ = round(78 * k), round(58 * k); b = Body(W, H_, 7); X = [10, 22, 34, 46, 58]; H = [27, 36, 38, 33, 23]; R = lambda p, r0, r1, z, sh=0: b.rod([(x * k, y * k) for x, y in p], r0 * k, r1 * k, z * k, sh)
    for i, (x, h) in enumerate(zip(X, H)): R([(x + 5, 42), (x + 10, 42 - h * .55), (x + 6, 40 - h * .86)], 2.2, .8, -8, .22)  # дальние
    R([(4, 46), (24, 44), (48, 44), (72, 47)], 3., 2.4, -1, .10)
    for q in range(11): x = 5 + q * 6.5; y = 44.6 - 2 * math.sin(q / 10 * math.pi); b.egg(x * k, y * k, 2.9 * k, 4.3 * k, 4 * k, k); R([(x, y - 3), (x + 2, y - 8)], 1.5, .5, 0)  # позвонки с отростками
    for i, (x, h) in enumerate(zip(X, H)):
        p = [(x + 1, 45), (x - 6, 46 - h * .42), (x - 4, 46 - h * .80), (x + 4, 45 - h), (x + 11, 47 - h)]; p = p[:3] if i == 3 else p; R(p, 2.5, 1.4 if i == 3 else .7, 5)
    for x, y, n in ((18, 30, 5), (33, 24, 6), (44, 34, 5)): b.crack((x - 6) * k, y * k, 1.4, int(n * k))
    a = b.draw(soot=.45); s = blank(W, round(60 * k)); ell(s, 40 * k, 50 * k, 35 * k, 6 * k, (8, 6, 12), 130); al = a[..., 3:] / 255; s[:H_, :, :3] = s[:H_, :, :3] * (1 - al) + a[..., :3] * al; s[:H_, :, 3:] = np.maximum(s[:H_, :, 3:], a[..., 3:]); r = np.random.default_rng(5)
    for _ in range(int(24 * k)): x = (8 + r.random() * 62) * k; y = (49 + r.random() * 4) * k; q = 2 + r.random() * 3.4; ell(s, x, y, q, q * .42, [(26, 20, 26), (38, 30, 34), (50, 40, 42)][int(r.integers(3))])
    return s, round(39 * k), round(51 * k)


def bone(b, x, y, a, n, r=1.7, z=0):
    c, q = math.cos(a) * n / 2, math.sin(a) * n / 2; b.rod([(x - c, y - q), (x + c * .1, y + q * .1 - .6), (x + c, y + q)], r, r, z)
    for s in (-1, 1):
        for k in (-1, 1): b.egg(x + s * c - k * math.sin(a) * r * .9, y + s * q + k * math.cos(a) * r * .9, r * 1.25, r * 1.2, None, z + .6)


def heap(i):
    """россыпь костей на земле"""
    b = Body(40, 24, 20 + i)
    if i == 0: bone(b, 17, 14, .35, 22, 1.8); bone(b, 22, 12, -.5, 20, 1.7, 2); b.rod([(28, 18), (33, 14), (32, 9)], 1.7, .7, 1); b.egg(9, 19, 2.2, 1.8); b.egg(33, 19, 1.9, 1.6)
    else: [b.rod([(8 + k * 6, 18), (6 + k * 6, 11), (11 + k * 6, 6 + k % 2)], 1.7, .7, k) for k in range(4)]; b.rod([(5, 18), (32, 19)], 1.9, 1.5, 1); bone(b, 29, 13, 1.0, 13, 1.5, 3)
    return b.draw(soot=.3), 20, 19


def skull(i):
    """человеческий череп лицом к зрителю: 0 целый, 1 с проломом. Половины зеркальны, зубы ровные"""
    b = Body(23, 21, 30 + i); x = 11
    b.egg(x, 7.6, 7, 6.4, 6); b.egg(x, 12.2, 4.2, 3.4, 5.4); [b.egg(x + q * 4.3, 10.6, 2.3, 1.8, 5.2) for q in (-1, 1)]; m = (np.abs(b.X - x) < 3.5) & (b.Y >= 14) & (b.Y < 17); o = np.ones_like(b.X); b.put(9 * o, 0 * o, .1 * o, .9 * o, m, -.05)
    [b.hole(x + q * 3, 8.8, 2, 1.8, q * .3) for q in (-1, 1)]; b.dark[(np.abs(b.X - x) < 1) & (b.Y >= 11) & (b.Y < 13)] = 1; b.dark[m & (np.abs(np.abs(b.X - x) - 1) < .5) & (b.Y > 14)] = .8; b.dark[(np.abs(b.X - x) < 3.5) & (b.Y == 14)] = np.maximum(b.dark[(np.abs(b.X - x) < 3.5) & (b.Y == 14)], .25)
    if i: b.hole(x + 3.4, 3.6, 1.8, 1.4, .5); b.crack(x + 2, 4.5, 2.2, 4)
    return b.draw(soot=.35), 11, 17


def add(P):
    P['bigskull'] = dragonskull(); P['ribs'] = ribs(); P['bones'] = heap(0); P['bones1'] = heap(1); P['skull'] = skull(0); P['skull1'] = skull(1)


if __name__ == '__main__':
    P = {}; add(P); S = Image.new('RGBA', (380, 110), (46, 36, 44, 255)); x = 4
    for a, _, _ in P.values(): im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); S.alpha_composite(im, (x, 4)); x += im.width + 5
    S.resize((1520, 440), 0).save(sys.argv[1])
