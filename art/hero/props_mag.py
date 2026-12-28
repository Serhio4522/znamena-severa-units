"""Картинки способностей и критов ветки «Маг» (кроме магов времени): python -B hero/props_mag.py -> props_mag.png и props_mag.json
Имена с mag_. Точка (0, 0) — земля под предметом, у летящих вещей — их середина."""
import props
from props import *
from props import K
P.clear(); SPEC.clear()
TAU = math.tau
def cut(a, x, y, rx, ry): a.img[a._poly([(x + rx * math.cos(q * TAU / 28), y + ry * math.sin(q * TAU / 28)) for q in range(28)])] = 0
def sn(t, k=0.): return math.sin(t * TAU + k)
def blob(n, f): return [v for i in range(n) for v in f(i, i / n * TAU)]

def smooth_(q):
    out = []
    for i in range(len(q) - 1):
        p0, p1, p2, p3 = q[max(0, i - 1)], q[i], q[i + 1], q[min(len(q) - 1, i + 2)]
        for j in range(4): t = j / 4; out.append((tuple(.5 * (2 * b + (c - a_) * t + (2 * a_ - 5 * b + 4 * c - e) * t * t + (3 * b - a_ - 3 * c + e) * t ** 3) for a_, b, c, e in zip(p0, p1, p2, p3)), i + t))
    return out + [(q[-1], len(q) - 1.)]
def p_off(s, i, W, k):
    (x, y), r = s[i]; (x0, y0), _ = s[max(0, i - 1)]; (x1, y1), _ = s[min(len(s) - 1, i + 1)]; L = math.hypot(x1 - x0, y1 - y0) or 1; z = int(min(r, len(W) - 1.01)); w = W[z] + (W[z + 1] - W[z]) * (r - z); return x - (y1 - y0) / L * w * k, y + (x1 - x0) / L * w * k


# ================================================================== врата
def gate(a, t, k, m, deep, gemm, spark, jag=2.):
    """разрыв в воздухе: рваный светящийся край, внутри ночь и воронка. k — насколько открыт"""
    w, h = 21 * k, 36 * min(1, .35 + k * .65); y = -37
    a.S(m, -20 * k, 3, 0, -1, 20 * k, 3, 0, 7, vol=0, ink=False, lift=-1); a.S(m, -12 * k, 3, 0, 1, 12 * k, 3, 0, 5, vol=0, ink=False)
    e = lambda q, i: 1 + (jag / 22) * (1 if i % 2 else -1) * (1 + .5 * math.sin(i * 2.3 + t * TAU))
    a.P(m, *blob(22, lambda i, q: (math.sin(q) * (w + 1.5) * e(q, i), y - math.cos(q) * (h + 1) * (1 + (e(q, i) - 1) * .55))), vol=2)
    a.E(m, 0, y, w * .84, h * .87, vol=0, ink=False, lift=2); a.E(deep, 0, y, w * .72, h * .8, vol=0, ink=False, lift=-1); a.E(deep, w * .06, y + 1, w * .58, h * .68, vol=0, ink=False, lift=-2)
    if k > .5:
        for j in range(3): a.l(m, 2 if j else 3, 1.8, *[v for n in range(9) for v in ((2 + n * 1.35) * k * d(t * 120 + j * 120 + n * 21)[0], y + (3 + n * 2.75) * d(t * 120 + j * 120 + n * 21)[1])])
        for j in range(5): u, v = d(j * 73 + 20); a.tone(spark, 4 if (j + int(t * 6)) % 3 else 3, u * 9 * k, y + v * (12 + j * 3))
        a.E('glow', 0, y, 2, 2.6, vol=0, ink=False, lift=2)
    for q, r in ((-52, 1.1), (58, 1.14), (128, 1.1), (-124, 1.16)):
        x, z = math.sin(math.radians(q)) * (w + 5) * r, y - math.cos(math.radians(q)) * (h + 2) * r * .92 + 1.2 * sn(t, q); a.P(gemm, x, z - 4, x + 2.6, z, x, z + 4, x - 2.6, z, vol=1)
@pic('mag_gate', 9, 6)
def _(a, i, t): gate(a, t, 1, 'viol', 'dusk', 'silver', 'aqua')
@pic('mag_gateo', 14, 4)
def _(a, i, t): gate(a, t * .5, (.12, .36, .68, .92)[i], 'viol', 'dusk', 'silver', 'aqua')
def hole(a, t, k, m, deep, spark):
    """врата, лежащие на земле: край, стенки вниз, звёзды в глубине"""
    w, h = 33 * k, 20 * k
    a.P(m, *blob(20, lambda i, q: (math.sin(q) * w * (1.05 + .05 * (i % 2)), math.cos(q) * h * (1.05 + .07 * (i % 2)))), vol=1); a.E(m, 0, 0, w * .92, h * .9, vol=0, ink=False, lift=2); a.E(deep, 0, .6, w * .84, h * .8, vol=0, ink=False); a.E(deep, 0, 2.4 * k, w * .74, h * .66, vol=0, ink=False, lift=-1); a.E(K, 0, 4 * k, w * .6, h * .48, vol=0, ink=False)
    if k > .6: [a.l(m, 1 + j % 2, 1.5, *[v for n in range(7) for v in (w * (.74 - .07 * n) * d(t * 180 + j * 180 + n * 22)[0], 3 + h * (.68 - .08 * n) * d(t * 180 + j * 180 + n * 22)[1])]) for j in range(2)]; [a.tone(spark, 4, 14 * d(j * 71)[0], 4 + 6 * d(j * 71)[1]) for j in range(5)]
@pic('mag_hole', 9, 6)
def _(a, i, t): hole(a, t, 1, 'viol', 'dusk', 'aqua')
@pic('mag_holeo', 14, 3)
def _(a, i, t): hole(a, 0, (.25, .55, .85)[i], 'viol', 'dusk', 'aqua')
@pic('mag_dgate', 8, 4)
def _(a, i, t):
    """дверь на тот свет: арка из костей с черепом, внутри зелёная мгла"""
    a.S('soul', -26, 6, 0, 0, 26, 6, 0, 10, vol=0, ink=False, lift=-1); a.P('black', -17, 4, -17, -46, -9, -58, 9, -58, 17, -46, 17, 4, vol=0, lift=-1); a.P('ecto', -14, 4, -14, -44, -7, -54, 7, -54, 14, -44, 14, 4, vol=0, ink=False, lift=-1)
    for j in range(4): x = -9 + j * 6; a.S('soul', x - 3, 4, x - 2 + 2 * sn(t, j), -14 - 7 * (j % 2), x + 1 + 2 * sn(t, j + 1), -30 - 8 * ((j + i) % 2), x + 3, -12, x + 4, 4, vol=1, ink=False, lift=-(j % 2))
    for s in (-1, 1):
        for j in range(5): y = 2 - j * 11; a.L('bone', 5, s * 18.5, y, s * 18.5, y - 7, vol=1); a.E('bone', s * 18.5, y - 9, 3.6, 2.6, vol=1)
        a.L('bone', 5, s * 17.5, -51, s * 9, -62, vol=1); a.P('bone', s * 19, -48, s * 29, -57, s * 22, -44, vol=1)
    smallskull(a, 0, -62, 2.1, 0, 'bone', 'soul')
@pic('mag_bolt', 12, 3)
def _(a, i, t): a.P('viol', 17, 0, 6, -5, -8, -3, -20 - 3 * (i == 1), 0, -8, 3, 6, 5, vol=2); a.P('glow', 13, 0, 5, -2.4, -4, 0, 5, 2.4, vol=0, ink=False, lift=2); [a.gem('aqua', -12 - 5 * j, (-5, 5)[(i + j) % 2], 1.2) for j in range(2)]
@pic('mag_vhit', 14, 5)
def _(a, i, t):
    r = (9, 20, 27, 31, 33)[i]; n = 9
    if i < 4: a.P('viol', *blob(n * 2, lambda j, q: ((r if j % 2 else r * (.42, .36, .5, .7)[i]) * math.sin(q + .2), (r if j % 2 else r * (.42, .36, .5, .7)[i]) * math.cos(q + .2))), vol=2)
    if i < 2: a.E('glow', 0, 0, r * .34, vol=0, ink=False, lift=2)
    if i in (2, 3): a.P('dusk', *blob(9, lambda j, q: (r * (.5, .74)[i - 2] * (1 + .12 * (j % 2)) * math.sin(q), r * (.5, .74)[i - 2] * (1 + .12 * (j % 2)) * math.cos(q))), vol=0, ink=False, lift=-1)
    if i == 4: [a.gem(('viol', 'aqua')[j % 2], r * d(j * 45)[0], r * d(j * 45)[1], 2) for j in range(8)]

# ================================================================== рука силы, тяготение, разлом пространства
def knuckle(a, m, w, *xy):
    a.L(m, w, *xy, vol=2); a.l(m, 4, 1.4, xy[0] - w * .22, xy[1], *[v - (w * .22 if n % 2 == 0 else 0) for n, v in enumerate(xy[2:4])])
@pic('mag_handb')
def _(a, i, t):
    """ладонь из лилового света: держит врага снизу, четыре пальца за его спиной"""
    for x, h in ((-19, -30), (-8, -41), (4, -43), (15, -36)): knuckle(a, 'purp', 9, x * .8, -2, x, h * .55, x * 1.12 + 2, h); a.E('viol', x * 1.12 + 2, h - 1, 3, 3.4, vol=1, ink=False)
    a.S('purp', -25, -6, -20, 7, -6, 14, 12, 13, 22, 4, 23, -8, 0, -3, vol=3)
@pic('mag_handf')
def _(a, i, t):
    a.S('purp', -26, -7, -22, 8, -7, 16, 12, 15, 23, 5, 24, -8, 12, 0, -10, 1, vol=4); knuckle(a, 'purp', 9, 20, 3, 28, -9, 25, -21); a.E('viol', 25, -23, 3, 3.4, vol=1, ink=False)
    a.S('dusk', -13, 15, -10, 25, 0, 29, 9, 24, 12, 14, 0, 18, vol=2); a.L('silver', 3.4, -13, 17, 0, 21, 13, 16, vol=1); a.gem('aqua', 0, 7, 3)
@pic('mag_well', 11, 6)
def _(a, i, t):
    """чёрная звезда: шар и плоский светящийся диск вокруг, ближняя половина диска спереди"""
    def disk(front):
        for r, m, l in ((29, 'viol', 0), (25, 'viol', 1), (20, 'glow', 1)):
            pts = [(r * math.cos(q), r * .3 * math.sin(q)) for q in [math.pi * n / 20 + (0 if front else math.pi) for n in range(21)]]; a.L(m, 4.4 if r > 21 else 3, *[v for p in pts for v in p], vol=0, ink=r == 29, lift=l)
        for j in range(4):
            q = t * TAU / 4 + j * TAU / 4 + r; s = math.sin(q)
            if (s > 0) == front: x, y = 25 * math.cos(q), 7.5 * s; a.P('white', x - 3, y, x, y - 1.4, x + 3, y, x, y + 1.4, vol=0, ink=False, lift=1)
    with a.at(0, 0, -14): disk(False)
    a.E('viol', 0, 0, 17.4, vol=0, lift=1); a.E('dusk', 0, 0, 15.4, vol=0, ink=False, lift=-1); a.E(K, 1, 1, 13, vol=0, ink=False); a.l('viol', 3, 1.4, -11, -7, -7, -11, -1, -13)
    with a.at(0, 0, -14): disk(True)
@pic('mag_funnel', 10, 6)
def _(a, i, t):
    """земля провалилась воронкой к середине, дёрн и камни сползают вниз"""
    for k, m, l in ((1, 'earth', 1), (.93, 'turf', -1), (.76, 'earth', 0), (.7, 'turf', -2), (.5, 'earth', -1), (.44, 'bark', -1), (.24, K, 0)): a.P(m, *blob(24, lambda j, q: (60 * k * math.sin(q) * (1 + .025 * (j % 3)), 7 * (1 - k) + 38 * k * math.cos(q) * (1 + .03 * (j % 2)))), vol=0, ink=k == 1, lift=l)
    for j in range(9):
        q = j * 40 + 60 * t; k = 1 - ((t + j * .37) % 1) * .75; u, w = d(q); a.E('hstone', 54 * k * u, 7 * (1 - k) + 34 * k * w, 1 + 3 * k, .8 + 2.2 * k, vol=1)
@pic('mag_rip', 13, 7)
def _(a, i, t):
    """шар с куском ночного неба трескается и рассыпается стеклом"""
    n = 9
    if i < 4:
        a.E('viol', 0, 0, 29, vol=0, lift=1 if i else -1); a.E('dusk', 0, 0, 26.5, vol=0, ink=False, lift=-1); a.E(K, 3, 3, 20, vol=0, ink=False); [a.star(21 * d(j * 137)[0] * (j % 4 + 1) / 4, 21 * d(j * 137)[1] * (j % 4 + 1) / 4, ('glow', 'aqua', 'viol')[j % 3], 1) for j in range(9)]
        for j in range((0, 3, 6, 9)[i]):
            u, w = d(j * 40 + 11); p, q = d(j * 40 + 28); z = [0, 0, u * 9, w * 9, p * 17, q * 17, u * 28, w * 28]; a.l(K, 0, 5, *z); a.l('viol', 4, 2.4, *z)
    else:
        for j in range(n):
            u, w = d(j * 40 + 20); r = (13, 23, 31)[i - 4]; s = (13, 10, 6)[i - 4]
            with a.at(u * r, w * r, j * 40 + (i - 4) * 24): a.P('viol', -s * .55, s * .6, 0, -s, s * .6, s * .4, vol=1); a.P('dusk', -s * .3, s * .35, 0, -s * .55, s * .32, s * .2, vol=0, ink=False, lift=-1)
        if i == 4: a.E('glow', 0, 0, 7, vol=0, ink=False, lift=2)

# ================================================================== камни, цепи, трещины
@pic('mag_rock')
def _(a, i, t): a.P('hstone', -12, 3, -11, -6, -4, -11, 5, -10, 12, -3, 11, 6, 3, 11, -7, 9, vol=3); a.P('hstone', -4, -11, 5, -10, 8, -4, 0, -2, -6, -5, vol=0, ink=False, lift=2); a.l('hstone', 0, 1.4, 0, -2, 2, 4, -2, 9); a.l('hstone', 0, 1.2, 2, 4, 8, 5); a.l('viol', 3, 1.2, -8, 1, -5, 4, -6, 7)
@pic('mag_rockc')
def _(a, i, t): a.P('clay', -11, 4, -11, -5, -5, -10, 4, -11, 11, -4, 10, 6, 2, 10, -7, 9, vol=3); a.P('clay', -5, -10, 4, -11, 7, -5, -1, -3, vol=0, ink=False, lift=1); a.l('clay', 0, 1.4, -1, -3, 1, 3, -3, 8); a.S('moss', -9, -6, -4, -11, 2, -11, -2, -7, -7, -3, vol=1, ink=False)
@pic('mag_bould')
def _(a, i, t):
    a.P('hstone', -20, 6, -20, -8, -12, -18, 3, -20, 16, -14, 21, 0, 16, 14, 3, 19, -13, 16, vol=4); a.P('hstone', -12, -18, 3, -20, 11, -12, -1, -6, -14, -9, vol=0, ink=False, lift=1); a.l('hstone', 0, 1.6, -1, -6, 3, 4, -2, 14); a.l('hstone', 0, 1.6, 3, 4, 13, 7); a.l('viol', 3, 1.4, -14, 1, -9, 5, -11, 11); a.S('moss', -18, -8, -12, -18, -3, -20, -7, -13, -14, -6, vol=1, ink=False)
@pic('mag_peak')
def _(a, i, t):
    """вершина горы, сорванная с места: снег, ели, рваный низ"""
    a.P('hstone', -32, -4, -24, -20, -17, -30, -9, -52, 0, -66, 8, -50, 17, -34, 25, -18, 33, -4, 22, 5, 12, 1, 4, 9, -6, 2, -16, 7, -24, 1, vol=5); a.P('hstone', 0, -66, 8, -50, 17, -34, 25, -18, 33, -4, 22, 5, 12, 1, 9, -16, 3, -36, vol=2, ink=False, lift=-1)
    a.P('white', -11, -47, 0, -66, 8, -50, 13, -41, 7, -37, 3, -45, -3, -34, -7, -43, -14, -37, vol=2); [a.l('hstone', 0, 1.6, *z) for z in ((-14, -26, -9, -14, -15, -3), (6, -28, 3, -12, 8, -2))]; [a.P('emer', x - 4, y, x, y - 11, x + 4, y, vol=1) for x, y in ((-22, -5), (-15, 1), (20, -3))]; a.gem('viol', -2, -16, 2.4)
def links(n, m, gem=None):
    @pic(n + '1')
    def _(a, i, t): a.E(m, 0, 0, 7, 4.8, vol=2); a.E(K, 0, 0, 4, 2.2, vol=0, ink=False); a.l(m, 4, 1.2, -4, -3, 3, -3)
    @pic(n + '2')
    def _(a, i, t): a.L(m, 3.6, -5, 0, 5, 0, vol=1); a.l(m, 4, 1.1, -4, -1, 3, -1)
    @pic(n + 'wrap', 12, 4)
    def _(a, i, t):
        """три витка цепи вокруг тела и замок"""
        for k, (y, w) in enumerate(((-9, 21), (-22, 20), (-35, 17))):
            if k > i: continue
            pts = [(w * math.cos(q), y + 5.4 * math.sin(q)) for q in [math.pi * (.02 + .96 * z / 6) for z in range(7)]]
            for j, (x, z) in enumerate(pts):
                q = math.degrees(math.atan2(math.cos(math.pi * j / 6) * 5.4, -math.sin(math.pi * j / 6) * w)) + 180
                with a.at(x, z, q if j not in (0, 6) else 90): (a.E(m, 0, 0, 5, 3.8, vol=1), a.E(K, 0, 0, 2.6, 1.6, vol=0, ink=False)) if j % 2 == 0 else a.L(m, 3, -3, 0, 3, 0, vol=1)
        if i == 3: a.L(m, 3.4, -5, -21, -5, -28, 0, -31, 5, -28, 5, -21, vol=1); a.P(gem or m, -9, -21, 9, -21, 8, -7, 0, -4, -8, -7, vol=3); a.E(K, 0, -15, 2.4, 2.4, vol=0, ink=False); a.P(K, -1.4, -14, 1.4, -14, 2, -9, -2, -9, vol=0, ink=False)
links('mag_link', 'silver', 'hiron'); links('mag_glink', 'gold', 'hiron'); links('mag_slink', 'soul', 'bone')
@pic('mag_stake')
def _(a, i, t): a.S('earth', -9, 3, -4, -2, 4, -2, 9, 3, 0, 6, vol=2); a.L('hiron', 5, 0, 1, 0, -13, vol=2); a.E('gold', 0, -13, 5, 5, vol=2); a.E(K, 0, -13, 2.2, 2.2, vol=0, ink=False)
def fissure(a, pts, w0, w1=.8):
    """разлом в земле: земля вздыблена светлой кромкой сверху и тёмной снизу, посередине чёрная щель, к концу сходит на нет"""
    n = len(pts); S = [math.hypot(1, 1)] * n; W = [w0 + (w1 - w0) * (i / (n - 1)) ** .8 for i in range(n)]
    def band(k, m, up=0, **o):
        A, B = [], []
        for i, (x, y) in enumerate(pts):
            (x0, y0), (x1, y1) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; L = math.hypot(x1 - x0, y1 - y0) or 1; u, v = (x1 - x0) / L, (y1 - y0) / L; r = W[i] * k; A += [x - v * r, y + u * r * .8 + up]; B = [x + v * r, y - u * r * .8 + up] + B
        a.P(m, *A, *B, **o)
    band(1.75, 'earth', -.8, vol=0, ink=False, lift=2); band(1.75, 'earth', 1.6, vol=0, ink=False, lift=-1); band(1, INK, 0, vol=0, ink=False)
def jag(x, y, q, L, n, amp, rnd):
    """ломаная щель от (x, y) в сторону q (градусы, земля приплюснута)"""
    c, s = math.cos(math.radians(q)), math.sin(math.radians(q)); out = [(x, y)]
    for i in range(1, n + 1): k = i / n; z = (0 if i == n else amp * (1 if i % 2 else -1) * rnd.uniform(.5, 1)); out.append((x + c * L * k - s * z, y + (s * L * k + c * z) * .72))
    return out
@pic('mag_crack', 10, 24)
def _(a, i, t):
    """щель от точки (0, -28) в сторону кадра (кадр — 15 градусов, 0 = вправо): ломаная, с боковыми трещинами"""
    g = random.Random(5); P_ = [(x, y - 28) for x, y in jag(0, 0, i * 15, 66, 6, 4.6, g)]
    for j, s in ((2, 1), (3, -1), (4, 1)): fissure(a, jag(*P_[j], i * 15 + s * 52, 15 - j, 3, 2, g), 2.2)
    fissure(a, P_, 4.4, 2.6)
def broke(a, i, t):
    """от точки (0, -22) земля лопнула от удара сверху: щели расходятся лучами, между ними встали обломки. Кадры — как растёт"""
    g = random.Random(11); k = (.35, .6, .82, .95, 1)[i]; rays = [(q + g.uniform(-9, 9), g.uniform(52, 70)) for q in range(8, 360, 40)]
    a.S('earth', *[v for j in range(18) for v in ((34 + 5 * math.sin(j * 2.3)) * k * math.cos(j * TAU / 18), (24 + 4 * math.sin(j * 2.3)) * k * math.sin(j * TAU / 18))], vol=0, ink=False, lift=-1)
    for q, L in rays:
        c, s = math.cos(math.radians(q)), math.sin(math.radians(q)); m = jag(c * 10, s * 7, q, L * k, 7, 5.4, g)
        for j, z in ((2, 1), (4, -1), (5, 1)):
            e = jag(*m[j], q + z * g.uniform(38, 62), (24 - j * 2) * k, 3, 2.4, g)
            if k > .5: fissure(a, e, 2.6)
        fissure(a, m, 6.2, .8)
    if i > 1:                                                  # поперечные щели: видно, что пласт раскололся
        for (q0, _), (q1, _) in zip(rays, rays[1:] + rays[:1]):
            q1 += 360 * (q1 < q0); r = 34 + g.uniform(-4, 9); M_ = [(r * math.cos(math.radians(q)), r * .72 * math.sin(math.radians(q))) for q in (q0, (2 * q0 + q1) / 3, (q0 + 2 * q1) / 3, q1)]; M_[1] = (M_[1][0] * 1.1, M_[1][1] * 1.1); fissure(a, M_, 2.4, 1.6)
        for j in range(9):
            q = j * 40 + 28 + g.uniform(-6, 6); r = 22 + 7 * (j % 3); x, y, w = r * math.cos(math.radians(q)), r * .72 * math.sin(math.radians(q)), 6 + 3 * (j % 2); h = w * (.9 + .3 * (j % 3)); a.P('earth', x - w, y + 3, x - w * .6, y - h, x + w * .5, y - h * 1.25, x + w, y + 2, vol=1, lift=1); a.P('earth', x - w * .6, y - h, x + w * .5, y - h * 1.25, x + w * .2, y - h * .5, x - w * .5, y - h * .3, vol=0, ink=False, lift=2)
@pic('mag_break', 12, 5)
def _(a, i, t):
    with a.at(0, -22): broke(a, i, t)
# ---- вырванный кусок поля: m — из чего он. Верх в игре красит сама земля под ним (scripts/hero.gd, tear)
SOIL = dict(earth=('turf', ('earth', 'earth', 'bark', 'earth'), 'hstone', 0), stone=('hstone', ('hstone', 'hiron', 'hstone', 'hiron'), 'hstone', 0), snow=('white', ('frost', 'earth', 'bark', 'earth'), 'frost', 0), ice=('ice', ('ice', 'frost', 'ice', 'frost'), 'white', 0), water=('sea', ('sea', 'aqua', 'sea', 'sea'), 'white', 1), lava=('flame', ('hiron', 'wrath', 'hiron', 'wrath'), 'flame', 0), mud=('moss', ('bark', 'earth', 'bark', 'bark'), 'moss', 0))
HEX_ = [(math.cos(math.pi / 3 * j + math.pi / 6) * 28, math.sin(math.pi / 3 * j + math.pi / 6) * 28 * .87) for j in range(6)]
LUMP = [(-21, -1), (-16, -11), (-4, -14), (9, -13), (19, -6), (20, 4), (10, 12), (-3, 13), (-15, 10)]
def torn(a, pts, deep, m, i=0):
    top, lay, bit, wet = SOIL[m]; H_ = -deep * .55; n = 14
    for j in range(n, 0, -1): k = j / n; a.P(lay[min(3, int(k * 3.9))], *[v for x, y in pts for v in (x * (1 - .5 * k ** 2) + 1.4 * math.sin(j * 1.9 + x + i), H_ + y * (1 - .42 * k) + deep * k)], vol=0, ink=j == n, lift=(1 if j % 5 == 0 else 0) + (1 if wet and j % 3 == 0 else 0))
    w = max(x for x, _ in pts); [a.E(bit, x * w, H_ + deep * z, w * r, w * r * .75, vol=1) for x, z, r in ((-.6, .42, .12), (.1, .78, .15), (.55, .5, .1))]
    a.P(top, *[v for x, y in pts for v in (x, H_ + y)], vol=0)
    if m == 'earth': [a.l('turf', 3 + j % 2, 1.4, x, y, x + 1, y - 3) for j in range(12) for x, y in ((w * .75 * math.sin(j * 2.7), H_ + w * .42 * math.cos(j * 1.9)),)]
    elif m in ('water', 'lava'): [a.l(top, 4, 1.4, -w * .6 + j * 5, H_ - 5 + j * 4 + math.sin(i + j), -w * .1 + j * 6, H_ - 6 + j * 4 + math.cos(i + j)) for j in range(3)]
    if wet: [a.E('sea', x * w, H_ + deep * (.9 + .25 * ((i * .25 + x) % 1)), 2, 3, vol=1) for x in (-.4, 0, .4)]
for m_ in SOIL:
    pic('mag_chunk_' + m_, 8, 4 if m_ in ('water', 'lava') else 1)(lambda a, i, t, m_=m_: torn(a, HEX_, 40, m_, i)); pic('mag_lump_' + m_, 8, 4 if m_ in ('water', 'lava') else 1)(lambda a, i, t, m_=m_: torn(a, LUMP, 27, m_, i))
# ---- молния и туча
def zg(x0, y0, x1, y1, n, amp, s=0):
    L = math.hypot(x1 - x0, y1 - y0) or 1; u, w = (x1 - x0) / L, (y1 - y0) / L; return [v for i in range(n + 1) for k, z in ((i / n, 0 if i in (0, n) else amp * (1 if (i + s) % 2 else -1) * (.45 + .55 * abs(math.sin(i * 12.9 + s * 7.3)))),) for v in (x0 + (x1 - x0) * k - w * z, y0 + (y1 - y0) * k + u * z)]
def vt(a, p, w): a.l('volt', 1, w + 2, *p); a.l('volt', 3, w * .75 + .5, *p); a.l('volt', 4, w * .3 + .6, *p)
@pic('mag_cloud', 9, 8)
def _(a, i, t):
    """живая туча: клубится, в брюхе вспыхивает"""
    q = t * TAU; hot = i in (2, 3, 6); W = lambda k, r=1.6: r * math.sin(q + k * 1.7)
    for k, (x, y, r) in enumerate(((-34, 5, 9), (34, 5, 9), (-22, -3, 13), (21, -4, 13), (-7, -10, 14), (9, -9, 14), (0, 3, 15))): a.E('gale', x + W(k), y + W(k + 2, .9), r, r * .78, vol=4)
    a.S('gale', -40 + W(1), 8, -20, 13 + W(2), 0, 15 + W(3), 22, 13 + W(4), 41 + W(5), 8, 20, 3, -20, 3, vol=2, lift=-1, ink=False)
    for k, (x, y, r) in enumerate(((-15, -7, 7), (8, -12, 7), (25, -5, 6), (-29, 2, 5))): a.E('gale', x + W(k + 4, 2), y + W(k, .8), r, r * .7, vol=2, ink=False, lift=1)
    if hot: s = -1 if i == 6 else 1; vt(a, zg(-20 * s, 6, 14 * s, 9, 5, 4, i), 1.6)
# клубы бури: из них hero/powers_storm.js собирает вихрь. s, m, l — размер; z — вспышка внутри, d — тёмное брюхо
def puff_(a, i, t, r, m, up):
    q = t * TAU; W = lambda k, z=.09: r * z * math.sin(q + k * 1.7); L = [(-.52, .16, .56), (.55, .12, .54), (-.16, -.30, .62), (.28, -.26, .56), (.02, .24, .66)]
    for x, y, z in L: a.E('gale', r * x, r * y + r * .1, r * z + 1.6, (r * z + 1.6) * .8, vol=0, ink=False, lift=-2)
    for k, (x, y, z) in enumerate(L): a.E(m, r * x + W(k), r * y + W(k + 2, .06), r * z, r * z * .8, vol=4, ink=False, lift=up)
    for k, (x, y, z) in enumerate(((-.30, -.28, .30), (.32, -.18, .28), (-.02, .06, .34))): a.E(m, r * x + W(k + 4), r * y + W(k, .06), r * z, r * z * .72, vol=2, ink=False, lift=up + 1)
for z_, r_ in (('s', 13), ('m', 19), ('l', 27)):
    for k_, m_, u_ in (('', 'gale', 0), ('d', 'gale', -1), ('z', 'gzap', 0)): pic('mag_puff_' + z_ + k_, 7, 6)(lambda a, i, t, r_=r_, m_=m_, u_=u_: puff_(a, i, t, r_, m_, u_))
@pic('mag_zaphit', 16, 6)
def _(a, i, t):
    """разряд ушёл в тело: вспышка и дуги во все стороны"""
    r = (6, 11, 13, 11, 8, 5)[i]
    if i < 3: a.E('volt', 0, 0, r, r, vol=0, ink=False, lift=1); a.E('volt', 0, 0, r * .6, r * .6, vol=0, ink=False, lift=2)
    for j in range(7): u, w = d(j * 51 + i * 23); vt(a, zg(u * r * .5, w * r * .5, u * (r + 9 + 3 * i), w * (r + 9 + 3 * i), 4, 3.4, i + j), (2.2, 2.4, 2, 1.5, 1, .6)[i])
@pic('mag_zapfoot', 14, 6)
def _(a, i, t):
    """молния растекается по земле под ногами"""
    k = (.4, .8, 1, 1.1, 1.15, 1.2)[i]
    if i < 3: a.E('volt', 0, 0, 20 * k, 8 * k, vol=0, ink=False, lift=(1, 1, 0)[i])
    for j in range(8): u, w = d(j * 45 + 20); vt(a, zg(u * 8 * k, w * 4 * k, u * 34 * k, w * 17 * k, 5, 3, i + j), (2.2, 2.2, 1.8, 1.4, .9, .5)[i])
@pic('mag_spear', 14, 3)
def _(a, i, t): a.P('volt', 34, 0, 8, -9, 11, -2, -14, -8, -10, -1, -34, -3, -8, 6, -11, 1, 13, 7, 9, 2, vol=1); a.P('volt', 28, 0, 9, -5, 12, 0, -10, -4, -7, 1, -24, -1, -6, 3, -8, 0, 12, 4, 9, 1, vol=0, ink=False, lift=2); vt(a, zg(-30, 0, 26, 0, 8, 9, i), .9)
@pic('mag_ballzap', 14, 4)
def _(a, i, t):
    """большая шаровая молния"""
    a.E('volt', 0, 0, 15, 15, vol=1); a.E('volt', -1, -1, 9, 9, vol=0, ink=False, lift=2)
    for j in range(6): u, w = d(j * 60 + i * 31); vt(a, zg(u * 10, w * 10, u * 24, w * 24, 4, 4, i + j), 1.5)
@pic('mag_skin')
def _(a, i, t):
    """каменные плиты сомкнулись на бойце: грудь, плечи, пояс; в швах янтарь"""
    for s in (-1, 1): a.P('hstone', s * 11, -38, s * 21, -35, s * 24, -26, s * 17, -21, s * 10, -27, vol=3); a.P('hstone', s * 15, -20, s * 22, -19, s * 21, -9, s * 14, -9, vol=2); a.P('hstone', s * 2, -5, s * 15, -7, s * 14, 3, s * 3, 4, vol=2)
    a.P('hstone', -13, -34, -1, -31, -1, -14, -10, -12, -15, -20, vol=3); a.P('hstone', 13, -34, 1, -31, 1, -14, 10, -12, 15, -20, vol=3, lift=-1); a.P('hstone', -13, -11, 13, -11, 11, -4, -11, -4, vol=2)
    a.l('amber', 3, 1.4, 0, -30, 0, -13); a.P('amber', 0, -27, 4, -22, 0, -17, -4, -22, vol=1); [a.S('moss', x, y, x + 5, y - 3, x + 9, y + 1, x + 4, y + 2, vol=0, ink=False, lift=1) for x, y in ((-22, -33), (12, -36), (-9, -4))]

# ================================================================== вода и лёд
@pic('mag_stream', 10, 6)
def _(a, i, t):
    """поток бежит кольцом по земле: гребешки идут друг за другом"""
    a.P('sea', *blob(28, lambda j, q: (29 * math.cos(q) * (1 + .04 * sn(j / 7, -t * TAU)), 16.5 * math.sin(q) * (1 + .06 * sn(j / 7, -t * TAU)))), vol=0); a.E('sea', 0, -.6, 25.5, 13.8, vol=0, ink=False, lift=1); a.E(K, 0, .4, 20.6, 10.2, vol=0, ink=False); cut(a, 0, .6, 19.4, 9)
    for j in range(4):
        q = t * TAU / 4 + j * TAU / 4; pts = [v for n in range(9) for v in (25 * math.cos(q - n * .1), 13.6 * math.sin(q - n * .1) - (3.4, 4, 3.4, 2.6, 1.8, 1.2, .6, .2, 0)[n])]; a.L('sea', 4.4, *pts, vol=1, ink=False, lift=1); a.l('white', 4, 1.8, *pts[:10]); a.E('white', pts[0], pts[1] + 1, 2, 1.8, vol=0, ink=False)
@pic('mag_drop', 8, 2)
def _(a, i, t): a.S('aqua', 0, -7, 4, 1, 0, 5, -4, 1, vol=2); a.tone('white', 4, -2, 0, -2, 1)
@pic('mag_spray', 13, 5)
def _(a, i, t):
    k = (.45, .85, 1.1, 1.2, 1.25)[i]
    if i < 3: a.S('sea', *blob(12, lambda j, q: ((17 if j % 2 else 9) * k * math.sin(q), 6 + (17 if j % 2 else 8) * k * math.cos(q) * .8)), vol=2); a.S('white', *blob(10, lambda j, q: ((9 if j % 2 else 4) * k * math.sin(q), 5 + (9 if j % 2 else 4) * k * math.cos(q) * .8)), vol=0, ink=False, lift=1)
    for j in range(9): u, w = d(j * 40 + 14); r = (12, 21, 26, 30, 32)[i] * (.75 + .25 * (j % 2)); a.E(('sea', 'aqua', 'white')[j % 3], u * r, w * r * .85 + (0, -2, 0, 6, 13)[i], *((3.4 - .4 * i, 3.8 - .4 * i)), vol=1)
@pic('mag_orb', 9, 4)
def _(a, i, t): a.S('sea', *blob(10, lambda j, q: (10 * (1 + .07 * sn(t, j * 1.9)) * math.sin(q), 10 * (1 + .07 * sn(t, j * 1.9 + 1)) * math.cos(q))), vol=4); a.l('aqua', 3, 1.8, -6, 3 + i % 2, -1, 5, 5, 2 + i % 2); a.tone('white', 4, -4, -5, -3, -6, -5, -4); a.E('aqua', 3, -2, 1.6, vol=0, ink=False, lift=1)
@pic('mag_pour', 10, 6)
def _(a, i, t):
    """живая вода льётся сверху из раковины и растекается у ног"""
    a.S('sea', -21, 3, -9, -2, 9, -2, 21, 3, 10, 8, -10, 8, vol=1); a.S('aqua', -14, 3, 0, 0, 14, 3, 0, 5, vol=0, ink=False, lift=1)
    for x, w in ((-9, 5), (0, 7), (9, 5)): a.S('sea', x - w * .5, -66, x + w * .5, -66, x + w * .6 + sn(t, x), -34, x + w * .5 + 1, 2, x - w * .6, 2, x - w * .6 + sn(t, x), -34, vol=2); a.l('white', 4, 1.5, x - 1, -62 + 6 * (i % 3), x - 1 + sn(t, x) * .8, -40 + 6 * (i % 3)); a.l('aqua', 3, 1.4, x + 1.4, -28 + 5 * (i % 3), x + 1.4, -12 + 4 * (i % 3))
    a.S('pearl', -17, -65, -19, -76, -8, -84, 0, -86, 8, -84, 19, -76, 17, -65, 0, -61, vol=4); [a.l('ruby' if 0 else 'pearl', 1, 1.3, x * .3, -84, x, -65) for x in (-13, -5, 5, 13)]; a.L('aqua', 3, -17, -65, 0, -62, 17, -65, vol=1)
@pic('mag_geyser', 11, 6)
def _(a, i, t):
    k = (.35, .75, 1, 1, .8, .45)[i]; h = 70 * k
    a.S('sea', -24, 3, -12, -5, 12, -5, 24, 3, 12, 9, -12, 9, vol=2); a.S('sea', -13, 3, -9, -h * .5, -12, -h, -4, -h - 8, 5, -h - 7, 13, -h, 9, -h * .5, 13, 3, vol=4)
    for s in (-1, 1): a.S('sea', s * 7, -h + 4, s * 14, -h - 9, s * 23, -h + 1, s * 21, -h + 11, s * 16, -h + 2, vol=1)
    [a.l('white', 4, 1.8, x, 0, x - 1 + sn(t, x), -h * .5, x + 1, -h + 3) for x in (-6, 1, 7)]; a.S('white', -13, -h - 1, -5, -h - 9, 5, -h - 9, 13, -h - 1, 5, -h - 3, -5, -h - 2, vol=0, ink=False); [a.E('white', x + 2 * sn(t, x), y, 2.8, 2.2, vol=0, lift=1) for x, y in ((-20, 3), (-8, 7), (9, 6), (21, 2))]; [a.E('aqua', x, -h - 8 - 5 * ((i + j) % 3), 2, vol=1) for j, x in enumerate((-19, -3, 17))]
@pic('mag_flake')
def _(a, i, t): [a.L('ice', 2.2, -6 * d(q)[0], -6 * d(q)[1], 6 * d(q)[0], 6 * d(q)[1], vol=0) for q in (0, 60, 120)]; [a.l('white', 4, 1.3, -6 * d(q)[0], -6 * d(q)[1], 6 * d(q)[0], 6 * d(q)[1]) for q in (0, 60, 120)]
@pic('mag_frost', 11, 4)
def _(a, i, t):
    """иней ползёт по земле большим узором"""
    k = (.3, .6, .85, 1)[i]
    a.P('ice', *blob(24, lambda j, q: ((60 if j % 2 else 47) * k * math.sin(q), (37 if j % 2 else 29) * k * math.cos(q))), vol=0, ink=False, lift=1); a.P('white', *blob(24, lambda j, q: ((53 if j % 2 else 42) * k * math.sin(q), (33 if j % 2 else 26) * k * math.cos(q))), vol=0, ink=False)
    for j in range(6):
        u, w = d(j * 60 + 30); L = 54 * k; a.l('ice', 2, 2.4, 0, 0, u * L, w * L * .62)
        for r in (.45, .72): [a.l('ice', 2, 1.8, u * L * r, w * L * r * .62, u * L * r + d(j * 60 + 30 + s * 50)[0] * 11 * k, (w * L * r + d(j * 60 + 30 + s * 50)[1] * 11 * k) * .62) for s in (-1, 1)]

# ================================================================== тьма
@pic('mag_scroll', 11, 6)
def _(a, i, t):
    """договор: разворачивается, внизу сургуч, потом горит снизу"""
    h = (8, 20, 30, 30, 22, 11)[i]; a.P('paper', -11, -h / 2 - 8, 11, -h / 2 - 8, 11, h / 2 - 8, 6, h / 2 - 6, 0, h / 2 - 8, -6, h / 2 - 6, -11, h / 2 - 8, vol=2); a.L('leath', 4.4, -13, -h / 2 - 9, 13, -h / 2 - 9, vol=1); [a.E('dgold', s * 14, -h / 2 - 9, 2.4, vol=1) for s in (-1, 1)]
    [a.l('blood', 2, 1.4, -7, y, 5 - (j % 2) * 4, y) for j, y in enumerate(range(int(-h / 2) - 3, int(h / 2) - 14, 5))]
    if i in (2, 3): a.E('blood', 4, h / 2 - 12, 4, vol=2); a.tone('ruby', 4, 3, h / 2 - 13)
    if i > 3: [a.S('flame', x - 3, h / 2 - 5, x, h / 2 - 14 - 3 * ((i + j) % 2), x + 3, h / 2 - 5, x, h / 2 - 2, vol=1) for j, x in enumerate((-8, -2, 4, 9))]
@pic('mag_bhit', 13, 5)
def _(a, i, t):
    k = (.5, .95, 1.15, 1.2, 1.2)[i]
    if i < 3: a.S('blood', *blob(14, lambda j, q: ((19 if j % 2 else 9) * k * math.sin(q), (18 if j % 2 else 9) * k * math.cos(q))), vol=3); a.E('ruby', -2, -2, 6 * k, 5 * k, vol=1, ink=False)
    for j in range(8): u, w = d(j * 45 + 12); r = (14, 23, 28, 30, 31)[i] * (.8 + .2 * (j % 2)); y = w * r * .9 + (0, 0, 3, 9, 17)[i]; a.S('blood', u * r, y - 5 + i, u * r + 3, y + 1, u * r, y + 4, u * r - 3, y + 1, vol=1)
@pic('mag_soul', 9, 4)
def _(a, i, t):
    """душа: лицо, огонёк на темени и хвост, а не просто пламя"""
    z = sn(t); a.S('soul', -9, -3, -7, -11, -2 + z, -18, 0 + z * 1.5, -13, 5, -14, 9, -6, 9, 2, 6, 8, 3 + z, 14, -1 + 2 * z, 21, -2 + z, 12, -7, 8, vol=3); a.S('white', -5, -6, 0, -10, 5, -6, 4, 2, 0, 4, -4, 2, vol=0, ink=False, lift=0); [a.E(K, s * 3.2, -3, 1.6, 2.1, vol=0, ink=False) for s in (-1, 1)]; a.E(K, 0, 2.6, 1.6, 1.8 + .5 * (i % 2), vol=0, ink=False)
@pic('mag_sbite', 11, 4)
def _(a, i, t):
    """голодная душа летит вправо, пасть открывается"""
    q = (1, 4, 7, 4)[i]; [a.S('soul', -8 - j * 7, 1 + 3 * sn(t, j) - 6 + j, -3 - j * 7, 3 * sn(t, j), -8 - j * 7, 7 - j, -16 - j * 7, 3 * sn(t, j + 1), vol=1, lift=-1) for j in (2, 1, 0)]
    a.S('soul', -11, 0, -8, -9, 1, -12, 10, -8, 13, -2 - q * .3, 3, 0, 3, 3, 11, 4 + q * .6, 6, 9 + q * .3, -5, 9, vol=3); a.P(K, 1, 0, 13, -2 - q * .35, 12, 4 + q * .6, 3, 4, vol=0, ink=False); [a.P('bone', x, -1.6 - q * .2, x + 3, -1.8 - q * .24, x + 1.4, 1.4 - q * .1, vol=0, ink=False, lift=1) for x in (5, 9)]; a.P('bone', 7, 4.4 + q * .4, 10, 4.6 + q * .5, 8.6, 1.6 + q * .4, vol=0, ink=False, lift=1); a.E(K, 2, -6, 2.4, 2.2, vol=0, ink=False); a.tone('ruby', 3, 2, -7, 3, -7)
@pic('mag_sblast', 13, 6)
def _(a, i, t):
    """взрыв собранных душ: столб крика, лица разлетаются в стороны"""
    k = (.35, .75, 1, 1.12, 1.18, 1.2)[i]
    if i < 4: a.P('soul', *blob(20, lambda j, q: ((44 if j % 2 else 27) * k * math.sin(q), -14 + (34 if j % 2 else 20) * k * math.cos(q))), vol=3); a.P('white', *blob(20, lambda j, q: ((27 if j % 2 else 15) * k * math.sin(q), -14 + (20 if j % 2 else 11) * k * math.cos(q))), vol=0, ink=False, lift=1)
    if i in (2, 3): a.E('soul', 0, -14, 17 * (i - 1) * .8, 11 * (i - 1) * .8, vol=0, ink=False, lift=-2)
    for j in range(6):
        u, w = d(j * 60 + 30); r = (10, 26, 40, 48, 53, 56)[i]; x, y = u * r, -14 + w * r * .72
        a.S('soul', x - 7, y + 2, x - 5, y - 7, x, y - 10, x + 5, y - 7, x + 7, y + 2, x + 3, y + 7, x, y + 4, x - 3, y + 7, vol=2); [a.E(K, x + s * 2.6, y - 3, 1.4, 1.9, vol=0, ink=False) for s in (-1, 1)]; a.E(K, x, y + 1.6, 1.6, 2, vol=0, ink=False)
@pic('mag_tomb', 8, 4)
def _(a, i, t):
    """плита раскрылась, из-под неё светит тот свет"""
    a.S('earth', -27, 5, -20, -5, 0, -9, 20, -5, 27, 5, 14, 12, -14, 12, vol=2); a.P('hstone', -20, 5, -16, -5, 16, -5, 20, 5, vol=2); a.P(K, -15, 4, -12, -2, 12, -2, 15, 4, vol=0, ink=False); a.P('soul', -13, 4, -11, 0, 11, 0, 13, 4, vol=0, ink=False, lift=1 if i % 2 else 0)
    a.P('hstone', -11, -6, -11, -26, -5, -33, 5, -33, 11, -26, 11, -6, vol=3); a.l('hstone', 0, 1.8, 0, -28, 0, -14); a.l('hstone', 0, 1.8, -5, -23, 5, -23); a.S('moss', -12, -26, -6, -33, -2, -31, -8, -25, vol=1, ink=False); a.l('soul', 3, 1.2, 4, -30, 7, -24, 5, -18)
    [a.P('hstone', x, 7, x + 9, 5, x + 10, 10, x + 2, 12, vol=1) for x in (-28, 18)]
@pic('mag_hex', 7, 6)
def _(a, i, t):
    """чёрная метка: клеймо с глазом, с него капает смола"""
    y = 1.5 * sn(t); a.P('blood', *blob(16, lambda j, q: ((14 if j % 2 else 10.5) * math.sin(q), y + (14 if j % 2 else 10.5) * math.cos(q))), vol=2); a.E('black', 0, y, 9.6, vol=2, ink=False, lift=-1)
    a.S('ruby', -7, y, 0, y - 4.6, 7, y, 0, y + 4.6, vol=1, lift=0); a.E(K, 0, y, 1.8, 3.6, vol=0, ink=False); a.tone('white', 4, -3, y - 1)
    for j, x in enumerate((-4, 4)): L = 2 + (i + j * 3) % 6; a.S('blood', x - 1.2, y + 11, x + 1.2, y + 11, x + 1.6, y + 14 + L, x, y + 17 + L, x - 1.6, y + 14 + L, vol=1)
@pic('mag_hexo', 13, 4)
def _(a, i, t):
    """метка раскалывается пополам"""
    s = (1.5, 5, 10, 15)[i]
    for k in (-1, 1):
        with a.at(k * s, i * i * 1.6, k * s * 2.4): a.P('blood', 0, -13, k * 8, -10, k * 14, 0, k * 9, 9, 0, 13, k * 4, 6, -k * 1, 1, k * 4, -5, vol=2); a.P('black', k * 3, -7, k * 8, -4, k * 9, 2, k * 6, 6, k * 5, 2, k * 2, 0, vol=1, ink=False)
@pic('mag_sigil', 8, 4)
def _(a, i, t):
    """круг проклятия на земле: два обода, зубцы и знаки между ними"""
    a.P('blood', *blob(24, lambda j, q: ((34 if j % 2 else 30) * math.sin(q), (20 if j % 2 else 17.6) * math.cos(q))), vol=0); a.E('black', 0, 0, 28, 16.4, vol=0, ink=False, lift=-1); a.E('blood', 0, 0, 20, 11.6, vol=0, ink=False); a.E('black', 0, 0, 18, 10.2, vol=0, ink=False)
    for j in range(8): u, w = d(j * 45); x, y = u * 24, w * 14; a.l('ruby', 3 if (j + i) % 4 == 0 else 2, 1.7, x - 2, y - 2, x + 2, y + 2) if j % 2 else a.l('ruby', 3 if (j + i) % 4 == 0 else 2, 1.7, x, y - 2, x, y + 2)
    p = [(17 * d(j * 144)[0], 9.6 * d(j * 144)[1]) for j in range(6)]; a.l('blood', 3, 1.8, *[v for q in p for v in q])
@pic('mag_rag', 10, 4)
def _(a, i, t):
    """клок украденной силы"""
    a.P('ruby', 7, 0, 1, -5 - i % 2, -5, -2, -12 - 2 * (i % 2), 0, -5, 3, 1, 5 - i % 2, vol=1); a.E('glow', 2, 0, 2, vol=0, ink=False, lift=1)
def ribbon(front):
    def f(a, i, t):
        for k in range(3):
            y0 = -10 - k * 15; q0 = 0 if front else math.pi; pts = [(25 * math.cos(q0 + math.pi * n / 9), y0 - 13 * n / 18 - (0 if front else 6.5) + (7 if front else 7) * math.sin(q0 + math.pi * n / 9)) for n in range(10)]
            a.P('black', *[v for x, y in pts for v in (x, y - 5)], *[v for x, y in reversed(pts) for v in (x, y + 5)], vol=1, lift=0 if front else -1); a.l('blood', 2, 1.3, *[v for x, y in pts for v in (x, y - 4)]); a.l('blood', 2, 1.3, *[v for x, y in pts for v in (x, y + 3.4)])
            if front: [(a.l('ruby', 2 + (n + i) % 2, 1.5, x - 1, y - 2, x + 1, y + 1), a.l('ruby', 2 + (n + i) % 2, 1.4, x + 1.4, y - 2, x - 1, y - 1)) for n, (x, y) in enumerate(pts) if 1 < n < 9 and n % 2]
        if front: a.P('black', 18, -48, 30, -52, 35, -44 + sn(t), 28, -42, 31, -36 + sn(t, 1), 22, -40, vol=1)
    return f
pic('mag_ribf', 8, 4)(ribbon(True)); pic('mag_ribb', 8, 4)(ribbon(False))
@pic('mag_puppet', 8, 2)
def _(a, i, t):
    """рука кукольника: висит над врагом ладонью вниз, с каждого пальца нить. Низ нитей — (0, 0)"""
    for x, x2, y in ((-15, -19, 2), (-6, -8, 10), (3, 6, 10), (12, 19, 2)): a.l('blood', 0, 3, x, -42, x2, y); a.l('ruby', 2 + (i + x) % 2, 1.4, x, -42, x2, y)
    a.S('black', -9, -84, 9, -84, 14, -70, 10, -62, -10, -62, -14, -70, vol=3); a.L('gold', 4, -12, -68, 0, -65, 12, -68, vol=1); a.S('blood', -15, -64, -8, -69, 8, -69, 16, -63, 15, -54, 0, -51, -15, -54, vol=4)
    for x, b in ((-13, 0), (-5, 2), (3, 2), (11, 0)): knuckle(a, 'blood', 6.6, x, -56, x - 1, -49 + b, x - 1 - i * .6, -44 + b); a.P('bone', x - 3.2, -43 + b, x + 1.6, -43 + b, x - 1, -37 + b, vol=1)
    knuckle(a, 'blood', 6.6, 14, -60, 22, -55, 21, -48); a.P('bone', 18.6, -47, 23, -47, 20, -41, vol=1); a.E('gold', -5, -57, 4, 2.4, vol=1); a.gem('ruby', -5, -58, 1.6)
@pic('mag_scythe')
def _(a, i, t):
    """призрачная коса, середина древка в (0, 0)"""
    a.L('ecto', 4.4, -2, 34, 3, -24, vol=2); a.S('soul', 0, -30, -20, -34, -38, -22, -43, -5, -31, -17, -17, -22, 2, -20, vol=3); a.l('white', 4, 1.6, -41, -10, -30, -20, -16, -25, 0, -23); a.E('bone', 3, -27, 5, vol=2); a.tone(K, 0, 1, -28, 4, -28)
@pic('mag_tent', 9, 6)
def _(a, i, t):
    """провал в бездну и щупальца: стоят вокруг врага, концы загнуты над ним"""
    k = (.3, .65, 1, 1, 1, 1)[i]; a.S('soul', -43, 0, -30, -16, 0, -22, 30, -16, 43, 0, 28, 17, 0, 22, -28, 17, vol=1, lift=-1); a.S('black', -38, 0, -27, -13, 0, -18, 27, -13, 38, 0, 25, 14, 0, 18, -25, 14, vol=0, ink=False, lift=-1); a.S(K, -30, 2, 0, -10, 30, 2, 0, 14, vol=0, ink=False)
    for j, (x, y, h, s) in enumerate(((-31, -4, 58, 1), (31, -4, 62, -1), (-20, 8, 40, 1), (22, 9, 36, -1), (-10, -13, 74, 1), (13, -13, 70, -1))):
        w = 3 * sn(t, j * 1.3); H = h * k; q = [(x, y), (x - s * 6 + w * .4, y - H * .35), (x - s * 3 + w, y - H * .72), (x + s * 6 + w, y - H), (x + s * 15 + w, y - H * .86), (x + s * 13 + w, y - H * .72)]; W = (5.6, 5.2, 4.4, 3.4, 2.4, 1.4)
        side = smooth_(q); n = len(side) - 1; a.P('teal', *[v for m_, (p, r) in enumerate(side) for v in p_off(side, m_, W, 1)], *[v for m_ in range(n, -1, -1) for v in p_off(side, m_, W, -1)], vol=2, lift=-1)
        [a.E('soul', side[z][0][0] + s * 1.6, side[z][0][1], 1.3, 1.1, vol=0, ink=False, lift=1) for z in (4, 8, 12, 15)]
# ================================================================== демон
@pic('mag_pent', 9, 4)
def _(a, i, t):
    """печать ада: выжженный круг, в нём горит звезда"""
    a.P('bark', *blob(26, lambda j, q: (45 * math.sin(q) * (1 + .04 * (j % 2)), 27 * math.cos(q) * (1 + .05 * (j % 2)))), vol=0, lift=-1); a.E('flame', 0, 0, 40, 23.6, vol=0, ink=False, lift=(0, 1, 0, 1)[i]); a.E('wrath', 0, 0, 37, 21.6, vol=0, ink=False, lift=-2); a.E('flame', 0, 0, 30, 17.4, vol=0, ink=False, lift=-1); a.E('black', 0, 0, 28, 16, vol=0, ink=False, lift=-1)
    p = [(27.5 * d(180 + j * 144)[0], 15.6 * d(180 + j * 144)[1]) for j in range(6)]; a.l('flame', 1, 4, *[v for q in p for v in q]); a.l('flame', 3 + i % 2, 1.8, *[v for q in p for v in q])
    for j in range(10): u, w = d(j * 36); a.l('flame', 3, 1.8, u * 33.5 - 1.5, w * 19.6 - 1, u * 33.5 + 1.5, w * 19.6 + 1)
def horned_face(a, m, s, open_):
    with a.at(0, 0, 0, s):
        for k in (-1, 1): a.S('bone', k * 10, -10, k * 20, -14, k * 25, -25, k * 22, -37, k * 30, -26, k * 29, -12, k * 15, -3, vol=2); a.l('bone', 1, 1.2, k * 21, -13, k * 24, -10)
        a.S(m, -14, -9, -7, -16, 0, -13, 7, -16, 14, -9, 13, 2, 8, 9 + open_, 0, 15 + open_, -8, 9 + open_, -13, 2, vol=4)
        for k in (-1, 1): a.P(K, k * 3, -3, k * 12, -8, k * 11, -1, k * 5, 1, vol=0, ink=False); a.P('glow', k * 4.6, -2.4, k * 10.4, -5.6, k * 9.4, -1.6, vol=0, ink=False)
        a.P(K, -7, 5, 7, 5, 5, 8 + open_, 0, 10 + open_, -5, 8 + open_, vol=0, ink=False); [a.P('bone', x - 1.6, 4.6, x + 1.6, 4.6, x, 8, vol=0, ink=False, lift=1) for x in (-5, -1.7, 1.7, 5)]; a.P('flame', -3, 8 + open_, 0, 5 + open_, 3, 8 + open_, 0, 9 + open_, vol=0, ink=False)
@pic('mag_devil', 10, 4)
def _(a, i, t):
    """морда демона из огня за спиной мага, растёт и раскрывает пасть"""
    y = (-38, -50, -56, -58)[i]
    flames(a, 0, 4, (1.9, 2.7, 3.1, 3.2)[i], 'flame', t, 5); flames(a, -17, 7, (1.2, 1.7, 1.9, 2)[i], 'flame', t + .3, 4); flames(a, 18, 7, (1.2, 1.6, 2, 1.9)[i], 'flame', t + .6, 4)
    with a.at(0, y): horned_face(a, 'wrath', (.75, 1.05, 1.2, 1.25)[i], (0, 1, 4, 5)[i])
@pic('mag_paw', 14, 5)
def _(a, i, t):
    """лапа демона проходит сверху вниз наискось: сама лапа и четыре горящие борозды за ней"""
    x, y = ((-20, -34), (-8, -14), (8, 8), (14, 17), (14, 17))[i]
    for j in range(4):
        o = (j - 1.5) * 9
        if i: k = (0, .5, 1, 1, 1)[i]; w = (0, 4, 5, 3.4, 1.8)[i]; X, Y = -22 + o * .8, -26 - o * .55; E = (X + 40 * k, Y + 48 * k); a.P('flame', X, Y, (X + E[0]) / 2 + w, (Y + E[1]) / 2 - w * .7, *E, (X + E[0]) / 2 - w * .7, (Y + E[1]) / 2 + w * .6, vol=1); a.l('glow', 3, 1.2, X + 5, Y + 6, (X + E[0]) / 2, (Y + E[1]) / 2)
    if i < 3:
        with a.at(x, y, -42): a.S('wrath', -12, -20, 12, -20, 15, -4, 8, 4, -8, 4, -15, -4, vol=4); a.L('dgold', 5, -13, -20, 13, -20, vol=1); [(a.L('wrath', 6.4, z, 0, z * 1.25, 9, vol=2), a.P('bone', z * 1.25 - 3, 9, z * 1.25 + 3, 9, z * 1.4, 21, vol=1)) for z in (-10, -3.4, 3.4, 10)]
@pic('mag_pillar', 12, 6)
def _(a, i, t):
    """столб адского огня: сплошной, с языками по краям и лицом внутри"""
    k = (.35, .75, 1, 1, 1, 1)[i]; h = 90 * k
    def tongue(m, c, lift, **o):
        L = [(-(25 - 12 * j / 8) * c + 3 * math.sin(j * 1.7 + i * 1.05) * c, 6 - (h * (.45 + .55 * c)) * j / 8) for j in range(9)]; R_ = [((25 - 12 * j / 8) * c + 3 * math.sin(j * 1.5 - i * 1.05 + 2) * c, 6 - (h * (.45 + .55 * c)) * j / 8) for j in range(9)]
        a.S(m, *[v for q in L for v in q], *[v for z in ((-7 * c, -9 * c - 3 * (i % 2)), (-2 * c, 3 * c), (4 * c, -12 * c + 3 * (i % 2)), (9 * c, 1)) for v in (z[0], L[8][1] + z[1])], *[v for q in reversed(R_) for v in q], 0, 11 * c, lift=lift, **o)
        if c == 1: [a.S(m, x_ * .8, y_ + 7, x_ + s_ * 6, y_ - 1, x_ + s_ * 5, y_ - 14 - 3 * ((i + n_) % 2), x_ + s_ * 1, y_ - 6, x_ * .7, y_ - 6, vol=2, lift=lift) for n_, (s_, (x_, y_)) in enumerate(((-1, L[2]), (1, R_[3]), (-1, L[5]), (1, R_[6])))]
    tongue('flame', 1, -1, vol=4); tongue('flame', .7, 1, vol=0, ink=False); tongue('glow', .38, 1, vol=0, ink=False)
    if i > 1: y = -h * .56; [a.P('wrath', s * 3, y, s * 11, y - 5, s * 10, y + 3, vol=0, ink=False, lift=-2) for s in (-1, 1)]; a.S('wrath', -7, y + 11, 0, y + 7, 7, y + 11, 4, y + 21, 0, y + 24, -4, y + 21, vol=0, ink=False, lift=-2)

# ---- стихии Искателя: песочный шар
@pic('mag_sand', 9, 4)
def _(a, i, t): a.E('gold', 0, 0, 10, vol=2); a.E('dusk', 0, 0, 7.6, vol=0, ink=False, lift=1); a.P('sand', -5, -5, 5, -5, 0, 0, vol=1, ink=False); a.S('sand', -5, 5, 0, 1 - i % 2, 5, 5, 0, 7, vol=1, ink=False); a.l('glow', 3, 1.4, 0, -1, 0, 3); a.tone('white', 4, -5, -4, -4, -5)

# ================================================================== каменные големы: листы движений (сборка бойца — golemSheet в powers_mag.js)
def golem(a, big, b=0, lean=0, R=(21, -13), Q=(-19, -14), lr=0, ll=0, eye=1, mouth=0, drop=0):
    """R, Q — ближний и дальний кулак, lr, ll — шаг ног, drop — на сколько осел"""
    m, dk, g, sh = ('hstone', 'hstone', 'emer', 1.12) if big else ('clay', 'brown', 'moss', 1.); y = b + drop
    def leg(x, s, l): a.P(m, x - 6, -17 + y * .6, x + 6, -17 + y * .6, x + 7 + s, -3 - max(0, l), x + 9 + s, 2 - max(0, l), x - 7 + s, 2 - max(0, l), x - 6 + s, -4 - max(0, l), vol=3, lift=-(x < 0)); a.l(m, 0, 1.3, x - 4 + s, -5 - max(0, l), x + 5 + s, -5 - max(0, l))
    def arm(S, F, near):
        E = ((S[0] + F[0]) / 2 + (6 if near else -6) * (abs(F[0] - S[0]) < 16), (S[1] + F[1]) / 2 + 3); a.L(m, 9.6 * sh, *S, *E, vol=3, lift=0 if near else -1); a.L(m, 10.6 * sh, *E, *F, vol=3, lift=0 if near else -1); a.P(m, *blob(8, lambda j, q: (F[0] + 9.4 * sh * math.sin(q + .4), F[1] + 8.6 * sh * math.cos(q + .4))), vol=4, lift=0 if near else -1)
    leg(-9, ll, ll if ll > 0 else 0); leg(9, lr, lr if lr > 0 else 0); q = lean * .16
    with a.at(0, 0, lean * .35):
        arm((-19, -41 + y), Q, False)
        a.P(m, -24, -41 + y, -17, -52 + y, 0, -55 + y, 17, -52 + y, 24, -41 + y, 18, -26 + y, 12, -15 + y * .7, -12, -15 + y * .7, -18, -26 + y, vol=5); a.P(m, -17, -52 + y, 0, -55 + y, 17, -52 + y, 9, -45 + y, -9, -45 + y, vol=0, ink=False, lift=1); [a.l(m, 0, 1.5, *z) for z in ((-9, -45 + y, -12, -34 + y, -7, -26 + y), (11, -45 + y, 14, -33 + y), (-12, -19 + y, -3, -22 + y, 9, -19 + y))]
        a.P('amber', 1, -39 + y, 6, -33 + y, 1, -27 + y, -4, -33 + y, vol=1); a.l('amber', 2, 1.4, 6, -33 + y, 12, -30 + y); a.l('amber', 2, 1.4, -4, -33 + y, -9, -37 + y)
        a.S(g, -25, -43 + y, -18, -53 + y, -8, -54 + y, -13, -46 + y, -21, -38 + y, vol=1); a.S(g, 12, -52 + y, 19, -51 + y, 24, -43 + y, 18, -45 + y, vol=1, ink=False)
        X, Y = 4 + q * 3, -55 + y; a.P(m, X - 10, Y + 5, X - 11, Y - 7, X - 5, Y - 13, X + 6, Y - 13, X + 11, Y - 6, X + 10, Y + 5, X + 3, Y + 8, X - 6, Y + 8, vol=3); a.P(m, X - 9, Y - 5, X + 11, Y - 5, X + 11, Y - 2, X - 8, Y - 2, vol=0, ink=False, lift=-1)
        if eye: [a.R('amber', X + z, Y - 2, 3.4, 2.6, vol=0, ink=False, lift=1) for z in (-4.4, 4.2)]
        else: a.l(m, 0, 1.3, X - 4, Y - 1, X + 7, Y - 1)
        a.P(K, X - 4, Y + 3, X + 7, Y + 3, X + 6, Y + 4 + mouth * 2, X - 3, Y + 4 + mouth * 2, vol=0, ink=False)
        if big:
            a.P(m, X - 11, Y - 6, X - 9, Y - 17, X - 3, Y - 24, X + 3, Y - 19, X + 8, Y - 22, X + 12, Y - 6, vol=3); a.P('white', X - 9, Y - 17, X - 3, Y - 24, X + 3, Y - 19, X + 8, Y - 22, X + 10, Y - 15, X + 5, Y - 16, X + 1, Y - 13, X - 4, Y - 17, vol=1, ink=False)
            for x, h in ((-20, 12), (-14, 9), (19, 10)): a.P('emer', x - 4, -48 + y, x, -48 - h + y, x + 4, -48 + y, vol=1)
        else: a.S('moss', X - 11, Y - 7, X - 6, Y - 14, X + 5, Y - 15, X + 10, Y - 9, X + 3, Y - 9, X - 5, Y - 6, vol=1); a.l('moss', 3, 1.4, X, Y - 14, X + 1, Y - 19); a.S('lime', X, Y - 19, X + 5, Y - 23, X + 6, Y - 18, vol=1)
        arm((20, -41 + y), R, True)
def rubble(a, big, k):
    """k 1 — груда камней, меньше — собирается"""
    m = 'hstone' if big else 'clay'; g = random.Random(4)
    for j in range(11): x = (j - 5) * 5.4 * k + g.uniform(-2, 2); y = -3 - (5 - abs(j - 5)) * 1.9 * (j % 2); s = g.uniform(5, 8); a.P(m, x - s, y + 4, x - s * .8, y - s * .7, x + s * .2, y - s, x + s, y - s * .2, x + s * .8, y + 5, vol=3)
    a.S('emer' if big else 'moss', -12, -8, -4, -15, 6, -12, 0, -7, vol=1); a.P('amber', 9, -7, 12, -4, 9, -1, 6, -4, vol=1)
S0 = lambda i, n: math.sin(i / n * TAU)
HIT = ((21, -13), (6, -56), (-2, -68), (24, -58), None, None, (28, -20), (22, -14))
def moves(big):
    A_ = []
    A_ += [dict(b=round(1.4 * S0(i, 6)), R=(21, -13 + round(S0(i, 6))), Q=(-19, -14 + round(S0(i + 1, 6)))) for i in range(6)]
    A_ += [dict(b=-abs(round(2 * S0(i, 8))), lr=7 * S0(i, 8), ll=-7 * S0(i, 8), R=(21 - 6 * S0(i, 8), -14), Q=(-19 + 6 * S0(i, 8), -14)) for i in range(8)]
    for h1, h2 in (((40, -30), (39, -27)), ((36, -58), (36, -54)), ((37, -8), (37, -6))):
        for i, z in enumerate(HIT): A_.append(dict(R=z or (h1 if i == 4 else h2), Q=(-19 - 3 * (i in (1, 2)), -14 - 8 * (i in (1, 2, 3))), lean=(0, -10, -16, 6, 18, 16, 8, 0)[i], b=(0, 0, -1, 0, 2, 2, 1, 0)[i], lr=(0, 0, 0, 5, 7, 7, 3, 0)[i], mouth=2 * (2 <= i <= 5)))
    A_ += [dict(z=1.), dict(z=.8), dict(drop=22, R=(17, -5), Q=(-16, -5), eye=0), dict(drop=13, R=(20, -8), Q=(-18, -8)), dict(drop=5, R=(21, -11), Q=(-19, -12)), dict(R=(18, -66), Q=(-20, -64), mouth=3, b=-2), dict(R=(18, -70), Q=(-20, -68), mouth=4, b=-3), dict(R=(24, -8), Q=(-22, -8), mouth=4, b=4), dict(R=(23, -10), Q=(-21, -10), mouth=2, b=2), dict()]
    A_ += [dict(lean=-14, b=1, R=(16, -22), Q=(-24, -20), eye=0), dict(lean=-18, b=2, R=(14, -24), Q=(-26, -22), eye=0), dict(lean=-9, b=1), dict(lean=-3)]
    A_ += [dict(lean=-12, eye=0), dict(lean=-18, drop=5, eye=0, R=(18, -10), Q=(-24, -12)), dict(drop=13, eye=0, R=(20, -7), Q=(-20, -7)), dict(drop=22, eye=0, R=(18, -4), Q=(-17, -4)), dict(z=.8), dict(z=.95), dict(z=1.05), dict(z=1.05)]
    return A_
def sheet(name, big):
    l = moves(big)
    @pic(name, 9, len(l))
    def _(a, i, t): q = dict(l[i]); z = q.pop('z', 0); rubble(a, big, z) if z else golem(a, big, **q)
sheet('mag_golem', False); sheet('mag_giant', True)
# ---- вода поля: клетки реки и топи, разлив и большие волны
def pond(a, i, t, mat, foam, r=35.9):
    q = hexa(r); a.P(mat, *q, vol=0, ink=False)
    for j, (y, x, L) in enumerate(((-24, -6, 9), (-16, 10, 13), (-9, -16, 12), (-1, 4, 15), (7, -12, 11), (14, 12, 10), (22, -3, 8))):
        k = x + 3.4 * sn(t, j * 1.7); a.l(mat, 3, 1.5, k - L * .6, y, k - L * .2, y - 1.4, k + L * .2, y, k + L * .6, y - 1.2); a.l(mat, 1, 1.3, k - L * .4, y + 3.4, k + L * .5, y + 3)
        if (j + i) % 4 == 0: a.l(foam, 4, 1.3, k - 2, y - 1.4, k + 3, y - .8)
@pic('hexw', 5, 4)
def _(a, i, t): pond(a, i, t, 'sea', 'white')
@pic('hexbog', 3, 4)
def _(a, i, t):
    pond(a, i, t, 'moss', 'slime')
    for j, (x, y) in enumerate(((-13, -8), (12, 6), (-4, 15), (9, -16))): r = (1.4, 2.6, 3.6, 0)[(i + j) % 4]; a.E('slime', x, y, r, r * .8, vol=1) if r else a.l('slime', 4, 1.2, x - 3, y, x + 3, y)
def foamy(a, pts, t, s=1.):
    """пена комками: каждый комок дышит сам по себе"""
    for j, (x, y, r) in enumerate(pts): k = r * s * (1 + .13 * sn(t, j * 2.1)); a.E('white', x + sn(t, j) * .8, y, k, k * .86, vol=2)
    for j, (x, y, r) in enumerate(pts): a.E('white', x - r * .2, y - r * .25, r * .5 * s, r * .4 * s, vol=0, ink=False, lift=1)
def curl(a, i, t):
    """большая волна сбоку: крутая спина, гребень загнулся вперёд, под ним тёмная впадина, внизу бурлит пена"""
    s = sn(t) * 2; c = sn(t, 1.2) * 1.6
    a.S('sea', -60, 9, -50, -4, -38, -22, -25, -46 + s, -8, -66 + s, 13, -73 + c, 33, -66 + c, 46, -51 + s, 48, -39, 40, -46, 30, -51, 20, -45, 14, -31, 16, -14, 26, -1, 44, 9, 10, 13, -30, 13, vol=5)
    a.S('navy', 34, -51, 22, -47, 14.4, -32, 16, -14, 26, -2, 38, 6, 27, 2, 12, -4, 5, -20, 7, -38, 16, -51, 27, -55, vol=1, ink=False)
    for j in range(5):                                             # струи бегут вверх по спине волны
        u = (t + j / 5) % 1; x = -46 + j * 11; a.l('aqua', 3, 1.9, x, 7, x + 9, -12 - j * 4, x + 21, -34 - j * 6 + s, x + 34, -47 - j * 4 + s); a.l('white', 4, 1.6, x + 21 * u, 4 - 38 * u - j * 4 * u, x + 21 * u + 5, -5 - 38 * u - j * 5 * u)
    a.l('aqua', 4, 1.7, 10, -8, 6, -22, 9, -38, 18, -48); a.l('aqua', 3, 1.4, 18, -2, 11, -14, 11, -29)
    foamy(a, ((-13, -64 + s, 5), (-3, -71 + s, 6), (8, -75 + c, 6.6), (19, -74 + c, 6.6), (30, -69 + c, 6.4), (39, -61 + c, 6), (46, -52 + s, 5.4), (49, -42 + s, 4.2)), t)
    for j, (x, y) in enumerate(((44, -33), (51, -29), (38, -36), (55, -38))): a.S('white', x - 2.4, y - 5, x + 2.4, y - 5, x + 1 + s * .4, y + 5 + (i + j) % 3 * 2, vol=1)      # когти пены срываются с гребня
    foamy(a, ((-56, 9, 4.4), (-44, 11, 5.4), (-30, 12, 5), (-14, 13, 5.6), (2, 12, 6), (17, 12, 7), (31, 10, 7.4), (44, 9, 6.6), (55, 10, 4.6)), t + .3)
@pic('mag_curl', 11, 6)
def _(a, i, t): curl(a, i, t)
@pic('mag_curls', 11, 6)
def _(a, i, t):
    with a.at(0, 2, 0, .74, .74): curl(a, i, t)
def swell(a, i, t, back=False):
    """волна в лицо: горб воды с загнутым гребнем. Соседние горбы ставятся внахлёст и сливаются в одну стену"""
    s = [2.4 * sn(t, j * 1.3) for j in range(7)]
    top = (-46, -14, -38, -34 + s[1], -26, -50 + s[2], -12, -59 + s[3], 2, -62 + s[4], 16, -58 + s[3], 29, -49 + s[2], 39, -33 + s[1], 46, -14)
    a.S('sea', -50, 9, *top, 50, 9, 26, 14, -26, 14, vol=5)
    if not back: a.S('navy', -33, -18, -28, -36 + s[2], -14, -47 + s[3], 2, -50 + s[4], 17, -46 + s[3], 30, -35 + s[2], 34, -18, 20, -26, 2, -31, -18, -27, vol=1, ink=False)
    for j in range(9):
        x = -36 + j * 9; h = 1 - (x / 52) ** 2; u = (t + j * .37) % 1; a.l('aqua', 3, 1.7, x * .72, -34 * h - 4, x * .92, -14 * h, x * 1.08, 7); a.l('white', 4, 1.6, x * (1.04 - .3 * u), 5 - 44 * u * h, x * (1.01 - .3 * u), -4 - 44 * u * h)
    foamy(a, [(top[2 * j], top[2 * j + 1] - 1, (3.6, 5, 6.2, 7, 7.2, 7, 6.2, 5, 3.6)[j]) for j in range(9)] + [(x, y + s[2] * .6, 5) for x, y in ((-32, -43), (-19, -56), (-5, -62), (9, -61), (23, -54), (35, -41))], t)
    if not back: [a.S('white', x - 2.6, y - 5 + s[j], x + 2.6, y - 5 + s[j], x + .4, y + 5 + (i + j) % 3 * 2.4, vol=1) for j, (x, y) in enumerate(((-24, -40), (-11, -47), (2, -49), (15, -46), (27, -38)))]
    foamy(a, [(-48 + j * 12, 10 + (j % 2) * 2.4, 5 + j % 3) for j in range(9)], t + .4)
@pic('mag_wall', 11, 6)
def _(a, i, t): swell(a, i, t)
@pic('mag_wallb', 11, 6)
def _(a, i, t): swell(a, i, t, True)
# струя: сперва все тёмные шарики, потом все светлые, выходит сплошная лента с обводкой
@pic('mag_blobk')
def _(a, i, t): a.E(K, 0, 0, 8.4, 8, vol=0, ink=False)
@pic('mag_blob', 10, 3)
def _(a, i, t): a.E('sea', 0, 0, 6.8, 6.4, vol=2, ink=False); a.E('aqua', -1.4, -1.8 + i * .6, 3.4, 2.6, vol=0, ink=False, lift=1); a.tone('white', 4, -3 + i, -3, -2 + i, -3)
# хлыст: круги от толстого к тонкому (кадр — толщина), сперва все тёмные, потом светлее: выходит гнутый столб воды
LR = (15, 13.4, 11.8, 10.2, 8.8, 7.4, 6.2, 5, 3.8, 2.8)
@pic('mag_lk', 1, 10)
def _(a, i, t): a.E(K, 0, 0, LR[i] + 1.7, LR[i] + 1.5, vol=0, ink=False)
@pic('mag_ls', 1, 10)
def _(a, i, t): a.E('sea', 0, 0, LR[i], LR[i] * .97, vol=0, ink=False, lift=-1)
@pic('mag_lm', 1, 10)
def _(a, i, t): a.E('sea', 0, 0, LR[i] * .78, LR[i] * .78, vol=0, ink=False, lift=1)
@pic('mag_la', 1, 10)
def _(a, i, t): a.E('aqua', 0, 0, LR[i] * .4, LR[i] * .4, vol=0, ink=False, lift=0)
@pic('mag_lw', 1, 10)
def _(a, i, t): r = max(1.2, LR[i] * .2); a.E('white', 0, 0, r, r * 1.25, vol=0, ink=False, lift=1)
@pic('mag_tip', 14, 4)
def _(a, i, t): foamy(a, [(-5, 0, 3.6), (1, -4, 4.2), (5, 1, 3.8), (0, 4, 3.4)], t)
def pool(a, i, t, w, h):
    """озерцо на земле: неровный край, пена по кромке, рябь; кадры 0–3 растёт, 4–7 стоит"""
    k = (.35, .62, .84, .96, 1, 1, 1, 1)[i]; g = random.Random(4); J = [1 + g.uniform(-.13, .12) for _ in range(20)]; q = i % 4 / 4
    f = lambda s: blob(20, lambda j, z: (w * k * s * J[j] * math.sin(z), h * k * s * J[(j + 3) % 20] * math.cos(z)))
    a.S('earth', *f(1.13), vol=0, ink=False, lift=-1); a.S('white', *f(1.04), vol=0, ink=False); a.S('sea', *f(.93), vol=0, ink=False, lift=1); a.S('sea', *f(.74), vol=0, ink=False); a.S('sea', *f(.44), vol=0, ink=False, lift=-1)
    for j, (x, y) in enumerate(((-.5, -.3), (.4, -.45), (-.2, .4), (.5, .3), (0, -.05))): X, Y = x * w * k + 2 * sn(q, j * 1.7), y * h * k; a.l('aqua', 3, 1.3, X - 5, Y, X, Y - 1, X + 5, Y)
@pic('mag_pool', 8, 8)
def _(a, i, t): pool(a, i, t, 27, 14)
@pic('mag_poolb', 8, 8)
def _(a, i, t): pool(a, i, t, 40, 20)
@pic('mag_ring', 9, 4)
def _(a, i, t):
    """вода расступилась вокруг столба: два кольца пены"""
    foamy(a, [(19 * math.cos(j * TAU / 11 + .2), 9 * math.sin(j * TAU / 11 + .2), 2.6 + (j + i) % 3 * .7) for j in range(11)], t); [a.l('white', 4, 1.4, *[v for z in range(5) for v in ((25 + 3 * t) * math.cos(q + z * .16), (12.5 + 1.6 * t) * math.sin(q + z * .16))]) for q in (.3, 1.9, 3.5, 5.1)]
def wade(a, t, back):
    """боец стоит в воде: тонкая полоска пены по ногам, отражение дрожит под ним, круги расходятся. Дальняя половина кругов рисуется до бойца, ближняя — поверх"""
    if not back:
        for j, (y, w) in enumerate(((5, 15), (8, 13), (11, 9), (14, 6))): x = 1.8 * sn(t, j * 1.5); a.L('navy', 2.2, x - w, y, x + w, y, vol=0, ink=False)
        [a.l('aqua', 4, 1.2, x + 2 * sn(t, y), y, x + 6 + 2 * sn(t, y), y) for x, y in ((-10, 6.4), (3, 9.6), (-5, 12.6))]
    for k in (0, .5):
        u = (t + k) % 1; r = 17 + 17 * u; w = 2.3 - 1.5 * u; m, c = ('white', 4) if u < .55 else ('aqua', 3 if u < .8 else 2)
        for j in range(4):
            q0 = (180 if back else 0) + j * 45 + 5 + 6 * u; a.l(m, c, w, *[v for z in range(5) for v in (r * math.cos(math.radians(q0 + z * (8.6 - 3 * u))), r * .4 * math.sin(math.radians(q0 + z * (8.6 - 3 * u))))])
    if not back: a.l('white', 4, 2.2, *[v for z in range(9) for v in (-14.5 + z * 3.6, (0, 2.2, 3.6, 4.4, 4.6, 4.4, 3.6, 2.2, 0)[z] + .8 * sn(t, z * 1.4))]); [a.E('white', s * 14 + .8 * sn(t, s), .4, 2, 1.5, vol=0, ink=False) for s in (-1, 1)]
@pic('mag_wade', 7, 8)
def _(a, i, t): wade(a, t, False)
@pic('mag_wadeb', 7, 8)
def _(a, i, t): wade(a, t, True)
# огромный столб воды из лужи складывают из трёх картинок: ствол (узор повторяется каждые 60 точек), шапка наверху, бурун внизу
@pic('mag_gshaft', 14, 6)
def _(a, i, t):
    e = lambda s: [v for j in range(12) for v in (s * (17 + 1.5 * sn(t - j * 8 / 60)), 6 - 8 * j)]; l, r = e(-1), e(1)
    a.S('sea', *l, *[v for j in reversed(range(12)) for v in r[2 * j:2 * j + 2]], vol=5)
    for j in range(-1, 4):
        y = 6 - 20 * j - 20 * t; a.l('sea', 1, 4, -14, y + 5, -5, y - 1, 6, y - 7, 14, y - 15); a.l('aqua', 3, 2.6, -15, y, -5, y - 6, 6, y - 12, 15, y - 20); a.l('white', 4, 1.8, -13, y - 2, -5, y - 7, 3, y - 11.4)
    for j in range(4): y = 2 - 20 * j - 20 * t; a.l('white', 4, 1.6, (6, -3, 10, 2)[j], y, (6, -3, 10, 2)[j], y - 8)
@pic('mag_gtop', 14, 6)
def _(a, i, t):
    for s in (-1, 1):
        for x0, dx, dy in ((9, 34, 40), (5, 22, 20)): a.S('sea', s * x0, 16, s * (x0 + 5), -8, s * (x0 + dx * .6), -14, s * (x0 + dx - 2), -4, s * (x0 + dx + 3), dy * .5, s * (x0 + dx + 1), dy + 3 * sn(t, dx), s * (x0 + dx - 6), dy * .55, s * (x0 + dx * .5), 4, s * (x0 + 4), 16, vol=3); a.l('white', 4, 1.8, s * (x0 + 6), -7, s * (x0 + dx * .6), -12, s * (x0 + dx - 3), -3, s * (x0 + dx), dy * .4)
    a.S('sea', -17, 24, -18, 4, -10, -10, 10, -10, 18, 4, 17, 24, vol=4); [a.l('white', 4, 1.8, x, 20 - 6 * ((i + n) % 3), x * 1.1, 8 - 6 * ((i + n) % 3)) for n, x in enumerate((-10, -2, 7, 12))]
    foamy(a, [(x + 1.6 * sn(t, x), -12 + abs(x) * .26 + 2 * sn(t, x * 2), 8.4 - abs(x) * .1) for x in (-30, -20, -10, 0, 10, 20, 30)], t)
    [a.E(('white', 'aqua')[j % 2], (-50, -38, -14, 12, 38, 50)[j], (-2, -18, -28, -26, -20, 0)[j] + 5 * ((i + j) % 4), 2.8, 3.2, vol=1) for j in range(6)]
@pic('mag_gbase', 12, 6)
def _(a, i, t):
    for x, h in ((-30, 15), (-21, 24), (21, 25), (31, 14)): k = h * (.8 + .2 * sn(t, x)); a.S('sea', x - 6, 5, x - 3 + x * .1, 2 - k * .7, x + x * .25, 2 - k, x + 4 + x * .1, 2 - k * .6, x + 6, 5, vol=2); a.E('white', x + x * .25, 2 - k, 2.8, 2.6, vol=1)
    foamy(a, [(-36 + j * 8, 4 + 7 * math.sin(j / 9 * math.pi) + 1.4 * sn(t, j), 5.4 + (j + i) % 3) for j in range(10)], t + .3)
@pic('mag_wet', 3, 1)
def _(a, i, t): a.S('sea', -27, 1, -18, -9, -2, -11, 14, -9, 27, -2, 22, 8, 6, 12, -14, 11, vol=0, ink=False); a.S('sea', -18, 0, -6, -6, 10, -5, 18, 0, 6, 6, -10, 6, vol=0, ink=False, lift=1); [a.l('aqua', 4, 1.3, x, y, x + 7, y) for x, y in ((-12, -3), (3, 2), (-6, 6))]
# берег: шесть сторон клетки, снизу полоска пены на песке, сверху виден земляной обрыв
@pic('shore', 1, 6)
def _(a, i, t):
    q = hexa(35.9); z = q + q; x0, y0, x1, y1 = z[2 * i:2 * i + 4]; g = random.Random(i * 7 + 1); up = i in (3, 4); inn = lambda x, y, k: (x * (1 - k), y * (1 - k)); W = 8 if up else 5
    pts = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u) for u in (0, .17, .34, .5, .67, .84, 1)]; low = [(x + (0 if n in (0, 6) else g.uniform(-1.4, 1.4)) - x * W / 36, y - y * W / 36 + (g.uniform(-1, 1) if 0 < n < 6 else 0)) for n, (x, y) in enumerate(pts)]
    foam = [(x - x * 3 / 36, y - y * 3 / 36) for x, y in low]
    a.l('white', 3, 2.2, *[c for p in foam for c in p]); a.P('earth', *[c for p in pts for c in p], *[c for p in reversed(low) for c in p], vol=0, ink=False); a.l('earth', 1, 1.6, *[c for p in low for c in p]); a.l('turf', 3, 1.6, *[c for p in pts for c in p])
    for n in (1, 3, 5): x, y = low[n]; a.E('hstone', x, y, 2.6, 2, vol=1)
@pic('foam', 5, 6)
def _(a, i, t):
    """кромка разлива: пенный валик по стороне клетки"""
    z = hexa(33.5) * 2; x0, y0, x1, y1 = z[2 * i:2 * i + 4]; foamy(a, [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 3 + (n % 2) * 1.1) for n, u in enumerate((.03, .2, .36, .52, .68, .84, .98))], i / 6)
def bridge(a):
    """мост через реку: сваи в воде, доски поперёк, перила"""
    g = random.Random(5)
    for y in (-46, -8, 32): [(a.L('bark', 6, k * 54, y, k * 54, y + 17, vol=2), a.l('white', 3, 1.6, k * 54 - 6, y + 17, k * 54 + 6, y + 17)) for k in (-1, 1)]
    a.P(K, -52, -60, 56, -60, 58, 49, -50, 49, vol=0, ink=False)
    for j in range(14):
        y = -61 + j * 7.8; o = g.uniform(-1.6, 1.6); a.P('wood', -53 + o, y, 53 + o, y, 53 + o, y + 7, -53 + o, y + 7, vol=0, lift=(0, -1, 0, 1, 0)[j % 5]); a.l('wood', 3 + (j % 5 == 3), 1.1, -51 + o, y + 1.4, 51 + o, y + 1.4); x = g.uniform(-30, 20); a.l('wood', 0, 1, x, y + 4.4, x + g.uniform(10, 22), y + 4.4); [a.tone('grey', 3, q, y + 3) for q in (-47, 47)]
        if j % 4 == 2: x = g.uniform(-40, 40); a.l(K, 0, 1.2, x, y, x + .6, y + 7)
    for k in (-1, 1):
        a.L('wood', 4.4, k * 55, -70, k * 55, 40, vol=1)
        for y in (-62, -28, 6, 40): a.P('bark', k * 55 - 3.4, y - 13, k * 55 + 3.4, y - 13, k * 55 + 3.4, y + 9, k * 55 - 3.4, y + 9, vol=2); a.P('wood', k * 55 - 4.4, y - 16, k * 55 + 4.4, y - 16, k * 55 + 4.4, y - 12, k * 55 - 4.4, y - 12, vol=1)
@pic('most')
def _(a, i, t):
    with a.at(0, -14): bridge(a)      # на поле рисуется на 14 точек ниже: в кадр снизу не влезают сваи
if __name__ == '__main__': main('mag')
