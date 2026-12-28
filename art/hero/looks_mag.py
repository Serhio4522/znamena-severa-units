"""Маг: пространство, вода, земля, тьма (время — looks_time.py)"""
from gearkit import *
from gearkit import _at
from heroes import Mag
import fire, rig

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
    hat = neck = backs = around = front = off_ = wpn = None; power = staticmethod(pswirl()); rag = False; rw = (10.2, 13); cw = 17.4; aw = 8; hand = (49.4, 41.6); off = (13.4, 43)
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
            if self.beard_: a.S(h, 23.6, 29.4, 31, 27, 39.6, 29.2, 36, 32, 31, 30.4, 26.6, 32.2, vol=1)
        if self.hood: a.L(self.trim, 2.4, 17.4, 31, 18.4, 18.4, 24.6, 12, 32, 10.4, 40.4, 12.6, 45.8, 20, 46, 30, vol=1)
        if self.hat: self.hat(a, p, self)
    def offhand(self, a, p): self.off_(a, p, self) if self.off_ else self.palm(a)
    def weapon(self, a, p): self.wpn(a, p, self)
    def arrow(self, a, y0, y1=None): dart(a, self.smear, y0, 17, 5.2)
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
    with a.at(0, 0, 0, 1.32):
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
ALL = []; CRIT = {}
def add(i, name, tier, look, crit, **k):
    k.setdefault('sleeve', k.get('robe_', 'purp')); k.setdefault('cuff', k.get('trim', 'gold'))
    for q in ('power', 'hat', 'neck', 'backs', 'around', 'front', 'off_', 'wpn'):
        if k.get(q): k[q] = staticmethod(k[q])
    i = 'hero_mag_' + i; ALL.append(type(i, (Wiz,), dict(id=i, name=name, tier=tier, look=look, **k))); CRIT[i] = (crit, 4 if crit not in (pound,) else 5)

# ================================================================== пространство
sp = dict(robe_='purp', lap='dusk', trim='silver', cape_='dusk', smear='viol')
def hbroken(a, p, u):
    """навершие Манипулятора: серебряное кольцо, внутри висит расколотый камень, и осколки ходят сами по себе"""
    q = p.sway; a.E('silver', 0, -34, 9, 9, vol=1); a.E('dusk', 0, -34, 7, 7, vol=0, ink=False, lift=-1); a.E('viol', 0, -34, 3, 3, vol=0, ink=False, lift=2)
    for (x, y), pts in zip(((-3 - q, -36 - q), (3.4 + q, -36.6), (0, -29 + q)), ((-3, -2, 1, -4, 2, 1, -1, 3), (-2, -3, 3, -2, 2, 3, -2, 2), (-4, -1, 3, -2, 2, 3, -1, 3))): a.P('hstone', *[v + (x if i % 2 == 0 else y) for i, v in enumerate(pts)], vol=1)
def hatcut(a, p, u):
    """шляпа, разрезанная пополам: верхушка висит над тульей со сдвигом, в разрезе светится чужое пространство"""
    s = p.sway; y = -4.4 - s
    a.S('black', 12, 18.4, 20, 12, 31, 10.6, 42, 11.8, 51.6, 17.4, 43.6, 20, 31, 18, 19.4, 20.6, vol=3); a.l('silver', 3, 1.6, 13.6, 18.8, 20, 19.8, 31, 17.4, 43.6, 19.2, 50, 17.4)
    a.P('black', 20.6, 13.6, 22.4, 4.4, 31, 3, 39.6, 4.4, 42, 13.4, 31, 11.4, vol=3); a.P('silver', 20.8, 13, 21.4, 9.4, 31, 7.6, 41, 9.2, 41.8, 12.8, 31, 10.8, vol=1); a.gem('viol', 31, 9.6, 2)
    a.E('viol', 31, 4, 8, 1.8, vol=0, ink=False, lift=1); a.E('white', 31, 4, 4, .8, vol=0, ink=False)
    a.S('black', 26, y + 5, 28, y - 3, 33, y - 10, 41, y - 13 + s, 46, y - 9 + s, 42, y - 7, 40.6, y - 1, 42, y + 4.6, 34, y + 6.4, vol=3); a.E('viol', 34, y + 5.4, 7.4, 1.5, vol=0, ink=False, lift=1)
    for x, v in ((23, y + 3), (45, y + 8), (25.6, y - 5)): a.P('black', x - 1.4, v, x, v - 1.8, x + 1.6, v + .4, x, v + 1.6, vol=1)
add('prostranstvo', 'Манипулятор пространства', 1, 'Шляпу он разрезал пополам, и верхушка так и висит в воздухе. Чёрная мантия с серебром, а в кольце посоха расколотый камень, который не падает.', heave, **{**sp, 'robe_': 'black', 'lap': 'viol', 'cape_': 'purp'}, hair='grey', beard_=3, power=prock(), rw=(9.4, 12), cw=16.4, hat=hatcut, neck=nplate('silver', 'viol'), wpn=staff('black', 'silver', hbroken), off_=ofloat(trock('hstone', .9, 'viol')))
add('portaly', 'Мастер порталов', 2, 'Носит капюшон: в портале шляпу сдувает. Навершие посоха — маленький портал.', blinkhit, **{**sp, 'robe_': 'dusk', 'lap': 'purp', 'hood': 'purp'}, beard_=1, wpn=staff('black', 'silver', hportal('silver', 'viol')), off_=ofloat(tportal('viol', 7.4)))
add('vrata', 'Хозяин врат', 3, 'За спиной приоткрыты врата, на поясе ключи от них. Глаза светятся тем же светом, что и проход.', blinkhit, **{**sp, 'robe_': 'dusk', 'lap': 'viol', 'trim': 'gold', 'hood': 'dusk'}, beard_=1, glow='viol', neck=nplate('gold', 'viol'), backs=disc('gold', 'viol', 22, 18), wpn=staff('gold', 'dusk', hportal('gold', 'viol', 10)), off_=ochain('lemon', 9))
add('pov_prostranstva', 'Повелитель пространства', 4, 'Вокруг головы медленно вращается кусок ночного неба. Корона держится в воздухе и ничего не касается.', blinkhit, **{**sp, 'robe_': 'black', 'lap': 'viol', 'trim': 'gold', 'cape_': 'purp', 'cuff': 'viol'}, glow='viol', neck=npads('gold', 'viol', 1.1), backs=disc('viol', 'dusk', 27, 16), hat=circlet('gold', 'viol', FIVE), wpn=staff('gold', 'viol', horbc('viol', 'gold', 7.4, 'gold')), off_=ofloat(tportal('viol', 9)))
gl = dict(robe_='clay', lap='dusk', trim='dgold', cape_='brown', smear='viol', power=prock())
add('glyby', 'Повелитель глыб', 2, 'Рукава засучены, на плечах каменная крошка. Посох держит целый булыжник.', heave, **gl, beard_=1, hat=witch('dusk', 'dgold', None, 18, (10, 4)), wpn=staff('wood', 'leath', hrock('hstone', None, 1.1)), off_=ofloat(trock('hstone', 1.2)), neck=nrock('hstone'))
add('sotryasatel', 'Сотрясатель', 3, 'Камни кружат над ним и ждут, в кого лететь. Каменные наплечники треснули и светятся изнутри.', pound, **{**gl, 'robe_': 'dusk', 'lap': 'clay'}, beard_=1, glow='viol', neck=nrock('hstone', 'viol'), hat=rockcap('hstone', 'viol'), wpn=staff('wood', 'dgold', hrock('hstone', 'viol', 1.2)), around=orbit(trock('hstone', .7), 4), off_=ofloat(trock('hstone', 1.1, 'viol')))
add('rushitel_gor', 'Рушитель гор', 4, 'Над его головой висит вершина горы. Плащ тяжёлый от каменной пыли, в бороде застряли самоцветы.', pound, **{**gl, 'robe_': 'black', 'lap': 'purp', 'trim': 'gold', 'cape_': 'dusk'}, glow='viol', neck=nrock('hstone', 'viol'), hat=rockcap('hstone', 'viol'), backs=lambda a, p, u: (a.P('hstone', 6, 14, 14, -4, 21, 0, 31, -18 - p.sway, 40, -2, 48, -7, 56, 14, 44, 18, 31, 13, 18, 18, vol=4), a.P('white', 25, -9, 31, -18 - p.sway, 36, -8, 33, -6, 30, -9, 27, -5, vol=1)) and None, wpn=staff('hstone', 'gold', hrock('hstone', 'viol', 1.35)), off_=ofloat(trock('hstone', 1.3, 'viol')), front=lambda a, p, u: [a.gem(m, x, y, 1.5) for m, x, y in (('viol', 28, 40), ('aqua', 34, 42))] and None)
add('zemlya_hoz', 'Хозяин земли', 3, 'Двигает землю, как мебель. На посохе глиняный куб с рунами, плащ в зелёной траве по краю.', heave, **{**gl, 'cape_': 'moss', 'lap': 'moss', 'trim': 'moss', 'smear': 'lime'}, beard_=2, hood='clay', neck=nrock('clay', 'lime'), wpn=staff('wood', 'moss', lambda a, p, u: (a.P('clay', 0, -45, 9, -39, 9, -29, 0, -24, -9, -29, -9, -39, vol=1), a.P('clay', 0, -45, 9, -39, 0, -34, -9, -39, vol=0, ink=False, lift=1), a.l('lime', 3, 1.4, -5, -34, -5, -30, -2, -28), a.l('lime', 3, 1.4, 5, -35, 3, -31, 6, -29)) and None), off_=ofloat(trock('clay', 1.1, 'lime')))
add('tyagotenie', 'Владыка тяготения', 4, 'Рядом с ним всё клонится к нему: полы плаща, камни, сам свет. В посохе чёрная звезда в золотом кольце.', pound, **{**sp, 'robe_': 'black', 'lap': 'purp', 'trim': 'gold', 'cape_': 'black', 'power': pswirl('viol')}, beard_=3, glow='viol', neck=nplate('gold', 'viol'), hat=SEQ(bangs('white'), circlet('gold', 'viol', THREE)), backs=halo('gold', 23, 16, 0, 2), around=orbit(trock('hstone', .6, 'viol'), 5, 30, 6, 30, -1), wpn=staff('gold', 'black', horbc('black', 'gold', 7.6, 'viol')), off_=ofloat(torb('black', 6.4)))
ok = dict(robe_='grey', lap='dusk', trim='silver', cape_='black', smear='steel', power=pswirl('silver'))
add('skovyvayushchiy', 'Сковывающий', 3, 'Весь обмотан цепями, и каждая слушается его руки. Кольцо на посохе — кандалы для великана.', whirl, **ok, beard_=1, hood='black', neck=lambda a, p, u: [chain(a, x0, 33, x1, 46, 'silver') for x0, x1 in ((20, 41), (42, 21))] and None, wpn=staff('black', 'silver', hchain('silver', 'viol')), off_=ochain('silver'))
add('okovy', 'Владыка оков', 4, 'Железная маска закрывает глаза: оковы он чувствует на расстоянии. Цепи висят за спиной, как крылья.', whirl, **{**ok, 'robe_': 'black', 'lap': 'wine', 'trim': 'gold'}, neck=npads('hiron', 'gold', 1.15), hat=SEQ(lambda a, p, u: a.P('hiron', 19, 19, 31, 17, 44, 19, 43, 27, 34, 27, 31, 25, 28, 27, 20, 26, vol=2) and [a.l('viol', 3, 1.8, x, 23, x + 4, 23) for x in (24.6, 35.4)] and None, circlet('hiron', 'viol', FIVE)), backs=lambda a, p, u: [chain(a, 31 + k * 6, 30, 31 + k * x, y + p.sway * k, 'silver') or ring(a, 31 + k * x, y + p.sway * k, 3.4, 3.4, 'silver', 3, 2.4) for k in (-1, 1) for x, y in ((26, 2), (30, 14), (29, 27))] and None, wpn=staff('hiron', 'gold', hchain('gold', 'viol')), off_=ochain('gold'))

# ================================================================== стихии
add('stikhii', 'Искатель стихий', 1, 'Ещё не выбрал, какой стихии служить: в посохе по очереди загораются вода, земля и время.', heave, robe_='emer', lap='navy', trim='gold', cape_='green', smear='aqua', power=pswirl('aqua'), hat=witch('emer', 'gold', 'aqua'), wpn=lambda a, p, u: (rod(a, 24, 18, 'wood', 3.6, (-12, 6), 'gold'), [a.E(m, x, y, 3.6, 3.6, vol=2) for m, x, y in (('sea', -5.4, -30), ('clay', 5.4, -30), ('chrono', 0, -38))], a.S('gold', -2, -20, 2, -20, 3, -27, 0, -30, -3, -27, vol=1)) and None, off_=obook('green', 'gold'))
va = dict(robe_='sea', lap='white', trim='aqua', cape_='navy', smear='aqua', power=pwave())
add('voda', 'Водяной маг', 2, 'Мантия стекает на землю волной, над ладонью висит капля, которая не падает.', whirl, **va, hat=witch('sea', 'aqua', None, 22, (15, 9)), wpn=staff('wood', 'aqua', hwave()), off_=ofloat(tdrop()))
add('lyod', 'Маг льда', 3, 'Меховой ворот в инее, борода смёрзлась. Посох растит на конце сосульки.', heave, **{**va, 'robe_': 'ice', 'lap': 'navy', 'trim': 'white', 'smear': 'ice'}, neck=nfur('white'), hood='navy', wpn=staff('white', 'ice', hice()), off_=ofloat(tice(), 9)); 
ALL[-1].power = staticmethod(pice())
add('zima', 'Повелитель вечной зимы', 4, 'Ледяная корона растёт прямо из головы. За ним идёт метель, и глаза у него белые.', pound, **{**va, 'robe_': 'white', 'lap': 'ice', 'trim': 'ice', 'cape_': 'ice', 'smear': 'ice', 'power': pice()}, glow='ice', neck=nfur('white'), hat=circlet('frost', 'ice', ((-2.3, 9), (-1.2, 13), (0, 19), (1.2, 13), (2.3, 9))), backs=lambda a, p, u: [a.P('ice', 31 + x - 4, 38, 31 + x * 1.9, 36 - h, 31 + x + 4, 38, vol=2) for x, h in ((-12, 26), (12, 26), (-14, 12), (14, 12))] and None, around=lambda a, p, u: [a.star(31 + 31 * d(i * 51 + p.t * 51)[0], 30 + 30 * d(i * 51 + p.t * 51)[1], 'white', 1) for i in range(7)] and None, wpn=staff('frost', 'ice', hice('ice')), off_=ofloat(tice('frost'), 9))
add('prilivy', 'Маг приливов', 3, 'Лечит живой водой: она течёт у него по рукавам. Капюшон с жемчугом, на посохе раковина.', whirl, **{**va, 'robe_': 'pearl', 'lap': 'sea', 'trim': 'aqua', 'cape_': 'sea'}, hood='sea', neck=lambda a, p, u: [a.E('pearl', 31 + x, 36 + 3.6 - abs(x) * .3, 1.8, 1.8, vol=1) for x in (-10, -6, -2, 2, 6, 10)] and None, wpn=staff('white', 'aqua', lambda a, p, u: (a.S('pearl', 0, -22, -9, -28, -9, -37, 0, -43, 9, -37, 9, -28, vol=2), [a.l('dawnc', 2, 1.2, 0, -24, x, -39 + abs(x) * .4) for x in (-6, 0, 6)], a.E('aqua', 0, -25, 2.6, 2.6, vol=1)) and None), off_=ofloat(torb('sea', 6)))
def river(a, p, u):
    """водоворот Хозяина океана: вода ходит вокруг него кругом, за спиной встают два гребня и бегут один за другим, спереди вода низкая и не закрывает мантию"""
    t = p.t * math.tau; up = 1 + .35 * min(1.2, getattr(p, 'power', 0) or 0)
    def top(g):                                                # g — угол по кругу: sin > 0 перед ним
        z = (.5 + .5 * math.cos(2 * g + t)) ** 1.6; b = max(0, -math.sin(g)); return 2.6 + 1.6 * z + b ** .62 * (7 + 31 * z) * up, z
    def at(g, r=1.): return 31 + 31 * r * math.cos(g), 57.6 + 7.4 * r * math.sin(g)
    a.use('fxback'); a.E('sea', 31, 58, 31, 7.6, vol=0, lift=-1); a.E('sea', 31, 58, 26, 5.6, vol=0, ink=False)
    for front in (0, 1):
        a.use('fxfront' if front else 'fxback'); G0, G1 = (math.pi, 0) if front else (math.pi, math.tau); n = 22; hi, lo = [], []
        for i in range(n + 1):
            g = G0 + (G1 - G0) * i / n; x, y = at(g); h, z = top(g); hi.append((x - (0 if front else 5.5 * z * math.sin(math.pi * i / n)), y - h, z)); lo.append((x, y))
        a.P('sea', *[v for x, y, _ in hi for v in (x, y)], *[v for x, y in reversed(lo) for v in (x, y + 1.6)], vol=3)
        for i in range(1, n, 2):                               # струи внутри идут вверх и вбок
            (x, y, z), (x1, y1) = hi[i], lo[i]; k = ((p.t * 2 + i * .37) % 1); L = y1 - y; a.l('aqua' if i % 4 == 1 else 'sea', 3 if i % 4 == 1 else 1, 1.7, x1 + (x - x1) * k * .7, y1 - L * k * .7, x1 + (x - x1) * min(1, k * .7 + .34), y1 - L * min(1, k * .7 + .34))
        for i, (x, y, z) in enumerate(hi):
            if i % 2 == 0: r = (1.5 + .9 * z) if front else 1.7 + 2.3 * z * math.sin(math.pi * i / n); a.E('white', x, y, r, r * .85, vol=1)
        a.l('white', 4, 1.5, *[v for x, y, _ in hi for v in (x, y - .3)])
        for i in range(2, n, 3):                               # с гребня срываются капли
            x, y, z = hi[i]
            if z > .72 and not front: k = (p.t * 3 + i * .41) % 1; a.E('aqua', x - 3 - 5 * k, y - 3 - 7 * math.sin(k * math.pi), 1.5, 1.7, vol=0, ink=False, lift=1)
    a.use('fxfront'); [a.E('white', *at(g + t / 2, 1.04), 2.1, 1.3, vol=0, ink=False) for g in (.2, .75, 1.4, 2.05, 2.7, 3.3) if math.sin(g + t / 2) > 0]
def surf(a, p, u, k): p.power = max(getattr(p, 'power', 0) or 0, k)      # сила у него не отдельный знак: сам водоворот встаёт выше
def swirl(u):
    out = []
    for i in range(10): t = i / 10; w = math.sin(t * math.tau); k = dict(rig.rest(u)); k.update(pose='idle', f=i, t=t, sway=1.2 * w, bob=.6 + .6 * w, hand=(u.hand[0], u.hand[1] + .7 * math.sin(t * math.tau - .7)), off=(u.off[0], u.off[1] + 1.1 * math.sin(t * math.tau - 1)), blink=i == 7); out.append(k)
    return out
add('okean', 'Хозяин океана', 4, 'Борода из морской пены, корона из кораллов, в руке трезубец. Стоит посреди водоворота: гребни волн ходят вокруг него и никогда не падают.', whirl, still=swirl, **{**va, 'lap': 'gold', 'trim': 'gold', 'cape_': 'sea', 'power': surf}, hair='frost', glow='aqua', neck=npads('gold', 'aqua', 1.1), hat=SEQ(coral('red'), circlet('gold', 'aqua', THREE)), around=river, wpn=staff('gold', 'sea', htrident()), off_=ofloat(torb('sea', 7)))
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
def hstorm_(m='copper', w=6, h=20, r=3.6, curl=0):
    """навершие громовых магов: узкая оковка-бутон, в ней грозовой камень, и по нему всё время бьёт живая молния"""
    def f(a, p, u):
        t = int(p.t * 10) + p.f; hot = t % 3 != 2
        a.L(m, 4.4, 0, -20, 0, -23, vol=1)
        for k in (-1, 1): a.S(m, k * .6, -21, k * w, -26, k * (w + 1), -32, k * (w - 2.4), -22 - h, k * (w - 1.8), -32, k * (w - 3), -27, k * .6, -25, vol=1)
        a.P('volt', 0, -24 - h, r, -34, 0, -25, -r, -34, vol=2, lift=1 if hot else 0); a.l('white', 4, 1.2, -1, -38, -1.4, -33)
        if curl: [a.L(m, 2, k * (w + .6), -30, k * (w + 3.4), -33, k * (w + 2.4), -37, vol=1) for k in (-1, 1)]
        if hot: volt(a, zig((-1) ** t * (w - 2), -22 - h, (t % 3 - 1) * 4, -32 - h, 3, 3, t), 1.2); a.star((-1) ** t * (w + 3), -31 - t % 4 * 3, 'volt', 1)
    return f
def hstormspear(a, p, u):
    """копьё-громоотвод Громовержца: чернёный наконечник с серебряной кромкой, вокруг обвивается живая молния"""
    t = int(p.t * 10) + p.f
    a.P('hiron', 0, -53, 4.6, -40, 2.4, -27, 0, -24, -2.4, -27, -4.6, -40, vol=3); a.l('silver', 4, 1.4, -.6, -50, -3.4, -40, -1.8, -28); a.l('volt', 3, 1.6, 0, -46, 0, -30)
    for k in (-1, 1): a.S('silver', k * 1, -22, k * 6.6, -25, k * 8.4, -33, k * 5, -28.6, k * 1, -27, vol=1)
    a.L('copper', 4.6, 0, -23, 0, -20, vol=1); a.gem('volt', 0, -23.4, 2.2)
    volt(a, zig(-6 if t % 2 else 6, -26, 5 if t % 2 else -5, -49, 5, 4.4, t), 1.4)
def hcrook(a, p, u):
    """посох Зовущего грозу: корень, закрученный крюком, на цепочке висит грозовой камень и качается"""
    q = p.sway; t = int(p.t * 10) + p.f
    a.L('wood', 4.2, 0, -18, -1, -30, 1, -40, 7, -45, 12.6, -42, 13.4, -35.6, 10, -33, vol=2); a.L('wood', 2.2, -.4, -30, -6, -35, vol=1); a.L('wood', 2, 0, -24, 5, -28, vol=1); a.S('moss', -6, -35, -9, -38, -7, -40, -4.6, -37, vol=1)
    a.l('copper', 3, 1.2, 9.6, -33, 8 + q, -29); a.P('volt', 8 + q, -30, 11 + q, -25, 8 + q, -19, 5 + q, -25, vol=2, lift=1 if t % 4 == 1 else 0); a.l('white', 4, 1, 7.4 + q, -27.6, 7 + q, -24)
    if t % 4 in (1, 2): volt(a, zig(8 + q, -19, 8 + q + (3 if t % 2 else -3), -9, 3, 2.4, t), 1.1)
def stormhair(m='white', wild=2):
    """грива, которую треплет собственная гроза: пряди летят назад и вверх, на концах искрит"""
    def f(a, p, u):
        s = p.sway; t = int(p.t * 10) + p.f
        for i in range(wild): x, y = 20 - i * 1.4, 7 + i * 6; a.S(m, x + 6, y - 4, x - 4, y - 6 + s, x - 11 - i % 2 * 3, y - 9 + s * 2 + i * 2, x - 5, y - 1 + s, x + 3, y + 4, vol=2)
        a.S(m, 17, 21, 16.6, 10, 22, 3, 32, 0, 42, 3.4, 47, 12, 45.4, 22, 41, 14, 34, 11.4, 26, 12.4, 21, 16, vol=4); [a.l(m, 1, 1.1, 31 + x * .5, 11, 30 + x, 3 + abs(x) * .4) for x in (-9, -4, 1, 6, 11)]
        if t % 4 == 1: volt(a, zig(12, 4, 24, -4, 4, 2.4, t), 1.1)
    return f
def stormring(a, p, u):
    """за спиной кованое кольцо с пятью грозовыми камнями, и молния бежит по нему кругом"""
    y = 15 + p.sway * .6; r = 27; f_ = int(p.t * 10) + p.f; ring(a, 31, y, r, r, 'hiron', 1, 5.4); ring(a, 31, y, r, r, 'hiron', 3, 2.6); ring(a, 31, y, r - 3, r - 3, 'silver', 2, 1.1)
    A = lambda q, z=0: (31 + d(q)[0] * (r + z), y + d(q)[1] * (r + z))
    for i in range(3 if getattr(p, 'power', 0) else 1): q = (f_ * 36 + i * 120) % 360; volt(a, [v for j in range(7) for v in A(q + j * 12, (3.4, -2.6)[j % 2] if 0 < j < 6 else 0)], 1.9)
    for i, q in enumerate((-100, -50, 0, 50, 100)):
        x, z = A(q); u_, v_ = d(q); a.P('silver', x + u_ * 7, z + v_ * 7, x - v_ * 4.6, z + u_ * 4.6, x - u_ * 5, z - v_ * 5, x + v_ * 4.6, z - u_ * 4.6, vol=1); a.gem('volt', x, z, 2.6)
def puff(a, m, x, y, r, **o): a.E(m, x, y, r, r * .74, **o)
def cloudlet(a, p, u):
    """ручная тучка над ладонью: клубится, поливает и посверкивает"""
    t = p.t * math.tau
    for i, x in enumerate((-7, -2, 3, 8)): v = (p.t * 2 + i * .37) % 1; a.l('ice', 3, 1.2, x, 3 + 11 * v, x - 1, 6 + 11 * v)
    if int(p.t * 10) % 5 == 2 or getattr(p, 'power', 0): volt(a, zig(1, 3, -2, 17, 4, 2.6, p.f), 1.3)
    for i, (x, y, r) in enumerate(((-9, 0, 5), (9, 0, 5), (-4, -4, 6.4), (4, -5, 6.8), (0, 1, 7))): puff(a, 'gale', x + math.sin(t + i * 2), y + .7 * math.sin(t + i * 3), r, vol=3)
    puff(a, 'gale', -2 + math.sin(t), -6, 4, vol=1, ink=False, lift=1)
def horb_storm(a, p, u):
    """навершие Повелителя бури: узкие серебряные когти держат шар, в котором ходит буря; из шара вверх то и дело бьёт молния"""
    t = p.t * math.tau; f_ = int(p.t * 10) + p.f; hot = f_ % 5 in (1, 2, 3)
    a.S('silver', -2.4, -19, 2.4, -19, 6.6, -26, 7.6, -34, 5.4, -31, 0, -25, -5.4, -31, -7.6, -34, -6.6, -26, vol=1)
    a.E('gale', 0, -35, 6.4, 6.6, vol=2, lift=1 if hot else 0); a.S('volt', -4, -34 + math.sin(t), 0, -38, 4, -35 - math.sin(t), 1, -33.6, vol=0, ink=False, lift=hot * 1); volt(a, zig(-4.6, -37 + f_ % 3, 4.6, -34 - f_ % 3, 4, 2.6, f_), 1.2); a.E('white', -2.2, -38, 1.5, 1.2, vol=0, ink=False, lift=2)
    for k in (-1, 1): a.P('silver', k * 4.6, -30, k * 7.8, -36, k * 4.4, -43, k * 5.8, -36, vol=1)
    if hot: volt(a, zig(0, -41, (-3, 0, 4)[f_ % 3], -56, 4, 3.4, f_), 1.9)
def thunderhead(a, p, u):
    """грозовая гора за спиной: клубы растут, внутри вспыхивает, по бокам хлещет дождь. Упал хозяин — тучи тают"""
    f0 = min(1., abs(getattr(p, 'fall', 0) or 0) * 1.4)
    if f0 > .05: [puff(a, 'gale', x * (1 - .4 * f0) + 12 * f0, y + 8 * f0, r * (1 - f0), vol=3) for x, y, r in ((12, -9, 11), (50, -8, 11), (22, -17, 11), (41, -18, 11)) if f0 < .8]; return
    t = p.t * math.tau; f_ = int(p.t * 10) % 10; k = getattr(p, 'power', 0) or 0; hot = k or f_ in (3, 4, 8); W = lambda i, r=1.4: r * math.sin(t + i * 1.7)
    for i, x in enumerate((-6, 0, 6, 12, 50, 56, 62, 68)):
        for z in (0, .5): v = (p.t * 2 + i * .37 + z) % 1; y = 14 + 44 * v; a.l('ice', 3 if i % 2 else 2, 1.2, x - 2 * v, y, x - 2 * v - 1.4, y + 5)
    if hot: s = 1 if f_ == 8 else -1; volt(a, zig(31 + s * 27, 8, 31 + s * 34, 58, 7, 4, f_), 2.6); volt(a, zig(31 + s * 30, 30, 31 + s * 40, 42, 3, 2.4, f_), 1.4); a.star(31 + s * 34, 58, 'volt', 2)
    a.E('gale', 31, 2, 31, 17, vol=0, lift=-2); a.E('gale', 31, -6, 24, 16, vol=0, ink=False, lift=-2)
    for i, (x, y, r) in enumerate(((2, 2, 10), (60, 3, 10), (12, -9, 12), (50, -8, 12), (22, -19, 11), (41, -20, 12), (31, -27, 9))): puff(a, 'gale', x + W(i), y + W(i + 2, .9), r * 1.12, vol=4, lift=1 if hot and i % 2 else 0)
    for i, (x, y, r) in enumerate(((-4, 9, 8), (66, 10, 8), (8, 4, 9), (54, 5, 9), (19, -8, 9), (44, -8, 9), (31, -14, 10))): puff(a, 'gale', x + W(i + 4, 1.7), y + W(i, .8), r, vol=3, ink=False, lift=(1 if hot and not i % 3 else 0) - 1)
    if hot: volt(a, zig(12, -4, 24, -16, 4, 3, f_), 1.4); volt(a, zig(52, -6, 40, -18, 4, 3, f_ + 1), 1.4)
def gusts(a, p, u):
    """низкие тучи ходят вокруг него кругом, как вода у Хозяина океана: дальние за спиной, ближние перед ногами"""
    f0 = min(1., abs(getattr(p, 'fall', 0) or 0) * 1.4); w = 32 - 14 * f0; t = p.t * math.tau; n = 11; up = 1 - .5 * f0 + .3 * min(1.2, getattr(p, 'power', 0) or 0); a.use('fxback'); a.E('gale', 31, 59, 31, 6.4, vol=0, lift=-1)
    l = sorted((math.sin(g), math.cos(g), i) for i in range(n) for g in ((i + p.t * 1) * math.tau / n,))
    for s, c, i in l:
        a.use('fxfront' if s > .1 else 'fxback'); q = .5 + .5 * math.cos(2 * math.atan2(s, c) + t); r = (4.4 + 2.6 * q) * (up if s <= .1 else .92); x, y = 31 + w * c, 57.6 + 6 * s - r * .5 - max(0, -s) * 7 * q
        puff(a, 'gale', x, y, r * 1.25, vol=2); puff(a, 'gale', x - 1, y - r * .4, r * .7, vol=1, ink=False, lift=1)
    a.use('fxfront'); f_ = int(p.t * 10) % 10
    if f_ in (1, 2, 6): s = -1 if f_ == 6 else 1; volt(a, zig(31 + s * 12, 61, 31 + s * 32, 58, 4, 2.4, f_), 1.2)
    a.use('fxback')
vo = dict(robe_='navy', lap='gale', trim='copper', cape_='gale', smear='volt', power=pvolt)
add('zemlya', 'Маг молнии', 2, 'Синяя шляпа в медной оковке, а в посохе заперт осколок грозы. Камень в нём не гаснет, на ладони сидит шаровая молния.', bolthand, **vo, hat=witch('navy', 'copper', 'volt', 24, (12, 6)), wpn=staff('wood', 'copper', hstorm_()), off_=ofloat(tball(4.6)))
add('kamen', 'Громовержец', 3, 'Седую гриву треплет его же гроза, рукава прожжены. Вместо посоха чёрное копьё-громоотвод, и молния ходит вокруг него.', bolthand, **{**vo, 'robe_': 'gale', 'lap': 'navy', 'cape_': 'navy', 'trim': 'silver', 'glove': 'copper'}, beard_=1, glow='volt', neck=npads('copper', 'volt', 1.05), hat=SEQ(stormhair('white'), circlet('copper', 'volt')), wpn=staff('black', 'copper', hstormspear), off_=ofloat(tball(5)))
add('zemletryaseniya', 'Владыка молний', 4, 'За спиной кованое кольцо с грозовыми камнями, и молния бежит по нему кругом. Глаз не видно за светом.', bolthand, still=swirl, **{**vo, 'robe_': 'black', 'lap': 'volt', 'trim': 'silver', 'cape_': 'navy', 'hair': 'frost'}, beard_=2, glow='volt', neck=npads('hiron', 'volt', 1.15), hat=SEQ(stormhair('frost', 0), circlet('silver', 'volt', FIVE)), backs=stormring, wpn=staff('hiron', 'silver', hstorm_('silver', 7, 22, 4.4, 1)), off_=ofloat(tball(6)))
add('golemy', 'Зовущий грозу', 3, 'Носит с собой ручную тучку: она ходит за его ладонью и поливает кого скажут. На кривом посохе качается грозовой камень.', heave, still=swirl, **{**vo, 'robe_': 'dusk', 'lap': 'gale', 'cape_': 'gale'}, beard_=2, hair='grey', hood='gale', neck=nfur('gale'), wpn=staff('wood', 'copper', hcrook), off_=ofloat(cloudlet, 20))
add('khran_gor', 'Повелитель бури', 4, 'За спиной у него стоит грозовая гора, у ног ходят кругом низкие тучи. Где он поднял посох, там темнеет небо.', skycall, still=swirl, **{**vo, 'robe_': 'black', 'lap': 'gale', 'trim': 'silver', 'cape_': 'dusk', 'hair': 'frost'}, beard_=2, glow='volt', neck=npads('silver', 'volt', 1.1), hat=SEQ(circlet('silver', 'volt', FIVE)), backs=thunderhead, around=gusts, wpn=staff('silver', 'volt', horb_storm), off_=ofloat(tball(5.4)))

# ================================================================== тьма
tm = dict(robe_='black', lap='wine', trim='dgold', cape_='wine', smear='ruby', power=pblood, hair='coal')
add('chernoknizhnik', 'Чернокнижник', 1, 'Сменил белую бороду на чёрную и книгу звёзд на книгу долгов. Каждая страница подписана кровью.', pact, **tm, beard_=3, hood='black', wpn=staff('black', 'dgold', hgem('ruby', 'dgold')), off_=obook('black', 'dgold', 'ruby'))
du = dict(robe_='dusk', lap='black', trim='soul', cape_='black', smear='soul', power=psoul(), hair='grey', rag=True)
add('zhnets', 'Жнец душ', 2, 'Посох заточен в косу. Вокруг неё вьётся первая собранная душа.', whirl, **du, beard_=3, hood='dusk', wpn=staff('black', 'soul', hscythe()), off_=ofloat(tsoul(.72)))
add('provodnik', 'Проводник мёртвых', 3, 'Идёт впереди мёртвых с фонарём. Лицо бледное, на груди монеты за перевоз.', heave, **{**du, 'trim': 'dgold', 'skin': 'linen'}, beard_=0, hood='black', glow='soul', neck=lambda a, p, u: [a.coin(31 + x, 38 - abs(x) * .3, 2) for x in (-8, -3, 3, 8)] and None, wpn=staff('wood', 'dgold', lambda a, p, u: (a.L('hiron', 2.6, 0, -24, 0, -44, 9, -44, vol=1), a.P('hiron', 4, -40, 14, -40, 15, -28, 3, -28, vol=1), a.P('soul', 5.6, -38, 12.4, -38, 13, -30, 5, -30, vol=0, ink=False, lift=1), a.E('white', 9, -33, 1.6, 2.2, vol=0, ink=False)) and None), off_=ofloat(tflame('soul', .8), 8))
add('tot_svet', 'Хозяин того света', 4, 'За плечами открыта дверь на тот свет, оттуда тянутся руки. Корона из костей, душа врага ждёт приказа.', heave, **{**du, 'robe_': 'black', 'lap': 'soul', 'trim': 'soul', 'skin': 'linen'}, beard_=3, glow='soul', neck=nspikes(), hat=SEQ(bangs('grey'), circlet('bone', 'soul', FIVE)), backs=SEQ(disc('soul', 'black', 26, 16), lambda a, p, u: [a.L('soul', 2.2, 31 + x, 16 + y, 31 + x * 1.7, 14 + y * 1.6 + p.sway * k, vol=0) for x, y, k in ((-13, -9, 1), (13, -8, -1), (-15, 3, 1), (15, 4, -1), (4, -15, 1))] and None), wpn=staff('bone', 'soul', hskull('bone', 'soul', True)), off_=ofloat(tsoul(.95)))
add('poglotitel', 'Поглотитель душ', 3, 'Души сидят у него под рёбрами и светят сквозь мантию. Рот не закрывается: он всё ещё голоден.', whirl, **du, beard_=0, glow='soul', skin='mist', hat=SEQ(bangs('coal'), horned('black', .8, 1, 13, 12)), neck=nspikes('black'), front=lambda a, p, u: [a.E('soul', x, y, 2.6, 2.6, vol=0, ink=False, lift=1) for x, y in ((26, 41), (31, 43.4), (36, 41))] and None, wpn=staff('black', 'soul', hscythe('hiron', 'soul')), off_=ofloat(tsoul(.72)))
add('sosud_bezdny', 'Сосуд бездны', 4, 'Внутри него уже ничего своего не осталось, только бездна и чужие голоса. Лицо — провал с двумя огнями.', pound, **{**du, 'robe_': 'black', 'trim': 'soul', 'skin': 'black'}, beard_=0, glow='soul', hood='black', neck=npads('hiron', 'soul', 1.15), hat=horned('black', 1.2, 1, 14, 9), backs=lambda a, p, u: flames(a, 31, 60, 3.3, 'soul', p.t, 7), around=orbit(tsoul(.55), 5, 31, 8, 30), wpn=staff('black', 'soul', horbc('soul', 'black', 8)), off_=ofloat(tflame('soul', 1.1), 8), front=lambda a, p, u: (a.E(K, 31, 41, 5, 5, vol=0, ink=False), ring(a, 31, 41, 5, 5, 'soul', 3, 1.8), a.E('white', 31, 41, 1.6, 1.6, vol=0, ink=False)) and None)
pr = dict(robe_='plum', lap='black', trim='dgold', cape_='black', smear='ruby', power=pblood, hair='coal')
add('proklyatiya', 'Мастер проклятий', 2, 'Пишет имена врагов на чёрных лентах. Лент на посохе уже много.', pact, **pr, beard_=3, hat=witch('black', 'plum', 'ruby', 25, (-10, 6), 19), wpn=SEQ(staff('black', 'dgold', heye('ruby', 'plum')), lambda a, p, u: [a.S('black', k * 2, -22, k * 6 + p.sway, -14, k * 4 + p.sway * 2, -5, k * 1.6, -14, vol=0) for k in (-1, 1)] and None), off_=ofloat(lambda a, p, u: (a.E('black', 0, 0, 7, 7, vol=1), a.l('ruby', 3, 2, -3, -3, 3, 3), a.l('ruby', 3, 2, 3, -3, -3, 3)) and None))
add('lom_volya', 'Ломающий волю', 3, 'Ворует чужую силу: чёрная метка на ладони наливается красным. Половину лица закрывает маска.', pact, **{**pr, 'robe_': 'black', 'lap': 'blood', 'trim': 'blood'}, beard_=3, glow='ruby', hood='blood', hat=lambda a, p, u: (a.S('bone', 33, 18, 44, 20, 44, 28, 39, 33.6, 33.4, 31, vol=2), a.E(K, 39, 24.6, 2.4, 2.6, vol=0, ink=False), a.tone('ruby', 4, 38.6, 24)) and None, neck=nplate('black', 'ruby'), wpn=staff('black', 'blood', heye('ruby', 'black')), off_=ofloat(lambda a, p, u: (a.E('black', 0, 0, 7.6, 7.6, vol=1), a.E('ruby', 0, 0, 3.6 + p.sway * .5, 3.6 + p.sway * .5, vol=1, ink=False)) and None))
add('pov_voli', 'Повелитель воли', 4, 'Держит чужие жизни на красных нитях. Мантия цвета запёкшейся крови, корона из шипов, сделка уже подписана.', pact, **{**pr, 'robe_': 'blood', 'lap': 'black', 'trim': 'gold', 'cape_': 'blood'}, beard_=3, glow='ruby', neck=SEQ(nspikes('black'), nplate('gold', 'ruby')), hat=SEQ(bangs('coal'), circlet('black', 'ruby', FIVE)), backs=halo('blood', 23, 15, 12, 2), wpn=staff('black', 'gold', heye('ruby', 'gold')), off=(5, 26), off_=marionette)
de = dict(robe_='wrath', lap='black', trim='dgold', cape_='black', smear='flame', power=pfire(), hair='coal')
add('sosud_demona', 'Сосуд демона', 3, 'Демон сидит внутри и примеряет его тело: одна рука уже чужая, рога режутся сквозь волосы.', heave, **{**de, 'robe_': 'black', 'lap': 'wrath'}, beard_=3, glow='flame', glove='wrath', hat=SEQ(bangs('coal'), horned('wrath', .7, 1, 12, 10)), neck=nplate('dgold', 'ruby'), wpn=staff('black', 'dgold', hclaw()), off_=ofloat(tflame('flame', .9), 7))
add('voploshchenie', 'Воплощение тьмы', 4, 'Человека больше нет. Красная кожа, большие рога, перепончатые крылья, в когтях горит ад.', heave, **{**de, 'robe_': 'black', 'trim': 'flame', 'skin': 'wrath', 'sleeve': 'wrath', 'cuff': 'black', 'glove': 'wrath'}, beard_=3, glow='flame', hat=SEQ(bangs('coal'), horned('bone', 1.3, 1, 12, 9)), neck=nspikes('black'), backs=wings('wrath', 1.05, 34, 'bat'), front=lambda a, p, u: (fire.fire(a, 31, 64, 58, 27, p.t, 'flame', 4, arch=.35, cup=True), fire.fire(a, 31, 63, 34, 13, p.t + .4, 'flame', 7, arch=.5, cup=True)) and None, wpn=staff('black', 'flame', hclaw('black', 'flame')), off_=ofloat(tflame('flame', 1.2), 7))
def lushwings(a, p, u):
    """крылья истинного облика: четыре пальца, рваная перепонка с огнём по краю, взмах вместе с дыханием"""
    for k in (-1, 1):
        with a.at(31 + k * 9, 33, k * p.sway * 3, k, 1):
            a.P('wrath', 0, 6, 4, -12, 13, -31, 25, -40, 28, -29, 41, -31, 38, -19, 47, -13, 39, -5, 43, 6, 32, 4, 31, 15, 22, 8, 17, 17, 10, 8, vol=3)
            a.P('blood', 6, 2, 12, -22, 22, -30, 25, -20, 34, -20, 32, -10, 37, -6, 29, -1, 29, 7, 20, 3, 13, 9, vol=2, ink=False)
            for x, y in ((25, -40), (41, -31), (47, -13), (43, 6), (31, 15)): a.L('black', 2.6, 8, -16, (8 + x) / 2 + 1, (y - 16) / 2 - 3, x, y, vol=1)
            a.L('black', 4.4, 0, 4, 4, -6, 8, -16, vol=1); a.E('black', 8, -16, 3.2, 3.2, vol=1); a.P('bone', 5, -17, 6, -27, 10, -18, vol=1); [a.P('bone', x - 1.6, y + 1, x + 1.6, y + 1, x + 1.4, y - 6, vol=1) for x, y in ((25, -40), (41, -31), (47, -13))]
def trident(a, p, u):
    a.L('black', 3.8, 0, 22, 0, -24, vol=1); [a.L('flame', 2.6, -2, y, 2, y - 1.6, vol=0) for y in (14, 2, -10)]; a.P('black', -2, 21, 2, 21, 0, 28, vol=1)
    [a.S('black', k * 1, -22, k * 7, -24, k * 10, -31, k * 8.4, -42, k * 6, -33, k * 3, -28, vol=1) for k in (-1, 1)]; a.P('black', -2.6, -22, 2.6, -22, 3, -36, 0, -49, -3, -36, vol=2); [a.l('flame', 3, 1.6, *q) for q in ((0, -45, 0, -28), (-8.4, -39, -8, -31), (8.4, -39, 8, -31))]; fire.fire(a, 0, -23, 13, 17, p.t, 'flame', 6, arch=.8, cup=True)
class Istinnyy(Wiz):
    """Истинный облик Воплощения тьмы. В списке героев его нет: в него превращаются умением"""
    id, name, tier, look = 'hero_mag_istinnyy', 'Истинный облик', 4, 'Демон во весь рост: крылья закрывают небо, грудь треснула и видно пекло, копыта прожигают землю.'
    size = 1.2; skin = sleeve = 'wrath'; glove = 'black'; cuff = 'gold'; aw = 11; smear = 'flame'; wlen = 28; sh = (45, 35); so = (17, 35); hand = (55, 41); off = (6, 43); fat = 14; power = staticmethod(pfire())
    def legs(self, a, p): from units import legs as l; l(a, p, 'wrath', 'black', 8, 10, 'gold')
    def back(self, a, p): lushwings(a, p, self); s = p.sway; a.L('wrath', 4, 30, 50, 12, 56 + s, 4, 50 + s, 1, 42 + s * 2, vol=2); a.P('black', 1, 45 + s * 2, -6, 40 + s * 2, 0, 30 + s * 2, 6, 40 + s * 2, vol=1)
    def body(self, a, p):
        a.S('wrath', 11, 34, 20, 27, 31, 29, 42, 27, 51, 34, 46, 44, 40, 51, 22, 51, 16, 44, vol=4)
        [a.S('wrath', 31 + k * 1.4, 32, 31 + k * 11, 30.6, 31 + k * 15, 35, 31 + k * 9, 40.6, 31 + k * 1.4, 39.4, vol=3) for k in (-1, 1)]; [a.S('wrath', 31 + k * 1.2, y, 31 + k * 6.6, y, 31 + k * 6, y + 3.4, 31 + k * 1.2, y + 3.6, vol=1) for k in (-1, 1) for y in (41.4, 45.4)]
        g = 3 + (p.t * 6 % 2 > 1); a.l('flame', 3, 2.4, 31, 30, 29, 34, 33, 37, 30, 41, 32, 46); a.l('glow', g, 1.1, 31, 31, 29.6, 34, 32.4, 37, 30.6, 41); [a.l('flame', 3, 1.5, *q) for q in ((29, 34, 23, 33, 20, 36), (33, 37, 39, 36, 43, 38), (30, 41, 25, 43))]
        a.P('black', 19, 49, 43, 49, 45 + p.sway, 58, 38 + p.sway, 55, 31 + p.sway, 60, 24 + p.sway, 55, 17 + p.sway, 58, vol=2); belt(a, 49, 13, 'black', 'gold', 4); smallskull_(a, 31, 49)
        [(a.S('black', 31 + k * 12, 33, 31 + k * 15, 26, 31 + k * 22, 26, 31 + k * 25, 34, 31 + k * 18, 37, vol=3), [a.P('bone', 31 + k * x - 2, 28, 31 + k * x + 2, 28, 31 + k * (x + 2), 18 + q, vol=1) for x, q in ((15.6, 0), (21, 3))]) for k in (-1, 1)]
        fire.fire(a, 31, 64, 62, 17, p.t, 'flame', 4, arch=.35, cup=True)
    def head(self, a, p):
        m = 3 if p.mouth else 0
        for k in (-1, 1): a.S('black', 31 + k * 9, 15, 31 + k * 17, 13, 31 + k * 25, 5, 31 + k * 25, -6, 31 + k * 19, -16, 31 + k * 19.6, -5, 31 + k * 15, 2, 31 + k * 7, 7, vol=3); [a.l('flame', 3, 1.5, 31 + k * x, y, 31 + k * (x + 1.6), y + 5) for x, y in ((15, 5), (19.6, 0))]; a.P('wrath', 31 + k * 13, 19, 31 + k * 23, 14, 31 + k * 14, 26, vol=1)
        # голова зверя, а не человека: рогатый костяной гребень вместо лысины, тяжёлые брови, морда с ноздрями, клыки снизу и сверху
        a.S('wrath', 17.6, 19, 21, 11, 31, 8, 41, 11, 44.4, 19, 42.6, 27, 39.6, 33, 37, 38 + m, 25, 38 + m, 22.4, 33, 19.4, 27, vol=4)
        a.P('black', 16.6, 19.4, 17.4, 9, 22, 3.6, 23.4, -3, 27, 1.4, 31, -8, 35, 1.4, 38.6, -3, 40, 3.6, 44.6, 9, 45.4, 19.4, 39.4, 14.4, 35.6, 14.6, 31, 21, 26.4, 14.6, 22.6, 14.4, vol=3)
        a.l('flame', 3, 1.4, 31, -2, 31, 12); [a.l('black', 4, 1.2, 31 + k * 5, 4, 31 + k * 6, 11) for k in (-1, 1)]
        a.P('black', 18.4, 16, 29.6, 21.6, 28.8, 24, 18.4, 19.4, vol=1); a.P('black', 43.6, 16, 32.4, 21.6, 33.2, 24, 43.6, 19.4, vol=1)
        [(a.P('flame', 31 - k * 10.4, 20.4, 31 - k * 3.6, 23.8, 31 - k * 5, 26, 31 - k * 9.6, 24.6, vol=0, lift=1), a.tone(K, 0, 31 - k * 6.4, 24)) for k in (-1, 1)] if not (p.blink or p.hurt) else None
        a.P('wrath', 29.4, 22.4, 32.6, 22.4, 35.4, 27, 33, 28.4, 29, 28.4, 26.6, 27, vol=0, ink=False); a.l('wrath', 0, 1.1, 26.8, 27.4, 29, 29, 33, 29, 35.2, 27.4); [a.S(K, 31 + k * 1.9 - .8, 25.6, 31 + k * 1.9 + .8, 25.4, 31 + k * 2.4, 27.4, 31 + k * 1.2, 27.2, vol=0, ink=False) for k in (-1, 1)]
        # пасть: чёрный зев, в глубине тлеет горло, внизу язык, ровные зубы сверху и снизу
        a.P(K, 21.6, 28.8, 26, 30, 36, 30, 40.4, 28.8, 38.6, 35 + m, 34, 37 + m, 28, 37 + m, 23.4, 35 + m, vol=0, ink=False)
        a.S('blood', 26.4, 36 + m, 28, 33.6 + m * .6, 31, 34.4 + m * .6, 34, 33.6 + m * .6, 35.6, 36 + m, 31, 37 + m, vol=1, ink=False)
        if m: a.E('flame', 31, 33.4, 2.6, 1.3, vol=0, ink=False); a.tone('flame', 4, 31, 33)
        [a.P('bone', x - 1.5, 29.8, x + 1.5, 29.8, x, 29.8 + h, vol=0, ink=False) for x, h in ((24.6, 2.6), (27.8, 3.2), (31, 2.4), (34.2, 3.2), (37.4, 2.6))]
        [a.P('bone', x - 1.2, 36.8 + m, x + 1.2, 36.8 + m, x, 34.8 + m, vol=0, ink=False) for x in (27.6, 34.4)]
        [a.P('bone', 31 + k * 8.6 - 2, 36.4 + m, 31 + k * 8.6 + 2, 35.6 + m, 31 + k * 9.8, 26 + m * .6, vol=1) for k in (-1, 1)]
        a.P('black', 28.4, 38 + m, 33.6, 38 + m, 31 + p.sway * .5, 44 + m, vol=1)
    def headfire(self, a, p, k=1): fire.fire(a, 31, 6, 27, 24 * k, p.t, 'flame', 9, arch=.7, cup=True) if k > .2 else None
    def offhand(self, a, p): self.palm(a); [a.P('bone', x - 1.3, 3, x + 1.3, 3, x, 8, vol=0) for x in (-3, 0, 3)]; fire.fire(a, 0, -1, 17, 22, p.t + .3, 'flame', 2, arch=.8, cup=True)
    def weapon(self, a, p): trident(a, p, self)
def smallskull_(a, x, y): a.S('bone', x - 4, y - 3, x, y - 4.6, x + 4, y - 3, x + 3, y + 1.6, x + 1.6, y + 4, x - 1.6, y + 4, x - 3, y + 1.6, vol=2); [a.tone(K, 0, x + k * 1.8, y - .6) for k in (-1, 1)]
ALL.append(Istinnyy); CRIT['hero_mag_istinnyy'] = (heave, 4)
