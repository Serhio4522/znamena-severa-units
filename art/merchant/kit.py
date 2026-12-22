"""Пиксельный набор для бойцов: фигуры, объёмная светотень, слои, скелет.
Персонаж рисуется в поле 64x64, кадр 160x160 даёт запас под замах оружия."""
import math
import numpy as np
from PIL import Image

N, OX, OY = 160, 46, 48         # кадр и сдвиг поля 64x64 внутри него
INK = (17, 19, 37)
YY, XX = np.mgrid[0:N, 0:N]


def ramp(*hexes):
    return [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in hexes]


# пять тонов: глубокая тень, тень, основной, свет, блик
M = {
    'skin':  ramp('703938', 'ba6341', 'f09a68', 'ffc08a', 'ffe2b0'),
    'tan':   ramp('5a2c30', '9a5238', 'cf8550', 'eba86c', 'ffd09a'),
    'brown': ramp('382035', '5e3222', '8e5633', 'b97a48', 'e3ac74'),
    'leath': ramp('301a2c', '4e2a2a', '774132', 'a5623c', 'd4935a'),
    'wood':  ramp('3a1f2a', '6b3a2a', 'a0623a', 'cf8f52', 'f5c684'),
    'linen': ramp('6a5a68', 'a08a80', 'd8c4a0', 'f2e4c2', 'fffdf0'),
    'white': ramp('5a6488', '98a8c8', 'd8e4f2', 'f4f8ff', 'ffffff'),
    'blue':  ramp('182650', '213a73', '2f66c4', '5298ee', '9adcff'),
    'navy':  ramp('12183a', '1c2856', '2c4284', '4668b4', '86acea'),
    'ice':   ramp('1e3a68', '26568d', '489dd0', '86cdf0', 'd3fdff'),
    'red':   ramp('3c1230', '7a1c38', 'c4303e', 'ee5f50', 'ffa084'),
    'wine':  ramp('260e2a', '4c1636', '862446', 'b84458', 'ee8078'),
    'green': ramp('0c2a34', '154239', '2c7a4c', '56ac56', 'b0e272'),
    'emer':  ramp('082c3a', '0a5048', '14906a', '3cc88a', 'a4ffc0'),
    'lime':  ramp('24482e', '44782f', '83b134', 'b4e04c', 'eeffa0'),
    'purp':  ramp('24123e', '412564', '7440b0', 'a46ee0', 'e0b0ff'),
    'dusk':  ramp('120e26', '221a40', '3a2e62', '5a4a90', '8e80cc'),
    'black': ramp('0e0e1c', '1a1b30', '2c2f4c', '4a5074', '8088b0'),
    'grey':  ramp('252a44', '42486b', '6c7698', 'a0aeca', 'dce8f8'),
    'steel': ramp('25304e', '42567e', '7a9abe', 'bdd8eb', 'ffffff'),
    'gold':  ramp('6a3020', 'ae6424', 'eca63a', 'ffd866', 'fffbd0'),
    'dgold': ramp('4c2028', '85481f', 'c07c2c', 'e8b048', 'ffe690'),
    'fur':   ramp('54485c', '8c7c80', 'cabcae', 'eee2cc', 'fffdf0'),
    'dfur':  ramp('2a1c2a', '4a3034', '755044', 'a0785c', 'd0aa84'),
    'hair':  ramp('2c1a2a', '4c2c2c', '744430', '9c6440', 'cc9060'),
    'ginger':ramp('5c1c28', '9c3a24', 'dc6a2c', 'ff9c48', 'ffd084'),
    'blond': ramp('6a3a28', 'a86c30', 'dca048', 'f8cc70', 'fff0a8'),
    'coal':  ramp('100e1e', '1c1a30', '302c46', '4e4a68', '7c7a9c'),
    'silver':ramp('444c70', '7480a4', 'a8b6d0', 'd6e2f0', 'ffffff'),
    'glow':  ramp('ffb040', 'ffd060', 'ffe88a', 'fff6c0', 'ffffff'),
    'aqua':  ramp('0c4c5c', '148890', '30d0c8', '84fff0', 'ffffff'),
    'viol':  ramp('5a1c8c', '9038d0', 'd070ff', 'f0b0ff', 'ffffff'),
    'ruby':  ramp('500a2c', '9c1438', 'f03048', 'ff7c78', 'ffffff'),
    'paper': ramp('86685c', 'bea07c', 'eed8a8', 'fbeecb', 'ffffff'),
}


def d(a):
    """единичный вектор, 0 = вверх, по часовой, градусы"""
    a = math.radians(a)
    return math.sin(a), -math.cos(a)


def smooth(pts, k=5):
    n = len(pts); out = []
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(k):
            t = j / k
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)
                             for a, b, c, e in zip(p0, p1, p2, p3)))
    return out


def blur(m, r):
    b = np.pad(m.astype(np.float32), r + 1)
    for ax in (0, 1):
        for _ in range(2):
            c = np.cumsum(b, ax)
            b = (np.roll(c, -r, ax) - np.roll(c, r + 1, ax)) / (2 * r + 1)
            b[:1] = 0; b[-1:] = 0; b[:, :1] = 0; b[:, -1:] = 0
    return b[r + 1:-r - 1, r + 1:-r - 1]


class Art:
    def __init__(self):
        self.mat = (1, 0, 0, 1, OX, OY)
        self.layers = {}
        self.order = []
        self.use('body')

    def use(self, name):
        if name not in self.layers:
            self.layers[name] = np.zeros((N, N, 4), np.uint8)
            self.order.append(name)
        self.img = self.layers[name]
        return self

    # --- преобразования
    def at(self, x, y, ang=0, sx=1, sy=None):
        art = self
        sy = sx if sy is None else sy

        class Ctx:
            def __enter__(s):
                s.old = art.mat
                a, b, c, h, e, f = art.mat
                u, v = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                art.mat = ((a * u + c * v) * sx, (b * u + h * v) * sx, (c * u - a * v) * sy, (h * u - b * v) * sy,
                           e + a * x + c * y, f + b * x + h * y)

            def __exit__(s, *q):
                art.mat = s.old
        return Ctx()

    def tr(self, x, y):
        a, b, c, h, e, f = self.mat
        return a * x + c * y + e, b * x + h * y + f

    # --- маски
    def _poly(self, pts):
        m = np.zeros((N, N), bool)
        px, py = XX + .5, YY + .5
        q = [self.tr(*p) for p in pts]
        j = len(q) - 1
        for i in range(len(q)):
            (xi, yi), (xj, yj) = q[i], q[j]
            if yi != yj:
                m ^= ((yi > py) != (yj > py)) & (px < (xj - xi) * (py - yi) / (yj - yi) + xi)
            j = i
        return m

    def _line(self, w, pts):
        a, b, c, h = self.mat[:4]
        w = w * math.sqrt(abs(a * h - b * c)) / 2
        m = np.zeros((N, N), bool)
        px, py = XX + .5, YY + .5
        q = [self.tr(*p) for p in pts]
        for (x1, y1), (x2, y2) in zip(q, q[1:]):
            dx, dy = x2 - x1, y2 - y1
            L = dx * dx + dy * dy or 1
            t = np.clip(((px - x1) * dx + (py - y1) * dy) / L, 0, 1)
            m |= (px - x1 - t * dx) ** 2 + (py - y1 - t * dy) ** 2 <= w * w + .02
        return m

    # --- вывод фигуры со светотенью
    def put(self, mat, m, ink=True, vol=2, lift=0):
        if not m.any():
            return self
        im = self.img
        if ink:
            g = m.copy()
            g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
            im[g & ~m] = (INK if ink is True else M[mat][0]) + (255,)
        cols = np.array(M[mat] if isinstance(mat, str) else [mat] * 5, np.uint8)
        idx = np.full((N, N), 2)
        if vol:
            b = blur(m, vol)
            gy, gx = np.gradient(b)
            lam = (gx * .62 + gy * .78) * (2 * vol + 1)
            idx = np.where(lam > .52, 4, np.where(lam > .2, 3, np.where(lam < -.5, 0, np.where(lam < -.17, 1, 2))))
        idx = np.clip(idx + lift, 0, 4)
        im[m, :3] = cols[idx[m]]
        im[m, 3] = 255
        return self

    def P(self, mat, *xy, sm=False, **k):
        pts = list(zip(xy[::2], xy[1::2]))
        return self.put(mat, self._poly(smooth(pts) if sm else pts), **k)

    def S(self, mat, *xy, **k):
        return self.P(mat, *xy, sm=True, **k)

    def E(self, mat, x, y, rx, ry=None, **k):
        ry = rx if ry is None else ry
        pts = [(x + rx * math.cos(i * math.pi / 14), y + ry * math.sin(i * math.pi / 14)) for i in range(28)]
        return self.put(mat, self._poly(pts), **k)

    def L(self, mat, w, *xy, **k):
        return self.put(mat, self._line(w, list(zip(xy[::2], xy[1::2]))), **k)

    def R(self, mat, x, y, w, h, **k):
        return self.P(mat, x, y, x + w, y, x + w, y + h, x, y + h, **k)

    def tone(self, mat, t, *xy):
        """отдельные пиксели нужного тона, xy парами"""
        c = (M[mat][t] if isinstance(mat, str) else mat) + (255,)
        for x, y in zip(xy[::2], xy[1::2]):
            u, v = self.tr(x + .5, y + .5)
            u, v = int(math.floor(u)), int(math.floor(v))
            if 0 <= u < N and 0 <= v < N:
                self.img[v, u] = c
        return self

    def l(self, mat, t, w, *xy):
        """линия одного тона без контура"""
        m = self._line(w, list(zip(xy[::2], xy[1::2])))
        self.img[m] = (M[mat][t] if isinstance(mat, str) else mat) + (255,)
        return self

    def flat(self, mat, t, *xy, sm=False):
        pts = list(zip(xy[::2], xy[1::2]))
        self.img[self._poly(smooth(pts) if sm else pts)] = (M[mat][t] if isinstance(mat, str) else mat) + (255,)
        return self

    # --- мелкие вещи
    def gem(self, mat, x, y, s=2.5):
        self.P(mat, x, y - s - .5, x + s + .5, y, x, y + s + .5, x - s - .5, y, vol=1)
        return self.tone('white', 4, x - 1, y - 1)

    def coin(self, x, y, r=2.6, turn=1):
        self.E('gold', x, y, max(.9, r * abs(turn)), r, vol=1)
        if r >= 2.4 and abs(turn) > .7:
            self.l('dgold', 1, 1, x, y - r * .35, x, y + r * .35)
        return self

    def star(self, x, y, mat='glow', s=2):
        x, y = round(x), round(y)
        for k in range(-s, s + 1):
            self.tone(mat, 4 if abs(k) < s else 3, x + k, y, x, y + k)
        return self

    def compose(self, skip=()):
        out = np.zeros((N, N, 4), np.uint8)
        for n in self.order:
            if n in skip or n.startswith('fx'):
                continue
            s = self.layers[n]; m = s[..., 3] > 0
            out[m] = s[m]
        for n in self.order:
            if n.startswith('fx') and n not in skip:
                s = self.layers[n]; m = s[..., 3] > 0
                if n == 'fxback':
                    m &= out[..., 3] == 0
                out[m] = s[m]
        return Image.fromarray(out)
