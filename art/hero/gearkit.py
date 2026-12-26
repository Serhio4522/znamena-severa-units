"""Детали для обликов героев: навершия, шлемы, щиты, свита. Каждая функция возвращает рисовальщик f(a, p, u)."""
import math
from kit import d, ramp, M, INK
from heroes import *
from heroes import K
from looks_time import P, SHOT, cog
from skeletons import tatter, horn, flames, smallskull, blade
from sorcerers import witchhat, rod, dart, soul
M.update(hstone=ramp('2a2c3c', '4c5064', '7c8296', 'aab0c0', 'dfe4ec'), moss=ramp('1c2c20', '34502c', '5c7c38', '8cac50', 'c8dc80'), sea=ramp('0a2448', '124c84', '1c84b8', '54c4dc', 'c8fcf4'), blood=ramp('2a0814', '5c0c20', '9c1c2c', 'd84844', 'ffa088'),
         clay=ramp('38201c', '64382a', '94583a', 'c48454', 'ecb884'), pearl=ramp('6a6090', 'a4a0c8', 'd8d8f0', 'f4f0ff', 'ffffff'), frost=ramp('2c4c78', '5c90bc', 'a0d4ec', 'd8f6ff', 'ffffff'), dawnc=ramp('7c2c38', 'c85c3c', 'f49c4c', 'ffd484', 'fff8d4'), moonc=ramp('343c74', '6470b4', 'a4b4e8', 'd8e4ff', 'ffffff'))
import fire as _fire
def flames(a, x, y, s, mat, ph=0, n=5):
    """пламя героев: снизу круглое, поэтому не выглядит обрезанным"""
    _fire.fire(a, x, y + 2 * s, (n * 3.1 + .5) * s, 12.5 * s, ph, mat, n, cup=True)
SEQ = lambda *f: lambda a, p, u: [g(a, p, u) for g in f if g] and None

# ---- навершия посоха: середина в (0, -34)
def hrock(m='hstone', vein=None, s=1):
    def f(a, p, u):
        a.P('dgold', -3, -20, 3, -20, 6.6, -28, -6.6, -28, vol=1); a.P(m, -6 * s, -29, -8.4 * s, -36, -4 * s, -34 - 9 * s, 3 * s, -34 - 10 * s, 8 * s, -38, 7 * s, -30, 0, -26, vol=3)
        if vein: a.l(vein, 3, 1.4, -4 * s, -31, 0, -36, 1, -41); a.l(vein, 3, 1.2, 0, -36, 5 * s, -34)
    return f
def hportal(rim='gold', core='viol', r=9):
    def f(a, p, u):
        a.E(rim, 0, -34, r, r, vol=1); a.E(core, 0, -34, r - 2.2, r - 2.2, vol=0, ink=False, lift=-1); q = p.t * 360
        for i in range(3): x, y = d(q + i * 120); a.l(core, 3, 1.8, x * (r - 3), -34 + y * (r - 3), d(q + i * 120 + 70)[0] * r * .35, -34 + d(q + i * 120 + 70)[1] * r * .35)
        a.tone('white', 4, 0, -35)
    return f
def hgem(m, claw='gold', s=1.2): return lambda a, p, u: crystal(a, -34, m, s, claw)
def horbc(m, claw='gold', r=7, band=None):
    def f(a, p, u):
        a.S(claw, -3, -20, 3, -20, r, -28, r + 1.6, -36, r - 1.4, -31, 0, -26, -r + 1.4, -31, -r - 1.6, -36, -r, -28, vol=1); a.E(m, 0, -34, r, r, vol=3); a.E('white', -r * .35, -34 - r * .4, 1.6, 1.4, vol=0, ink=False, lift=2)
        if band: ring(a, 0, -34, r + 4, 3, band, 1, 2.8); ring(a, 0, -34, r + 4, 3, band, 3, 1.4)
    return f
def htrident(m='gold', gem='aqua'):
    def f(a, p, u):
        a.L(m, 3, 0, -20, 0, -40, vol=1); a.L(m, 2.8, -8, -36, -7, -27, 0, -24, 7, -27, 8, -36, vol=1)
        for x, y in ((0, -45), (-8, -41), (8, -41)): a.P(m, x, y, x + 3.4, y + 7, x - 3.4, y + 7, vol=1)
        if gem: a.gem(gem, 0, -25, 2.6)
    return f
def hice(m='ice'):
    def f(a, p, u):
        for x, L, w in ((-6.4, 9, 2.6), (6.4, 10, 2.6), (-3, 14, 3), (3.6, 15, 3), (0, 21, 3.8)): a.P(m, x * .4 - w * .6, -23, x * 1.2, -25 - L, x * .4 + w * .6, -23, vol=1)
        a.L('silver', 3, -4, -22, 4, -22, vol=1)
    return f
def hskull(m='bone', eye='soul', horns=False):
    def f(a, p, u):
        if horns: [horn(a, k, k * 3, -36, .9, m) for k in (-1, 1)]
        a.L('dgold', 3, -3.4, -24, 3.4, -24, vol=1); smallskull(a, 0, -31, 1.5, 0, m, eye); a.tone(eye, 3, -4, -32, 3, -32)
    return f
def hscythe(m='steel', edge='soul'):
    def f(a, p, u): a.S(m, -2, -27, 3, -34, 12, -37, 21, -31, 25, -21, 18, -27, 10, -29, 3, -26, vol=2); a.l(edge, 3, 1.4, 5, -28, 12, -29.4, 19, -26, 23.6, -22); a.L('bone', 3.4, -3, -28, 4, -29, vol=1); a.P(m, -3, -30, -8, -34, -3, -26, vol=1)
    return f
def heye(m='ruby', rim='black'):
    def f(a, p, u):
        a.S(rim, -9, -34, 0, -42, 9, -34, 0, -26, vol=1); a.S('white', -6.4, -34, 0, -39, 6.4, -34, 0, -29, vol=0); a.E(m, p.sway, -34, 3, 3.4, vol=0, ink=False); a.l(K, 0, 1.4, p.sway, -36, p.sway, -32)
        for k in (-1, 1): a.P(rim, k * 5, -39, k * 9, -45, k * 8, -37, vol=1)
    return f
def hwave(m='sea'):
    def f(a, p, u): a.S(m, -7, -22, -9, -32, -4, -41, 5, -42, 9, -35, 5, -30, 2, -34, 4, -37, 0, -37, -3, -32, 1, -26, 6, -24, 3, -20, vol=2); a.l('white', 4, 1.6, -7, -33, -3, -39.6, 4, -40.6); [a.tone('white', 4, x, y) for x, y in ((9, -29), (11, -34), (-10, -38))]
    return f
def hclaw(m='wrath', orb_='flame'):
    def f(a, p, u): a.E(orb_, 0, -34, 5.4, 5.4, vol=0, lift=1); a.E('white', 0, -34, 2, 2, vol=0, ink=False); [a.S(m, k * 2, -20, k * 9, -26, k * 9.6, -35, k * 4.4, -42, k * 5.6, -33, k * 3, -26, vol=1) for k in (-1, 1)]; a.S(m, -2, -20, 2, -20, 2.4, -27, 0, -30, -2.4, -27, vol=1)
    return f
def hchain(m='silver', orb_='viol'):
    def f(a, p, u):
        ring(a, 0, -34, 8, 8, m, 1, 4.6); ring(a, 0, -34, 8, 8, m, 3, 2.4); a.E(orb_, 0, -34, 3.6, 3.6, vol=1)
        for k in (-1, 1): chain(a, k * 8, -32, k * (10 + p.sway), -20, m)
    return f
def staff(wood, trim, head, wraps=(-12, 6), w=3.6): return lambda a, p, u: (rod(a, 24, 18, wood, w, wraps, trim), head(a, p, u)) and None

# ---- в левой руке (0, 0 — ладонь)
def obook(cover='wine', trim='gold', glow=None):
    def f(a, p, u):
        with a.at(0, -1, -10):
            a.P(cover, -11, -7, 0, -4.6, 11, -7, 11, 6, 0, 8.6, -11, 6, vol=2); [a.P('paper', k * 9.4, -7.6, 0, -5, 0, 5.4, k * 9.4, 3.6, vol=1) for k in (-1, 1)]; [a.l(glow or 'dusk', 3 if glow else 1, 1, k * 7.4, y, k * 2.4, y + 1) for k in (-1, 1) for y in (-3.6, -.8, 2)]; a.S(trim, -1, -4, 1.4, -4, 1.4, 11, 0, 9.6, -1, 11, vol=0)
    return f
def ofloat(fn, up=12): return lambda a, p, u: (u.palm(a), _at(a, p, u, 0, -up - p.sway * 1.6, fn)) and None
def _at(a, p, u, x, y, fn):
    with a.at(x, y): fn(a, p, u)
def trock(m='hstone', s=1, vein=None):
    def f(a, p, u):
        with a.at(0, 0, 0, s):
            a.P(m, -7, 1, -6, -5, 0, -7.6, 6, -5, 7.4, 1, 3, 6.4, -4, 5.6, vol=2)
            if vein: a.l(vein, 3, 1.2, -3, 3, 0, -1, 3, -4)
    return f
def torb(m='aqua', r=5.6): return lambda a, p, u: (a.E(m, 0, 0, r, r, vol=2), a.E('white', -r * .35, -r * .4, 1.5, 1.3, vol=0, ink=False, lift=2)) and None
def tportal(m='viol', r=8): return lambda a, p, u: (a.E(m, 0, 0, r * .62, r, vol=0, lift=-1), a.E(K, 0, 0, r * .36, r * .68, vol=0, ink=False), ring(a, 0, 0, r * .62, r, m, 3, 1.6)) and None
def tskull(m='bone', eye='soul', s=1.4): return lambda a, p, u: smallskull(a, 0, 0, s, p.sway * 5, m, eye)
def tflame(m='soul', s=1.0): return lambda a, p, u: flames(a, 0, 6, s, m, p.t, 3)
def tsoul(s=.8): return lambda a, p, u: soul(a, 0, 0, s)
def tdrop(m='sea'): return lambda a, p, u: (a.S(m, 0, -8, 4.6, 0, 3, 5, -3, 5, -4.6, 0, vol=2), a.tone('white', 4, -2, 0)) and None
def tice(m='ice'): return lambda a, p, u: [a.P(m, x, -5 - h, x + 2.4, -2 - h * .3, x, 5, x - 2.4, -2 - h * .3, vol=1) for x, h in ((-5, 2), (5, 3), (0, 7))] and None
def ochain(m='silver'): return lambda a, p, u: (u.palm(a), chain(a, 0, 3, -3 + p.sway, 14, m), chain(a, 2, 3, 5 + p.sway, 12, m), ring(a, -3 + p.sway, 17, 3.4, 3.4, m, 3, 2)) and None

# ---- головные уборы (после лица)
def witch(m, band='gold', gem=None, L=24, tip=(13, 5), brim=20): return lambda a, p, u: witchhat(a, m, band, L, (tip[0] + p.sway, tip[1]), brim, 15, gem)
def circlet(m='gold', gem='aqua', spikes=()):
    def f(a, p, u):
        for i, h in spikes: x = 31.4 + i * 5.4; a.P(m, x - 2.6, 11 + abs(i) * .8, x + i * .9, 9 - h + abs(i), x + 2.6, 11 + abs(i) * .8, vol=1)
        a.S(m, 17.6, 16.6, 24, 13, 31, 12, 39, 13, 45, 16.6, 44.6, 12, 31, 7.6, 18.2, 12, vol=2)
        if gem: a.gem(gem, 31.4, 10.4, 2.8)
    return f
FIVE = ((-2, 4), (-1, 6), (0, 10), (1, 6), (2, 4)); THREE = ((-1.6, 6), (0, 10), (1.6, 6))
def horned(m='bone', L=1., up=1, x=14, y=12): return lambda a, p, u: [horn(a, k, 31 + k * x, y, L, m, up) for k in (-1, 1)] and None
def bangs(m): return lambda a, p, u: a.S(m, 18, 23, 19, 11, 26, 5, 35, 4.4, 43, 9, 45, 21, 41, 15.6, 36, 13.6, 30, 18, 25, 15, vol=3) and None
def rockcap(m='hstone', vein=None):
    def f(a, p, u):
        a.P(m, 16.6, 19, 15.4, 10, 20, 9, 21, 2, 27, 4, 31, -3, 36, 3, 42, 1, 43, 8, 47.4, 10, 46, 19, 38, 15, 31, 17, 24, 15, vol=3)
        if vein: a.l(vein, 3, 1.4, 22, 12, 27, 9, 31, 12, 38, 7)
    return f
def coral(m='red'): return lambda a, p, u: [a.L(m, 2.6, 31 + k * 9, 11, 31 + k * 13, 3, 31 + k * 11, -4, vol=1) or a.L(m, 2.2, 31 + k * 13, 3, 31 + k * 18, -1, vol=1) for k in (-1, 1)] and None

# ---- за спиной и вокруг
def orbit(fn, n=4, r=28, ry=8, y=36, back=1):
    """вещи кружат вокруг героя: дальняя половина круга идёт за спиной, ближняя перед ним (в портрет не входит)"""
    def f(a, p, u):
        for v, i in sorted((math.sin(math.radians(360 * i / n + 360 / n * p.t * back)), i) for i in range(n)): q = math.radians(360 * i / n + 360 / n * p.t * back); a.use('fxfront' if v > .02 else 'fxback'); _at(a, p, u, 31 + r * math.cos(q), y + ry * v, fn)
        a.use('fxback')
    return f
def halo(m='gold', r=17, y=14, rays=0, w=3): return lambda a, p, u: ([a.L(m, 2, 31 + d(i * 360 / rays)[0] * r, y + d(i * 360 / rays)[1] * r, 31 + d(i * 360 / rays)[0] * (r + (7 if i % 2 else 4)), y + d(i * 360 / rays)[1] * (r + (7 if i % 2 else 4)), vol=0) for i in range(rays)], ring(a, 31, y, r, r, m, 1, w + 2), ring(a, 31, y, r, r, m, 3, w)) and None
def disc(m='viol', core='dusk', r=24, y=18, swirl=True):
    """большой круг за головой: врата, луна, солнце"""
    def f(a, p, u):
        a.E(m, 31, y, r, r, vol=2); a.E(core, 31, y, r * .84, r * .84, vol=0, ink=False, lift=-1)
        if swirl:
            for i in range(5): q = i * 72 + p.t * 72; x0, y0 = d(q); x1, y1 = d(q + 46); a.l(m, 3, 2, 31 + x0 * r * .8, y + y0 * r * .8, 31 + x1 * r * .5, y + y1 * r * .5)
    return f
def wings(m='white', s=1., y=34, kind='feather', trim=None):
    def f(a, p, u):
        for k in (-1, 1):
            with a.at(31 + k * 9, y, k * (p.sway * 2), k * s, s):
                if kind == 'bat':
                    a.P(m, 0, 0, 8, -20, 24, -28, 22, -14, 27, -8, 19, -6, 18, 3, 11, -1, 5, 6, vol=2); [a.l(m, 1, 1.2, 1, -1, x, y_) for x, y_ in ((23, -26), (25, -8), (17, 2))]
                    a.P('bone', 8, -20, 9, -26, 11, -20, vol=0)
                elif kind == 'bone': [a.L('bone', 2.4, 0, 0, 8, -16, x, y_, vol=1) for x, y_ in ((25, -26), (27, -13), (24, -1), (16, 6))]; a.E('bone', 8, -16, 2.4, 2.4, vol=1)
                else:
                    for i in range(4): a.S(m, 2, 2 - i * 5, 12, -8 - i * 6, 25 - i * 2, -10 - i * 5.6, 22 - i * 2, -2 - i * 5, 8, 6 - i * 4, vol=2)
                    if trim: a.S(trim, 0, 2, 4, -14, 13, -26, 17, -26, 9, -12, 6, 4, vol=1)
    return f
def capes(m, trim=None, rag=False, w=20): return lambda a, p, u: tatter(a, p, m, w, 59, trim=trim, n=6) if rag else cape(a, p, m, w, 59, trim=trim)

# ---- шея и плечи
def nfur(m='fur'): return lambda a, p, u: furcollar(a, m, 14.6, 35, 4)
def nplate(m='gold', gem=None): return lambda a, p, u: (a.S(m, 17, 36, 22, 31.6, 31, 34.4, 40, 31.6, 45, 36, 38, 38.4, 31, 40.4, 24, 38.4, vol=2), a.gem(gem, 31, 37.4, 2.4) if gem else 0) and None
def npads(m='steel', trim=None, s=1.05): return lambda a, p, u: pads(a, m, trim, s)
def nrock(m='hstone', vein=None):
    def f(a, p, u):
        for k in (-1, 1):
            a.P(m, 31 + k * 7, 34, 31 + k * 10, 28, 31 + k * 16, 27, 31 + k * 20, 32, 31 + k * 19, 38, 31 + k * 11, 39, vol=2)
            if vein: a.l(vein, 3, 1.2, 31 + k * 10, 35, 31 + k * 14, 32, 31 + k * 17, 34)
    return f
def nspikes(m='bone'): return lambda a, p, u: [a.P(m, 31 + k * x, 35, 31 + k * (x + 3), 24 + i * 2, 31 + k * (x + 5), 35, vol=1) for k in (-1, 1) for i, x in enumerate((7, 11.6, 16))] and None
