"""Картинки способностей главных героев и клетки поля: python -B hero/props.py -> hero/props.png и hero/props.json
Запись та же, что в fx/fx.json: размер, точка опоры, кадры. Точка (0, 0) рисунка — земля под предметом."""
import sys, json, math, random
from pathlib import Path
A_ = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(A_ / q) for q in ("hero", "merchant", "folk", "archer", "skeleton", "sorcerer", "beast", "")]
import numpy as np
from PIL import Image
from gearkit import *
from gearkit import _at
from kit import Art, M, INK, ramp, d, N, OX, OY
M.update(turf=ramp('22362c', '35523c', '4f7450', '6f9a5c', 'a2c878'), earth=ramp('24171a', '3f2a22', '5f4430', '7f5f40', 'aa8458'), bark=ramp('1c1418', '33241e', '4c3626', '6a4c32', '8e6c48'))
P, SPEC = {}, {}
def pic(name, fps=8, n=1, alpha=1.):
    def deco(fn):
        out = []
        for i in range(n):
            a = Art(); a.use('body')
            with a.at(31, 60): fn(a, i, i / n)
            im = a.compose()
            if alpha < 1: q = np.array(im); q[..., 3] = (q[..., 3] * alpha).astype(np.uint8); im = Image.fromarray(q)
            out.append(im)
        P[name] = out; SPEC[name] = fps; return fn
    return deco
def hexa(r, y=0, x=0): return [v for i in range(6) for v in (x + math.cos(math.pi / 3 * i + math.pi / 6) * r, y + math.sin(math.pi / 3 * i + math.pi / 6) * r)]
def grass(a, r, y, seed, k=1.):
    """трава, камешки и цветы на верхней грани"""
    g = random.Random(seed)
    def spot(m=.8):
        while True:
            u, v = g.uniform(-r, r) * .84, g.uniform(-r, r)
            if abs(u) < r * .86 * m and abs(v) < (r - abs(u) * .577) * m: return u, y + v
    for _ in range(int(5 * k)): u, v = spot(.72); w = g.uniform(4, 9); a.S('turf', u - w, v, u, v - w * .4, u + w, v, u, v + w * .45, vol=0, ink=False, lift=g.choice((-1, 1)) if _ % 2 else 1)
    if seed % 4 == 1: u, v = spot(.5); a.S('earth', u - 8, v, u - 2, v - 4, u + 7, v - 1, u + 2, v + 4, vol=0, ink=False, lift=1); a.S('earth', u - 5, v + .6, u, v - 2, u + 4, v, u, v + 2.4, vol=0, ink=False)
    for _ in range(int(16 * k)):
        u, v = spot(); q = g.choice((3, 3, 4)); a.tone('turf', q, u, v, u + 2, v - 1); a.tone('turf', q, u, v - 1, u + 2, v - 2); a.tone('turf', 1, u + 1, v, u - 1, v)
    for _ in range(int(2 * k) + (seed % 3 == 0)): u, v = spot(.7); a.E('hstone', u, v, g.uniform(1.4, 2.8), g.uniform(1.2, 1.9), vol=1)
    if seed % 3 == 2:
        for _ in range(3): u, v = spot(.7); c = ('white', 'gold', 'red')[seed % 5 % 3]; a.tone(c, 3, u - 1, v, u + 1, v, u, v - 1, u, v + 1); a.tone('gold', 4, u, v)
for s in range(8):
    @pic('hex%d' % s)
    def tile(a, i, t, s=s):
        r = 35.9; q = hexa(r); a.P('turf', *q, vol=0, ink=False); a.P('turf', *hexa(r - 1.6), vol=0, ink=False, lift=0)
        for j in range(6): z = q[2 * j:2 * j + 2] + (q + q)[2 * j + 2:2 * j + 4]; a.l('turf', 1, 1.7, *z)
        for j in (3, 4): z = [v * .955 for v in q[2 * j:2 * j + 2] + (q + q)[2 * j + 2:2 * j + 4]]; a.l('turf', 3, 1, *z)
        grass(a, r, 0, s)
def chunk(a, r, deep, seed=3):
    """вырванный кусок земли: трава сверху, под ней слои, корни и камни"""
    g = random.Random(seed); top = -deep - r * .55
    for x, L in ((-.45, 10), (-.1, 15), (.3, 11), (.5, 6)): x *= r; y = top + r * .55 + deep * .82; a.L('bark', 1.8, x, y - 3, x + g.uniform(-2, 2), y + L * r / 50, x + g.uniform(-5, 5), y + L * r / 30, vol=0)
    lay = ['earth', 'earth', 'bark', 'earth', 'earth', 'bark']; n = 18
    low = [(math.cos(math.pi / 3 * j + math.pi / 6), math.sin(math.pi / 3 * j + math.pi / 6)) for j in range(6)]
    for i in range(n, 0, -1): k = i / n; rr = r * (1 - .34 * k ** 2.4); a.P(lay[min(5, int(k * 5.4))], *[v for x, y in low for v in (x * rr + math.sin(i * 1.9 + x * 5) * 1.1, top + y * rr * (1 - .25 * k) + deep * k)], vol=0, ink=i == n, lift=1 if i % 5 == 0 else 0)
    for x, y, w in ((-.55, .62, 3.6), (.25, .95, 4.6), (.62, .5, 3), (-.1, .72, 2.6)): a.E('hstone', x * r, top + r * y + deep * .4, w * r / 30, w * r / 38, vol=1)
    q = hexa(r, top); a.P('turf', *q, vol=0); grass(a, r, top, seed, r / 36)
    for j in range(6): z = q[2 * j:2 * j + 2] + (q + q)[2 * j + 2:2 * j + 4]; a.l('turf', 4 if j in (3, 4) else 3, 1.2, *z)
    for j in range(9): x = r * .8 * math.sin(j * 2.1); y = top + r * .9 - abs(x) * .5; a.l('turf', 2 + j % 2, 1.4, x, y, x + 1, y + 3 + j % 3)
@pic('chunk')
def _(a, i, t): chunk(a, 28, 40, 5)
@pic('clod')
def _(a, i, t): chunk(a, 15.5, 22, 8)
@pic('pit')
def _(a, i, t):
    a.P('earth', *hexa(33), vol=0, lift=1); a.P('bark', *hexa(30.5, 1), vol=0, ink=False, lift=-1); a.P(INK, *hexa(25, 5), vol=0, ink=False)
    for x, y in ((-22, -10), (-9, -20), (8, -21), (21, -9), (-24, 4), (24, 6)): a.L('bark', 1.6, x, y, x * .86, y + 7, vol=0, ink=False, lift=1); a.E('hstone', x * .95, y - 2, 2, 1.5, vol=1)
@pic('pit_s')
def _(a, i, t): a.S('earth', -18, 0, -9, -11, 8, -12, 18, -1, 10, 9, -8, 10, vol=0, lift=1); a.S(INK, -13, 1, -6, -7, 6, -8, 13, 0, 7, 6, -6, 7, vol=0, ink=False); [a.E('hstone', x, y, 2, 1.5, vol=1) for x, y in ((-16, 3), (15, -5), (6, 9))]
@pic('boulder')
def _(a, i, t):
    a.P('hstone', -25, 0, -27, -13, -19, -29, -4, -36, 12, -33, 24, -20, 26, -4, 18, 4, -12, 5, vol=4); a.P('hstone', -19, -29, -4, -36, 12, -33, 6, -24, -10, -21, vol=2, ink=False, lift=1); a.l('hstone', 0, 1.6, 6, -24, 9, -12, 3, -5, 7, 3); a.l('hstone', 0, 1.6, -10, -21, -15, -10, -11, -2); a.l('hstone', 4, 1.2, 8, -22, 11, -12)
    a.S('moss', -23, -18, -16, -29, -8, -27, -14, -20, -20, -13, vol=1, ink=False); a.S('turf', -29, 4, -16, -1, 0, 5, 18, 1, 30, 5, 10, 8, -16, 8, vol=1, ink=False); a.gem('viol', 15, -12, 2.4)
@pic('mount')
def _(a, i, t):
    a.P('hstone', -46, 0, -37, -22, -27, -40, -17, -70, -6, -84, 3, -92, 14, -70, 24, -52, 35, -24, 47, 0, 24, 12, -20, 12, vol=5); a.P('hstone', 3, -92, 14, -70, 24, -52, 35, -24, 47, 0, 24, 12, 12, -20, 6, -50, vol=2, ink=False, lift=-1)
    a.P('white', -17, -70, -6, -84, 3, -92, 14, -70, 19, -61, 11, -56, 6, -64, 0, -54, -7, -64, -13, -57, -21, -61, vol=2); [a.l('hstone', 0, 1.7, *z) for z in ((-20, -40, -14, -22, -22, -6), (4, -44, 0, -24, 8, -6), (24, -34, 20, -16, 28, -2))]
    [a.P('emer', x - 4, y, x, y - 11, x + 4, y, vol=1) for x, y in ((-33, -8), (-26, 0), (30, -4), (-12, 6), (17, 4))]
@pic('stonewall')
def _(a, i, t):
    for x, h, w in ((-24, 36, 12), (22, 40, 12), (-9, 50, 13), (9, 45, 12)): a.P('hstone', x - w * .8, 4, x - w * .9, -h * .6, x - w * .3, -h, x + w * .5, -h * .9, x + w * .9, -h * .5, x + w * .8, 5, vol=3); a.l('hstone', 0, 1.4, x, -h * .8, x + 2, -h * .4, x - 3, -h * .1); a.l('hstone', 4, 1.1, x - w * .5, -h * .7, x - w * .55, -h * .3)
    a.S('turf', -33, 6, -18, 0, 0, 5, 18, 1, 33, 6, 10, 10, -14, 10, vol=1); [a.S('moss', x, y, x + 5, y - 3, x + 8, y + 1, x + 3, y + 4, vol=0, ink=False, lift=1) for x, y in ((-14, -45), (14, -36), (-30, -22))]
@pic('bonewall')
def _(a, i, t):
    for x, h, q in ((-25, 34, -8), (-13, 48, -3), (0, 54, 0), (13, 47, 4), (25, 35, 9)): a.S('bone', x - 4, 4, x - 3.4 + q * .4, -h * .5, x - 1.6 + q, -h, x + 2 + q, -h - 3, x + 4.4 + q * .5, -h * .5, x + 4, 4, vol=2)
    a.L('bone', 4, -31, -16, -10, -21, 12, -20, 31, -14, vol=1); a.L('bone', 3.4, -27, -30, 0, -35, 27, -29, vol=1)
    for x, y, s in ((-14, -5, 1.5), (3, -8, 1.8), (19, -4, 1.4)): smallskull(a, x, y, s, x * .6, 'bone', 'soul')
@pic('spike', 14, 5)
def _(a, i, t):
    k = (.25, .6, 1.08, 1., 1.)[i]
    for x, h, y in ((-17, 26, -5), (15, 30, -6), (0, 46, -3), (-9, 32, 4), (10, 28, 5)): a.P('hstone', x - 6, y, x + x * .25 - 1, y - h * k, x + 6, y, vol=2); a.l('hstone', 4, 1.2, x - 2.6, y - 3, x + x * .22 - 1.4, y - h * k * .86)
    [a.E('earth', x, y, 3, 2, vol=1) for x, y in ((-23, 2), (22, 3), (-3, 8), (6, 9), (-14, 8))]
def flagp(m, trim, sign, col, L, w):
    def f(a, i, t):
        q = lambda x: 2.6 * math.sin(t * math.tau + x * .16) * x / w; a.E('hstone', 0, 0, 7, 3, vol=1); a.L('wood', 3.4, 0, 2, 0, -L, vol=1); a.P(trim, 0, -L - 11, 4, -L - 3, 0, -L + 2, -4, -L - 3, vol=1); a.L(trim, 2.8, -3, -L + 4, w + 2, -L + 3, vol=1); xs = [w * j / 5 for j in range(6)]; h = L * .56
        a.P(m, *[v for x in xs for v in (x + 1, -L + 6 + q(x) * .3)], *[v for j, x in reversed(list(enumerate(xs))) for v in (x + 1, -L + 6 + h + q(x) + (0 if j % 2 else -5))], vol=3); a.l(trim, 3, 1.6, *[v for x in xs for v in (x + 1, -L + 9 + q(x) * .4)])
        with a.at(w * .5 + 1, -L + 6 + h * .48 + q(w * .5) * .6, 0, w / 24): emblem(a, sign, col)
    return f
pic('flag', 7, 6)(flagp('blue', 'gold', 'cross', 'white', 62, 24)); pic('flagbig', 7, 6)(flagp('navy', 'gold', 'sun', 'gold', 84, 34))
@pic('portal', 9, 6)
def _(a, i, t):
    a.E('viol', 0, 2, 20, 6, vol=0, ink=False, lift=-1); a.E('gold', 0, -30, 19, 31, vol=2); a.E('viol', 0, -30, 15.6, 27.4, vol=0, lift=-1); a.E('dusk', 0, -30, 12, 23, vol=0, ink=False, lift=-1)
    for j in range(4): q = t * 360 + j * 90; pts = [v for k in range(9) for v in ((3 + k * 1.35) * d(q + k * 24)[0], -30 + (4 + k * 2.5) * d(q + k * 24)[1])]; a.l('viol', 3 if j % 2 else 4, 1.8, *pts)
    [a.gem('aqua', 19 * d(z)[0], -30 + 31 * d(z)[1], 2.2) for z in (0, 90, 180, 270)]
@pic('web', 6, 4)
def _(a, i, t):
    for j in range(8): u, v = d(j * 45 + 12); a.l('white', 3, 1.3, 0, 0, u * 31, v * 25)
    for k in (9, 17, 25, 31): a.l('white' if (k + i) % 2 else 'ice', 4, 1.3, *[v for j in range(9) for v in (d(j * 45 + 12)[0] * k, d(j * 45 + 12)[1] * k * .8)])
    [a.star(d(j * 97 + i * 40)[0] * 20, d(j * 97 + i * 40)[1] * 15, 'glow', 1) for j in range(4)]
@pic('iceblock', alpha=.72)
def _(a, i, t): a.P('ice', -20, 4, -24, -18, -18, -44, -5, -60, 9, -57, 21, -42, 24, -14, 19, 5, vol=5); a.P('ice', -5, -60, 9, -57, 5, -40, -9, -38, vol=1, ink=False, lift=1); [a.l('white', 4, 1.8, *z) for z in ((-16, -40, -19, -20), (-11, -44, -13, -32), (14, -36, 17, -18), (5, -36, 8, -8, 3, 2))]
@pic('phoenix', 12, 6)
def _(a, i, t):
    w = math.sin(t * math.tau); y = -26
    for k in (.8, 1): a.S('flame' if k == 1 else 'red', -4, y - 2, -14 * k, y - 16 - 18 * w * k, -34 * k, y - 22 - 22 * w * k, -26 * k, y - 8 - 10 * w, -38 * k, y - 6 - 12 * w * k, -20, y + 2, vol=2); a.S('flame' if k == 1 else 'gold', 4, y - 2, 6 * k, y - 18 - 18 * w * k, -8 * k, y - 34 - 16 * w * k, -2, y - 14, -14, y - 12 - 8 * w, -4, y + 2, vol=2)
    a.S('red', -8, y + 1, -26, y + 6 + w, -44, y + 2 - 2 * w, -30, y + 9, -46, y + 12 - w, -20, y + 11, vol=1); a.S('gold', -12, y + 4, 2, y - 5, 16, y - 7, 26, y - 9, 30, y - 5, 22, y + 1, 10, y + 7, -4, y + 8, vol=3); a.P('dgold', 28, y - 8, 37, y - 5, 28, y - 3, vol=1); a.P('red', 20, y - 8, 15, y - 17, 24, y - 10, vol=1); a.tone(INK, 0, 25, y - 7, 25, y - 6)
@pic('skullfly', 9, 4)
def _(a, i, t):
    [a.E('soul', -12 - j * 7, -14 + 3 * math.sin(t * math.tau + j), 7 - j * 1.6, 5.4 - j * 1.2, vol=1, ink=False, lift=-(j > 1)) for j in (3, 2, 1, 0)]; smallskull(a, 0, -14, 2.3, 8, 'bone', 'soul'); a.P(K, 1, -5, 11, -7, 10, -2 + 3 * (i % 2), 3, -1 + 3 * (i % 2), vol=0, ink=False); a.L('bone', 2.6, 1, 0 + 3 * (i % 2), 10, -2 + 3 * (i % 2), vol=1)
@pic('mark', 7, 6)
def _(a, i, t):
    y = -20 + 2 * math.sin(t * math.tau); a.S('blood', 0, y - 15, 11, y, 7, y + 9, 0, y + 12, -7, y + 9, -11, y, vol=3); a.S(K, 0, y - 8, 6, y + 1, 0, y + 8, -6, y + 1, vol=0, ink=False); a.S('ruby', -4.6, y + 1, 0, y - 2, 4.6, y + 1, 0, y + 4, vol=0, ink=False, lift=1); a.tone(K, 0, 0, y, 0, y + 1); [a.S('blood', x, y + 11, x + 1.8, y + 15 + (i + j) % 3 * 2, x, y + 18 + (i + j) % 3 * 2, x - 1.8, y + 15, vol=0) for j, x in enumerate((-5, 1, 6))]
@pic('hourglass', 7, 6)
def _(a, i, t): _at(a, None, None, 0, -20, lambda a, p, u: __import__('looks_time').hourglass(a, 0, 0, 1.7, 1 - t, 0, 'gold'))
@pic('dome', 7, 6, .5)
def _(a, i, t):
    a.S('glow', -27, 4, -29, -22, -18, -52, 0, -62, 18, -52, 29, -22, 27, 4, 0, 11, vol=4, lift=-1); [a.l('white', 4, 1.6, -29 + 58 * ((j / 5 + t / 5) % 1), -20, -14 + 28 * ((j / 5 + t / 5) % 1), -56) for j in range(5)]
@pic('kiteglow')
def _(a, i, t):
    with a.at(0, -24): a.S('gold', -16, -18, 0, -22, 16, -18, 15, 3, 0, 21, -15, 3, vol=2); a.S('blue', -12.6, -15, 0, -18.6, 12.6, -15, 11.8, 2, 0, 16.6, -11.8, 2, vol=3); emblem(a, 'cross', 'white')
@pic('wavefront', 10, 6)
def _(a, i, t):
    s = math.sin(t * math.tau) * 2; a.S('sea', -28, 6, -24, -24 + s, -8, -46 - s, 12, -48, 24, -38 + s, 26, -28, 16, -34, 10, -26, 16, -8, 30, 6, 0, 11, vol=4); a.l('white', 4, 3, -22, -26 + s, -8, -45 - s, 12, -47, 24, -37 + s, 25, -30); [a.l('sea', 4, 1.6, x, 4, x + 2, -10, x + 9, -24) for x in (-18, -8, 2)]; [a.E('white', x + 3 * math.sin(i + x), y, 2.6, 2, vol=0, lift=1) for x, y in ((-24, 5), (-10, 8), (8, 9), (22, 6), (26, -24), (20, -20))]
@pic('ghosthand', 8, 4)
def _(a, i, t):
    k = (.5, .8, 1, 1)[i]
    for x, q in ((-13, -9), (12, 10), (0, 0)):
        with a.at(x, 4, q, .9, k): a.L('soul', 5, 0, 0, 0, -26, vol=1); a.E('soul', 0, -28, 5, 4.6, vol=1); [a.L('soul', 2.2, z, -30, z * 1.8, -39 + abs(z) * .7, vol=1) for z in (-4, -1.4, 1.4, 4)]
@pic('rootring', 8, 4)
def _(a, i, t): [a.L('silver' if j % 2 else 'grey', 3.2, 24 * d(j * 30)[0], -9 + 9 * d(j * 30)[1], 24 * d(j * 30 + 18)[0], -9 + 9 * d(j * 30 + 18)[1], vol=1) for j in range(12) if d(j * 30)[1] > -.3 or i % 2]
def bigchain(a, x0, y0, x1, y1, m='silver', n=9):
    for j in range(n): x, y = x0 + (x1 - x0) * j / (n - 1), y0 + (y1 - y0) * j / (n - 1); (a.E(m, x, y, 4.4, 3, vol=1), a.E(K, x, y, 1.8, 1.1, vol=0, ink=False)) if j % 2 else a.L(m, 3, x - 2, y - 1, x + 2, y + 1, vol=1)
@pic('bound', 10, 6)
def _(a, i, t):
    n = min(3, i)
    for k, (y, w) in enumerate(((-12, 20), (-26, 19), (-39, 15))):
        if k <= n: bigchain(a, -w, y + 4, 0, y + 7, n=6); bigchain(a, 0, y + 7, w, y + 2, n=6)
    if i > 2: a.S('hiron', -7, -27, 7, -27, 7, -15, -7, -15, vol=2); a.L('hiron', 3, -4, -27, -4, -33, 4, -33, 4, -27, vol=1); a.E('gold', 0, -21, 1.8, 2.2, vol=0, ink=False)
@pic('shackleball')
def _(a, i, t): a.E('hiron', 0, -12, 13, 13, vol=4); a.L('hiron', 3, -5, -24, 0, -30, 5, -24, vol=1); [a.P('hiron', 13 * d(q)[0] - 3 * d(q)[1], -12 + 13 * d(q)[1] + 3 * d(q)[0], 20 * d(q)[0], -12 + 20 * d(q)[1], 13 * d(q)[0] + 3 * d(q)[1], -12 + 13 * d(q)[1] - 3 * d(q)[0], vol=1) for q in range(0, 360, 60)]
@pic('bat', 14, 4)
def _(a, i, t): w = (-9, -2, 7, -2)[i]; [a.S('blood', 0, -12, k * 7, -18 + w * .5, k * 17, -13 + w, k * 12, -9 + w * .6, k * 7, -11, k * 4, -6, vol=1) for k in (-1, 1)]; a.E('blood', 0, -11, 4, 4.6, vol=2); [a.P('blood', k * 1, -15, k * 3.4, -20, k * 4.4, -13, vol=0) for k in (-1, 1)]; a.tone('ruby', 4, -2, -13, 1, -13)
@pic('star')
def _(a, i, t): a.P('gold', *[v for j in range(10) for v in ((11 if j % 2 == 0 else 4.6) * d(j * 36)[0], -12 + (11 if j % 2 == 0 else 4.6) * d(j * 36)[1])], vol=1); a.E('white', 0, -12, 3, 3, vol=0, ink=False)
@pic('moonbig')
def _(a, i, t): a.E('pearl', 0, -22, 21, 21, vol=5); [a.E('pearl', x, y, r, r * .9, vol=0, ink=False, lift=-1) for x, y, r in ((-7, -28, 4), (6, -19, 5.4), (-5, -11, 3), (9, -32, 2.4))]; a.E('white', -8, -34, 4, 3, vol=0, ink=False)
@pic('gravecross')
def _(a, i, t): a.S('earth', -18, 5, -12, -2, 0, -4, 12, -2, 18, 5, 0, 8, vol=2); a.P('hstone', -9, 0, -9, -24, 0, -32, 9, -24, 9, 0, vol=3); a.L('hstone', 2.2, 0, -25, 0, -9, vol=0, ink=False, lift=-2); a.L('hstone', 2.2, -4, -20, 4, -20, vol=0, ink=False, lift=-2)
@pic('bloodorb', 9, 4)
def _(a, i, t): [a.E('blood', -9 - 7 * j, -12 + 2 * math.sin(t * math.tau + j), 5 - j, 4 - j, vol=1) for j in (2, 1, 0)]; a.E('blood', 0, -12, 8, 8, vol=3); a.E('ruby', 1, -13, 4, 4, vol=1, ink=False); a.tone('white', 4, -3, -16, -2, -16)
@pic('icelance')
def _(a, i, t): a.P('ice', 26, -12, 6, -18, -16, -14, -22, -12, -16, -9, 6, -6, vol=2); a.l('white', 4, 1.6, -12, -13, 20, -13); [a.P('ice', x, -12, x - 9, -12 + 9 * k, x + 5, -12 + 3 * k, vol=1) for x, k in ((-8, -1), (-8, 1))]
@pic('gravity', 10, 6)
def _(a, i, t): a.E('dusk', 0, -22, 13, 13, vol=0, lift=-1); a.E(INK, 0, -22, 9, 9, vol=0, ink=False); [ring(a, 0, -22, 19 + j * 5, 6 + j * 2.4, 'viol', 3 + j % 2, 1.8, (int(t * 360 + j * 150), int(t * 360 + j * 150 + 240))) for j in range(3)]; ring(a, 0, -22, 13, 13, 'viol', 4, 1.4)
@pic('stonefist', 9, 4)
def _(a, i, t):
    k = (.45, .8, 1, 1)[i]; y = -46 * k
    a.P('clay', -9, 5, -10, y + 14, 10, y + 14, 9, 5, vol=3); a.P('hstone', -12, y + 17, -14, y + 1, -9, y - 9, 8, y - 10, 14, y - 3, 13, y + 15, 2, y + 19, vol=5)
    for x in (-8, -2.4, 3.2, 8.8): a.P('hstone', x - 2.7, y - 1, x - 2.7, y - 9, x + 2.6, y - 9, x + 2.6, y - 1, vol=2)
    a.P('hstone', -14, y + 9, -6, y + 3, 4, y + 5, 3, y + 10, -8, y + 12, vol=2); a.l('amber', 4, 1.6, -6, y + 17, -2, y + 24, 3, y + 27); a.l('amber', 3, 1.4, 6, 0, 3, -8); [a.E('clay', x, 5, 5, 3.4, vol=2) for x in (-13, -4, 6, 14)]
@pic('terror', 9, 4)
def _(a, i, t):
    k = 3 * math.sin(t * math.tau); a.S('dusk', -30, 6, -33, -24, -24, -48 - k, 0, -58 - k, 24, -48 - k, 33, -24, 30, 6, 18, -2, 10, 8, 0, 0, -10, 8, -18, -2, vol=3, lift=-1)
    for x in (-1, 1): a.P(K, x * 5, -32, x * 20, -42, x * 21, -29, x * 11, -25, vol=0, ink=False); a.P('ruby', x * 8, -32, x * 18, -38, x * 17, -31, x * 11, -28, vol=1, ink=False); a.tone('glow', 4, x * 13, -33, x * 14, -33)
    a.S(K, -17, -19, 0, -23, 17, -19, 12, -4, 0, 0, -12, -4, vol=0, ink=False); [a.P('bone', x - 2.4, -20 - (abs(x) < 9), x + 2.4, -20 - (abs(x) < 9), x, -11, vol=1) for x in (-12, -6, 0, 6, 12)]; [a.P('bone', x - 2, -4, x + 2, -4, x, -10, vol=1) for x in (-8, -2.7, 2.7, 8)]
@pic('icehead', 9, 4)
def _(a, i, t):
    with a.at(0, -26, 0, 2.5): a.S('frost', -9.4, -1, -8.4, -8, -3, -12.4, 4, -12, 8.6, -7.4, 9, -.6, 6, 3.6, 5.4, 6, -4.6, 6.4, -5.6, 3.4, vol=4); [(a.E(K, x, -2.6, 2.8, 3, vol=0, ink=False), a.E('ice', x, -2.6, 1.6 + .2 * (i % 2), 1.8, vol=0, ink=False, lift=1)) for x in (-3.8, 3.8)]; a.P(K, -1.2, 2.6, 0, -.4, 1.2, 2.6, vol=0, ink=False); a.P(K, -4, 4, 4, 4, 3, 7 + (i % 2), -3, 7 + (i % 2), vol=0, ink=False); [a.P('ice', x - 1.8, -11, x, y, x + 1.8, -11, vol=1) for x, y in ((-5, -17), (0, -20), (5, -17))]
@pic('voidball', 10, 6)
def _(a, i, t):
    a.E('viol', 0, -26, 29, 29, vol=0, lift=-1); a.E('dusk', 0, -26, 26.5, 26.5, vol=0, ink=False, lift=-1); a.E(INK, 3, -23, 21, 21, vol=0, ink=False)
    for j in range(13): u, w = d(j * 137 + t * 60); r = 5 + j * 1.55; a.star(u * r, -26 + w * r, ('glow', 'viol', 'aqua')[j % 3], 1 + (j + i) % 3 // 2)
    ring(a, 0, -26, 28, 28, 'viol', 4, 1.6, (int(t * 360), int(t * 360 + 120)))
@pic('darkhand', 9, 4)
def _(a, i, t):
    k = (.4, .75, 1, 1)[i]
    for x, q in ((-19, 12), (19, -12)):
        with a.at(x, 6, q, 1, k): a.L('dusk', 8, 0, 0, 0, -28, vol=2, lift=-1); a.E('dusk', 0, -32, 8, 7, vol=2, lift=-1); [(a.L('dusk', 3.4, z, -36, z * 1.7 - q * .3, -48 + abs(z) * .6, vol=1, lift=-1), a.P('viol', z * 1.7 - q * .3 - 1.6, -47 + abs(z) * .6, z * 1.7 - q * .5, -54 + abs(z) * .6, z * 1.7 - q * .3 + 1.6, -47 + abs(z) * .6, vol=0, ink=False, lift=1)) for z in (-6, -2, 2, 6)]
def main(part=''):
    """part — картинки одной ветки: файл props_<part>.py зовёт main('<part>') и пишет props_<part>.png/json, общий лист не трогает"""
    here = Path(__file__).resolve().parent; items = []; name = 'props' + ('_' + part if part else '')
    for n, l in P.items():
        q = np.max([np.array(im)[..., 3] for im in l], 0) > 0; ys, xs = np.where(q); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        assert x0 > 0 and y0 > 0 and x1 < N and y1 < N, (n, x0, x1, y0, y1); items.append((n, [im.crop((x0, y0, x1, y1)) for im in l], x1 - x0, y1 - y0, OX + 31 - x0, OY + 60 - y0))
    items.sort(key=lambda z: -z[3]); W = 1024; x = y = h = 0; S = {}; put = []
    for n, l, w, hh, ax, ay in items:
        at = []
        for im in l:
            if x + w > W: x = 0; y += h + 1; h = 0
            put.append((im, x, y)); at.append([int(x), int(y)]); x += w + 1; h = max(h, hh)
        S[n] = dict(w=int(w), h=int(hh), x=int(ax), y=int(ay), fps=SPEC[n], at=at, p=name if part else 1)
    im = Image.new('RGBA', (W, int(y + h + 1))); [im.paste(a, (int(x), int(y))) for a, x, y in put]; im.save(here / (name + '.png')); (here / (name + '.json')).write_text(json.dumps(S), encoding='utf8'); print(im.size, len(S))
if __name__ == '__main__': main()
