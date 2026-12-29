"""Скелет: холодный меч, войско мёртвых, проклятая корона"""
from gearkit import *
from gearkit import _at
from heroes import SkeletHero, blegs
from skeletons import hoodrim, helm, bonearmor, ghostskull
from looks_pal import schalice, skite, stower, sround, brush, plates, spin, ram, _turn, ce, C
from arms import *
from arms import arm as arm_
import bows, riders
import fire as _fire
from deathride import deadhorse, dead, reap
from crits_two import slash
M.update(shade=ramp('0b0916', '1b1532', '332857', '5b4899', 'b39cf0'))

# ---- головы: череп и то, что на нём
def kskull(eye='soul', mat='bone', crack=True, big=1.): return lambda a, p, u: skull(a, p, eye, mat, big, True, crack)
def kcowl(m='night', trim=None):
    """капюшон: изнанка за черепом и край поверх него (over), чтобы кость пряталась внутри"""
    f = lambda a, p, u: cowl(a, p, m); f.over = lambda a, p: hoodrim(a, p, m, trim); return f
def khelm(m='hiron', trim='dgold', nose=True): return lambda a, p, u: helm(a, m, trim, nose, -1)
def kgreat(m='hiron', trim='dgold', eye='soul'):
    """глухой шлем, из щели горят глаза, снизу торчит челюсть"""
    def f(a, p, u):
        skull(a, p, eye, u.bone_, 1.); a.S(m, 15.6, 28, 15.6, 14, 21, 5, 31, 1.4, 41, 5, 47, 14, 47, 28, 38, 30, 31, 28, 24, 30, vol=4); a.P(K, 20, 19, 31, 22, 45, 18.6, 44, 24, 32, 26.6, 21, 24.6, vol=0, ink=False)
        if not (p.blink or p.hurt): [a.l(eye, 3, 2.4, x - 1.6, 22, x + 1.6, 22) or a.tone('white', 4, x, 21.6) for x in (26, 38.4)]
        a.L(trim, 2.6, 16, 17, 31, 19.6, 47, 16.4, vol=1); a.P(trim, 31, 3, 34, 3, 34, 19, 32.4, 22, 31, 19, vol=1)
    return f
def kcrown(m='dgold', gem='soul', sp=FIVE, dy=-4): return lambda a, p, u: _at(a, p, u, 0, dy, circlet(m, gem, sp))
def kfire(m='soul', s=1.6): return lambda a, p, u: flames(a, 31, 10, s, m, p.t, 5)
def khair(m='grey'): return lambda a, p, u: a.S(m, 14 - p.sway, 44, 15, 24, 18, 9, 31, 2, 44, 9, 48, 24, 48 - p.sway, 44, 43, 38, 40, 44, 22, 44, 19, 38, vol=3) and None

# ---- грудь
def fribs(glow='soul', m='bone'): return lambda a, p, u: ribs(a, p, m, glow=glow)
def fplate(m='hiron', trim='dgold', gem='soul'):
    def f(a, p, u): a.S(m, 19, 35, 31, 32.4, 43, 35, 41.6, 45, 31, 48, 20.4, 45, vol=4); a.l(trim, 3, 1.4, 20, 36, 31, 41, 42, 36); a.l(trim, 3, 1.4, 31, 41, 31, 46); a.gem(gem, 31, 38.6, 2.8) if gem else 0
    return f
def fhalf(m='hiron', glow='soul'): return lambda a, p, u: (ribs(a, p, u.bone_, glow=glow), a.S(m, 18.6, 34, 29, 31.6, 28, 37, 30, 40, 26, 43, 27, 47, 20.6, 46, vol=3), a.S(m, 43.4, 34, 36, 31.6, 37, 37, 35, 41, 37.4, 46.4, 41.4, 46, vol=3)) and None
def fbone(trim=None): return lambda a, p, u: bonearmor(a, p, u.bone_, trim)

# ---- за спиной
def bwings(m='night'): return wings(m, 1.05, 34, 'bat')
def spikes(m='ice', hs=((-13, 24), (13, 24), (-19, 14), (19, 14), (-7, 30), (7, 30))): return lambda a, p, u: [a.P(m, 31 + x - 4, 40, 31 + x * 1.7, 34 - h, 31 + x + 4, 40, vol=2) for x, h in hs] and None
def tombs(a, p, u): [(a.P('hstone', x - 7, 56, x - 7, 26 + y, x, 20 + y, x + 7, 26 + y, x + 7, 56, vol=3), a.L('hstone', 2.4, x, 27 + y, x, 37 + y, vol=0, ink=False, lift=-2), a.L('hstone', 2.4, x - 3.6, 30 + y, x + 3.6, 30 + y, vol=0, ink=False, lift=-2)) for x, y in ((6, 2), (57, -3))]
def banners(m='night', sign='skull', col='bone'):
    def f(a, p, u):
        for k in (-1, 1):
            x = 31 + k * 22; a.L('wood', 2.6, x, 50, x + k * 3, -12, vol=1); s = p.sway * 1.4; a.P(m, x + k * 3, -10, x + k * 3 - 14 * k, -9, x + k * 2 - 14 * k + s, 14, x + k * 2 - 8 * k + s, 9, x + k * 2 - 2 * k + s, 16, vol=3); _in2(a, x - 4 * k, 0, .55, sign, col)
    return f
def _in2(a, x, y, s, sign, col):
    with a.at(x, y, 0, s): emblem(a, sign, col)
def skel(x, s=.7, m='bone', eye='soul', y=60):
    """поднятый мертвец стоит рядом"""
    def f(a, p, u):
        with a.at(x, y, 0, s):
            [a.L(m, 2.6, k * 3, -14, k * 4, 0, vol=1) for k in (-1, 1)]; a.S(K, -6, -27, 6, -27, 5, -15, -5, -15, vol=0); [a.L(m, 1.8, -6 + i * .6, -25 + i * 3.4, 6 - i * .6, -25 + i * 3.4, vol=0) for i in range(4)]; smallskull(a, 0, -34 + p.sway, 1.5, 0, m, eye); a.L(m, 2.4, 6, -25, 10, -16, vol=1); a.L(m, 2.4, -6, -25, -10, -16, vol=1)
    return f
def skulls(n=5, eye='soul', s=1.1, r=29, y=30): return orbit(lambda a, p, u: smallskull(a, 0, 0, s, 0, 'bone', eye), n, r, 9, y)
def snowf(m='white', n=8): return lambda a, p, u: [a.star(31 + 31 * d(i * 45 + p.t * 45)[0], 32 + 29 * d(i * 45 + p.t * 45)[1], m, 1) for i in range(n)] and None
def rack(m='steel', n=5):
    """за спиной строй копий его дружины"""
    return lambda a, p, u: [(a.L('wood', 2.2, 31 + x * .5, 46, 31 + x, -6 + abs(x) * .5, vol=1), a.P(m, 31 + x - 2.6, -5 + abs(x) * .5, 31 + x * 1.08, -15 + abs(x) * .5, 31 + x + 2.6, -5 + abs(x) * .5, vol=1), a.S('wine', 31 + x, -3 + abs(x) * .5, 31 + x - 7 - p.sway, -1 + abs(x) * .5, 31 + x - 1, 3 + abs(x) * .5, vol=1)) for x in [(i - (n - 1) / 2) * 44 / (n - 1) for i in range(n)]] and None
def iceskull(a, p, u):
    """ледяной череп на ладони: глазницы горят, костяные пальцы держат его снизу"""
    with a.at(0, -8 - p.sway * .4, -6, 1.12):
        a.S('frost', -9.4, -1, -8.4, -8, -3, -12.4, 4, -12, 8.6, -7.4, 9, -.6, 6, 3.6, 5.4, 6, -4.6, 6.4, -5.6, 3.4, vol=4); a.P('ice', -5, -11.4, -3.4, -18, -1, -12.4, vol=1); a.P('ice', 0, -12.6, 2.6, -20, 4.4, -11.8, vol=1)
        for x in (-3.8, 3.8): a.E(K, x, -2.6, 2.8, 3, vol=0, ink=False); a.E('ice', x, -2.6, 1.7, 1.9, vol=0, ink=False, lift=1); a.tone('white', 4, x - .5, -3.4)
        a.P(K, -1.2, 2.6, 0, -.4, 1.2, 2.6, vol=0, ink=False); [a.l(K, 0, 1, x, 3.6, x, 6.4) for x in (-3, -1, 1, 3)]; a.l('white', 4, 1.2, -7, -6, -3.6, -10); a.l('ice', 1, 1, 3, -11, 5, -7, 3.6, -5.6)
    [a.L('bone', 2.2, x * .5, 2, x, -1, x * 1.12, -6, vol=1) for x in (-7.6, 7.6)]; u.palm(a); [a.L('bone', 2, x, 1, x * 1.4, -3, vol=1) for x in (-2.6, 2.6)]
# кисть с суставами: пальцы вверх, начало в запястье. Позы: у каждого пальца место на ладони и наклон трёх костей, 0 — вверх
HANDS = dict(open=((-6, -36, -26, -12), (-2.2, -13, -8, -2), (1.8, 7, 9, 10), (5.6, 28, 26, 22), (-64, -34, -8)), hook=((-5, 16, 62, 112), (-1.6, 24, 72, 122), (2, 32, 82, 132), (5, 42, 94, 144), (30, 84, 128)),
             claw=((-6, -52, -8, 40), (-2.2, -24, 12, 52), (1.8, 14, -16, -52), (5.6, 44, 4, -40), (-84, -30, 20)), point=((-5, -30, 40, 130), (-2, -10, 60, 150), (1.6, 12, 70, 160), (5, 22, 20, 17), (-50, -10, 40)), beg=((-6, -22, -44, -62), (-2.2, -8, -30, -50), (1.8, 4, -16, -36), (5.6, 18, 0, -20), (-70, -78, -86)))
def pose_(a, b, k): return tuple(tuple(x + (y - x) * k for x, y in zip(p, q)) for p, q in zip(HANDS[a], HANDS[b]))
def nhand(a, pose='open', m='shade', claw='viol', s=1., bony=False, rim=True):
    """подробная кисть: ладонь, четыре пальца по три кости, большой палец, суставы, когти и светлый край. bony — голые кости"""
    fs = HANDS[pose] if isinstance(pose, str) else pose; W = (2.6, 2.3, 2.) if bony else (3.8, 3.2, 2.6)
    def finger(x, y, qs, Ls):
        J = [(x, y)]
        for q, L in zip(qs, Ls): e, f = d(q); J.append((J[-1][0] + e * L, J[-1][1] + f * L))
        for i in (2, 1, 0): a.L(m, W[i], *J[i], *J[i + 1], vol=1)
        for i in (0, 1, 2): a.E(m, *J[i], W[i] * .62, W[i] * .62, vol=1, ink=False, lift=1)
        if rim and not bony: a.l(m, 4, 1, J[0][0] - 1, J[0][1] - 1, J[1][0] - 1, J[1][1] - .6, J[2][0] - .8, J[2][1] - .4)
        e, f = d(qs[2] + (0 if bony else 8)); X, Y = J[3]; a.P(claw, X - f * 1.5, Y + e * 1.5, X + e * (3.6 if bony else 5.4), Y + f * (3.6 if bony else 5.4), X + f * 1.5, Y - e * 1.5, vol=1, lift=0 if bony else 1)
    with a.at(0, 0, 0, s):
        finger(-4.4, -4, fs[4], (4.6, 4.4, 2.6))
        for i in (0, 3, 1, 2): x, *q = fs[i]; finger(x, -10 - (2 if i in (1, 2) else .6), q, (5.6, 4.8, 3.6) if i in (1, 2) else (4.8, 4.2, 3.2))
        if bony: [a.L(m, 1.9, x * .45, -2, x, -10, vol=1) for x in (-5.4, -1.9, 1.9, 5.4)]; a.E(m, 0, -1.6, 4.2, 2.4, vol=1)
        else:
            a.S(m, -4, 1, -6.6, -5, -7, -11, -2, -13, 3, -13, 7, -10.6, 6, -4, 4, 1, vol=3); [a.l(m, 0, 1, x * .5, -4, x, -10) for x in (-3.6, 0, 3.6)]
            if rim: a.l(m, 4, 1, -6, -5, -6.2, -10, -2, -12); a.E(claw, 0, -6, 1.6, 1.9, vol=0, ink=False); a.tone('white', 4, 0, -7)
def tline(a, m, pts, w0, w1, vol=2, rim=None):
    """щупальце или рука: линия, которая сужается к концу"""
    L, R = [], []; n = len(pts)
    for i, (x, y) in enumerate(pts):
        (x0, y0), (x1, y1) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; dx, dy = x1 - x0, y1 - y0; q = math.hypot(dx, dy) or 1; w = (w0 + (w1 - w0) * i / (n - 1)) / 2; L.append((x + dy / q * w, y - dx / q * w)); R.append((x - dy / q * w, y + dx / q * w))
    a.P(m, *[v for c in L + R[::-1] for v in c], vol=vol)
    if rim is not None: a.l(m, rim, 1, *[v for x, y in L[:-1] for v in (x + (.8 if x < pts[0][0] else -.2), y + .8)])
def bez(p, q, r, n=9): return [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * q[0] + t * t * r[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * q[1] + t * t * r[1]) for t in [i / (n - 1) for i in range(n)]]
def bighorn(a, s=1., mouth=0):
    """боевой рог: мундштук в (0, 0), изгиб вниз, широкий раструб справа сверху; золотой обод, кольца и резьба"""
    with a.at(0, 0, 0, s):
        c = [(0, 0), (5, 3.4), (11, 5), (17, 4), (22, .4), (26, -5), (28.6, -11)]; w = (2.6, 3.8, 5.4, 7.4, 9.6, 12.6, 17)
        L, R = [], []
        for i, (x, y) in enumerate(c): (x0, y0), (x1, y1) = c[max(0, i - 1)], c[min(6, i + 1)]; dx, dy = x1 - x0, y1 - y0; q = math.hypot(dx, dy); L.append((x + dy / q * w[i] / 2, y - dx / q * w[i] / 2)); R.append((x - dy / q * w[i] / 2, y + dx / q * w[i] / 2))
        a.S('bone', *[v for z in L + R[::-1] for v in z], vol=3)
        with a.at(28.8, -11.6, 24): a.E('dgold', 0, 0, 10.6, 5, vol=1); a.E('gold', 0, -.6, 9.6, 4, vol=0, ink=False, lift=1); a.E('dusk', 0, -.4, 7.8, 2.9, vol=0, ink=False, lift=-1); a.E('viol', .6, .4, 4.8 + mouth, 1.5 + mouth * .5, vol=0, ink=False); a.gem('viol', -9.6, .4, 1.5); a.gem('viol', 9.6, .4, 1.5)
        for i, z in ((1, 2.4), (3, 3)): a.L('gold', z, *L[i], *R[i], vol=1)
        a.L('gold', 3.2, -1.6, -1, .8, .6, vol=1)
        for x, y in ((8.6, 4.2), (11.6, 5), (14, 4.8)): a.l('bone', 0, 1, x - .8, y - 1.6, x + .8, y, x - .6, y + 1.6)      # резьба
        a.l('bone', 0, 1, 20.4, 5, 22.6, 2.4, 21.6, 0, 24.6, -1.4, 23.8, -4.4); a.tone('viol', 2, 23, 2, 25, -2, 19, 3)
def horn_(a, p, u):
    """рог в опущенной руке раструбом вверх; в способности и крите он у рта"""
    k = getattr(p, 'blow', 0)
    if k:
        with a.at(-11.4, -2.9, -14 * k): bighorn(a, .86, .4 * (p.f % 2))
        u.palm(a)
    else:
        with a.at(9.6, -1, 20 + p.sway, -.8, .8): bighorn(a)
        u.palm(a)
def shades(a, p, u):
    """четыре чёрные руки тянутся из-за спины, каждая занята своим: грозит, манит, хватает, указывает"""
    k = getattr(p, 'reach', 0); t = p.sway
    for x, y, X, Y, q, pose, z in ((22, 38, -2, 10 - 6 * k, -24 - 6 * t, 'claw' if k < .5 else 'open', .86), (40, 38, 61 - 3 * k, 6 - 5 * k, 20 + 6 * t, 'open' if k < .5 else 'claw', .84), (20, 46, -6, 40 - 8 * k, -66 + 5 * t, 'beg' if k < .5 else 'hook', .74), (42, 46, 64, 37 - 6 * k, 62 - 5 * t, 'hook', .74)):
        side = -1 if x < 31 else 1; Y += t * 1.2; e, f = d(q)
        tline(a, 'shade', bez((x, y), (X - side * 2 - e * 12, (y + Y) / 2 + 9), (X, Y)), 7.6 * z, 5 * z, rim=4); [a.P('shade', X - e * i - f * 3, Y - f * i + e * 3, X - e * (i + 5) - f * 6.4, Y - f * (i + 5) + e * 6.4, X - e * (i + 4), Y - f * (i + 4), vol=0) for i in (5, 11)]
        with a.at(X, Y, q, side, 1): nhand(a, pose, s=z)
def nightskull(a, p, u):
    """череп расколот сверху, из пролома растут щупальца ночи, на двух открыты глаза"""
    k = getattr(p, 'reach', 0); s = p.sway
    a.S('dbone', 17.6, 14, 19, 5, 25, 1.4, 32, .4, 39, 1.6, 44, 6, 45.4, 14, 32, 18, vol=1, lift=-1); a.S(K, 20, 13, 21.6, 6, 27, 3, 32, 2.2, 37, 3, 41.8, 6.6, 43, 13, 32, 18, vol=0, ink=False); a.S('viol', 23, 14, 25, 9, 32, 7, 39, 9, 40.6, 14, 32, 18, vol=0, ink=False, lift=-1)
    T = ((24, 9, 12, -4, 7 - s * 2, -13 - 3 * k, 5, 1), (39, 9, 51, -3, 56 + s * 2, -11 - 3 * k, 5, 1), (28, 8, 20, -9, 25 + s * 2, -20 - 4 * k, 5.4, 0), (35.6, 8, 45, -9, 38 - s * 2, -21 - 4 * k, 5.4, 0), (31.6, 9, 29, -5, 32 + s, -14 - 5 * k, 6, 0))
    for x, y, cx, cy, X, Y, w, eye in T:
        tline(a, 'shade', bez((x, y), (cx, cy), (X, Y)), w, 1.6, rim=4)
        if eye: a.E('shade', X, Y, 4.4, 4, vol=1); a.E('white', X, Y, 2.8, 2.4 if not p.blink else .6, vol=0, ink=False); a.E('viol', X + .4, Y, 1.4, 1.9 if not p.blink else .5, vol=0, ink=False, lift=-1)
        else: a.tone('viol', 3, X, Y, X, Y + 1)
def nightedge(a, p, u):
    """край пролома поверх щупалец и трещины по лбу"""
    a.P('dbone', 18, 21, 18.6, 12, 21.4, 8, 23.6, 12.4, 26, 9, 28.4, 14, 31, 11, 33.6, 14.6, 36, 9.6, 38.6, 13, 41.4, 8.6, 44.4, 14, 44.6, 20, 41, 17.6, 36, 18.6, 31.6, 16.8, 27, 18.4, 22, 17.4, vol=2); a.l('dbone', 0, 1, 28.4, 14, 27.4, 18, 29, 20); a.l('dbone', 0, 1, 38.6, 13, 39.6, 16); a.l('viol', 3, 1, 33.6, 14.6, 33, 17.6)
def darkcowl(a, p, u):
    """глухой капюшон, под ним пусто"""
    cowl(a, p, 'black'); a.l('black', 4, 1.3, 14, 24, 18, 12, 27, 5)
darkcowl.over = lambda a, p: hoodrim(a, p, 'black')
def facefire(m='ruby'):
    """лица нет: только два уголька в темноте"""
    def f(a, p, u):
        a.S(K, 17.6, 32, 18, 18, 24, 10, 32, 8, 40, 10, 45, 18, 45, 31, 39, 37, 23, 37, vol=0, ink=False)
        if not (p.blink or p.hurt):
            for x, k in ((26.4, 1), (38, -1)): a.P(m, x - 3.4, 21 - k, x + 3, 21 + k, x + 2, 24.4, x - 2, 24.4, vol=0, ink=False, lift=1); a.tone('white', 4, x, 22.4)
    return f
def _antler(a, k, x, y, m='dbone', s=1.):
    with a.at(x, y, 0, k * s, s): a.L(m, 3.4, 0, 0, 5, -7, 11, -11, 13, -19, vol=1); a.L(m, 2.4, 5, -7, 4, -14, vol=1); a.L(m, 2.4, 11, -11, 18, -14, vol=1); a.L(m, 2.2, 0, 0, 6, -1, vol=1)
def antlered(a, p, u): [_antler(a, k, 31 + k * 12, 10, 'dbone', .8) for k in (-1, 1)]
def stagskull(a, p, u):
    """олений череп вместо лица: вытянутая морда, рога, в глазницах лиловый огонь"""
    m = 3 if p.mouth else 0; [_antler(a, k, 32 + k * 8, 11, 'bone') for k in (-1, 1)]
    a.S(K, 17.6, 32, 18, 18, 24, 10, 32, 8, 40, 10, 45, 18, 45, 31, 39, 37, 23, 37, vol=0, ink=False)
    a.S('bone', 27, 30 + m, 33, 36, 38.6, 30 + m, 37, 38 + m, 33, 40 + m, 29, 38 + m, vol=1, lift=-1)
    a.S('bone', 21, 14, 26, 8.4, 33, 7.6, 40, 8.4, 44.6, 14, 43, 21, 39.4, 25, 38.4, 33, 36, 36.4, 31, 36.4, 28.4, 33, 26.6, 25, 22.6, 21, vol=3)
    for x in (26.4, 39.6): a.E(K, x, 18, 3.9, 3.7, vol=0, ink=False)
    if not (p.blink or p.hurt): [(a.E('viol', x, 18.2, 2, 1.9, vol=0, ink=False, lift=1), a.tone('white', 4, x, 17.6)) for x in (26.8, 39.4)]
    a.P(K, 30, 33.4, 31.6, 28.6, 32.4, 33.4, vol=0, ink=False); a.P(K, 34, 33.4, 35, 28.6, 36.4, 33.4, vol=0, ink=False); a.l('bone', 0, 1.1, 33, 10, 33, 20)
def regal(u):
    """король стоит, опершись на меч: остриё в земле, правая ладонь на рукояти, левая на поясе"""
    out = [dict(k) for k in bows.idle(u)]
    for i, k in enumerate(out): y = .7 * math.sin(i / len(out) * math.tau); k.update(hand=(53, 27 + y), wa=180, off=(14, 45), away=False)
    return out
def choir(a, p, u):
    """пять черепов дугой над ним, рты открываются по очереди"""
    for i, (x, y) in enumerate(((2, 16), (12, -4), (31, -13), (50, -4), (60, 16))): smallskull(a, x, y + p.sway * (1 if i % 2 else -1) * 1.4, 1.6, (x - 31) * .5, 'bone', 'soul')
def baton(a, p, u): a.E('dgold', 0, -25, 3, 3, vol=1); a.gem('soul', 0, -25, 1.8)
# ---- оружие
def kblade(L=27, w=3.8, m='hiron', glow='soul', guard='bone'): return lambda a, p, u: notched(a, L, w, m, glow, guard)
def kscythe(m='steel', edge='ruby', s=1.): return lambda a, p, u: (a.L('wood', 3.2, 0, 18, 0, -28, vol=1), _at2(a, 0, 4, s, hscythe(m, edge), p, u)) and None
def _at2(a, x, y, s, fn, p, u):
    with a.at(x, y, 0, s): fn(a, p, u)
def warscythe(a, p, u):      # Косарь: коса с поля, перекованная на войну: гнутое древко, узкое полотно, красная заточка
    a.L('wood', 3.4, 2, 20, -1.4, 6, vol=1); a.L('wood', 3.4, -1.4, 6, 0, -30, vol=1); a.L('wood', 2.6, -1, 11, -7, 9.6, vol=1)
    a.S('steel', -3.6, -29, -1, -34.6, 6, -38, 14, -36.4, 20.6, -30, 23, -21, 17.6, -27, 11, -31, 5, -31, 1, -27.6, vol=2)
    a.l('white', 4, 1.2, 1, -35, 7, -36.8, 13.6, -35, 19, -29.6); a.l('ruby', 3, 1.6, 4, -30.4, 11, -30.4, 17, -26.6, 21.6, -21.8)
    a.L('hiron', 4.6, -.4, -31, 0, -25, vol=1); a.P('blood', -2, -25, 2, -25, 1 + p.sway, -15, -3 + p.sway, -18, vol=1)
def deathscythe(a, p, u):      # Смерть во плоти: древко из позвонков, череп на сгибе, чёрное зубчатое полотно с горящей кромкой
    a.L('hiron', 2.6, 0, 20, 0, -32, vol=1); [a.E('bone', 0, y, 2.9, 2, vol=1) for y in range(-26, 20, 6)]; a.P('bone', -2, 19, 2, 19, 0, 26, vol=1)
    a.P('black', -3, -31, -9.6, -37, -7, -29.6, -3, -27, vol=2)
    a.P('black', -3, -30, -1.6, -36.6, 4, -40.4, 6, -45, 9.6, -41, 15, -40, 19, -43.6, 20.6, -36.4, 24.4, -30, 25.4, -20, 20.6, -27, 14.6, -31.6, 7, -32, 2, -27.6, vol=3)
    a.l('silver', 4, 1.3, 1, -37.4, 8, -39.6, 15, -38, 21, -33); a.l('ruby', 3, 2, 5, -31, 13, -30.6, 19.4, -26.6, 24, -21.4)
    smallskull(a, 0, -31, 1.1, 0, 'bone', 'ruby')
def wine(a, x, y, rx, ry, t, runs=()):      # вино до краёв: тёмная гладь, светлый край, блик; струйки через край, на конце капля
    a.E('blood', x, y, rx, ry, vol=0, ink=False); a.E('ruby', x + .4, y + .5, rx - 1.3, ry - .8, vol=0, ink=False, lift=1)
    a.L('white', 1, x - rx * .5, y - ry * .2, x - rx * .1, y - ry * .35, vol=0, ink=False)
    for k, (q, n, h) in enumerate(runs):
        a.L('ruby', 2, q, y + 1, q, y + n, vol=0, ink=False, lift=1); a.E('blood', q, y + n + .6, 1.7, 1.9, vol=0, ink=False)
        z = (t + h) % 1; a.E('ruby', q, y + n + 3 + 12 * z, 1.1, 1.6, vol=0, ink=False, lift=1) if z < .8 else 0
def bonecup(a, p, u):      # Пьющий жизнь: чаша из черепа в серебряной оправе, на витой ножке
    u.palm(a); a.L('steel', 2.6, 0, -6, 0, 0, vol=1); a.S('steel', -4.6, 1.6, 4.6, 1.6, 2, -1.6, -2, -1.6, vol=1)
    a.S('bone', -7.4, -17, 7.4, -17, 7.8, -11.5, 5, -7.6, 3.4, -4.6, -3.4, -4.6, -5, -7.6, -7.8, -11.5, vol=2)
    [a.E('black', q, -11, 1.9, 2.1, vol=0, ink=False) for q in (-3, 3)]; a.P('black', -1, -7.6, 1, -7.6, 0, -9.4, vol=0, ink=False)
    a.E('steel', 0, -17.4, 8.6, 3.4, vol=1); wine(a, 0, -17.6, 6.8, 2.2, p.t, ((6, 6, .2),))
def feastcup(a, p, u):      # Ненасытный: тяжёлый золотой кубок с ушками и камнями, вино льётся через край
    u.palm(a); a.L('gold', 3.2, 0, -7, 0, 0, vol=1); a.E('gold', 0, -3.4, 2.8, 1.8, vol=1); a.S('gold', -6.4, 2.4, 6.4, 2.4, 3, -1.4, -3, -1.4, vol=2)
    for k in (-1, 1): a.L('dgold', 2, k * 8, -17, k * 12, -15, vol=1); a.L('dgold', 2, k * 12, -15, k * 6, -8.6, vol=1)
    a.S('gold', -9, -20, 9, -20, 8.4, -12.6, 4.4, -7, -4.4, -7, -8.4, -12.6, vol=3); a.L('dgold', 1.6, -7.6, -10.6, 7.6, -10.6, vol=0, ink=False)
    a.E('ruby', 0, -14.4, 1.7, 1.9, vol=1)
    a.E('gold', 0, -20.4, 10.4, 4, vol=1); wine(a, 0, -20.6, 8.4, 2.6, p.t, ((-7.8, 6, .1),))
def small(f, s):
    def g(a, p, u):
        with a.at(0, 0, 0, s): f(a, p, u)
    return g
def kbone(L=26): return lambda a, p, u: (a.L('bone', 4.4, 0, 8, 0, -L, vol=1), [a.E('bone', k * 3.4, -L - 1, 4, 4, vol=2) for k in (-1, 1)], [a.E('bone', k * 2.4, 9, 2.6, 2.6, vol=1) for k in (-1, 1)]) and None
def kstaff(head, m='bone'): return lambda a, p, u: (a.L(m, 3.4, 0, 18, 0, -24, vol=1), head(a, p, u)) and None
def bookd(cover='night', glow='soul'): return obook(cover, 'dgold', glow)

class Ske(SkeletHero):
    bone_, eye, cape_, trim, plate_, cloth, rag, padm, pad, padn = 'bone', 'soul', 'night', None, 'hiron', 'night', True, 'hiron', 1.02, 1
    helm_ = staticmethod(kskull()); pre = top = backs = around = off_ = None; front = staticmethod(fhalf()); wpn = staticmethod(kblade()); light_ = 'soul'; power = None
    @property
    def bonemat(self): return self.bone_
    steed_ = None
    def legs(self, a, p):
        if self.steed_: self.steed_(a, p, self); return
        blegs(a, p, self.bone_, w=3.8, plate=self.plate_)
    def back(self, a, p):
        if self.backs: self.backs(a, p, self)
        if self.cape_: capes(self.cape_, self.trim, self.rag, 19 + self.tier * .4)(a, p, self)
    def body(self, a, p):
        s = p.sway; self.front(a, p, self); belt(a, 48, 11, 'leath', self.trim or 'rust'); a.P(self.cloth, 23, 49.6, 39, 49.6, 38 + s, 57, 35 + s, 54, 31 + s, 59, 28 + s, 54.6, 24 + s, 57.6, vol=2); a.l(self.trim, 2, 1.2, 38 + s, 56.4, 35 + s, 53.6, 31 + s, 58.4, 28 + s, 54, 24 + s, 57) if self.trim else 0
        bonepads(a, self.padm, self.pad, self.padn)
    def head(self, a, p):
        for f in (self.pre, self.helm_, self.top):
            if f: f(a, p, self)
            if f and f is self.helm_ and hasattr(self.pre, 'over'): self.pre.over(a, p)
    def offhand(self, a, p): self.off_(a, p, self) if self.off_ else self.palm(a)
    def weapon(self, a, p): self.wpn(a, p, self)
    def aura(self, a, p):
        if self.around: self.around(a, p, self)
        k = getattr(p, 'light', 0)
        if k: (self.power or (lambda a, p, u, k: flames(a, 31, 62, 2.4 * k, u.light_, p.f * .2, 7)))(a, p, self, k)
    def fx(self, a, p):
        if getattr(self.power, 'behind', 0):          # тьма встаёт за спиной, самого героя не закрывает
            if 3 <= p.f <= 8 and not getattr(p, 'light', 0): a.use('fxback'); self.power(a, p, self, .4 + .08 * p.f)
            return
        if 3 <= p.f <= 8: (self.power(a, p, self, .4 + .08 * p.f) if self.power else flames(a, 31, 60, 1.5 + p.f * .06, self.light_, p.f * .2, 7))

def kice(a, p, u, k):
    for i in range(8): x = 31 + (i - 3.5) * 8.6; h = (12 + 20 * (i * 29 % 10) / 10) * k; a.P('ice', x - 3.4, 62, x + (i - 3.5) * 1.2, 60 - h, x + 3.4, 62, vol=1)
def kblood(a, p, u, k):
    for i in range(12): c, s = d(i * 30 + p.f * 20); r = 32 * k; a.S('blood', 31 + c * r, 26 + s * r - 3, 31 + c * r + 2, 26 + s * r + 1, 31 + c * r, 26 + s * r + 3, 31 + c * r - 2, 26 + s * r + 1, vol=0, ink=False, lift=1)
def kbones(a, p, u, k):
    for i in range(8): x = 31 + (i - 3.5) * 8.4; y = 60 - (10 + 30 * (i * 37 % 10) / 10) * k; _at(a, p, u, x, y, lambda a, p, u: smallskull(a, 0, 0, .9) if i % 3 == 0 else a.L('bone', 2.4, -4, -2, 4, 2, vol=1))
def kfear(m='viol'):
    """тьма поднимается от земли языками, в ней открываются глаза. Голых колец больше нет"""
    def f(a, p, u, k):
        for i, x in enumerate((-29, 29, -21, 21, -14, 14)):
            h = (15 + 7 * (i % 3)) * min(1.3, k) * (1 + .12 * math.sin(p.f * 1.3 + i)); w = math.sin(p.f * .9 + i * 1.7) * 3; X = 31 + x
            a.S('shade', X - 5, 62, X - 4 + w * .3, 62 - h * .5, X + w + (3 if x > 0 else -3), 61 - h, X + 4 + w * .4, 62 - h * .4, X + 5, 62, vol=1); a.l(m, 2, 1, X - 2 + w * .3, 60 - h * .4, X + w + (2 if x > 0 else -2), 63 - h)
            if i < 4 and k > .5: a.E(m, X + w * .3 - 1.4, 62 - h * .42, 1.3, 1 + (p.f + i) % 4 * .3, vol=0, ink=False, lift=1); a.E(m, X + w * .3 + 2, 62 - h * .42, 1.3, 1 + (p.f + i) % 4 * .3, vol=0, ink=False, lift=1)
    f.behind = 1; return f

# ---- свои движения способностей: десять кадров, миг действия — кадр 4
def S_(u, *ks):
    out = ce.P(u, *ks); [q.update(pose='skill', k=1 if 2 <= i <= 7 else .4, sway=math.sin(i * .9)) for i, q in enumerate(out)]; return out
def z_(x, y, wa, X, Y, **k): return dict(hand=(x, y), wa=wa, off=(X, Y), **k)
def trumpet(u):
    """поднёс рог ко рту, набрал воздуха, запрокинул голову и дует"""
    return S_(u, z_(48, 42, 24, 20, 40), z_(47, 43, 30, 34, 36, lean=3, bob=1.4), z_(47, 44, 40, 43, 33, lean=5, bob=2, blow=.4, light=.2), z_(48, 44, 46, 44, 30, lean=-6, bob=-1, blow=1, light=.5), z_(49, 43, 50, 44, 26, lean=-15, dx=-1, blow=1.7, light=1), z_(49, 43, 52, 44, 25, lean=-17, dx=-2, bob=1, blow=1.8, light=1.2), z_(49, 43, 50, 44, 26, lean=-15, dx=-1, blow=1.7, light=1), z_(48, 43, 44, 44, 28, lean=-9, blow=1.2, light=.6), z_(48, 42, 30, 32, 36, lean=-2), {})
def nightcall(u):
    """сжался, а потом вскинул все руки: и свои, и чужие"""
    return S_(u, z_(48, 44, 16, 18, 46, lean=3, bob=2), z_(47, 47, 14, 24, 48, lean=7, bob=4, light=.3), z_(47, 47, 12, 25, 47, lean=8, bob=5, light=.6, reach=-.4), z_(50, 30, 6, 13, 24, lean=-2, dy=-3, light=.9, reach=.6, mouth=1), z_(52, 17, 2, 8, 13, lean=-6, dy=-7, light=1.3, reach=1, mouth=1, away=True), z_(52, 16, 2, 7, 12, lean=-7, dy=-8, light=1.4, reach=1.2, mouth=1, away=True), z_(52, 18, 4, 8, 14, lean=-6, dy=-7, light=1.2, reach=1, mouth=1, away=True), z_(51, 28, 10, 11, 26, lean=-3, dy=-3, light=.7, reach=.6), z_(49, 38, 14, 13, 40, reach=.2), {})
def showeye(u):
    """наклонился вперёд и вытянул ладонь с открытым глазом к врагу"""
    return S_(u, z_(48, 42, 20, 16, 40), z_(47, 43, 24, 22, 32, lean=-4, bob=1), z_(47, 43, 26, 30, 24, lean=-7, bob=1, away=True), z_(42, 46, 80, 44, 26, behind=True, lean=4, dx=3, light=.4), z_(39, 47, 118, 54, 30, lean=11, dx=6, headx=3, behind=True, light=.8, mouth=1), z_(39, 47, 118, 55, 30, lean=12, dx=6, headx=3, behind=True, light=.9, mouth=1), z_(39, 47, 118, 54, 30, lean=11, dx=6, headx=3, behind=True, light=.7), z_(43, 45, 80, 44, 33, behind=True, lean=6, dx=3, light=.3), z_(48, 42, 22, 24, 40), {})
def glare(u):
    """щит в сторону, шея вперёд: смотрят и он, и все змеи"""
    return S_(u, z_(49, 41, 12, 14, 44), z_(50, 38, 8, 10, 40, lean=-5, bob=1), z_(51, 36, 6, 7, 36, lean=-9, bob=1, headx=-2), z_(50, 38, 10, 6, 36, lean=3, dx=2, headx=2, light=.4), z_(49, 40, 14, 6, 38, lean=13, dx=6, headx=5, bob=1, light=.8, mouth=1), z_(49, 40, 14, 6, 38, lean=14, dx=6, headx=5, bob=1, light=.9, mouth=1), z_(49, 40, 14, 6, 38, lean=13, dx=6, headx=5, bob=1, light=.7, mouth=1), z_(49, 40, 12, 9, 41, lean=7, dx=3, headx=2, light=.3), z_(49, 41, 12, 12, 44, lean=2), {})
def hurl(u):
    """череп срывается со щита: щит отвёл и резко толкнул вперёд. Пока череп грызёт врага, на щите пусто, потом он прилетает обратно и щит вздрагивает"""
    return S_(u, z_(48, 42, 20, 14, 42), z_(47, 43, 26, 10, 36, lean=-7, bob=1, dx=-2), z_(46, 44, 30, 8, 33, lean=-12, bob=2, dx=-4, light=.3), z_(45, 44, 34, 30, 32, lean=2, dx=3, light=.6), z_(38, 47, 124, 53, 33, lean=13, dx=9, stride=.8, behind=True, light=1, mouth=1), z_(38, 47, 124, 53, 33, lean=13, dx=9, stride=.8, behind=True, light=.8, mouth=1), z_(40, 46, 100, 48, 35, behind=True, lean=9, dx=7, stride=.6, light=.5), z_(46, 43, 28, 32, 39, lean=4, dx=3, stride=.3), z_(48, 42, 22, 20, 41), z_(48, 42, 22, 19, 41, bob=.6), z_(48, 42, 22, 20, 40, bob=.4), z_(48, 42, 22, 24, 38, lean=1), z_(48, 42, 22, 14, 42, lean=-4, dx=-2, bob=1), {})
def shrug(u):
    """сжался в комок и распрямился: кости летят во все стороны"""
    return S_(u, z_(45, 44, 10, 18, 45, bob=2), z_(40, 45, 2, 24, 45, lean=5, bob=5), z_(37, 45, -4, 27, 45, lean=7, bob=7, light=.4), z_(38, 44, -4, 26, 44, lean=7, bob=7, light=.7), z_(57, 25, 40, 4, 25, lean=-4, dy=-7, bob=-2, stride=.6, mouth=1, light=1.2), z_(58, 25, 44, 3, 25, lean=-5, dy=-8, bob=-2, stride=.6, mouth=1, light=1.2), z_(57, 30, 40, 5, 30, lean=-3, dy=-3, stride=.6, light=.8), z_(53, 38, 30, 9, 38, bob=3, light=.4), z_(50, 41, 20, 12, 43, bob=1), {})

# ---- критические удары
def rise_(u):
    """вонзает клинок в землю, и то, что внизу, отзывается"""
    return C(u, dict(hand=(47, 34), wa=20, lean=-2), dict(hand=(46, 18), wa=150, off=(10, 32), lean=-6, bob=-2, away=True, light=.2), dict(hand=(46, 13), wa=170, off=(8, 24), lean=-8, bob=-2, dy=-4, away=True, light=.4, mouth=1), dict(hand=(48, 36), wa=178, off=(12, 34), lean=6, bob=5, light=.8), dict(hand=(48, 38), wa=178, off=(10, 32), lean=9, bob=7, light=1.2, mouth=1), dict(hand=(48, 38), wa=178, off=(10, 32), lean=9, bob=7, light=1), dict(hand=(48, 34), wa=170, lean=4, bob=3, light=.5), dict(hand=(48, 40), wa=30, bob=1, light=.2), {})
def scream(u):
    """откидывается и кричит: челюсть до груди, звук бьёт кругами"""
    return C(u, dict(lean=4, bob=3, off=(18, 44), hand=(44, 45), wa=20), dict(lean=9, bob=6, off=(22, 45), hand=(42, 46), wa=24, light=.2), dict(lean=11, bob=7, off=(23, 45), hand=(41, 46), wa=26, light=.4), dict(lean=-10, bob=-1, off=(6, 26), hand=(54, 28), wa=30, mouth=1, light=.8, dy=-2, headx=-1), dict(lean=8, bob=0, off=(4, 28), hand=(57, 30), wa=50, mouth=1, light=1.1, dx=6, headx=3), dict(lean=9, bob=0, off=(4, 28), hand=(57, 30), wa=52, mouth=1, light=1.3, dx=6, headx=3), dict(lean=5, off=(9, 34), hand=(53, 36), wa=30, mouth=1, light=.7, dx=3), dict(hand=(49, 40), dx=1), {})
def backup(u):
    """падает замертво и тут же бьёт снизу"""
    return C(u, dict(lean=-6, bob=2, hand=(48, 44), wa=60), dict(lean=-16, bob=7, dx=-4, hand=(46, 50), wa=110, off=(8, 50)), dict(lean=-24, bob=11, dx=-8, hand=(42, 53), wa=130, off=(4, 53), hurt=True), dict(lean=10, bob=6, dx=2, hand=(38, 52), wa=200, light=.8, stride=.4, behind=True), dict(lean=8, bob=-1, dx=12, hand=(56, 26), wa=48, smear=(190, 50), light=1.1, stride=.9, mouth=1), dict(lean=2, bob=-2, dx=12, hand=(53, 14), wa=14, away=True, smear=(80, 20), light=.7, stride=.8), dict(hand=(51, 26), wa=20, dx=7, light=.3), dict(hand=(49, 38), dx=2), {})
def toss(u):
    """бросает то, что держал в левой руке"""
    return C(u, dict(off=(15, 38), lean=-3), dict(off=(10, 26), lean=-8, bob=1, dx=-3, hand=(47, 44)), dict(off=(9, 16), lean=-13, bob=2, dx=-5, away=True, hand=(46, 45), light=.4, mouth=1), dict(off=(30, 10), lean=4, dx=4, away=True, hand=(42, 46), light=.8), dict(off=(56, 28), lean=14, dx=11, bob=1, hand=(38, 45), wa=40, behind=True, stride=.9, light=1.1, mouth=1), dict(off=(56, 32), lean=13, dx=11, bob=1, hand=(38, 45), wa=40, behind=True, stride=.9, light=.8), dict(off=(36, 40), lean=6, dx=6, stride=.4, light=.3), dict(off=(18, 43), dx=2), {})
def _gone(p, a=4, b=99): return p.pose == 'skill' and a <= p.f <= b
def gravecrown(m='hiron', fire='soul'):
    """чёрный железный венец, и огонь горит внутри него, как в жаровне: пять ровных языков над ободом"""
    def f(a, p, u):
        for i, (x, y, h) in enumerate(((21, 9.6, 9), (26, 7.6, 13), (31.6, 7, 17), (37.2, 7.6, 13), (42, 9.6, 9))): _fire.fire(a, x, y, 7.4, h, (p.t + i * .37) % 1, fire, i, cup=True)
        for x, h in ((18.4, 5), (24.6, 6), (31.4, 7.6), (38.4, 6), (44.8, 5)): y = 9 + abs(x - 31.4) * .22; a.P(m, x - 2.2, y + 2, x - .4, y - h, x + .6, y - h, x + 2.2, y + 2, vol=1)
        a.S(m, 16.4, 16.6, 23, 12.4, 31.4, 11, 40, 12.4, 46.6, 16.6, 46.4, 11.4, 40, 8, 31.4, 6.8, 23, 8, 16.8, 11.4, vol=2); a.l('gold', 3, 1.3, 17.4, 15, 24, 11, 31.4, 9.8, 39, 11, 45.6, 15); a.gem(fire, 31.4, 9.4, 2.2)
    return f
def furcrown(a, p, u):
    """корона вечной зимы: серебряная, с пятью высокими зубцами и льдинками на остриях, понизу узкая белая опушка. Не шире черепа"""
    a.P('silver', 17.6, 13, 16.4, 1, 21.6, 5.4, 23.8, -3.4, 27.6, 3.4, 31.4, -8.4, 35.2, 3.4, 39, -3.4, 41.2, 5.4, 46.4, 1, 45.2, 13, 38.6, 9.2, 31.4, 8, 24.2, 9.2, vol=3)
    for x, y in ((16.4, 1), (23.8, -3.6), (31.4, -8.8), (39, -3.6), (46.4, 1)): a.P('ice', x - 1.8, y + 1.4, x, y - 4, x + 1.8, y + 1.4, x, y + 3.4, vol=1)
    a.gem('ice', 31.4, 3.4, 2.4); [a.tone('ice', 3, x, y, x, y + 1) for x, y in ((24.4, 5), (38.4, 5))]; a.l('silver', 4, 1.1, 31, -5, 28.8, 3)
    n = 8; a.S('white', *[v for i in range(n) for t in (i / (n - 1) * 2 - 1,) for v in (31.4 + t * 14.6, 8.4 + 4.6 * t * t)], *[v for i in range(n)[::-1] for t in (i / (n - 1) * 2 - 1,) for v in (31.4 + t * 14.8, 11.4 + 4.6 * t * t + (i % 2) * 1.2)], vol=1)
def bloodcollar(a, p, u):
    """высокий стоячий ворот: снаружи чёрный, изнутри алый, острые концы выше скул. Гладкие седые волосы зачёсаны назад"""
    for k in (-1, 1):
        a.P('black', 31.4 + k * 8, 42, 31.4 + k * 14, 34, 31.4 + k * 25, 8, 31.4 + k * 25.6, 24, 31.4 + k * 20, 40, 31.4 + k * 12, 45, vol=2); a.P('blood', 31.4 + k * 8, 41, 31.4 + k * 13, 31, 31.4 + k * 23.4, 12, 31.4 + k * 22, 25, 31.4 + k * 17, 37, vol=2); a.l('gold', 3, 1.2, 31.4 + k * 24.8, 10, 31.4 + k * 25, 24, 31.4 + k * 19.6, 39)
    a.S('grey', 15, 30, 15.4, 16, 20, 6, 31.4, .4, 43, 6, 47.6, 16, 48, 30, 45, 36, 40, 26, 23, 26, 18, 36, vol=3)
def slickhair(a, p, u):
    """волосы от острого мысика назад, на лбу узкий венец с каплей рубина"""
    a.S('grey', 16.6, 21, 17.6, 11, 24, 3.4, 31.4, 1.6, 39, 3.4, 45.4, 11, 46.4, 21, 42.4, 14.6, 37, 11.6, 31.6, 16.4, 26, 11.6, 20.4, 14.6, vol=3); [a.l('grey', k, 1.1, *q) for k, q in ((1, (29, 12, 26, 4)), (1, (34.6, 12, 37.4, 4)), (4, (24, 9, 27, 4)))]
    a.l('dgold', 3, 1.5, 17.6, 18, 24, 13.6, 31.6, 18, 39.4, 13.6, 45.6, 18); a.P('ruby', 31.6, 15.4, 33.6, 19, 31.6, 21.6, 29.6, 19, vol=1)
def cravat(a, p, u):
    """чёрный камзол с золотым шитьём, белое жабо с рубином"""
    fplate('black', 'gold', None)(a, p, u); [a.E('gold', x, y, .9, .9, vol=0, ink=False, lift=1) for x in (26, 37) for y in (41, 44.4)]
    a.P('white', 25, 34, 38, 34, 36.6, 39, 34.6, 37.6, 33.4, 43, 31.4, 40, 29.4, 43, 28.4, 37.6, 26.4, 39, vol=2); a.gem('ruby', 31.4, 36, 2.2)
def maw(a, p, u):
    """рёбра разошлись, внутри темнота, и в ней ровно горит голод"""
    a.S('blood', 18.4, 36, 24, 32.6, 31.4, 34, 39, 32.6, 44.4, 36, 45, 44, 40, 51, 31.4, 53, 23, 51, 18, 44, vol=3); a.S(K, 23, 37, 31.4, 35.6, 40, 37, 41, 44, 37, 50, 31.4, 51, 26, 50, 22, 44, vol=0, ink=False)
    q = .5 + .5 * p.sway; a.E('blood', 31.4, 42.4, 3.6 + q * .6, 3.8 + q * .6, vol=0, ink=False, lift=1); a.E('ruby', 31.4, 42.4, 2 + q * .5, 2.2 + q * .5, vol=0, ink=False, lift=1)
    for k in (-1, 1): [a.S('bone', 31.4 + k * 13, y - 1.4, 31.4 + k * 9, y - 3, 31.4 + k * (5.4 - i * .4), y - .4, 31.4 + k * 9, y, 31.4 + k * 12.6, y + 1.4, vol=1) for i, y in enumerate((38, 42, 46))]
def ramhorn(a, k, m='dbone'):
    """бараний рог: поднимается от виска, круто уходит наружу и закручивается остриём внутрь"""
    pt = lambda t: (31.4 + k * (11 + (1 - math.cos(4.9 * t)) * 9.6 * (1 - .34 * t) + 2 * t), 13.4 - math.sin(4.9 * t) * 14.4 * (1 - .4 * t) - 4 * t); n = 13
    for i in range(n): (x, y), (X, Y) = pt(i / n), pt((i + 1) / n); a.L(m, 9 - 7 * i / n, x, y, X, Y, vol=3, ink=True)
    for i in range(n): (x, y), (X, Y) = pt(i / n), pt((i + 1) / n); a.L(m, 7.6 - 6.4 * i / n, x, y, X, Y, vol=3, ink=False)
    for i in range(1, n - 2, 2):                              # кольца на роге и светлый гребень
        (x, y), (X, Y) = pt(i / n), pt(i / n + .02); w = (3.6 - 3 * i / n) / max(.01, math.hypot(X - x, Y - y)); a.l(m, 1, 1.1, x - (Y - y) * w, y + (X - x) * w, x + (Y - y) * w, y - (X - x) * w)
def glutton(a, p, u):
    """голова Ненасытного: голый череп и крутые завитые рога"""
    for k in (-1, 1): ramhorn(a, k)
    skull(a, p, 'ruby', 'bone', 1.04, True, False)
def cleaver(a, p, u):
    """тесак мясника с крюком на обухе, лезвие в крови"""
    a.L('leath', 3.6, 0, 8, 0, -4, vol=1); a.E('hiron', 0, 9, 2.8, 2.6, vol=1); a.L('hiron', 2.8, -4, -5, 4.4, -5, vol=1)
    a.P('steel', -3, -6, 3, -6, 9.4, -12, 10.4, -31, 5, -35, -3, -33, vol=3); a.P('steel', -3, -28, -8.6, -31, -9, -36, -5, -34, -3, -33.4, vol=1)
    a.P('blood', 9.8, -13, 10.4, -31, 5, -35, 6.4, -30, 4.6, -26, 7.4, -22, 6, -18, vol=1, ink=False, lift=1); a.l('white', 4, 1.1, -1.6, -9, -1.6, -31); a.E(K, 1.6, -30, 1.3, 1.3, vol=0, ink=False)
cleaver.L, cleaver.how = 36, 'cut'
ALL = []; CRIT = {}
def add(i, name, tier, look, crit, **k):
    k = arm_(k); k.setdefault('glove', k.get('bone_', 'bone')); k.setdefault('sleeve', k.get('bone_', 'bone')); k.setdefault('smear', k.get('light_', 'soul'))
    for q in ('helm_', 'pre', 'front', 'top', 'backs', 'off_', 'around', 'wpn', 'power'):
        if k.get(q): k[q] = staticmethod(k[q])
    if k.get('act'): k['act'] = staticmethod(k['act'])
    i = 'hero_skelet_' + i; ALL.append(type(i, (Ske,), dict(id=i, name=name, tier=tier, look=look, **k))); CRIT[i] = (crit, 5 if crit in (ce.leap, ce.verdict) else 4)

# ================================================================== холодный меч
co = dict(eye='ice', light_='ice', power=kice, bone_='dbone')
add('mechnik', 'Мёртвый мечник', 1, 'Огонь в глазах из зелёного стал голубым. Меч обледенел, но держит заточку.', ce.crosscut, **co, pre=kcowl('navy'), helm_=kskull('ice', 'dbone'), cape_='navy', cloth='navy', front=fhalf('hiron', 'ice'), off_=sround('navy', 'hiron', 'gem', 'ice', 11.6), wpn=blade_('barbed', 33, 3, 'steel', 'hiron', 'ice', 'cross', 'ice'))
add('stuzha', 'Рыцарь стужи', 2, 'Надел шлем северного воина и мех, хотя мёрзнуть ему нечему.', ce.crosscut, **co, helm_=kskull('ice', 'dbone'), top=SEQ(khelm('steel', 'silver'), horned('dbone', .5, 1, 13, 10)), cape_='navy', trim='ice', cloth='navy', front=SEQ(fplate('steel', 'silver', 'ice')), padm='steel', off_=skite('navy', 'silver', 'gem', 'ice'), wpn=blade_('broad', 37, 3, 'frost', 'silver', 'ice', 'cross', 'white'))
add('sklep', 'Хозяин склепа', 3, 'Доспех вытесан из камня его склепа. Рядом с ним пар идёт даже от мёртвых.', rise_, **co, pre=kcowl('hstone'), helm_=kskull('ice', 'dbone'), top=kcrown('hstone', 'ice', THREE), cape_='black', trim='ice', cloth='black', front=fplate('hstone', 'silver', 'ice'), padm='hstone', pad=1.25, off_=stower('hstone', 'hiron', 'skull', 'dbone', .92), wpn=blade_('broad', 39, 3.8, 'hstone', 'hiron', 'ice', 'skull', 'ice', True))
add('merzlota', 'Король мерзлоты', 4, 'Трон замёрз вместе с ним, и теперь обломки торчат у него из плеч. Земля под ногами белеет.', rise_, **co, helm_=kskull('ice', 'dbone'), top=kcrown('frost', 'ice', FIVE, -4), backs=spikes('ice', ((-15, 15), (15, 15), (-20, 7), (20, 7))), cape_='white', trim='ice', cloth='navy', front=SEQ(fplate('frost', 'silver', 'ice'), nfur('white')), padm='frost', pad=1.35, padn=2, off_=stower('ice', 'silver', 'skull', 'white', .98), wpn=blade_('shard', 43, 4, 'ice', 'silver', 'ice', 'moon'))
add('iney', 'Рыцарь инея', 3, 'Доспех покрыт инеем, и рука у него тяжёлая: кого коснётся, тот стоит столбом.', ce.leap, **co, helm_=kgreat('frost', 'silver', 'ice'), cape_='ice', trim='white', cloth='ice', front=fplate('frost', 'silver', 'ice'), padm='frost', pad=1.2, off_=skite('ice', 'silver', 'chevron', 'white', 1.02), wpn=maul(30, 'ice', 'silver', 'ice', 'white', .98))
add('vechnyy_holod', 'Вечный холод', 4, 'Кости у него изо льда, мех на короне и плечах давно побелел. Если он бьёт, лёд поёт.', ce.leap, **{**co, 'bone_': 'ice'}, helm_=kskull('white', 'ice', False), top=furcrown, cape_='navy', trim='ice', cloth='navy', plate_='frost', front=SEQ(fribs('white', 'ice'), nfur('white')), padm='frost', pad=1.2, padn=1, wpn=spear('ice', 33, 'ice', 'silver', 'ice', 'frost', 'white'))
bl = dict(eye='ruby', light_='ruby', power=kblood)
add('pyushchiy', 'Пьющий жизнь', 2, 'Нашёл старый красный плащ и чашу. Пьёт не вино.', ce.crosscut, **bl, pre=kcowl('wine'), helm_=kskull('ruby'), cape_='wine', cloth='wine', trim='blood', front=fhalf('hiron', 'ruby'), off_=bonecup, wpn=saber(36, 'steel', 'dgold', 'ruby', 'ruby'))
def kite_blood(a, p, u):
    """щит цвета крови в золотой оправе"""
    kite(a, 'blood', 'gold', 'none', 'ruby', 1.02); a.S('ruby', -5, -8, 0, -4, 5, -8, 6, -3, 1.6, 1, 0, 6, -1.6, 1, -6, -3, vol=2, ink=False); a.gem('ruby', 0, -3, 2.2)
add('krov_knyaz', 'Кровавый князь', 3, 'Высокий ворот, белое жабо, осанка прежнего хозяина замка. Клинок он отлил из собственной крови.', ce.crosscut, **bl, helm_=kskull('ruby', crack=False), pre=bloodcollar, top=slickhair, cape_='blood', rag=False, trim='gold', cloth='blood', front=cravat, padm='black', pad=1.15, wpn=blade_('taper', 42, 2.3, 'blood', 'gold', 'ruby', 'basket', 'ruby'))
add('nenasytnyy', 'Ненасытный', 4, 'Рёбра разошлись, и внутри горит голод. Ест за двоих, а ему всё мало.', spin, **bl, helm_=glutton, cape_='wine', trim='blood', cloth='blood', front=maw, padm='blood', pad=1.2, padn=2, plate_='blood', wpn=cleaver)
de = dict(eye='ruby', light_='ruby', power=kblood)
add('kosar', 'Косарь', 3, 'Меч сменил на косу: так удобнее, когда врагов много.', spin, **de, pre=kcowl('black', 'blood'), helm_=kskull('ruby'), cape_='black', trim='blood', cloth='black', front=fhalf('hiron', 'ruby'), wpn=warscythe)
add('smert', 'Смерть во плоти', 4, 'Чёрный саван, песочные часы на поясе и коса выше роста. Ходит без звука.', spin, **de, pre=kcowl('black', 'bone'), helm_=kskull('ruby', 'white', False), cape_='black', trim='bone', cloth='black', front=SEQ(fribs('ruby'), lambda a, p, u: a.S('black', 18, 34, 27, 32, 26, 46, 20, 50, vol=3) and a.S('black', 44, 34, 35, 32, 36, 46, 42, 50, vol=3) and None), padm='black', pad=1.15, padn=0, off_=lambda a, p, u: (u.palm(a), chain(a, 0, 2, p.sway, 7), a.P('dgold', -5 + p.sway, 7, 5 + p.sway, 7, 1 + p.sway, 13, 5 + p.sway, 19, -5 + p.sway, 19, -1 + p.sway, 13, vol=1), a.flat('ruby', 3, -3 + p.sway, 18, 3 + p.sway, 18, p.sway, 14.6)) and None, wpn=deathscythe)

# ================================================================== войско мёртвых
ho = dict(eye='soul', light_='soul', power=kbones)
hr = dict(ho, light_='ruby', smear='ruby')
add('budyashchiy', 'Будящий мёртвых', 1, 'Нашёл книгу, которую похоронили вместе с ним, и прочёл вслух.', rise_, **ho, pre=kcowl('night'), helm_=kskull(), trim='soul', off_=bookd(), wpn=kstaff(hskull('bone', 'soul')))
add('polkovodets', 'Мёртвый полководец', 2, 'Старый шлем с щёткой и командирский голос. За спиной копья тех, кто снова встал в строй.', rise_, **ho, helm_=kskull(), top=SEQ(khelm('rust', 'dgold'), brush('wine')), backs=rack('steel', 3), cape_='wine', trim='dgold', cloth='wine', front=fplate('rust', 'dgold', None), padm='rust', off_=sround('wine', 'rust', 'skull', 'bone', 11.6), wpn=blade_('broad', 37, 4.2, 'steel', 'dgold', 'soul', 'basket'))
add('druzhina', 'Князь дружины', 3, 'Ведёт дружину под чёрным знаменем. Приказы отдаёт молча: у остальных тоже нет ушей.', rise_, **ho, helm_=kskull(), top=khelm('hiron', 'dgold'), cape_='wine', trim='dgold', cloth='wine', front=SEQ(fplate('hiron', 'dgold', 'soul'), nfur('dfur')), pad=1.2, off_=skite('night', 'dgold', 'skull', 'bone'), wpn=standard('night', 'dgold', 'skull', 'bone', 39, .98, 'hiron'))
add('korol', 'Король мёртвых', 4, 'Корона вросла в череп. Стоит, опершись на меч, а черепа верных слуг кружат рядом и ждут приказа.', rise_, **ho, helm_=kskull(big=1.02), top=kcrown('gold', 'soul', FIVE), around=skulls(5, 'soul', 1.05, 33, 31), cape_='purp', rag=False, trim='gold', cloth='purp', front=SEQ(fplate('hiron', 'gold', 'soul'), nfur('fur')), pad=1.35, padn=2, still=regal, wpn=blade_('broad', 38, 3.8, 'steel', 'gold', 'soul', 'skull', 'soul', True))
add('sobiratel', 'Собиратель костей', 3, 'Мешок с запасными частями за спиной, на поясе бечёвка и игла. Ничего не выбрасывает.', toss, **ho, helm_=kskull(), pre=kcowl('dfur'), backs=lambda a, p, u: (a.S('tan', -4, 52, -6, 32, 2, 20, 14, 20, 20, 34, 18, 54, vol=3), [a.L('bone', 2.6, x, 24, x + dx, 10, vol=1) or a.E('bone', x + dx, 9, 2.6, 2.4, vol=1) for x, dx in ((3, -5), (8, 0), (13, 4))]) and None, cape_='brown', trim='bone', cloth='brown', front=fbone(), padm='bone', padn=2, pad=1.15, wpn=boneclub(28))
def dragonhead(a, p, u):
    """голова костяного дракона над плечом. Призван: слез со спины, за плечом пусто"""
    if _gone(p): return
    y = max(-1.4, min(1.4, p.sway * .8))
    for i in range(9):                                        # шея целая от лопаток до затылка: позвонки тянутся за головой, поэтому она не отрывается
        t = i / 8; q = t * t * (3 - 2 * t); X, Y = 40 + 13 * q + 7 * math.sin(math.pi * t), 44 - 41 * t + y * q
        a.P('dbone', X + 1, Y - 2.6, X + 7.4 - 2 * t, Y - 4.6, X + 2, Y + 2.4, vol=1); a.E('bone', X, Y, 4.8 - 1.2 * t, 4.2 - .8 * t, vol=1)
    a.S('bone', 46, 4 + y, 48, -8 + y, 56, -13 + y, 64, -9 + y, 74, -3 + y, 73, 2 + y, 62, 3 + y, 54, 8 + y, vol=3); a.S('bone', 56, 5 + y, 70, 5 + y, 68, 9 + y, 57, 10 + y, vol=1); a.E(K, 57, -4 + y, 3, 2.8, vol=0, ink=False); a.E('soul', 57, -4 + y, 1.5, 1.5, vol=0, ink=False, lift=1); [a.P('bone', 50 - i, -8 + i * 4 + y, 43 - i * 2, -16 + i * 5 + y, 49 - i, -2 + i * 4 + y, vol=1) for i in range(2)]
add('drakon', 'Хозяин костяного дракона', 4, 'Собрал то, что не решались собрать другие. Дракон смотрит через плечо и дышит холодом.', rise_, **ho, helm_=kskull(), top=khelm('bone', 'dgold', False), backs=dragonhead, cape_='teal', trim='soul', cloth='teal', front=fbone('dgold'), padm='bone', padn=1, pad=1.2, wpn=spear('bone', 34, 'bone', 'dgold', 'soul', 'dbone', 'soul'))
add('drakon_bez', 'Хозяин без дракона', 4, 'Собрал то, что не решались собрать другие. Дракон смотрит через плечо и дышит холодом.', rise_, **ho, helm_=kskull(), top=khelm('bone', 'dgold', False), cape_='teal', trim='soul', cloth='teal', front=fbone('dgold'), padm='bone', padn=1, pad=1.2, wpn=spear('bone', 34, 'bone', 'dgold', 'soul', 'dbone', 'soul'))      # тот же, пока дракон сошёл со спины и дерётся рядом
# всадники смерти: прежние облики nosyashchiy, kurgan, krepost, yozh, oskolki были веткой костяных стен. id старые, чтобы сохранения и списки игры не сломались
add('nosyashchiy', 'Мёртвый всадник', 2, 'Конь пал под ним в одном бою, и поднялись они тоже вместе. Сена больше не просит.', riders.gallop, **ho, helm_=kskull(), top=khelm('rust', 'dbone'), cape_='night', cloth='brown', trim=None, front=fhalf('hiron', 'soul'), padm='rust', wpn=lance(48, 'dbone', 'rust', 'night', 'hiron', 'soul', False, .9), **dead(deadhorse('bone', 'soul', 'night', 'brown', 'rust')))
add('kurgan', 'Всадник смерти', 3, 'Скачет через чужой строй и не сворачивает. За ним остаётся тишина.', riders.pierce, hs=.84, **ho, helm_=kskull(), pre=kcowl('night'), cape_='night', cloth='night', trim='dgold', front=fplate('hiron', 'dgold', 'soul'), padm='hiron', pad=1.15, wpn=lance(56, 'dbone', 'dgold', 'night', 'hiron', 'soul', False, .76), **dead(deadhorse('bone', 'soul', 'coal', 'night', 'dgold', 'hiron', 'black')))
add('krepost', 'Вожак дикой охоты', 4, 'Рогатый шлем, костяной конь и рог, которого никто не слышал дважды. Зимой его отряд проносится над крышами.', riders.bound, **dict(ho, light_='ice', smear='ice'), helm_=kskull('ice', 'dbone'), top=SEQ(khelm('hiron', 'silver'), antlered), cape_='navy', cloth='navy', trim='silver', front=SEQ(fplate('hiron', 'silver', 'ice'), nfur('dfur')), padm='hiron', pad=1.2, wpn=lance(58, 'dbone', 'silver', 'navy', 'steel', 'ice', False, .76), **dead(deadhorse('white', 'ice', 'white', 'navy', 'silver', 'steel', 'hiron')))
add('yozh', 'Чёрный охотник', 3, 'Чёрный плащ, чёрный конь, под капюшоном темнота. Раненого чует за три дня пути.', reap, hs=.78, **hr, pre=darkcowl, helm_=facefire('ruby'), cape_='black', cloth='black', trim=None, front=fplate('coal', 'hiron', 'ruby'), padm='coal', wpn=blade_('broad', 42, 3, 'steel', 'hiron', 'ruby', 'cross'), **dead(deadhorse('dbone', 'ruby', 'black', 'black', None, None, 'coal'), -12))
add('oskolki', 'Вестник гибели', 4, 'Железная корона поверх пустого капюшона. Птицы замолкают раньше, чем слышен стук копыт.', reap, hs=.78, **hr, pre=darkcowl, helm_=facefire('ruby'), top=kcrown('steel', 'ruby', FIVE, -3), cape_='black', cloth='black', trim='steel', front=fplate('hiron', 'steel', 'ruby'), padm='hiron', pad=1.25, wpn=blade_('barbed', 45, 3.2, 'steel', 'hiron', 'ruby', 'thorn', 'ruby'), **dead(deadhorse('bone', 'ruby', 'black', 'black', 'steel', 'steel', 'coal'), -12))

# ================================================================== проклятая корона
cr = dict(eye='viol', light_='viol', power=kfear())
add('knyaz', 'Проклятый князь', 1, 'Вспомнил, что был князем, и нашёл свою корону. Она узнала его первой.', scream, **cr, helm_=kskull('viol'), top=kcrown('dgold', 'viol', THREE), cape_='purp', trim='dgold', cloth='purp', front=fhalf('hiron', 'viol'), off_=skite('purp', 'dgold', 'skull', 'bone', .95), wpn=blade_('barbed', 33, 3, 'steel', 'dgold', 'viol', 'cross', 'viol'))
add('uzhas', 'Ужас ночи', 2, 'Плащ шевелится сам. Факелы гаснут раньше, чем он входит.', scream, **cr, pre=kcowl('black'), helm_=kskull('viol'), cape_='black', trim='viol', cloth='black', front=fplate('hiron', 'dgold', 'viol'), backs=lambda a, p, u: [a.S('black', 31 + k * 9, 40, 31 + k * 21, 28 + p.sway * k, 31 + k * 27, 12 + i * 12 + p.sway * k * 2, 31 + k * 23, 34, 31 + k * 16, 46, vol=1) for k in (-1, 1) for i in (0, 1)] and None, wpn=blade_('flame', 37, 3.2, 'black', 'dgold', 'viol', 'thorn', 'viol'))
add('vopyashchiy', 'Вопящий', 3, 'Кричал ещё при жизни. Голоса не осталось, зато остался рог с золотым раструбом, и крик в нём не кончается.', scream, **cr, pre=khair('dusk'), helm_=kskull('viol', 'dbone'), cape_='dusk', trim='viol', cloth='dusk', bone_='dbone', front=fribs('viol', 'dbone'), padm='dbone', padn=2, off_=horn_, act=trumpet, wpn=blade_('barbed', 39, 3.2, 'steel', 'hiron', 'viol', 'skull', 'viol'))
add('koshmar', 'Живой кошмар', 4, 'Вместо лица олений череп, под ним чернота. Рога скребут по притолоке, когда он входит в чужой сон.', scream, **cr, act=nightcall, pre=darkcowl, helm_=stagskull, top=None, cape_='black', trim=None, cloth='black', bone_='dbone', front=fribs('viol', 'dbone'), padm='black', padn=1, pad=1.15, wpn=kscythe('black', 'viol', 1.))
def _ghost(a, p, x, y, q, s=1.5):
    with a.at(x, y + p.sway, q, s): a.S('lilac', -5, 2, -5, -4, 0, -7, 5, -4, 5, 2, 3, 8, 0, 5, -3, 8, vol=2); [a.E(K, k * 2, -2, 1.3, 1.7, vol=0, ink=False) for k in (-1, 1)]; a.E(K, 0, 2.4, 1.5, 2.2, vol=0, ink=False)
st = dict(eye='glow', light_='glow', power=kfear('amber'))
add('vzglyad', 'Мёртвый взгляд', 3, 'Один глаз больше другого и не моргает. Встретишься с ним взглядом, и ноги забудут, как ходить.', scream, **st, act=showeye, pre=kcowl('dusk'), helm_=SEQ(kskull('amber'), lambda a, p, u: (a.E(K, 38, 21, 6.4, 6.4, vol=0), a.E('white', 38, 21, 5, 5, vol=1, ink=False), a.E('amber', 38.6, 21, 3, 3, vol=0, ink=False, lift=1), a.l(K, 0, 1.6, 38.6, 19, 38.6, 23)) and None), cape_='dusk', trim='amber', cloth='dusk', front=fhalf('hiron', 'amber'), off_=lambda a, p, u: (u.palm(a), _at(a, p, u, 0, 23 - p.sway, heye('amber', 'dusk'))) and None, wpn=blade_('falch', 38, 3, 'steel', 'dgold', 'amber', 'moon', 'amber', True))
def snakehead(a, m='moss', eye='ruby', jaw=0):
    """голова змеи смотрит вверх, шея в (0, 0): щитки, глаза, раздвоенный язык"""
    a.l('ruby', 2, 1, 0, -8, 0, -11.4, -1.6, -13.4); a.l('ruby', 3, 1, 0, -11.4, 1.6, -13.4); a.S(m, -1.8, 1.4, -3.8, -2.4, -3.4, -5.6, -1.4 - jaw, -8.6, 0, -8.2, 1.4 + jaw, -8.6, 3.4, -5.6, 3.8, -2.4, 1.8, 1.4, vol=1, lift=1)
    if jaw: a.P(K, -1.4, -8.8, 0, -4.6, 1.4, -8.8, vol=0, ink=False); [a.tone('white', 4, x, -8, x, -7) for x in (-1.6, .8)]
    a.l(m, 0, 1, 0, -4, 0, -1); [a.E(eye, x, -5.2, .9, .9, vol=0, ink=False, lift=1) for x in (-2.4, 2.4)]
def snakes(a, p, u):
    """семь змей, каждая смотрит в свою сторону"""
    for i, (x, L) in enumerate(((-16, 5), (-11, 12), (-5.6, 17), (0, 20), (5.6, 17), (11, 12), (16, 5))):
        s = p.sway * (1 if i % 2 else -1); X, Y = 31 + x * 1.7 + s * 1.6, 8 - L; tline(a, 'moss', bez((31 + x * .8, 13), (31 + x * 1.1 + (5 if i % 2 else -5), 9 - L * .5), (X, Y)), 4.4, 3, vol=1, rim=3)
        with a.at(X, Y, x * 4 + s * 8, .9): snakehead(a)
add('kamen_vzor', 'Каменящий взор', 4, 'На черепе проросли змеи. Кто посмотрел на них дважды, тот уже статуя.', scream, **{**st, 'light_': 'amber'}, act=glare, helm_=kskull('amber', 'obone'), top=SEQ(snakes, kcrown('dgold', 'amber', (), -2)), bone_='obone', cape_='moss', trim='amber', cloth='moss', front=fplate('dgold', 'gold', 'amber'), padm='dgold', pad=1.25, off_=sround('hstone', 'dgold', 'gem', 'amber', 12.6), wpn=spear('leaf', 34, 'gold', 'dgold', 'amber', 'moss', 'amber'))
un = dict(eye='soul', light_='soul')
add('pokoy', 'Не знающий покоя', 2, 'Собран заново, и не всё на своих местах: ремни, скобы, одна рука чужая.', backup, **un, helm_=SEQ(kskull(), lambda a, p, u: (a.L('leath', 2.6, 19, 14, 43, 9, vol=1), [a.l('steel', 3, 1.4, x, 15 - (x - 19) * .2 - 2.4, x, 15 - (x - 19) * .2 + 1.6) for x in (24, 31, 38)]) and None), top=kcrown('rust', 'soul', THREE), cape_='green', cloth='green', trim='rust', front=SEQ(fribs('soul'), lambda a, p, u: [a.L('leath', 2.6, 20, 36 + y, 42, 40 + y, vol=1) for y in (0, 5)] and None), padm='rust', off_=sround('wood', 'rust', 'bars', 'rust', 11.6), wpn=kblade(27, 4, 'rust', 'soul', 'bone'))
add('vechnyy_knyaz', 'Вечный князь', 3, 'Хоронили его трижды, и каждый раз с новыми почестями. Носит все награды сразу.', backup, **un, pre=khair('white'), helm_=kskull(), top=kcrown('gold', 'soul', FIVE), cape_='emer', rag=False, trim='gold', cloth='emer', front=SEQ(fplate('hiron', 'gold', 'soul'), lambda a, p, u: [a.E('gold', x, 43, 1.8, 2, vol=1) for x in (24, 27.6, 35, 38.6)] and None), pad=1.2, off_=skite('emer', 'gold', 'skull', 'bone', 1.02), wpn=blade_('broad', 38, 2.9, 'steel', 'gold', 'soul', 'basket', 'soul', True))
add('ne_umiraet', 'Тот, кто не умирает', 4, 'В железном венце зелёный огонь, и его не задуть. Смерть приходила дважды и ушла ни с чем.', backup, **un, helm_=kskull('white', 'bone'), top=gravecrown(), cape_='emer', trim='soul', cloth='black', front=fribs('soul'), padm='gold', padn=1, pad=1.2, plate_='gold', wpn=blade_('flame', 41, 3.6, 'steel', 'gold', 'soul', 'skull', 'white'))
add('cherep', 'Говорящий с черепом', 3, 'Череп со щита даёт советы, чаще дурные. Зато кусается хорошо.', toss, **un, act=hurl, pre=kcowl('teal'), helm_=kskull(), cape_='teal', trim='dgold', cloth='teal', front=fhalf('hiron', 'soul'), off_=lambda a, p, u: (kite(a, 'hiron', 'dgold', 'gem', 'soul', 1.05), None if _gone(p, 4, 12) else smallskull(a, 0, -3, 2.1, 0, 'bone', 'soul')) and None, wpn=blade_('barbed', 38, 3, 'steel', 'dgold', 'soul', 'skull', 'soul'))
add('hor', 'Хор черепов', 4, 'Черепа летают вокруг и поют на разные голоса. Он дирижирует.', toss, **un, helm_=kskull(), pre=kcowl('teal'), backs=choir, cape_='teal', rag=False, trim='gold', cloth='teal', front=fplate('hiron', 'gold', 'soul'), pad=1.25, wpn=kstaff(baton, 'dgold'))

KICK = {U.id: ((slash if U.id.endswith(('yozh', 'oskolki')) else riders.stab) if U.steed_ else backhand, 4) for U in ALL if U.steed_ or U.tier > 2 and getattr(U.wpn, 'how', '') == 'cut'}
