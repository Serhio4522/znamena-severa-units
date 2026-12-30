"""Маг: пространство, вода, земля, тьма (время — looks_time.py)"""
from gearkit import *
from gearkit import _at
from heroes import Mag, tash
from engine import HIT
import fire, random, rig

# ---- сила: что поднимается вокруг мага в миг чар и крита, k от 0 до 1.3
def prock(m='hstone'):
    def f(a, p, u, k):
        for i in range(7): x = 31 + (i - 3) * 9.4; y = 60 - (14 + 26 * ((i * 37 % 10) / 10)) * k; _at(a, p, u, x, y, trock(m, .4 + .35 * (i * 13 % 7) / 7))
    return f
def pswirl(m='viol'):
    def f(a, p, u, k):
        for j in range(3): ring(a, 31, 26, (30 - j * 7) * k, (30 - j * 7) * k, m, 3 - j % 2, 2.4 - j * .4, (p.f * 40 + j * 120, p.f * 40 + j * 120 + 252))
    return f
def pwave(m='sea'):
    def f(a, p, u, k):
        for s in (-1, 1):
            h = 40 * k; x = 31 + s * 24; a.S(m, x - 9, 62, x - 8, 62 - h * .6, x - s * 2, 62 - h, x - s * 10, 62 - h * .92, x - s * 5, 62 - h * .7, x + 5, 62 - h * .4, x + 9, 62, vol=2, ink=False); a.l('white', 4, 1.8, x + s * 3, 62 - h * .7, x - s * 2, 62 - h, x - s * 9, 62 - h * .93)
    return f
def pice(m='ice'):
    def f(a, p, u, k):
        for i in range(8): x = 31 + (i - 3.5) * 8.6; h = (12 + 20 * (i * 29 % 10) / 10) * k; a.P(m, x - 3.4, 62, x + (i - 3.5) * 1.2, 60 - h, x + 3.4, 62, vol=1)
    return f
def psoul(n=5):
    def f(a, p, u, k):
        for i in range(n): x = 31 + (i - (n - 1) / 2) * 60 / n; y = 56 - 44 * k * (.5 + .5 * (i * 31 % 10) / 10); _at(a, p, u, x, y, tsoul(.62))
    return f
def pfire(m='flame'): return lambda a, p, u, k: flames(a, 31, 62, 2.2 * k, m, p.f * .2, 7)
def pblood(a, p, u, k):
    for i in range(12): u_, v = d(i * 30 + p.f * 20); r = 32 * k; a.S('blood', 31 + u_ * r, 26 + v * r - 3, 31 + u_ * r + 2, 26 + v * r + 1, 31 + u_ * r, 26 + v * r + 3, 31 + u_ * r - 2, 26 + v * r + 1, vol=0, ink=False, lift=1)
    ring(a, 31, 26, 26 * k, 26 * k, 'blood', 3, 1.8)


def slammed(a, p):
    """оружие вошёл в землю: след замаха, комья и пыль"""
    q = math.radians(p.wa + 14); x, y = p.hand[0] + 34 * math.sin(q), 60
    if p.slam == 1:
        o, n = [], []
        for i in range(15): g = math.radians(-58 + 172 * i / 14); r = 43; o += [31 + math.sin(g) * r, 32 - math.cos(g) * r]; w = r - 13 * (i / 14) ** 1.5; n = [31 + math.sin(g) * w, 32 - math.cos(g) * w] + n
        a.use('smear'); a.flat('linen', 3, *o, *n)
    a.use('fxfront'); k = p.slam
    for i in range(8): u, v = d(-78 + i * 156 / 7); r = 10 + 4 * k + 3 * (i % 2); a.P('clay' if i % 2 else 'hstone', x + u * r - 2.6, y + v * r * .8 + 1.6, x + u * r, y + v * r * .8 - 2.8, x + u * r + 2.6, y + v * r * .8 + 1.4, vol=1)
    [a.E('linen', x + s * (10 + 2 * k), y + 1, 5 - k, 3.4 - .6 * k, vol=1, ink=False) for s in (-1, 1)]


class Wiz(Mag):
    robe_, lap, trim, cape_, hair, beard_, skin, glow, hood = 'purp', 'navy', 'gold', 'navy', 'white', 2, 'skin', None, None
    hat = neck = backs = around = front = off_ = wpn = None; power = staticmethod(pswirl()); rag = True; rw = (10.2, 13); cw = 17.4; aw = 8; hand = (49.4, 41.6); off = (13.4, 43)
    def back(self, a, p):
        if self.backs: self.backs(a, p, self)
        capes(self.cape_, self.trim, self.rag, self.cw)(a, p, self)
    def body(self, a, p):
        s = p.sway; robe(a, p, self.robe_, *self.rw, 60, self.trim, 32, 4, not self.rag); a.P(self.lap, 26.6, 34, 35.4, 34, 37 + s, 57, 25 + s, 57, vol=2); a.l(self.trim, 3, 1.2, 26.6, 35, 25.2 + s, 56); a.l(self.trim, 3, 1.2, 35.4, 35, 36.8 + s, 56)
        belt(a, 47, self.rw[0] + .2, 'leath', self.trim); (self.neck or nplate(self.trim))(a, p, self)
        if self.front: self.front(a, p, self)
    def head(self, a, p):
        h, s = self.hair, p.sway
        if self.hood: a.S(self.hood, 13, 36, 12.6, 21, 17, 9, 27, 3, 38, 3.4, 47, 11, 50, 22, 49, 35, 42, 40, 21, 40, vol=4); a.S(K, 18, 31, 19, 18.6, 25, 12.4, 32, 11, 40, 13, 45, 20, 45, 31, 40, 36, 23, 36, vol=0, ink=False)
        elif h: a.S(h, 17.6, 33, 18, 15, 24, 8, 38, 8, 43, 15, 44.6, 33, 40, 36, 22, 36, vol=2)
        with a.at(*((1, 1) if self.hood else (0, 0))):
            face(a, p, self.skin, h or 'hair', self.beard_ != 2 and bool(self.glow), self.glow)
            if self.beard_ == 2:
                a.S(h, 21, 27, 25, 30, 31, 28.6, 37, 30, 42.4, 26.6, 43, 34, 39 + s, 42, 32 + s * 1.4, 48, 26 + s, 43, 21, 35, vol=4); [a.l(h, 1, 1.1, x, 34, x + s * .8, 41) for x in (27, 31, 35.4)]
            elif self.beard_ == 1: a.S(h, 21, 27, 25, 30, 31, 28.6, 37, 30, 42.4, 26.6, 42, 33, 37, 38, 31.6, 39, 26, 37.6, 22, 33, vol=3)
            elif self.beard_ == 3: a.P(h, 27, 32, 31, 33.6, 36, 32, 34, 40, 31.6 + s, 45, 29, 39, vol=2)                    # острая бородка
            if self.beard_: tash(a, h, self.beard_ != 3)
        if self.hood: a.L(self.trim, 2.4, 17.4, 31, 18.4, 18.4, 24.6, 12, 32, 10.4, 40.4, 12.6, 45.8, 20, 46, 30, vol=1)
        if self.hat: self.hat(a, p, self)
    keep = False                                               # обычный удар — молния из шара, сам шар остаётся в руке; летит он вторым ударом
    ball = None                                                # маг без посоха: шар над ладонью. Он же и летит во врага, в руке собирается новый
    def offhand(self, a, p): self.off_(a, p, self) if self.off_ else self.palm(a)
    over = False                                               # шар рисуется поверх кисти: капля, что кружит, проходит над рукой, а не под ней
    def fist(self, a, p):
        super().fist(a, p)
        if self.over: self.orb_(a, p)
    def weapon(self, a, p):
        if not self.ball: return self.wpn(a, p, self)
        if not self.over: self.orb_(a, p)
    def orb_(self, a, p):
        k = 1 if p.pose not in ('attack', 'crit') or p.f < HIT or self.keep and not getattr(p, 'throw', 0) else max(0, (p.f - HIT - 1) / 6)      # выпустил — ладонь пуста, потом шар нарастает снова
        if k > .1:
            with a.at(0, -self.wlen, -p.wa, k): self.ball(a, p, self)
    def arrow(self, a, y0, y1=None):
        if not self.ball: return dart(a, self.smear, y0, 17, 5.2)
        import types
        with a.at(0, y0 + 8): self.ball(a, types.SimpleNamespace(t=.3, f=3, sway=0, pose='fly', power=0), self)
    def aura(self, a, p):
        if self.around: self.around(a, p, self)
        if getattr(p, 'slam', 0): slammed(a, p)
        k = getattr(p, 'power', 0) or (p.pose == 'skill' and 2 <= p.f <= 8) * min(1, (p.f - 1) / 4)
        if k: self.power(a, p, self, k)
    def fx(self, a, p):
        if 3 <= p.f <= 8:
            x, y = p.hand
            for i in range(6): u, v = d(i * 60 + p.f * 25); a.star(x + u * (8 + p.f), y - 32 + v * (8 + p.f), self.smear, 2)


# ---- критические удары
def heave(u):
    """вырывает силу из земли двумя руками и швыряет"""
    return P(u, dict(hand=(48, 44), wa=12, off=(14, 48), lean=4, bob=4, power=.2), dict(hand=(47, 40), wa=4, off=(13, 42), lean=2, bob=5, power=.45), dict(hand=(47, 24), wa=-8, off=(9, 22), lean=-5, bob=0, power=.85, charge=.6, away=True, mouth=1), dict(hand=(46, 14), wa=-16, off=(6, 12), lean=-9, bob=-1, dy=-2, power=1.15, charge=1.2, away=True, mouth=1), dict(SHOT, off=(10, 34), shot=1, power=1), dict(SHOT, hand=(53, 37), wa=56, off=(10, 36), power=.6), dict(hand=(50, 39), wa=24, lean=2, power=.25), {})
def pound(u):
    """бьёт посохом в землю, и сила расходится кругом"""
    return P(u, dict(hand=(49, 32), wa=2, lean=-2), dict(hand=(48, 19), wa=0, off=(8, 24), lean=-6, bob=-2, dy=-3, away=True, charge=.5), dict(hand=(48, 15), wa=0, off=(6, 18), lean=-7, bob=-2, dy=-6, away=True, charge=1, mouth=1), dict(hand=(51, 46), wa=4, off=(7, 32), lean=8, bob=5, power=.7), dict(hand=(51, 46), wa=4, off=(6, 30), lean=8, bob=6, power=1.15, charge=1.3), dict(SHOT, shot=1, power=1.1), dict(SHOT, hand=(52, 38), wa=50, power=.6), dict(hand=(50, 40), wa=18, power=.2), {})
def whirl(u):
    """широкий взмах посохом из-за спины: волна идёт следом"""
    return P(u, dict(hand=(44, 40), wa=-20, lean=-4, dx=-2), dict(hand=(36, 34), wa=-70, off=(12, 38), lean=-10, dx=-5, bob=2, stride=-.5, power=.4), dict(hand=(32, 32), wa=-96, off=(11, 38), lean=-13, dx=-7, bob=3, stride=-.6, power=.8, charge=1, mouth=1), dict(hand=(46, 22), wa=0, lean=2, dx=2, power=1.1, away=True, charge=1.2), dict(SHOT, hand=(56, 38), wa=74, lean=14, dx=9, stride=1, shot=1, power=1.2), dict(SHOT, hand=(55, 40), wa=84, lean=13, dx=9, stride=1, power=.9), dict(hand=(52, 42), wa=52, lean=6, dx=5, stride=.5, power=.4), dict(hand=(50, 42), wa=14, dx=1), {})
def marionette(a, p, u):
    """кукла на красных нитях: крестовина в пальцах, внизу деревянный человечек в короне дёргает руками и ногами"""
    s = p.sway; q = math.sin(p.t * math.tau); k = (getattr(p, 'power', 0) or 0) * 3; up, dn = 2.4 * q + k, -2.4 * q + k
    with a.at(0, 0, 0, .86):
        a.L('wood', 2.2, -8, -1.6, 8, 1.4, vol=1); a.L('wood', 2.2, -1, -5, 1, 5, vol=1)
        x, y = s * 1.4, 19; H = ((-7.4, y + 1 - up), (7.4, y + 1 - dn)); F_ = ((-4.4, y + 13 - max(0, dn)), (4.4, y + 13 - max(0, up)))
        for (u0, v0), (u1, v1) in (((-8, -1.6), (x + H[0][0], H[0][1])), ((8, 1.4), (x + H[1][0], H[1][1])), ((0, 0), (x, y - 11))): a.l('ruby', 3, 1.2, u0, v0, u1, v1)
        for (hx, hy), z in zip(F_, (-1, 1)): a.L('bone', 2.6, x + z * 2, y + 5, x + hx, hy - 3, x + hx, hy, vol=1); a.E('coal', x + hx + .6, hy + .6, 1.9, 1.3, vol=1)
        for (hx, hy), z in zip(H, (-1, 1)): a.L('bone', 2.4, x + z * 3, y - 1.4, x + hx, hy, vol=1); a.E('bone', x + hx, hy, 1.9, 1.9, vol=1)
        a.S('blue', x - 3.8, y - 3, x + 3.8, y - 3, x + 4.4, y + 7, x, y + 8.4, x - 4.4, y + 7, vol=2); a.L('gold', 1.6, x - 4, y + 3, x + 4, y + 3, vol=0); a.E('bone', x, y - 7, 5, 4.8, vol=2)
        a.tone(K, 0, x - 2, y - 7.6); a.tone(K, 0, x + 2, y - 7.6); a.l('ruby', 1, 1, x - 1.4, y - 5, x + 1.4, y - 5); a.P('gold', x - 4, y - 9.4, x - 4.4, y - 13, x - 2, y - 11, x, y - 14, x + 2, y - 11, x + 4.4, y - 13, x + 4, y - 9.4, vol=1)
    u.palm(a)
def pact(u):
    """прижимает кулак к груди, отдаёт свою кровь и бросает её во врага"""
    return P(u, dict(off=(22, 42), hand=(48, 40), wa=6, lean=3, bob=2), dict(off=(29, 40), hand=(47, 40), wa=2, lean=8, bob=5, power=.3), dict(off=(30, 40), hand=(46, 38), wa=-4, lean=11, bob=7, power=.7, charge=.5, hurt=False), dict(off=(8, 18), hand=(47, 17), wa=-12, lean=-10, bob=-1, dy=-2, power=1.15, charge=1.3, away=True, mouth=1), dict(SHOT, off=(12, 30), shot=1, power=1.1), dict(SHOT, hand=(53, 37), off=(12, 34), power=.6), dict(hand=(51, 39), wa=22, lean=2, power=.2), {})
def bolthand(u):
    """собирает разряд над головой обеими руками и швыряет его сверху вниз"""
    return P(u, dict(hand=(48, 34), wa=-4, off=(14, 34), lean=-3), dict(hand=(46, 20), wa=-20, off=(16, 16), lean=-7, away=True, power=.4, charge=.5), dict(hand=(42, 12), wa=-34, off=(24, 6), lean=-10, dx=-3, dy=-4, away=True, power=.9, charge=1, mouth=1), dict(hand=(40, 10), wa=-40, off=(26, 4), lean=-11, dx=-4, dy=-6, away=True, power=1.15, charge=1.3, mouth=1), dict(SHOT, off=(8, 32), dx=6, stride=.9, shot=1, power=1), dict(SHOT, hand=(54, 38), wa=62, off=(9, 34), dx=6, stride=.8, power=.6), dict(hand=(51, 39), wa=26, lean=3, dx=2, power=.2), {})
def skycall(u):
    """поднимается над землёй, поднимает посох к небу и обрушивает грозу вниз"""
    return P(u, dict(hand=(50, 34), wa=2, off=(10, 36), dy=-2), dict(hand=(50, 18), wa=2, off=(5, 24), dy=-6, lean=-3, away=True, charge=.4, power=.5), dict(hand=(50, 9), wa=0, off=(2, 14), dy=-10, lean=-5, away=True, charge=.9, power=.9, mouth=1), dict(hand=(50, 7), wa=0, off=(1, 11), dy=-12, lean=-6, away=True, charge=1.3, power=1.15, mouth=1), dict(SHOT, hand=(54, 40), wa=48, off=(7, 38), dy=-4, shot=1, power=1.1), dict(hand=(53, 42), wa=44, off=(9, 38), lean=8, bob=2, power=.7), dict(hand=(50, 40), wa=16, power=.2), {})
def blinkhit(u):
    """исчезает во вратах, появляется вплотную и бьёт в упор"""
    return P(u, dict(hand=(48, 34), wa=0, power=.4), dict(hand=(46, 26), wa=-12, off=(16, 34), bob=3, lean=4, power=.9, sheer=.5, sq=.9), dict(hand=(44, 30), wa=-10, off=(20, 36), bob=5, power=1.1, sheer=1, sq=.7), dict(hand=(46, 20), wa=-20, lean=-6, dx=14, power=1, sheer=.6, charge=1, away=True), dict(SHOT, dx=18, lean=12, stride=1, shot=1, power=.8), dict(SHOT, dx=17, lean=10, stride=1, power=.4), dict(hand=(51, 38), wa=30, dx=9, lean=3, stride=.4), dict(dx=3), {})
NOSTAFF = dict(wlen=11, hand=(50, 39))      # без посоха: рука чуть вперёд, шар висит над ладонью
ALL = []; CRIT = {}
def add(i, name, tier, look, crit, **k):
    k.setdefault('sleeve', k.get('robe_', 'purp')); k.setdefault('cuff', k.get('trim', 'gold'))
    for q in ('power', 'hat', 'neck', 'backs', 'around', 'front', 'off_', 'wpn', 'ball'):
        if k.get(q): k[q] = staticmethod(k[q])
    i = 'hero_mag_' + i; ALL.append(type(i, (Wiz,), dict(id=i, name=name, tier=tier, look=look, **k))); CRIT[i] = (crit, 4 if crit not in (pound,) else 5)

# ================================================================== пространство
sp = dict(robe_='void', lap='black', trim='dusk', cape_='black', cuff='dgold', smear='viol')
def hbroken(a, p, u):
    """навершие Манипулятора: серебряное кольцо, внутри висит расколотый камень, и осколки ходят сами по себе"""
    q = p.sway; a.E('silver', 0, -34, 9, 9, vol=1); a.E('dusk', 0, -34, 7, 7, vol=0, ink=False, lift=-1); a.E('viol', 0, -34, 3, 3, vol=0, ink=False, lift=2)
    for (x, y), pts in zip(((-3 - q, -36 - q), (3.4 + q, -36.6), (0, -29 + q)), ((-3, -2, 1, -4, 2, 1, -1, 3), (-2, -3, 3, -2, 2, 3, -2, 2), (-4, -1, 3, -2, 2, 3, -1, 3))): a.P('hstone', *[v + (x if i % 2 == 0 else y) for i, v in enumerate(pts)], vol=1)
def hatcut(a, p, u):
    """старая шляпа звездочёта: мятый колпак в складках с загнутым концом, на конце серебряный отвес, по тулье серебром вышито созвездие, вокруг лента с пряжкой, поля потёрты и прошиты"""
    s = p.sway
    a.S('black', 21, 14, 22.6, 5, 27, -5, 34, -12, 43, -13.6, 49, -8 + s * .4, 51.6, -2 + s, 46.6, -5 + s * .6, 42, -5.4, 40, -1, 41.4, 6, 42, 14, 31, 17, vol=4)
    a.l('black', 0, 1.3, 25.6, 3, 31, 1.4, 36, 2.8); a.l('black', 0, 1.3, 28.6, -4, 33.4, -5, 38, -3.4); a.l('black', 4, 1.3, 24, 6, 27, -2, 32, -8.4); a.l('black', 0, 1.2, 40, -9.6, 43, -8, 44.6, -6)
    st = ((26.6, 5.6), (30.4, -.6), (35, .8), (37.6, 6.4), (33, -7)); a.l('dusk', 3, .9, *st[0], *st[1], *st[2], *st[3]); a.l('dusk', 3, .9, *st[1], *st[4])
    for i, (x, y) in enumerate(st): a.star(x, y, 'silver', 1 + (i == int(p.t * 5) % 5))
    a.l('silver', 3, 1, 50.6, -2 + s, 51 + s * .4, 3 + s); a.P('silver', 48.8 + s * .5, 3 + s, 53.2 + s * .5, 3 + s, 51 + s * .6, 8.6 + s, vol=1)
    a.S('black', 10.4, 21.6, 15, 16.4, 23, 13.4, 31, 14.6, 40, 13.2, 48, 16, 52.8, 20.6, 46, 21.4, 40, 19.4, 31, 20.8, 22, 19.6, 16, 22, vol=3); a.l('dusk', 2, 1.2, 13, 20.4, 20, 18.2, 31, 19.2, 42, 18, 50, 19.8); [a.tone('black', 4, x, y) for x, y in ((17, 16.6), (21, 15.2), (44, 15.4))]
    a.S('dusk', 20.8, 14.6, 21.4, 9.4, 31, 11.2, 41.4, 9, 42, 14.2, 31, 16.4, vol=2); a.l('dusk', 1, 1, 22, 13, 27, 14.2); a.l('dusk', 4, 1, 22.4, 10.8, 28, 12)
    a.P('silver', 30.4, 9.4, 37.4, 8.8, 38, 15.6, 30.6, 16.4, vol=1); a.gem('viol', 34.2, 12.6, 1.8)
add('prostranstvo', 'Манипулятор пространства', 1, 'На старой шляпе серебром вышиты звёзды, которых нет на этом небе. В кольце посоха расколотый камень, который не падает.', heave, **{**sp, 'robe_': 'black', 'lap': 'void', 'cape_': 'void'}, hair='grey', beard_=3, power=prock(), rw=(9.4, 12), cw=16.4, hat=hatcut, wpn=staff('black', 'dusk', hbroken))
add('portaly', 'Мастер порталов', 2, 'Носит капюшон: в портале шляпу сдувает. Навершие посоха — маленький портал.', blinkhit, **{**sp, 'hood': 'void'}, hair='grey', beard_=1, wpn=staff('black', 'dusk', hportal('hiron', 'viol', 8)))
add('vrata', 'Хозяин врат', 3, 'На поясе и в руке ключи от чужих врат. Глаза светятся тем же светом, что и проход.', blinkhit, **{**sp, 'trim': 'dgold', 'hood': 'black'}, hair='grey', beard_=1, glow='viol', neck=nplate('dgold'), wpn=staff('hiron', 'dgold', hportal('dgold', 'viol', 8.6)), off_=lambda a, p, u: (u.palm(a), ring(a, p.sway, 7, 4, 4, 'dgold', 1, 3.6), ring(a, p.sway, 7, 4, 4, 'dgold', 3, 1.8), [(a.L('dgold', 2, x * .3 + p.sway, 10, x + p.sway * 1.4, 19, vol=1), a.L('dgold', 1.8, x + p.sway * 1.4, 18.6, x + 3 + p.sway * 1.4, 18.2, vol=1)) for x in (-4, 1.4)]) and None)
add('pov_prostranstva', 'Повелитель пространства', 4, 'Над ладонью держит дыру в чужое небо. Лица под капюшоном не разглядеть, железный венец ничего не касается.', blinkhit, **{**sp, 'robe_': 'black', 'lap': 'void', 'trim': 'dgold', 'cape_': 'void'}, beard_=0, glow='viol', skin='dusk', hood='black', neck=npads('hiron', 'dgold', 1.1), hat=lambda a, p, u: _at(a, p, u, 0, -7 - p.sway * .6, circlet('hiron', 'viol', THREE)), wpn=staff('hiron', 'dgold', hgem('viol', 'dgold', 1.)), off_=ofloat(tportal('viol', 9)))
gl = dict(robe_='peat', lap='ash', trim='leath', cape_='black', cuff='leath', hair='grey', smear='viol', power=prock())
def brow(m='hiron', vein=None):
    """кованый обруч на капюшоне: заклёпки, спереди зубец на лоб"""
    def f(a, p, u):
        a.S(m, 14.6, 18, 17, 11.4, 23, 7, 32, 5.4, 41.4, 7.4, 47.4, 13, 49, 19, 45.6, 16.6, 41, 12.6, 32.4, 10.4, 24, 12.4, 18.4, 17, vol=2); a.P(m, 28.6, 9.6, 36.4, 9.6, 32.6, 17.4, vol=1)
        [a.tone(m, 4, x, y) for x, y in ((19.4, 12.4), (25, 9), (40, 9.2), (45.4, 13.6))]
        if vein: a.gem(vein, 32.4, 9.4, 2)
    return f
def ironcrown(m='hiron', gem='viol'):
    """корона из обломков железа: зубцы разной высоты, кованая полоса"""
    def f(a, p, u):
        for x, h, k in ((20, 7, -2), (25.4, 11, -1), (31.6, 14, 0), (37.6, 10, 1), (43, 7, 2)): a.P(m, x - 2.8, 13, x + k * .9 - .6, 11 - h, x + k * .5 + 1, 12.4 - h, x + 2.8, 13, vol=1)
        a.S(m, 17.4, 17.4, 24, 13.4, 31, 12.4, 39, 13.4, 45.4, 17.4, 45, 11.6, 31, 7.8, 17.8, 11.6, vol=2); a.gem(gem, 31.4, 10.4, 2.4)
    return f
def hbound(vein=None, k=1.):
    """угловатая глыба, вклиненная в развилку сука и стянутая верёвкой"""
    def f(a, p, u):
        with a.at(0, -33, 6, k):
            a.P('hstone', -9, 5, -11, -3, -5, -10, 3, -8, 9, -11, 12, -2, 8, 6, 0, 8, vol=3); a.P('hstone', -5, -10, 3, -8, 0, -1, -8, -2, vol=0, ink=False, lift=1); a.P('hstone', 12, -2, 8, 6, 0, 8, 2, 0, vol=0, ink=False, lift=-1); a.l('hstone', 0, 1.2, 3, -8, 0, -1, 2, 7)
            if vein: a.l(vein, 3, 1.3, -7, 3, -3, 0, -4, -5); a.l(vein, 3, 1.1, 5, -6, 7, 0)
            a.l('peat', 4, 2, -10, 1, 0, 3.4, 11, .4); a.l('peat', 3, 2, -2, 8, 1, 0, 1, -9)
        for z in (-1, 1): a.L('wood', 3, 0, -19, z * 7, -25, z * 8.6, -31, vol=1)
    return f
def hmaul(a, p, u):
    """навершие Рушителя: гранёная глыба в железных скобах, по сколу тлеет жила"""
    hbound('viol', 1.12)(a, p, u); a.L('hiron', 2.6, -11, -30, 0, -28, 12, -31, vol=1); a.L('hiron', 3.4, 0, -18, 0, -24, vol=1)
def seacrown(a, p, u):
    """корона со дна: зелёная бронза, обросшая ракушками, один зубец отломан"""
    for x, h, k in ((20, 6, -2), (25.4, 10, -1), (31.6, 13, 0), (43, 8, 2)): a.P('murk', x - 2.8, 13, x + k * .9, 11 - h, x + 2.8, 13, vol=1, lift=1); a.tone('pearl', 3, x + k * .9, 11.6 - h)
    a.S('murk', 17.4, 17.4, 24, 13.4, 31, 12.4, 39, 13.4, 45.4, 17.4, 45, 11.6, 31, 7.8, 17.8, 11.6, vol=2, lift=1); [a.E('pearl', x, y, r, r, vol=1, lift=-1) for x, y, r in ((21.6, 13, 1.8), (24.8, 11.4, 1.3), (39.4, 11.6, 1.7))]; a.gem('aqua', 31.4, 10.4, 2.4)
add('glyby', 'Повелитель глыб', 2, 'Капюшон из мешковины серый от каменной пыли. На корявом посохе привязан целый булыжник.', heave, **gl, beard_=1, hood='peat', wpn=staff('wood', 'leath', hbound(None, .92)), neck=nrock('hstone'))
add('sotryasatel', 'Сотрясатель', 3, 'Каменные наплечники треснули и светятся изнутри. На капюшоне железный обруч, чтобы голова не гудела от собственных ударов.', pound, **{**gl, 'robe_': 'ash', 'lap': 'peat'}, beard_=1, glow='viol', hood='ash', neck=nrock('hstone', 'viol'), hat=brow('hiron'), wpn=staff('wood', 'hiron', hbound(None, 1.05)))
add('rushitel_gor', 'Рушитель гор', 4, 'Корона из обломков кирки, борода серая от пыли. Посохом ему служит гранёная глыба в железных скобах, и горы помнят её удары.', pound, **{**gl, 'robe_': 'black', 'lap': 'ash', 'trim': 'hiron', 'cape_': 'ash'}, glow='viol', neck=nrock('hstone', 'viol'), hat=ironcrown(), wpn=staff('hiron', 'dgold', hmaul, w=4))
add('zemlya_hoz', 'Хозяин земли', 3, 'Двигает землю, как мебель. На посохе глиняный куб с рунами, плащ по краю порос мхом.', heave, **{**gl, 'cape_': 'moss', 'lap': 'moss', 'trim': 'moss', 'smear': 'lime'}, beard_=2, hood='peat', neck=nrock('clay'), wpn=staff('wood', 'moss', lambda a, p, u: (a.P('clay', 0, -43, 8, -38, 8, -29, 0, -24, -8, -29, -8, -38, vol=1), a.P('clay', 0, -43, 8, -38, 0, -33.6, -8, -38, vol=0, ink=False, lift=1), a.l('lime', 3, 1.3, -4.6, -33, -4.6, -30, -2, -28), a.l('lime', 3, 1.3, 4.6, -34, 3, -31, 5.6, -29)) and None))
def darkstar(a, p, u):
    """чёрная звезда: провал без блика, по краю светлая кайма, к ней тянет искры"""
    a.E('viol', 0, 0, 7.4, 7.4, vol=0, lift=1); a.E('void', 0, 0, 6.2, 6.2, vol=0, ink=False, lift=-1); a.E(K, 0, 0, 4.8, 4.8, vol=0, ink=False)
    for i in range(3): q = i * 120 + p.t * 120; r = 12 - 5 * ((p.t * 2 + i * .33) % 1); x, y = d(q); a.tone('viol', 4 if i else 3, x * r, y * r)
add('tyagotenie', 'Владыка тяготения', 4, 'Посох ему не нужен: над ладонью висит чёрная звезда, и всё вокруг клонится к ней. Полы плаща, пыль, сам свет.', pound, **{**sp, **NOSTAFF, 'robe_': 'black', 'lap': 'void', 'trim': 'dgold', 'cape_': 'black', 'power': pswirl('viol')}, hair='grey', beard_=2, glow='viol', neck=npads('hiron', 'dgold', 1.05), hat=circlet('dgold', 'viol', THREE), ball=darkstar)
ok = dict(robe_='ash', lap='black', trim='hiron', cape_='black', hair='grey', smear='steel', power=pswirl('silver'))
add('skovyvayushchiy', 'Сковывающий', 3, 'Весь обмотан цепями, и каждая слушается его руки. Кольцо на посохе — кандалы для великана.', whirl, **ok, beard_=1, hood='black', neck=lambda a, p, u: [chain(a, x0, 33, x1, 46, 'hiron') for x0, x1 in ((20, 41), (42, 21))] and None, wpn=staff('black', 'hiron', hchain('hiron', 'black')))
add('okovy', 'Владыка оков', 4, 'Железная маска закрывает глаза: оковы он чувствует на расстоянии. Из кулака до самой земли свисает цепь, которой он держал королей.', whirl, **{**ok, 'robe_': 'black', 'lap': 'dread', 'trim': 'dgold'}, beard_=2, hood='black', neck=npads('hiron', 'dgold', 1.15), hat=lambda a, p, u: _at(a, p, u, 1, 1, lambda a, p, u: (a.P('hiron', 19, 18, 31, 16, 44, 18, 43.4, 27.4, 34, 28, 31, 25.4, 28, 28, 19.6, 27, vol=2), [a.l(K, 0, 2.2, x, 23, x + 5, 23) for x in (23.6, 34.6)], [a.tone('hiron', 4, x, y) for x, y in ((21, 20), (31, 18.6), (42, 20))])) and None, wpn=staff('hiron', 'dgold', hchain('hiron', 'black')), off_=ochain('hiron', 16))

# ================================================================== стихии
add('stikhii', 'Искатель стихий', 1, 'Ещё не выбрал, какой стихии служить: в посохе по очереди загораются вода, земля и время.', heave, robe_='murk', lap='black', trim='dgold', cape_='black', hair='grey', smear='aqua', power=pswirl('aqua'), hat=witch('murk', 'leath', None, 22, (14, 9)), wpn=lambda a, p, u: (rod(a, 24, 18, 'wood', 3.4, (-12, 6), 'leath'), [a.E(m, x, y, 3, 3, vol=2) for m, x, y in (('sea', -4.6, -29), ('clay', 4.6, -29), ('chrono', 0, -36))], a.S('wood', -2, -20, 2, -20, 2.6, -26, 0, -29, -2.6, -26, vol=1)) and None, off_=obook('black', 'dgold'))
va = dict(robe_='murk', lap='black', trim='dgold', cape_='black', hair='grey', smear='aqua', power=pwave())
add('voda', 'Водяной маг', 2, 'Полы мантии всегда мокрые, с полей шляпы капает. Навершие посоха — волна, которая никак не упадёт.', whirl, **va, hat=witch('murk', 'dgold', None, 21, (15, 10)), wpn=staff('wood', 'dgold', hwave()))
def frostcrown(a, p, u):
    """железный венец, с которого свисает лёд: зубцы чёрные, на кончиках и по краю белый иней, а не торчащие сосульки"""
    for x, h, k in ((20.4, 6, -2), (25.8, 9, -1), (31.4, 13, 0), (37, 9, 1), (42.6, 6, 2)): a.P('hiron', x - 2.7, 13, x + k * .8, 11 - h, x + 2.7, 13, vol=1); a.P('frost', x + k * .5 - 1.4, 11.8 - h * .55, x + k * .8, 11 - h, x + k * .5 + 1.4, 11.8 - h * .55, vol=0, ink=False, lift=1)
    a.S('hiron', 17.4, 17.4, 24, 13.4, 31, 12.4, 39, 13.4, 45.4, 17.4, 45, 11.6, 31, 7.8, 17.8, 11.6, vol=2); a.l('frost', 4, 1.6, 18.4, 12.2, 24, 9.8, 31, 8.6, 38, 9.8, 44.4, 12.2)
    [a.P('frost', x - 1.3, y, x + 1.3, y, x, y + h, vol=0, ink=False) for x, y, h in ((21, 14.8, 4), (26, 13, 3), (36.4, 13, 3), (41.8, 14.8, 4))]; a.gem('ice', 31.2, 10.6, 2.2)
add('lyod', 'Маг льда', 3, 'Меховой ворот в инее, борода смёрзлась. Посох растит на конце сосульки.', heave, **{**va, 'robe_': 'rime', 'trim': 'ash', 'smear': 'ice'}, neck=nfur('grey'), hood='rime', wpn=staff('wood', 'silver', hice()))
ALL[-1].power = staticmethod(pice())
add('zima', 'Повелитель вечной зимы', 4, 'Корона из чёрного железа обмёрзла и приросла к голове. Глаза у него белые, а мех на плечах не тает ни у какого костра.', pound, **{**va, 'robe_': 'black', 'lap': 'rime', 'trim': 'rime', 'cape_': 'rime', 'smear': 'ice', 'power': pice()}, glow='ice', neck=nfur('white'), hat=frostcrown, wpn=staff('hiron', 'ice', hice('ice')))
add('prilivy', 'Маг приливов', 3, 'Лечит живой водой: она течёт у него по рукавам. На груди нитка речного жемчуга, на посохе раковина.', whirl, **{**va, 'lap': 'murk', 'robe_': 'ash', 'cape_': 'murk'}, hood='murk', neck=lambda a, p, u: [a.E('pearl', 31 + x, 36 + 3.6 - abs(x) * .3, 1.6, 1.6, vol=1) for x in (-10, -6, -2, 2, 6, 10)] and None, wpn=staff('wood', 'dgold', lambda a, p, u: (a.S('pearl', 0, -22, -8, -28, -8, -36, 0, -41, 8, -36, 8, -28, vol=2, lift=-1), [a.l('dawnc', 1, 1.2, 0, -24, x, -37 + abs(x) * .4) for x in (-5, 0, 5)], a.E('aqua', 0, -25, 2.4, 2.4, vol=1)) and None))
def waterball(a, p, u):
    """капля воды кружит над ладонью: вытянута по ходу, спереди круглая с бликом, сзади острый хвост. Ни кольца, ни шара. Во врага летит она же, крупнее"""
    if p.pose == 'fly': x, y, q, k = 0, 0, 0, 1.7
    else: q0 = p.t * 360 + (p.f * 36 if p.pose in ('attack', 'crit') else 0); v = d(q0); x, y, q, k = v[0] * 8.6, v[1] * 8.6, q0 + 90, 1
    with a.at(x, y, q, k, k):
        a.S('sea', 0, -4.4, 3, -2.6, 3.2, .8, 1.6, 4, 0, 8.6, -1.6, 4, -3.2, .8, -3, -2.6, vol=2); a.l('aqua', 4, 1.3, -1.2, -2.4, -1.2, .6); a.tone('white', 4, -1, -2.6, 0, -2.6)
def swirl(u):
    out = []
    for i in range(10): t = i / 10; w = math.sin(t * math.tau); k = dict(rig.rest(u)); k.update(pose='idle', f=i, t=t, sway=1.2 * w, bob=.6 + .6 * w, hand=(u.hand[0], u.hand[1] + .7 * math.sin(t * math.tau - .7)), off=(u.off[0], u.off[1] + 1.1 * math.sin(t * math.tau - 1)), blink=i == 7); out.append(k)
    return out
add('okean', 'Хозяин океана', 4, 'Старая корона со дна, борода в морской соли. Посох он бросил: капля и так кружит над его ладонью и летит, куда он скажет.', whirl, **{**va, **NOSTAFF, 'robe_': 'black', 'lap': 'murk', 'trim': 'dgold', 'cape_': 'murk', 'hair': 'frost'}, glow='aqua', neck=npads('dgold', 'murk', 1.1), hat=seacrown, ball=waterball, over=True)
# ---- молния. Имена облика (zemlya, kamen, zemletryaseniya, golemy, khran_gor) остались от прежней ветки земли: по ним живут старые сохранения
def zig(x0, y0, x1, y1, n, amp, s=0):
    """ломаная молнии из точки в точку; s меняет её рисунок"""
    L = math.hypot(x1 - x0, y1 - y0) or 1; u, w = (x1 - x0) / L, (y1 - y0) / L; out = []
    for i in range(n + 1): k = i / n; z = 0 if i in (0, n) else amp * (1 if (i + s) % 2 else -1) * (.45 + .55 * abs(math.sin(i * 12.9 + s * 7.3))); out += [x0 + (x1 - x0) * k - w * z, y0 + (y1 - y0) * k + u * z]
    return out
def volt(a, pts, w=2.6): a.l('volt', 1, w + 2, *pts); a.l('volt', 3, w * .75 + .5, *pts); a.l('volt', 4, w * .3 + .5, *pts)
def pvolt(a, p, u, k):
    """молнии бьют из него во все стороны и бегут по земле"""
    for i in range(6): q = i * 60 + p.f * 37; c, s = d(q); volt(a, zig(31 + c * 12, 30 + s * 14, 31 + c * (18 + 20 * k), 30 + s * (18 + 22 * k), 4, 4, p.f + i), 1.4 + 1.2 * k)
    for s in (-1, 1): volt(a, zig(31 + s * 8, 60, 31 + s * (14 + 20 * k), 61, 4, 2.4, p.f), 1.4)
def tball(r=5.6):
    """шаровая молния: внутри бело, вокруг бегают искры"""
    def f(a, p, u):
        f_ = int(p.t * 10) + p.f; a.E('volt', 0, 0, r, r, vol=1); a.E('volt', 0, 0, r * .55, r * .55, vol=0, ink=False, lift=2)
        for i in range(3): c, s = d(i * 120 + f_ * 47); volt(a, zig(c * r * .7, s * r * .7, c * (r + 5), s * (r + 5), 3, 2, f_ + i), .9)
    return f
def hstorm_(m='copper', w=6, h=20, r=3.6, curl=0, live=1):
    """навершие громовых магов: узкая оковка-бутон, в ней грозовой камень, и по нему всё время бьёт живая молния"""
    def f(a, p, u):
        t = int(p.t * 10) + p.f; hot = live and t % 3 != 2
        a.L(m, 4.4, 0, -20, 0, -23, vol=1)
        for k in (-1, 1): a.S(m, k * .6, -21, k * w, -26, k * (w + 1), -32, k * (w - 2.4), -22 - h, k * (w - 1.8), -32, k * (w - 3), -27, k * .6, -25, vol=1)
        a.P('volt', 0, -24 - h, r, -34, 0, -25, -r, -34, vol=2, lift=1 if hot else 0); a.l('white', 4, 1.2, -1, -38, -1.4, -33)
        if curl: [a.L(m, 2, k * (w + .6), -30, k * (w + 3.4), -33, k * (w + 2.4), -37, vol=1) for k in (-1, 1)]
        if hot: volt(a, zig((-1) ** t * (w - 2), -22 - h, (t % 3 - 1) * 4, -32 - h, 3, 3, t), 1.2); a.star((-1) ** t * (w + 3), -31 - t % 4 * 3, 'volt', 1)
    return f
def hrod(a, p, u):
    """посох-громоотвод Владыки молний: разряд рождается у руки, каждый раз своей дорогой ползёт по древку вверх, стягивается в камень и срывается с острия"""
    m = 'hiron'; q = int(round(p.t * 6)) % 6; R_ = random.Random(q * 7 + 3)
    a.L(m, 4, 0, -18, 0, -24, vol=1); [a.S(m, k * .6, -22, k * 5, -26, k * 5.6, -33, k * 2.6, -41, k * 2.8, -33, k * 1.6, -27, vol=1) for k in (-1, 1)]; [a.L(m, 2.2, -3, y, 3, y - 1.4, vol=1) for y in (-14, -6)]
    a.P('volt', 0, -45, 3, -34, 0, -25, -3, -34, vol=2, lift=(0, 0, 0, 1, 2, 1)[q]); a.l('white', 4, 1.2, -1, -39, -1.4, -33)
    if q < 4:                                                                   # ползёт по древку: зигзаг обвивает его то слева, то справа
        y0, y1 = ((6, -6), (-3, -15), (-12, -24), (-20, -33))[q]; k = 1 if q % 2 else -1; n = 4; pts = [(k * (-1) ** i * R_.uniform(2.4, 4.6) if 0 < i < n else 0, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
        volt(a, [v for c in pts for v in c], 1.2); a.star(pts[2][0] + k * 3, pts[2][1], 'volt', 1)
    if q == 4: [volt(a, zig(0, -42, x, y, 3, 2.4, s), 1.2) for x, y, s in ((-8, -48, 1), (9, -46, 2))]
    if q == 5: volt(a, zig(0, -44, 5, -55, 3, 3, 5), 1.2); a.star(-5, -47, 'volt', 1)
def hcrook(a, p, u):
    """посох Зовущего грозу: корень, закрученный крюком, на цепочке висит грозовой камень и качается"""
    q = p.sway; t = int(p.t * 10) + p.f
    a.L('wood', 4.2, 0, -18, -1, -30, 1, -40, 7, -45, 12.6, -42, 13.4, -35.6, 10, -33, vol=2); a.L('wood', 2.2, -.4, -30, -6, -35, vol=1); a.L('wood', 2, 0, -24, 5, -28, vol=1); a.S('moss', -6, -35, -9, -38, -7, -40, -4.6, -37, vol=1)
    a.l('copper', 3, 1.2, 9.6, -33, 8 + q, -29); a.P('volt', 8 + q, -30, 11 + q, -25, 8 + q, -19, 5 + q, -25, vol=2, lift=1 if t % 4 == 1 else 0); a.l('white', 4, 1, 7.4 + q, -27.6, 7 + q, -24)
    if t % 4 in (1, 2): volt(a, zig(8 + q, -19, 8 + q + (3 if t % 2 else -3), -9, 3, 2.4, t), 1.1)
def hcrook_(a, p, u):
    """посох попроще: сук с развилкой, грозовой камень висит на ремешке и пока спит"""
    q = p.sway; a.L('wood', 3.8, 0, -18, -1, -28, 2, -36, 8, -38, vol=2); a.L('wood', 2.2, -.6, -27, -5, -32, vol=1); a.l('leath', 3, 1.2, 7.4, -37, 7.4 + q, -31); a.P('volt', 7.4 + q, -31.6, 10 + q, -27, 7.4 + q, -21.6, 4.8 + q, -27, vol=2, lift=-1)
def raincap(a, p, u):
    """широкая войлочная шляпа, размокшая под дождём: поля обвисли, с них срываются капли"""
    s = p.sway
    for i, (x, y) in enumerate(((13.4, 23), (49.6, 23))): v = (p.t * 2 + i * .5) % 1; a.l('ice', 3, 1.2, x, y + 12 * v, x, y + 2.4 + 12 * v)
    a.S('gale', 20.6, 14, 22.6, 3, 29, -3.4, 37, -3 + s * .5, 40.4, 3, 42, 14, vol=4); a.l('gale', 0, 1.4, 27, 0, 32, 2, 36, -.6)
    a.S('gale', 10.6, 23.6, 14, 16, 21, 11.6, 31, 10, 42, 11.4, 49, 15.6, 52.4, 23.4, 46.6, 20.4, 39, 18.6, 31, 17.6, 23, 18.8, 16.4, 20.8, vol=3); a.S('leath', 20.8, 12.6, 31, 9.6, 41.8, 12, 41.4, 8.4, 31, 6, 21.4, 8.8, vol=1)
def stormhair(m='white', wild=2):
    """грива, которую треплет собственная гроза: пряди летят назад и вверх, на концах искрит"""
    def f(a, p, u):
        s = p.sway; t = int(p.t * 10) + p.f
        for i in range(wild): x, y = 20 - i * 1.4, 7 + i * 6; a.S(m, x + 6, y - 4, x - 4, y - 6 + s, x - 11 - i % 2 * 3, y - 9 + s * 2 + i * 2, x - 5, y - 1 + s, x + 3, y + 4, vol=2)
        a.S(m, 17, 21, 16.6, 10, 22, 3, 32, 0, 42, 3.4, 47, 12, 45.4, 22, 41, 14, 34, 11.4, 26, 12.4, 21, 16, vol=4); [a.l(m, 1, 1.1, 31 + x * .5, 11, 30 + x, 3 + abs(x) * .4) for x in (-9, -4, 1, 6, 11)]
        if t % 4 == 1: volt(a, zig(12, 4, 24, -4, 4, 2.4, t), 1.1)
    return f
def puff(a, m, x, y, r, **o): a.E(m, x, y, r, r * .74, **o)
def cloudlet(a, p, u):
    """ручная тучка над ладонью: клубится, поливает и посверкивает"""
    t = p.t * math.tau
    for i, x in enumerate((-7, -2, 3, 8)): v = (p.t * 2 + i * .37) % 1; a.l('ice', 3, 1.2, x, 3 + 11 * v, x - 1, 6 + 11 * v)
    if int(p.t * 10) % 5 == 2 or getattr(p, 'power', 0): volt(a, zig(1, 3, -2, 17, 4, 2.6, p.f), 1.3)
    for i, (x, y, r) in enumerate(((-9, 0, 5), (9, 0, 5), (-4, -4, 6.4), (4, -5, 6.8), (0, 1, 7))): puff(a, 'gale', x + math.sin(t + i * 2), y + .7 * math.sin(t + i * 3), r, vol=3)
    puff(a, 'gale', -2 + math.sin(t), -6, 4, vol=1, ink=False, lift=1)
vo = dict(robe_='gale', lap='black', trim='copper', cape_='black', hair='grey', smear='volt', power=pvolt)
add('zemlya', 'Маг молнии', 2, 'Обгорелая шляпа, а в посохе заперт осколок грозы. Камень в нём тихо тлеет и ждёт хозяина.', bolthand, **vo, hat=witch('gale', 'copper', None, 22, (13, 8)), wpn=staff('wood', 'copper', hstorm_('copper', 4.4, 17, 2.8, live=0), w=3))
add('kamen', 'Громовержец', 3, 'Седую гриву треплет его же гроза, рукава прожжены. Посоха нет: он швыряет во врага саму шаровую молнию.', bolthand, **{**vo, **NOSTAFF, 'keep': True, 'robe_': 'black', 'lap': 'gale', 'cape_': 'gale', 'glove': 'copper'}, beard_=1, glow='volt', neck=npads('copper', 'hiron', 1.05), hat=SEQ(stormhair('grey'), circlet('copper')), ball=tball(6))
add('zemletryaseniya', 'Владыка молний', 4, 'Чёрная мантия в прожжённых дырах, глаз не видно за светом. В одной руке узкий посох-громоотвод, над другой сидит шаровая молния.', bolthand, still=swirl, **{**vo, 'robe_': 'black', 'lap': 'gale', 'trim': 'hiron', 'cape_': 'black'}, beard_=2, glow='volt', neck=npads('hiron', None, 1.15), hat=ironcrown('hiron', 'volt'), wpn=staff('black', 'hiron', hrod, w=3), off_=ofloat(tball(5)))
add('golemy', 'Зовущий грозу', 3, 'С обвисших полей шляпы вечно капает: дождь ходит за ним следом. На кривом посохе качается грозовой камень.', heave, still=swirl, **{**vo, 'robe_': 'ash', 'lap': 'gale', 'trim': 'leath', 'cape_': 'gale'}, beard_=1, hat=raincap, wpn=staff('wood', 'leath', hcrook_))
add('khran_gor', 'Повелитель бури', 4, 'Носит с собой ручную бурю: туча ходит за его ладонью и бьёт, кого он скажет. На кривом посохе качается грозовой камень.', skycall, still=swirl, **{**vo, 'robe_': 'dusk', 'lap': 'gale', 'cape_': 'gale', 'rag': False}, beard_=2, hood='gale', neck=nfur('gale'), wpn=staff('wood', 'copper', hcrook), off_=ofloat(cloudlet, 20))

# ================================================================== тьма
tm = dict(robe_='black', lap='dread', trim='dgold', cape_='dread', smear='ruby', power=pblood, hair='coal')
add('chernoknizhnik', 'Чернокнижник', 1, 'Сменил белую бороду на чёрную и книгу звёзд на книгу долгов. Каждая страница подписана кровью.', pact, **tm, beard_=3, hood='black', wpn=staff('black', 'dgold', hgem('ruby', 'dgold')), off_=obook('black', 'dgold', 'ruby'))
du = dict(robe_='dusk', lap='black', trim='soul', cape_='black', smear='soul', power=psoul(), hair='grey', rag=True)
add('zhnets', 'Жнец душ', 2, 'Посох заточен в косу. Вокруг неё вьётся первая собранная душа.', whirl, **du, beard_=3, hood='dusk', wpn=staff('black', 'soul', hscythe()), off_=ofloat(tsoul(.72)))
add('provodnik', 'Проводник мёртвых', 3, 'Идёт впереди мёртвых с фонарём. Лицо бледное, на груди монеты за перевоз.', heave, **{**du, 'trim': 'dgold', 'skin': 'linen'}, beard_=0, hood='black', glow='soul', neck=lambda a, p, u: [a.coin(31 + x, 38 - abs(x) * .3, 2) for x in (-8, -3, 3, 8)] and None, wpn=staff('wood', 'dgold', lambda a, p, u: (a.L('hiron', 2.6, 0, -24, 0, -44, 9, -44, vol=1), a.P('hiron', 4, -40, 14, -40, 15, -28, 3, -28, vol=1), a.P('soul', 5.6, -38, 12.4, -38, 13, -30, 5, -30, vol=0, ink=False, lift=1), a.E('white', 9, -33, 1.6, 2.2, vol=0, ink=False)) and None))
add('tot_svet', 'Хозяин того света', 4, 'Корона из пальцев, лицо белое, как полотно. Душа врага уже у него на ладони и ждёт приказа.', heave, **{**du, 'robe_': 'black', 'lap': 'ash', 'trim': 'dusk', 'skin': 'linen'}, beard_=3, glow='soul', neck=npads('hiron', None, 1.1), hat=SEQ(bangs('grey'), circlet('bone', None, FIVE)), wpn=staff('bone', 'hiron', hskull('bone', 'soul')), off_=ofloat(tsoul(.85)))
add('poglotitel', 'Поглотитель душ', 3, 'Души сидят у него под рёбрами и светят сквозь мантию. Рот не закрывается: он всё ещё голоден.', whirl, **du, beard_=0, glow='soul', skin='mist', hood='black', front=lambda a, p, u: [a.E('soul', x, y, 2.4, 2.4, vol=0, ink=False, lift=1 if int(p.t * 5) % 3 != i else 0) for i, (x, y) in enumerate(((26, 40), (31, 42.4), (36, 40)))] and None, wpn=staff('black', 'dusk', hscythe('hiron', 'dusk')))
def habyss(a, p, u):
    """железные когти держат каплю бездны: внутри медленно крутится зелёный водоворот, в середине зрачок, по стеклу трещина и блик"""
    q = p.t * 360; a.P('hiron', -3, -19, 3, -19, 5, -25, 3, -28, -3, -28, -5, -25, vol=1); a.L('dgold', 2, -3.4, -21, 3.4, -21, vol=1)
    a.E('void', 0, -35, 7.4, 8, vol=3)
    for r, k, w, m, tn in ((5.4, 0, 1.6, 'murk', 3), (3.9, 120, 1.5, 'soul', 2), (2.6, 250, 1.4, 'soul', 3)):
        a.l(m, tn, w, *[v for i in range(8) for v in (d(q + k + i * 24)[0] * (r - i * .12), -35 + d(q + k + i * 24)[1] * (r + .4 - i * .12))])
    a.E(K, 0, -35, 1.8, 2.6, vol=0, ink=False); a.tone('soul', 4, 0, -35.6, 0, -34.6)
    a.l('void', 4, 1.2, -4.6, -39.4, -2, -41.2); a.tone('white', 4, -4, -39); a.l('void', 0, 1, 3.4, -41, 2, -39, 4, -37.4)
    for k in (-1, 1): a.S('hiron', k * 2.4, -25, k * 7, -27, k * 10.4, -33, k * 9.4, -40, k * 5.6, -45, k * 7, -39, k * 7.4, -33, k * 4.4, -28.4, vol=2); a.l('hiron', 4, 1, k * 8.8, -31, k * 8.8, -38)
add('sosud_bezdny', 'Сосуд бездны', 4, 'Внутри него уже ничего своего не осталось. Под капюшоном провал с двумя огнями, в груди такая же дыра.', pound, **{**du, 'robe_': 'black', 'lap': 'ash', 'trim': 'hiron', 'skin': 'black'}, beard_=0, glow='soul', hood='black', neck=npads('hiron', None, 1.2), wpn=staff('black', 'hiron', habyss), front=lambda a, p, u: (a.E(K, 31, 39.6, 5, 5, vol=0, ink=False), ring(a, 31, 39.6, 5, 5, 'soul', 2, 1.6), a.E('soul', 31, 39.6 + p.sway * .4, 1.4, 1.8, vol=0, ink=False, lift=1)) and None)
pr = dict(robe_='void', lap='black', trim='dgold', cape_='black', smear='ruby', power=pblood, hair='coal')
add('proklyatiya', 'Мастер проклятий', 2, 'Пишет имена врагов на чёрных лентах. Лент на посохе уже много.', pact, **pr, beard_=3, hat=witch('black', 'dread', None, 22, (-11, 9), 19), wpn=SEQ(staff('black', 'dgold', heye('ruby', 'plum')), lambda a, p, u: [a.S('black', k * 2, -22, k * 6 + p.sway, -14, k * 4 + p.sway * 2, -5, k * 1.6, -14, vol=0) for k in (-1, 1)] and None), off_=ofloat(lambda a, p, u: (a.E('black', 0, 0, 7, 7, vol=1), a.l('ruby', 3, 2, -3, -3, 3, 3), a.l('ruby', 3, 2, 3, -3, -3, 3)) and None))
add('lom_volya', 'Ломающий волю', 3, 'Ворует чужую силу: чёрная метка на ладони наливается красным. Половину лица закрывает маска.', pact, **{**pr, 'robe_': 'black', 'lap': 'dread', 'trim': 'dread'}, beard_=3, glow='ruby', hood='dread', hat=lambda a, p, u: (a.S('bone', 33, 18, 44, 20, 44, 28, 39, 33.6, 33.4, 31, vol=2), a.E(K, 39, 24.6, 2.4, 2.6, vol=0, ink=False), a.tone('ruby', 4, 38.6, 24)) and None, neck=nplate('black', 'ruby'), wpn=staff('black', 'blood', heye('ruby', 'black')), off_=ofloat(lambda a, p, u: (a.E('black', 0, 0, 7.6, 7.6, vol=1), a.E('ruby', 0, 0, 3.6 + p.sway * .5, 3.6 + p.sway * .5, vol=1, ink=False)) and None))
add('pov_voli', 'Повелитель воли', 4, 'Держит чужие жизни на красных нитях. Мантия цвета запёкшейся крови, корона из шипов, сделка уже подписана.', pact, **{**pr, 'robe_': 'dread', 'lap': 'black', 'cape_': 'black'}, beard_=3, glow='ruby', neck=nplate('hiron', 'ruby'), hat=SEQ(bangs('coal'), circlet('black', None, FIVE)), wpn=staff('black', 'dgold', lambda a, p, u: (a.L('dgold', 3, 0, -20, 0, -24, vol=1), a.S('hiron', -3, -24, 3, -24, 4.4, -30, 0, -35, -4.4, -30, vol=2)) and None, w=3), off=(5, 26), off_=marionette)
de = dict(robe_='dread', lap='black', trim='dgold', cape_='black', smear='flame', power=pfire(), hair='coal')
add('sosud_demona', 'Сосуд демона', 3, 'Демон сидит внутри и примеряет его тело: одна рука уже чужая, глаза тлеют под волосами.', heave, **{**de, 'robe_': 'black', 'lap': 'dread'}, beard_=3, glow='flame', glove='wrath', hat=bangs('coal'), neck=nplate('hiron'), wpn=staff('black', 'hiron', hclaw('hiron')))
add('voploshchenie', 'Воплощение тьмы', 4, 'Человека больше нет: кожа красная, изо лба режутся рога. Чёрная мантия пока ещё держит в себе то, что внутри.', heave, **{**de, 'robe_': 'black', 'lap': 'dread', 'skin': 'wrath', 'sleeve': 'black', 'cuff': 'hiron', 'glove': 'wrath'}, beard_=3, glow='flame', hat=SEQ(bangs('coal'), horned('bone', .62, 1, 9, 9)), neck=npads('hiron', None, 1.15), wpn=staff('black', 'hiron', hclaw('black', 'flame')))
add('istinnyy', 'Истинный облик', 4, 'Тот же, что и был, только за спиной раскрылись крылья.', heave, **{**de, 'robe_': 'black', 'lap': 'dread', 'skin': 'wrath', 'sleeve': 'black', 'cuff': 'hiron', 'glove': 'wrath'}, beard_=3, glow='flame', hat=SEQ(bangs('coal'), horned('bone', .62, 1, 9, 9)), neck=npads('hiron', None, 1.15), backs=wings('wrath', .95, 34, 'bat'), wpn=staff('black', 'hiron', hclaw('black', 'flame')))      # в списке героев его нет: в него превращается Воплощение тьмы
