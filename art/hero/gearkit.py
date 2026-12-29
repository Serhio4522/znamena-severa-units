"""Детали для обликов героев: навершия, шлемы, щиты, свита. Каждая функция возвращает рисовальщик f(a, p, u)."""
import math
TAU = math.tau
from kit import d, ramp, M, INK
from heroes import *
from heroes import K
from looks_time import P, SHOT, cog
from skeletons import tatter, horn, flames, smallskull, blade
from sorcerers import witchhat, rod, dart, soul
M.update(lemon=ramp('6a4a00', 'c89400', 'ffd820', 'fff27a', 'ffffe0'), hstone=ramp('2a2c3c', '4c5064', '7c8296', 'aab0c0', 'dfe4ec'), moss=ramp('1c2c20', '34502c', '5c7c38', '8cac50', 'c8dc80'), sea=ramp('0a2448', '124c84', '1c84b8', '54c4dc', 'c8fcf4'), blood=ramp('2a0814', '5c0c20', '9c1c2c', 'd84844', 'ffa088'),
         clay=ramp('38201c', '64382a', '94583a', 'c48454', 'ecb884'), pearl=ramp('6a6090', 'a4a0c8', 'd8d8f0', 'f4f0ff', 'ffffff'), frost=ramp('2c4c78', '5c90bc', 'a0d4ec', 'd8f6ff', 'ffffff'), dawnc=ramp('7c2c38', 'c85c3c', 'f49c4c', 'ffd484', 'fff8d4'), moonc=ramp('343c74', '6470b4', 'a4b4e8', 'd8e4ff', 'ffffff'),
         volt=ramp('2a3aa0', '4a78ec', '7cbcff', 'c8f0ff', 'ffffff'), gale=ramp('141a30', '26304c', '3e4c70', '64749c', '9cacd0'), gzap=ramp('26304c', '4a62a8', '6c9ae8', 'a4d4ff', 'f0fbff'))
# краски мрачных мантий: та же стихия, но без праздника
M.update(murk=ramp('07131f', '0e2a3c', '1b4a5c', '3c8088', '9cd0c8'), void=ramp('0c0716', '1c1030', '352050', '5c3c7c', 'a084b8'), rime=ramp('121e34', '263c58', '4a6c8c', '86acc0', 'dcecf0'), peat=ramp('14100e', '2a201a', '463629', '6e5840', 'a48c66'), dread=ramp('120608', '2a0c10', '4c161a', '7c2a28', 'b85c44'), ash=ramp('14141c', '282a34', '464a56', '747884', 'b0b4bc'))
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
def ochain(m='silver', L=14): return lambda a, p, u: (u.palm(a), chain(a, 0, 3, -3 + p.sway, L, m), chain(a, 2, 3, 5 + p.sway, L - 2, m), ring(a, -3 + p.sway, L + 3, 3.4, 3.4, m, 1, 3.6) if L < 14 else 0, ring(a, -3 + p.sway, L + 3, 3.4, 3.4, m, 3, 2)) and None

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
def plume(a, m, x, y, q, L, w, tip=None, lift=0):
    """одно перо: узкое у корня, полное к середине, острый кончик, светлый стержень"""
    u, v = d(q); n, k = -v, u; p = lambda t, s: (x + u * L * t + n * w * s, y + v * L * t + k * w * s)
    a.S(m, *p(0, -.2), *p(.4, -.5), *p(.8, -.46), *p(1, .04), *p(.82, .4), *p(.4, .5), *p(0, .2), vol=1, lift=lift)
    if tip: a.P(tip, *p(.76, -.42), *p(.86, -.36), *p(1, .04), *p(.86, .32), *p(.76, .4), *p(.82, 0), vol=0, ink=False, lift=1)
    a.l(m, 4, 1, *p(.16, 0), *p(.62, 0))
def wings(m='white', s=1., y=34, kind='feather', trim=None, tip=None, cov=None, burn=None):
    """feather — большое птичье крыло: плечо с золотой кромкой, маховые перья веером, под ними короткие, у плеча чешуя мелких.
    trim — кромка и кисть, tip — кончики маховых, cov — мелкие перья, burn — перья горят. bat — кожистое, на пальцах, с рваным краем. bone — голые кости с клочьями кожи"""
    def f(a, p, u):
        for k in (-1, 1):
            with a.at(31 + k * 8, y, k * p.sway * 2.4, k * s, s):
                g = p.sway
                if kind == 'feather':
                    if burn:                                                # язык пламени сидит на каждом маховом пере: корень спрятан под самим пером, наружу торчит только огонь
                        for i in range(7): q = 118 - i * 17.5 + g * (1 + i * .5); L_ = 25 + (0, 2, 4.6, 7, 8, 6.4, 2)[i]; u_, v_ = d(q); [_fire.fire(a, 14 - i * .5 + u_ * L_ * z, -20 + i * .9 + v_ * L_ * z + 3, 8, h, (p.t + i * .31 + z) % 1, burn, 20 + i, cup=True) for z, h in ((.62, 9), (.9, 12))]
                    for i in range(5): plume(a, m, 4 + i * 2.1, -3 - i * 3.2, 166 - i * 11 + g * (5 - i) * .8, 16 + i * 1.6, 7.4, tip)                    # второстепенные, вниз от предплечья
                    for i in range(7): plume(a, m, 14 - i * .5, -20 + i * .9, 118 - i * 17.5 + g * (1 + i * .5), 25 + (0, 2, 4.6, 7, 8, 6.4, 2)[i], 7.2, tip)      # маховые веером от кисти
                    c = cov or m
                    for i in range(6): plume(a, c, 5 + i * 1.9, -5 - i * 2.8, 146 - i * 21 + g, 11.6 + (i > 2) * 1.6, 6.4, None, 1)
                    for i in range(4): a.E(c, 6 + i * 2.6, -4 - i * 4.4, 3.6, 3.2, vol=1, lift=1)
                    a.S(trim or c, -2, 4, 0, -6, 5, -15, 11, -23, 17, -26, 20, -23.4, 15, -18, 9, -10, 4, 2, 1, 6, vol=2)
                    if trim: a.E(trim, 16.4, -23.4, 3, 2.8, vol=1); a.l(trim, 4, 1.2, 1, -3, 7, -14, 14, -23)
                else:
                    T = ((21, -37), (35, -28), (39, -12), (33, 3), (20, 13)); E, W = (4, -9), (10, -21)
                    if kind == 'bat':
                        a.P(m, 0, 6, *E, *W, *T[0], 25, -28, *T[1], 33, -18, *T[2], 32, -7, *T[3], 25, 1, *T[4], 13, 6, 7, 11 + g, vol=3)
                        a.P(m, 5, 2, 11, -16, 19, -27, 23, -19, 29, -20, 28, -10, 31, -7, 24, -2, 24, 2, 15, 3, 10, 6, vol=1, ink=False, lift=-1)
                    else: [a.P('dusk', *q, vol=1) for q in ((11, -19, 20, -34, 24, -25, 19, -20), (12, -17, 32, -26, 28, -17, 33, -12, 20, -12), (9, -12, 30, 1, 23, 1, 19, 10, 12, 3 + g, 6, 6))]
                    b = 'bone' if kind == 'bone' else trim or 'black'
                    for x, y_ in T: mx, my = W[0] + (x - W[0]) * .52 + 1.6, W[1] + (y_ - W[1]) * .5 - 2.4; a.L(b, 2.4, *W, mx, my, x, y_, vol=1); kind == 'bone' and a.E(b, mx, my, 1.9, 1.7, vol=1)
                    a.L(b, 4, 0, 4, *E, *W, vol=1); a.E(b, *E, 2.6, 2.6, vol=1); a.E(b, *W, 3, 3, vol=1); a.P('bone', W[0] - 2.6, W[1] - 1, W[0] - 2, W[1] - 10, W[0] + 2.4, W[1] - 1, vol=1)
                    [a.P('bone', x - 1.5, y_ + 1, x + 1.5, y_ + 1, x + (x - 18) * .1, y_ - 5, vol=1) for x, y_ in T[:3]]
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
