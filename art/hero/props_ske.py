"""Картинки способностей и критов Скелета: python -B hero/props_ske.py -> props_ske.png и props_ske.json. Точка (0, 0) — земля под предметом, у летящего — его середина."""
from props import *
import props
from looks_ske import nhand, pose_, tline, bez, snakehead, HANDS
from skeletons import smallskull, flames
P.clear(); SPEC.clear(); T = math.tau
def soft(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def torn(a, w, k=1, front=False, seed=0):
    """разорванная земля: яма и комья по краю. front — ближний край, он закрывает то, что лезет из ямы"""
    if not front: a.S('earth', -w, 0, -w * .6, -w * .34 * k, w * .5, -w * .36 * k, w, 0, w * .5, w * .32, -w * .6, w * .3, vol=1); a.E(INK, 0, -w * .02, w * .74, w * .22 * k, vol=0, ink=False)
    for i in range(5):
        x = (-.82 + .41 * i) * w + (i * 7 + seed) % 3 - 1; y = (w * .3 if front else -w * .3) * math.sqrt(max(0, 1 - (x / w) ** 2)); r = 2.2 + (i * 5 + seed) % 3 * .7
        a.P('earth', x - r, y + 1.4, x - r * .5, y - r * 1.1, x + r * .7, y - r * .9, x + r, y + 1.4, vol=1, lift=(i + seed) % 2)
# ---- руки ночи и костяные руки
def reachhand(a, x, k, g, side, L, m, claw, bony=False, s=.95, tip=0):
    """рука выросла из земли на k, пальцы сжаты на g; side — в какую сторону она хватает"""
    X, Y = x + side * (3 + 5 * g), 2 - L * k; q = side * (4 + 26 * g) + tip
    if bony:
        for z in (-1.7, 1.7): a.L(m, 2.2, x + z, 4, X + z * .7, Y, vol=1)
    else: tline(a, m, bez((x - side * 3, 5), (x - side * 5, 2 - L * k * .5), (X, Y)), 9, 5.4, rim=4); [a.P(m, x - side * (5 + z), 2 - L * k * z / 9, x - side * (10 + z), -4 - L * k * z / 9, x - side * (4 + z * .6), -5 - L * k * z / 9, vol=0) for z in (2, 5) if k > .6]
    with a.at(X, Y, q, side, 1): nhand(a, pose_('open', 'hook', g), m, claw, s, bony)
GRAB = ((.15, 0), (.5, 0), (.85, 0), (1.08, -.1), (1, .25), (.96, .75), (.9, 1), (.92, .9))
def grab(front, m, claw, bony=False, L=24):
    def f(a, i, t):
        k, g = GRAB[i]; torn(a, 25 if front else 20, 1, False, 1) if not front else None
        if front: reachhand(a, -21, k, g, 1, L, m, claw, bony); reachhand(a, 21, k * (.94 if i < 4 else 1), g, -1, L - 3, m, claw, bony); torn(a, 25, 1, True, 2)
        else: reachhand(a, -9, k, g * .7, 1, L + 21, m, claw, bony, .9); reachhand(a, 12, k * .96, g * .6, -1, L + 13, m, claw, bony, .85)
    return f
for n, z in dict(night=('shade', 'viol'), bone=('bone', 'bone', True), ice=('dbone', 'ice', True)).items(): pic('ske_%s_f' % n, 13, 8)(grab(True, *z)); pic('ske_%s_b' % n, 13, 8)(grab(False, *z))
@pic('ske_lone', 11, 8)
def _(a, i, t):
    """одинокая рука ночи шарит в воздухе"""
    k = (.2, .7, 1.05, 1, 1, 1, .9, .5)[i]; torn(a, 12, 1); q = 9 * math.sin(i * 1.4); tline(a, 'shade', bez((0, 4), (-6, -12 * k), (q * .3, -22 * k)), 8, 5, rim=4)
    with a.at(q * .3, -22 * k, q, .9): nhand(a, pose_('open', 'claw', .5 + .5 * math.sin(i * 1.7)))
    torn(a, 12, 1, True)
@pic('ske_gloom', 8, 6)
def _(a, i, t):
    """пятно ночи на клетке: щупальца по земле, в темноте мигают глаза"""
    k = min(1, .5 + i * .25)
    def tongue(x, h, b, lean, tone=-1):      # язык тьмы: широкий снизу, острый загнутый кончик
        w = 2.4 * math.sin(t * T + x); X = x + lean + w; a.S('shade', x - b, 1, x - b * .8 + w * .3, -h * .42 * k, X - 1, -h * k, X + lean * .5 + 1, -h * k - 1, x + b * .5 + w * .5, -h * .5 * k, x + b, 1, vol=2, lift=tone); a.l('shade', 4, 1, x - b * .55 + w * .3, -h * .36 * k, X - .6, -h * k + 2)
    for z in ((-12, 15, 4.6, -5), (1, 23, 5.4, 3), (13, 13, 4.6, 6)): tongue(*z)
    a.E('shade', 0, 2, 25 * k, 6.4 * k, vol=1, lift=-1); a.E(INK, 0, 2, 20 * k, 4 * k, vol=0, ink=False)
    for z in ((-21, 8, 3.4, -4), (-6, 10, 3.6, -3), (7, 9, 3.4, 4), (21, 7, 3.2, 5)): tongue(z[0] * k, *z[1:], 0)
    for j, (x, y) in enumerate(((-15, 2.6), (-1, 4), (11, 2))):
        h = (0, .7, 1.6, 1.6, 1.6, .7)[(i + j * 2) % 6]
        if h: [a.P('viol', x + z * 1, y + h * .4, x + z * 4.4, y - h, x + z * 3.4, y + h * .9, vol=0, ink=False, lift=1) for z in (-1, 1)]
@pic('ske_dread', 9, 8)
def _(a, i, t):
    """страх встаёт у врага за спиной: рваный саван, пустое лицо, две руки над плечами"""
    k = soft((i + 1) / 4); w = math.sin(t * T) * 2; y = -60 * k
    for z in (-1, 1): [a.P('shade', z * 13, y * f, z * (27 + 2 * g) + w, y * f + 13 + g * 2, z * 14, y * f + 15, vol=1, lift=-1) for g, f in enumerate((.5, .3, .12))]      # клочья савана
    a.P('shade', -19, 6, -23, y * .3, -21, y * .56, -14, y * .72, -11, y * .92, -3, y * 1.02, 3 + w, y * 1.13, 6, y * 1.0, 12, y * .9, 14, y * .72, 21, y * .56, 23, y * .3, 19, 6, 14, -2, 9, 7, 4, -1, 0, 8, -5, -1, -9, 7, -14, -2, vol=4, lift=-1)
    a.l('shade', 4, 1, -20, y * .54, -13, y * .72, -10, y * .91, -2, y * 1.01, 3 + w, y * 1.11); [a.l('shade', 0, 1.4, x, y * .5, x * 1.3 + w * .5, -2) for x in (-11, -4, 5, 12)]
    a.S(K, -9.6, y * .7, -8, y * .9, 0, y * .99, 8.6, y * .9, 10, y * .7, 7, y * .47, 0, y * .4, -7, y * .47, vol=0, ink=False)
    if k > .4:
        for z in (-1, 1): a.P('viol', z * 1.4, y * .72, z * 5, y * .8, z * 9, y * .86, z * 7.6, y * .73, z * 4, y * .69, vol=0, ink=False, lift=1); a.tone('white', 4, z * 5, y * .77)
        o = .13 + .04 * math.sin(i * 1.6); a.S('viol', -6.4, y * .62, 0, y * .6, 6.4, y * .62, 5, y * (.6 - o), 0, y * (.56 - o), -5, y * (.6 - o), vol=0, ink=False, lift=-2)
        for x in (-4.4, -1.5, 1.5, 4.4): a.P('white', x - 1.4, y * .62, x + 1.4, y * .62, x, y * .62 + 4.4, vol=0, ink=False); a.P('white', x - 1.1, y * (.585 - o), x + 1.1, y * (.585 - o), x, y * (.585 - o) - 3.4, vol=0, ink=False)
        q = min(1, max(0, (i - 2) / 3))
        for z in (-1, 1):
            tline(a, 'shade', bez((z * 15, y * .58), (z * 31, y * .66), (z * 27, y * .92)), 7, 4.4, rim=4)
            with a.at(z * 27, y * .92, -z * 20, -z, 1): nhand(a, pose_('open', 'hook', q), s=.8)
# ---- крик рога: волна с раскрытой пастью
def wail(m, eye, song=False):
    def f(a, i, t):
        o = (2.2, 3.8, 5, 3.8)[i]; ar = lambda R, q, c=-12, e=1.12: (c + R * math.cos(math.radians(q)), R * e * math.sin(math.radians(q)))
        def moon(R, th, Q, lift, **k):
            qs = [-Q + 2 * Q * n / 14 for n in range(15)]; a.P(m, *[v for q in qs for v in ar(R, q)], *[v for q in qs[::-1] for v in ar(R - th * math.cos(math.pi / 2 * q / Q) ** .7, q)], lift=lift, **k)
        moon(12 + i % 2, 4.6, 50, -1, vol=1); moon(20 + (i + 1) % 2, 5.4, 58, 0, vol=1); moon(37, 15, 66, 0, vol=2)      # два отголоска и сама волна
        qs = [-44 + 88 * n / 12 for n in range(13)]; W = lambda q: o * math.cos(math.pi / 2 * q / 46) ** .6
        a.P(K, *[v for q in qs for v in ar(29.6 + W(q), q)], *[v for q in qs[::-1] for v in ar(29.6 - W(q), q)], vol=0, ink=False); a.P('ruby', *[v for q in (-20, 0, 20) for v in ar(29.6 + W(q) * .3, q)], *[v for q in (20, 0, -20) for v in ar(29.6 - W(q) * .5, q)], vol=0, ink=False, lift=-1)
        for n in range(8):      # пасть во всю волну
            q = -36 + n * 10.3; z = 1 if n % 2 else -1; a.P('white', *ar(29.6 + z * (W(q) + .8), q - 4.4), *ar(29.6 + z * (W(q) + .8), q + 4.4), *ar(29.6 - z * W(q) * .7, q), vol=0, ink=False)
        a.l(m, 4, 1.4, *[v for q in range(-54, 20, 6) for v in ar(35.8, q)])
        for q in (-54, 54): x, y = ar(33, q); a.E(eye, x, y, 1.6, 1.3, vol=0, ink=False, lift=1)
    return f
pic('ske_wail', 12, 4)(wail('purp', 'viol')); pic('ske_song', 12, 4)(wail('emer', 'soul'))
# ---- взгляд
def eyeball(a, r, o, iris, pup=1., vein=True):
    """глаз в костяных веках: o — насколько открыт"""
    h = r * .72 * o
    a.S('dusk', -r * 1.34, 0, -r * .7, -h - r * .3, 0, -h - r * .42, r * .7, -h - r * .3, r * 1.34, 0, r * .7, h + r * .3, 0, h + r * .4, -r * .7, h + r * .3, vol=2)
    for q in (-56, -28, 0, 28, 56): u, w = d(q); a.P('dbone', u * r * 1.0 - 2, w * (h + r * .26) , u * r * 1.5, w * (h + r * .84), u * r * 1.0 + 2, w * (h + r * .26), vol=1)
    if o < .12: a.L(K, 1.6, -r, 0, 0, r * .14, r, 0, vol=0, ink=False); return
    a.S('white', -r, 0, -r * .5, -h, r * .5, -h, r, 0, r * .5, h, -r * .5, h, vol=2)
    if vein and r > 8: [a.l('ruby', 2, 1, x * r, y * h, x * r * .7, y * h * .6 + 1, x * r * .56, y * h * .7) for x, y in ((-.86, .1), (.86, .16), (-.6, -.6), (.6, .66))]
    R = min(r * .5, h * .94); a.E(iris, 0, 0, r * .5, R, vol=1, ink=False); a.E(iris, 0, 0, r * .36, R * .72, vol=0, ink=False, lift=1); a.E(K, 0, 0, max(1, r * .15 * pup), R * .86, vol=0, ink=False); a.E('white', -r * .2, -R * .42, r * .1, r * .1, vol=0, ink=False)
@pic('ske_eye', 12, 8)
def _(a, i, t): eyeball(a, 19, (.05, .4, .85, 1, 1.05, 1, 1, 1)[i], 'amber', (1.6, 1.6, 1.8, 1.6, 1, .7, .6, .6)[i])
@pic('ske_eyelet', 7, 8)
def _(a, i, t): eyeball(a, 6.6, (.05, .6, 1, 1, 1, 1, .1, 1)[i], 'amber', 1.4, False)
@pic('ske_gaze', 12, 4)
def _(a, i, t):
    """взгляд летит: зрачок в огне"""
    for j in range(4): x = -9 - j * 8; a.S('amber' if j < 2 else 'dgold', x + 7, -6 + j * 1.2, x - 6, -4 + j + 2 * math.sin(t * T + j), x - 9, 0, x - 6, 4 - j + 2 * math.sin(t * T + j), x + 7, 6 - j * 1.2, vol=1, ink=j < 2)
    a.S('amber', -10, -5, 0, -8, 9, -4, 14, 0, 9, 4, 0, 8, -10, 5, vol=2, lift=1); a.S(K, 1, -5, 4, 0, 1, 5, -2, 0, vol=0, ink=False); a.tone('white', 4, 5, -3, 6, -3)
@pic('ske_snake', 12, 4)
def _(a, i, t):
    with a.at(0, 0, 90, 2.1): snakehead(a, 'moss', 'ruby', (0, 1.2, 2.2, 1.4)[i])
@pic('ske_scale')
def _(a, i, t): a.E('moss', 0, 0, 5.4, 4.6, vol=2, lift=1); a.l('moss', 0, 1, -2, -3, 0, 0, -2, 3); a.tone('dgold', 3, 2, 1, 2, -2)
@pic('ske_crust', 11, 7)
def _(a, i, t):
    """камень ползёт по врагу снизу вверх пластами"""
    h = (6, 12, 18, 24, 28, 28, 28)[i]
    for j in range(16):
        y = -(j // 3) * 9.4; x = (-13, 0, 13)[j % 3] * (1 - .05 * (j // 3)) + (5 if j // 3 % 2 else -1)
        if -y < h and (j * 7 % 5 or -y < 12): z = 7.4 - j // 3 * .5; a.P('hstone', x - z, y + 2, x - z * .8, y - 5, x - 1, y - 8, x + z * .9, y - 5.4, x + z, y + 1, x + 1, y + 4, vol=2, lift=j % 2)
        if -y < h and j % 5 == 2: a.l('hstone', 0, 1, x - 3, y - 4, x, y - 1, x - 1, y + 2)
    [a.P('hstone', x - 4, 7, x - 2, 1, x + 3, 2, x + 5, 7, vol=1) for x in (-19, -6, 9, 20)]
# ---- удары: свои осколки вместо общих искр с кольцом
def thorn(m, n=9):
    def f(a, i, t):
        k = (.55, 1, 1.1, 1.2, 1.3)[i]; r = random.Random(4)
        for j in range(n):
            q = j * 360 / n + r.uniform(-12, 12); L = r.uniform(17, 31) * k; w = r.uniform(3, 5) * (1, 1, .8, .5, .25)[i]; u, v = d(q); b = (3, 4, 11, 19, 26)[i]
            a.P(m, u * b - v * w, v * b + u * w, u * (L + b * .4), v * (L + b * .4), u * b + v * w, v * b - u * w, u * b * .8, v * b * .8, vol=1, lift=1 if j % 2 else 0)
        if i < 2: a.P(m, *[v for j in range(12) for v in ((12 if j % 2 else 6) * k * d(j * 30)[0], (12 if j % 2 else 6) * k * d(j * 30)[1])], vol=0, ink=False, lift=2)
    return f
for n, m in dict(ice='ice', viol='viol', amber='amber', steel='steel', bone='bone').items(): pic('ske_hit_' + n, 15, 5)(thorn(m))
@pic('ske_hit_red', 14, 6)
def _(a, i, t):
    r = random.Random(9); k = (i + 1) / 6
    if i < 4: a.S('blood', *[v for j in range(14) for v in (((20 if j % 2 else 9) + r.uniform(-3, 5)) * min(1, .5 + k) * d(j * 25.7)[0], ((18 if j % 2 else 8) + r.uniform(-3, 5)) * min(1, .5 + k) * d(j * 25.7)[1])], vol=2); a.S('ruby', -5, -4, 3, -6, 6, 1, 0, 6, -6, 3, vol=0, ink=False)
    for j in range(9): u, v = d(j * 40 + r.uniform(-14, 14)); L = r.uniform(18, 34) * k ** .6; x, y = u * L, v * L + 22 * k * k; z = r.uniform(1.8, 3.4) * (1.2 - k * .6); a.S('blood', x, y - z * 1.7, x + z, y + z * .4, x, y + z, x - z, y + z * .4, vol=1, lift=1)
@pic('ske_hit_soul', 13, 6)
def _(a, i, t):
    k = (.7, 1.2, 1.5, 1.4, 1., .5)[i]; flames(a, 0, 14, 2. * k, 'soul', i * .21, 5)
    if i < 4: smallskull(a, 0, 0 - i * 6, 2. - i * .25, 0, 'soul')
# ---- кости: каждая своя
@pic('ske_bone1')
def _(a, i, t): a.L('bone', 3.4, -8, 0, 8, 0, vol=1); [a.E('bone', x, y, 2.6, 2.4, vol=1) for x in (-9, 9) for y in (-1.8, 1.8)]
@pic('ske_bone2')
def _(a, i, t): tline(a, 'bone', bez((-10, 5), (0, -11), (11, 4)), 4, 1.4, rim=4)
@pic('ske_bone3')
def _(a, i, t): a.P('bone', -8, -3, 3, -4, 12, 0, 3, 2.6, -8, 3, -5, 0, vol=1); a.l('bone', 0, 1, -4, 0, 5, -.6)
@pic('ske_bone4')
def _(a, i, t): [a.P('bone', x - 2.6, 2.4, x - 2, -2.6, x, -6, x + 2, -2.6, x + 2.6, 2.4, vol=1) for x in (-6.4, 0, 6.4)]; a.L('bone', 3, -8, 2, 8, 2, vol=1)
@pic('ske_plate', 12, 4)
def _(a, i, t):
    k = (1.35, 1.1, .95, 1)[i]
    with a.at(0, 0, 0, k): a.S('bone', -13, -11, 0, -14, 13, -11, 12, 2, 0, 13, -12, 2, vol=3); a.L('dbone', 2, 0, -12, 0, 10, vol=0, ink=False); [a.l('dbone', 1, 1.6, s * 1, y, s * 9, y - 3) for s in (-1, 1) for y in (-5, 0, 5)]; [a.E('dbone', s * 10, -9, 1.6, 1.6, vol=1) for s in (-1, 1)]
@pic('ske_ribs', 14, 6)
def _(a, i, t):
    """рёбра выстрелили из тела вперёд (вправо) и ушли назад"""
    k = (.3, 1, 1.1, 1, .7, .3)[i]
    for y, q, L in ((-15, -20, 30), (-8, -8, 40), (0, 2, 46), (8, 13, 38), (15, 25, 28)):
        with a.at(0, y * .7, q): tline(a, 'bone', bez((-4, 0), (L * .5 * k, -6 if y < 0 else 6), (L * k, 0)), 6, 1, rim=4); [a.E('bone', x, (-2 if y < 0 else 2), 1.8, 1.8, vol=1) for x in (2, 9) if x < L * k * .5]
@pic('ske_storm', 14, 6)
def _(a, i, t):
    """вихрь из костей: каждый осколок виден, крутятся ярусами"""
    B = []
    for j in range(26): r = 9 + j * .95; y = -2 - j * 2.7; q = (j * 137 + i * 60) % 360; u, w = d(q); B.append((w, u * r, y + w * r * .3, q, j))
    for w, x, y, q, j in sorted(B):
        with a.at(x, y, q * 1.3 + j * 20, .62 + .22 * (w + 1) / 2):
            if j % 7 == 3: smallskull(a, 0, 0, 1.3, 0, 'bone' if w > 0 else 'dbone', 'soul')
            elif j % 3: a.P('bone' if w > -.2 else 'dbone', 0, -9, 3.6, 1, 0, 6, -3.6, 1, vol=1)
            else: m = 'bone' if w > -.2 else 'dbone'; a.L(m, 3, -6, 0, 6, 0, vol=1); [a.E(m, z, 0, 2.6, 2.8, vol=1) for z in (-7, 7)]
    for j in range(4): r = 14 + j * 6; y = -10 - j * 17; q = i * 60 + j * 80; a.l('soul', 3, 1.4, *[v for z in range(5) for v in (r * d(q + z * 18)[0], y + r * .3 * d(q + z * 18)[1])])
# ---- черепа со щита и из хора
def flyskull(a, i, t, sing=False, trim=None):
    o = (1, 5, 8, 4)[i]; w = math.sin(t * T) * 2
    a.S('soul', -4, -10, -16, -11 + w, -30, -7 - w, -22, -3 + w, -34, 1 + w, -20, 4 - w, -26, 9, -6, 8, vol=2); a.S('soul', -4, -5, -14, -5 + w, -20, -1, -12, 3 - w, -4, 4, vol=0, ink=False, lift=2)
    a.S('dbone', -4, 6, -2, 4 + o * .5, 4, 7 + o, 11, 5 + o, 13, 3 + o * .8, 10, 3 + o * .4, 4, 3, vol=1); a.S(K, -2, 3, 11, 2, 11, 3 + o * .6, 3, 5 + o * .7, vol=0, ink=False)
    [a.P('white', x - 1.3, 4.4 + o * .8 - (x < 6) * -.6, x + 1.3, 4.4 + o * .8, x, 1.6 + o * .7, vol=0, ink=False) for x in (4.6, 7.8, 10.8)]
    a.S('bone', -9, 1, -11, -7, -6, -14.6, 3, -16, 11, -12, 14, -4, 13, 1.4, 6, 3.6, -3, 5, vol=4); [a.P('white', x - 1.5, 2, x + 1.5, 1.8, x + .2, 6, vol=1) for x in (3.4, 7, 10.8)]
    a.S(K, -1, -6.4, 3, -9, 6, -6, 4.6, -2, 0, -2, vol=0, ink=False); a.S(K, 8.6, -6.4, 11.4, -8, 13, -4.6, 11, -2, 8.6, -3, vol=0, ink=False); [a.E('soul', x, -5, 1.6, 1.6, vol=0, ink=False, lift=2) for x in (3, 11)]; a.P(K, 6.8, -1.4, 8, -3, 8.8, -1, vol=0, ink=False)
    a.l('bone', 0, 1, -4, -14, -2, -10, -5, -8); a.l('bone', 1, 1.2, -2, -10.4, 5, -9); a.S('dbone', -7, 0, -3, 2, -1, 5, -5, 4, vol=0, ink=False)
    if trim: a.L(trim, 3, -9, -10, 0, -13.6, 12, -10, vol=1); [a.P(trim, x - 2, y, x, y - 6, x + 2, y, vol=1) for x, y in ((-6, -12), (1, -14.6), (8, -13))]; a.gem('soul', 1.6, -12.8, 1.5)
pic('ske_biter', 11, 4)(flyskull)
@pic('ske_biter_k', 11, 4)
def _(a, i, t): flyskull(a, i, t, trim='gold')
# ---- дракон
@pic('ske_dragon', 6, 4)
def _(a, i, t):
    """голова костяного дракона на позвонках, смотрит вправо и вниз, пасть раскрывается"""
    o = (0, 7, 14, 13)[i]
    for j in range(8): x, y = -14 - j * 6.4, -2 + 8 * math.sin(j * .55 + .4) + j * 1.4; a.P('dbone', x - 2, y - 4, x - 5, y - 12 + j * .6, x + 3, y - 4, vol=1); a.E('bone', x, y, 6 - j * .3, 5.4 - j * .3, vol=2)
    with a.at(-6, 4, o * 1.5): a.S('dbone', -8, -2, 4, 2, 20, 2, 33, 0, 30, 6, 14, 10, -4, 8, vol=2); [a.P('white', x - 1.8, 2, x + 1.8, 2, x + .6, -5, vol=1) for x in (12, 18, 24, 29)]
    if o: a.S('soul', -6, 0, 10, 0, 18, o * .5, 4, 6 + o * .3, vol=0, ink=False, lift=1)
    with a.at(-6, 0, -o * .7):
        [a.P('dbone', x, y, x - 22, y - 13 + z, x + 7, y - 5, vol=2) for x, y, z in ((-8, -8, 0), (-10, -2, 9))]
        a.S('bone', -13, 2, -14, -9, -4, -17, 8, -15, 14, -9, 26, -8, 37, -4, 38, 1, 30, 3.6, 12, 4, 0, 7, vol=4); [a.P('white', x - 2, 3, x + 2, 3, x + .8, 10, vol=1) for x in (10, 16, 22, 28, 34)]
        a.S(K, -1, -9, 5, -12, 10, -8, 6, -4, 0, -4, vol=0, ink=False); a.E('soul', 5, -7.6, 2.4, 2, vol=0, ink=False, lift=1); a.tone('white', 4, 5, -8); a.S(K, 30, -4, 34, -4.6, 34, -2, 31, -1.6, vol=0, ink=False); a.l('bone', 0, 1, 14, -6, 25, -4); a.L('bone', 2.6, -2, -13.6, 9, -13, vol=1)
@pic('ske_breath', 14, 6)
def _(a, i, t):
    """клуб мертвого огня: родился, вырос, распался на языки"""
    k = (.45, .8, 1.15, 1.4, 1.3, .8)[i]
    flames(a, 0, 8 * k, 1.1 * k, 'emer', i * .2, 4); flames(a, 0, 8 * k, .72 * k, 'soul' if i < 4 else 'emer', i * .27 + .2, 3)
# ---- войско
def spear(a, k):
    torn(a, 9, 1); y = 34 - 64 * k
    if k < .4: torn(a, 9, 1, True, 1); a.P('steel', -3, 1, 0, -9, 3, 1, vol=1); return
    a.L('wood', 3, 0, 6, 0, y - 6, vol=1); a.P('steel', -4.4, y - 5, 0, y - 24, 4.4, y - 5, 0, y - 1, vol=2); a.l('white', 4, 1, -1, y - 8, -.4, y - 17); a.S('wine', 0, y - 1, -9, y + 1, -11, y + 7, -4, y + 5, 0, y + 6, vol=1)
    if k > .4:
        z = -8 * k; [a.L('bone', 2, x, 5, x * .6, z, vol=1) for x in (-2.6, 2.6)]; a.L('rust', 6, 0, 3, 0, z + 5, vol=1); a.E('bone', 0, z, 4.6, 3.8, vol=2); [a.l('bone', 0, 1, x, z - 2, x, z + 2) for x in (-1.6, 1)]
    torn(a, 9, 1, True, 1)
@pic('ske_spear', 16, 6)
def _(a, i, t): spear(a, (.2, .75, 1.12, 1.04, 1, 1)[i])
@pic('ske_grave', 10, 9)
def _(a, i, t):
    """могила раскрылась: плита накренилась, из земли выбирается мертвец"""
    k = soft(i / 6); torn(a, 27, .8 + .2 * k)
    with a.at(-15, -7, -4 - 16 * k): a.P('hstone', -9, 2, -9, -20, -5, -26, 5, -26, 9, -20, 9, 2, vol=3); smallskull(a, 0, -15, .9, 0, 'hstone'); a.l('hstone', 0, 1, -5, -7, 5, -7); a.l('hstone', 0, 1, -4, -4, 4, -4); a.l('hstone', 0, 1, 6, -24, 3, -18, 5, -14); a.S('moss', -9, 0, -10, -6, -6, -4, -3, 1, vol=1, ink=False)
    if i > 1: h = 24 * soft((i - 1) / 6); a.S(K, 0, 0, 0, -h * .7, 6, -h, 14, -h * .7, 14, 0, vol=0, ink=False); [a.L('bone', 2, 1.6, -h * .3 - j * 3, 13, -h * .3 - j * 3, vol=1) for j in range(2) if h > 12]; smallskull(a, 7, 2 - h, 2, 5 * math.sin(i), 'bone', 'soul')
    if i > 0:
        for x, s in ((-6, 1), (20, -1)):
            with a.at(x, 3 - 8 * min(1, i / 2), 14 * s, s, 1): [a.L('bone', 1.8, z, 6, z, 0, vol=1) for z in (-1.4, 1.4)]; nhand(a, pose_('open', 'hook', min(1, max(0, (i - 2) / 3))), 'bone', 'bone', .72, True)
    torn(a, 27, 1, True, 1)
@pic('ske_order', 8, 4)
def _(a, i, t):
    """приказ над головой мертвеца: череп и два меча в холодном огне"""
    flames(a, 0, 5, 2., 'soul', t, 5)
    for s in (-1, 1): a.L('steel', 2.6, s * 11, -13, -s * 8, 8, vol=1); a.L('dgold', 2.4, -s * 9, 3, -s * 4, 7, vol=1)
    smallskull(a, 0, -2, 1.5, 0, 'bone', 'soul')
@pic('ske_banner', 8, 5)
def _(a, i, t):
    """боевой клич: призрачное знамя с черепом бьётся над полком"""
    q = lambda x: 2.4 * math.sin(t * T + x * .2); a.L('hiron', 2.6, -20, 30, -20, -20, vol=1); a.P('dgold', -23, -20, -20, -29, -17, -20, vol=1); xs = (-19, -8, 3, 14, 24)
    a.P('soul', *[v for x in xs for v in (x, -17 + q(x))], *[v for j, x in enumerate(reversed(xs)) for v in (x - (j == 0) * 7, 11 + q(x) - (4 if j % 2 else 0))], vol=2, lift=-1); a.l('dgold', 3, 1.6, *[v for x in xs for v in (x, -14 + q(x))]); smallskull(a, 2, -2 + q(2), 1.9, 0, 'bone', 'soul')
# ---- могильный холод
@pic('ske_frost', 11, 6)
def _(a, i, t):
    """изморозь проступает на земле, из неё лезут острые льдины и мёрзлая рука"""
    k = (.3, .6, .85, 1, 1, 1)[i]; a.S('frost', *[v for j in range(14) for v in ((26 if j % 2 else 15) * k * math.cos(j * T / 14), 1 + (15 if j % 2 else 9) * k * math.sin(j * T / 14))], vol=1); [a.l('white', 4, 1, 0, 1, 20 * k * math.cos(j * T / 7), 1 + 11 * k * math.sin(j * T / 7)) for j in range(7)]
    if i > 1:
        [a.P('ice', x - 3.4, y, x + x * .16, y - h * k, x + 3.4, y, vol=1) for x, y, h in ((-15, -2, 15), (13, -3, 19), (-8, 6, 10), (17, 5, 9))]
        with a.at(0, 1 - 6 * k, 8): [a.L('dbone', 2, z, 7, z, 0, vol=1) for z in (-1.6, 1.6)]; nhand(a, 'claw', 'dbone', 'ice', .72, True)
@pic('ske_tomb', 12, 7)
def _(a, i, t):
    """ледяное надгробие вырастает за врагом"""
    h = (.15, .5, .9, 1.06, 1, 1, 1)[i]; torn(a, 24, 1); y = 58 * (1 - h)
    a.S('ice', -21, 2, -20, -10 * h, -13, -2, vol=1); a.P('hstone', -17, 3, -17, -38 + y, -11, -50 + y, 0, -57 + y, 11, -50 + y, 17, -38 + y, 17, 3, vol=4)
    if h > .7: a.P('hstone', -12, -4, -12, -36 + y, 0, -49 + y, 12, -36 + y, 12, -4, vol=1, ink=False, lift=-1); smallskull(a, 0, -31 + y, 2.1, 0, 'dbone', 'ice'); [a.l('hstone', 0, 1.4, -8, v, 8, v) for v in (-15, -11, -7)]; [a.P('ice', x - 2, z + y, x + 2, z + y, x, z + 8 + y, vol=1) for x, z in ((-14, -40), (-6, -53), (7, -52), (14, -40))]; a.l('frost', 4, 2, -15, -40 + y, 0, -55 + y, 14, -41 + y)
    torn(a, 24, 1, True, 3)
# ---- корона и кровь
@pic('ske_crown', 8, 6)
def _(a, i, t):
    """проклятая корона: зубцы вверх, шипы внутрь, с обода стекает ночь"""
    w = math.sin(t * T); a.E('dgold', 0, 0, 17, 6, vol=1, lift=-1); a.E(K, 0, -.6, 14, 4, vol=0, ink=False)
    for x, h in ((-15, 10), (-8, 15), (0, 20), (8, 15), (15, 10)): y = 5.4 * math.sqrt(1 - min(1, (x / 17) ** 2)); a.P('dgold', x - 3.4, y, x * 1.12, y - h, x + 3.4, y, vol=1); a.tone('viol', 3, x * 1.1, y - h, x * 1.1, y - h + 1)
    a.S('dgold', -17, -1, -10, 4, 0, 5.4, 10, 4, 17, -1, 16.4, 5, 9, 9.4, 0, 11, -9, 9.4, -16.4, 5, vol=2); [a.gem('viol', x, y, 2.2) for x, y in ((-10, 6.6), (0, 8.2), (10, 6.6))]
    [a.S('shade', x - 1.8, y, x - 1.4 + w, y + 8, x + w * 1.4, y + 13 + (i + j) % 3 * 2, x + 1.6, y + 7, x + 1.8, y, vol=1) for j, (x, y) in enumerate(((-13, 7), (-5, 10), (5, 10), (13, 7)))]
@pic('ske_drop', 10, 3)
def _(a, i, t): a.S('blood', 7, 0, 3, -4, -2, -3, -13 - i * 2, 0 + i - 1, -2, 3, 3, 4, vol=2); a.E('ruby', 2.4, -.6, 2.6, 2, vol=0, ink=False, lift=1); a.tone('white', 4, 3, -2)
# ---- подъём из костей
@pic('ske_pyre', 12, 7)
def _(a, i, t):
    """столб зелёного огня, внутри собирается череп"""
    k = (.6, 1.1, 1.5, 1.6, 1.5, 1.1, .6)[i]; flames(a, 0, 4, 2.6 * k, 'emer', i * .19, 5); flames(a, 0, 5, 1.7 * k, 'soul', i * .23 + .3, 4)
# ---- костяной дракон целиком: 60 кадров в том же порядке, что у каменного голема (props_mag.py): стоит 6, идёт 8, бьёт 8 вбок, вверх и вниз, дышит 10, ранен 4, гибнет 8
def bonedrake():
    import sys; sys.path.append(str(Path(__file__).resolve().parents[1] / 'beast')); import branch, beasts
    class Drake(beasts.Dragon):
        id, name, tier = 'sum_drakon', 'Костяной дракон', 4; size = 1.13; scale = 1; mat = 'bone'; dark = 'dbone'; mem = 'murk'; pale = 'dbone'; horn = 1.1; wingsz = 1; crest = 6; eyes = 'soul'; spike = 'bone'; lw = (7, 4.4); smear = 'soul'; sk = 'self'; skill = 'Дыхание'
        def bare(self, a, p, x, y):
            """шея из позвонков, грудь пустая: между рёбрами темно и тлеет зелёный огонь"""
            a.S(K, 22, 41, 23, 32, 31, 28, 42, 31, 46, 39, 40, 48, 29, 49, vol=0); a.E('emer', 34, 40, 7, 5, vol=0, ink=False); a.E('soul', 34, 40 + p.sway * .5, 4, 3, vol=0, ink=False, lift=1); a.tone('white', 4, 34, 39)
            for i in range(4): q = 25.4 + i * 5.6; a.L('bone', 2.4, 33 + (i - 1.5) * 2, 30, q - 1 + (i > 1) * 2, 37, q + (1.5 - i) * 1.6, 47, vol=1)
            a.L('bone', 3, 26, 47.4, 33, 49, 41, 46.6, vol=1)
            for i in range(5): t = i / 4; bx, by = 34 + (x - 34) * t, 33 + (y - 33) * t; a.P('bone', bx - 3, by, bx - 8.6, by - 5, bx - 1, by - 3.4, vol=1); a.E('bone', bx, by, 4.6 - t * .6, 3.8 - t * .4, vol=2)
    u = Drake(); out = []
    for w, n in (('idle', 6), ('walk', 8), ('attack_side', 8), ('attack_up', 8), ('attack_down', 8), ('attack_side', 10), ('hurt', 4), ('death', 8)):
        ps = branch.poses('beast', u, w); ps = [q for q in ps if not q.get('blink')] if w == 'idle' else ps; out += [branch.FRAME.get('beast', __import__('engine').frame)(u, ps[min(len(ps) - 1, round(i * len(ps) / n)) if w in ('idle', 'walk') else min(i, len(ps) - 1)]).compose() for i in range(n)]
    P['ske_drake'] = out; SPEC['ske_drake'] = 9
if __name__ == '__main__':
    bonedrake()
    main('ske')
    if len(sys.argv) > 1:      # лист для просмотра глазами
        rows = [(n, l) for n, l in P.items()]; W = Image.new('RGB', (1000, 104 * len(rows)), (74, 96, 70)); from PIL import ImageDraw; g = ImageDraw.Draw(W)
        for r, (n, l) in enumerate(rows): [W.paste(im.crop((25, 30, 145, 134)), (j * 110, r * 104), im.crop((25, 30, 145, 134))) for j, im in enumerate(l)]; g.text((2, r * 104 + 2), n, fill='white')
        W.save(sys.argv[1])
