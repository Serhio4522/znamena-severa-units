"""Ветка Лучника: 17 бойцов. Каждый нарисован отдельно: силуэт, оружие, стрела и умение свои."""
import math
import bows
from kit import d, M, INK
import units as mu
from units import legs, face, beard, lip, torso, skirt, belt, cape, pads, furcollar, pouch, fistshape, chain, crown, feather, burst, ring

K = INK


# ------------------------------------------------------------------ детали стрелков
def bow(a, p, L, D, mat='wood', w=3.4, rec=2, grip='leath', tip=None, string='linen', bend=0):
    """лук: L — длина плеча, D — глубина, rec — загиб рогов вперёд"""
    k = p.draw; L_ = L * (1 - .13 * k); D_ = D + 5.5 * k; hook = rec > 1; tl = L_ * (.875 if hook else 1)      # у загнутых рогов тетива держится под загибом, а не на кончике
    pts = []
    for i in range(-8, 9):
        t = i / 8; s = abs(t)
        pts += [t * L_, D_ * s ** 1.7 - (rec * max(0, s - .875) / .125 if hook else rec * max(0, s - .72) / .28) + (bend - 1.7 * k) * math.sin(s * math.pi)]
    ty = .8 * D_ + 1.8 if hook else D_ - rec; ny = p.u.bd + p.u.pull * k if p.hold else ty + p.vib
    a.l(K, 0, 2.2, -tl, ty, 0, ny); a.l(K, 0, 2.2, tl, ty, 0, ny)
    a.L(mat, w, *pts, vol=1)
    a.l(mat, 4, 1, *[v for i in range(3, 7) for v in (pts[2 * i], pts[2 * i + 1] - .6)])
    a.l(string, 3, 1, -tl, ty, 0, ny); a.l(string, 3, 1, tl, ty, 0, ny)
    a.L(grip, w + .8, -3.4, .2, 3.4, .2, vol=1)
    if tip:
        for s in (-1, 1): a.E(tip, s * L_, D_ - rec, 1.7, 1.7, vol=1)
    if p.nock:
        p.u.arrow(a, ny - p.u.alen, ny)
    return L_, D_


def shaft(a, y0, y1=None, L=22, mat='wood', head='steel', fl='white', fl2=None, big=1):
    """стрела: остриё в y0, хвост в y1; смотрит вперёд (-y)"""
    y1 = y0 + L if y1 is None else y1
    a.L(mat, 1.5 * big, 0, y0 + 3, 0, y1, vol=0)
    a.P(head, 0, y0 - 1.5 * big, 2.4 * big, y0 + 4 * big, 0, y0 + 3 * big, -2.4 * big, y0 + 4 * big, vol=0, lift=1)
    a.P(fl, 0, y1 - 6, 2.4 * big, y1 - 4, 2.4 * big, y1, 0, y1 - 1.4, -2.4 * big, y1, -2.4 * big, y1 - 4, vol=0)
    a.l(fl2 or fl, 1, 1, 0, y1 - 5, 0, y1 - 1)


def quiver(a, x, y, ang, mat='leath', trim='dgold', fl=('white', 'red', 'white'), s=1):
    with a.at(x, y, ang, s):
        for i, m in enumerate(fl):
            u = (i - (len(fl) - 1) / 2) * 3.4
            a.L('wood', 1.6, u, -6, u * 1.3, -12, vol=0)
            a.P(m, u * 1.3 - 2, -17, u * 1.3, -18.6, u * 1.3 + 2, -17, u * 1.3 + 1.8, -11, u * 1.3 - 1.8, -11, vol=1)
        a.P(mat, -5, -9, 5, -9, 4, 13, -4, 13, vol=2)
        a.R(trim, -5.4, -9.4, 10.8, 3, vol=1); a.l(trim, 3, 1.4, -4, 9, 4, 9)


def xbow(a, p, W=13, back=9, fore=17, mat='wood', prod='steel', w=3.6, trim='dgold', scope=None):
    """арбалет: дуга впереди, приклад к плечу"""
    k = p.draw; y = -fore; W_ = W * (1 - .08 * k); D = 3 + 3 * k
    a.L(mat, 4.4, 0, back, 0, y, vol=2); a.P(mat, -2.6, back - 4, 2.6, back - 4, 3.8, back + 4, -2, back + 4, vol=2)
    a.l('black', 1, 1.2, 0, 3, 0, y + 1)
    sy = y + D + (9 * k if k else p.vib * .5)
    a.l(K, 0, 2, -W_, y + D, 0, sy); a.l(K, 0, 2, W_, y + D, 0, sy)
    pts = []
    for i in range(-6, 7):
        t = i / 6; pts += [t * W_, y + D * abs(t) ** 1.6]
    a.L(prod, w, *pts, vol=1)
    a.l('linen', 4, 1, -W_, y + D, 0, sy); a.l('linen', 4, 1, W_, y + D, 0, sy)
    a.L('steel', 1.8, -2, y - 4, 2, y - 4, vol=0)
    if p.bolt: p.u.arrow(a, y - 5, y + D + 9)
    a.R(trim, -2.8, y + 1, 5.6, 2.6, vol=1); a.R(trim, -2.6, 1.5, 5.2, 2.2, vol=1)
    if scope:
        a.L('black', 3.4, -3.6, 1, -3.6, -9, vol=1); a.R('gold', -5.8, -11, 4.4, 2.4, vol=1); a.E(scope, -3.6, -12, 2, 1.6, vol=1)


def hoodback(a, mat, tail=True, trim=None):
    a.S(mat, 13, 34, 13, 20, 19, 10, 29, 6, 39, 9, 44, 18, 44, 30, 39, 36, 22, 37, vol=3)
    if tail: a.S(mat, 19, 11, 11, 9, 5, 13, 9, 17, 16, 18, vol=1)
    a.S(K, 20, 27, 25, 18, 35, 15, 42, 20, 43, 29, 37, 35, 26, 35, vol=0, ink=False)
    if trim: a.l(trim, 3, 1.6, 17, 31, 18, 21, 24, 13, 34, 10.5, 42, 17)


def scarf(a, mat, y=34):
    a.S(mat, 19, y, 25, y - 3, 37, y - 3, 42, y, 37, y + 4, 31, y + 5, 24, y + 4, vol=2)


def mask(a, mat, y=27):
    a.S(mat, 21, y, 31, y + .6, 42, y - .6, 41, y + 5, 34, y + 8.5, 26, y + 7, vol=2)


def leaves(a, pts, mats=('green', 'lime')):
    for i, (x, y, q) in enumerate(pts):
        with a.at(x, y, q): a.S(mats[i % len(mats)], 0, 2, -2.6, -1, 0, -6, 2.6, -1, vol=1)


def vial(a, x, y, mat='lime', s=1, ang=0):
    with a.at(x, y, ang, s):
        a.R('wood', -1.2, -5.4, 2.4, 2, vol=0); a.S(mat, -1.6, -3, 1.6, -3, 3, 1, 1.8, 4, -1.8, 4, -3, 1, vol=1); a.tone('white', 4, -1.6, -1)


def paw(a, x, y, mat, s=1, t=3):
    with a.at(x, y, 0, s):
        a.flat(mat, t, -3, 0, 0, -2, 3, 0, 3, 3, -3, 3, sm=True)
        for u, v in ((-4, -2.5), (-1.6, -4.6), (1.6, -4.6), (4, -2.5)): a.flat(mat, t, u - 1, v - 1.3, u + 1, v - 1.3, u + 1, v + 1.3, u - 1, v + 1.3)


def drip(a, p, x, y, mat='lime'):
    t = (p.t * 2) % 1
    a.E(mat, x, y + 7 * t, 1.5 * (1 - t) + .5, 1.8 * (1 - t) + .6, ink=False, vol=0, lift=1)


def fly(a, p, u, ang=0, off=0):
    """стрела умения летит два кадра, на кадре LAND она уже в цели"""
    i = p.f - 5
    if 0 <= i < 2:
        m = u.muzzle + u.alen + 1; h, q = getattr(p, 'aim', (p.hand, p.wa)); L = (bows.tx(u) - h[0] - m) * .62
        with a.at(*h, q + ang), a.at(off, 0): u.arrow(a, -m - L * i)


# ------------------------------------------------------------------ база
class Archer(mu.Unit):
    kind = 'bow'; sk = 'shot'; tier = 0; far = (2,)
    hand = (54, 40); wa = 86; off = (13, 45); reach = 16; aw = 7
    bd = 8; pull = 16; alen = 30; muzzle = 4; rest_draw = 0; fore = 9
    smear = 'linen'; glove = 'skin'
    fl = 'white'; fl2 = 'red'; ahead = 'steel'; amat = 'wood'; abig = 1

    def hand_free(self, th): return (16, 33) if th < 150 else (15, 38)
    def wind(self, k): pass
    def arrow(self, a, y0, y1=None): shaft(a, y0, y1, self.alen, self.amat, self.ahead, self.fl, self.fl2, self.abig)

    def offhand(self, a, p):
        if p.pose in ('idle', 'walk') and self.kind == 'bow':          # стрела наготове
            with a.at(0, 0, 212): self.arrow(a, -13, 5)
        fistshape(a, self.glove)


class XBow(Archer):
    kind = 'xbow'; hand = (39, 46); wa = 56; rest_draw = 1; alen = 15; muzzle = 18; fore = 9
    def offhand(self, a, p): fistshape(a, self.glove, .95)


# ================================================================== тир 0
class Luchnik(Archer):
    id, name, tier, skill = 'luchnik', 'Лучник', 0, ''
    size = .87; sleeve = 'linen'; cuff = 'leath'; bd = 6; pull = 18
    look = 'Новобранец замка: холщовая рубаха, кожаная безрукавка, простой ясеневый лук.'

    def legs(self, a, p): legs(a, p, 'grey', 'leath', cuff='linen')
    def back(self, a, p): quiver(a, 14, 35, -20 + p.sway, fl=('white', 'linen'))

    def body(self, a, p):
        torso(a, 'linen', 10); skirt(a, p, 'brown', w=11, hem=53, waist=10)
        a.S('brown', 20, 33, 26, 32, 31, 38, 36, 32, 41, 33, 41, 47, 20, 47, vol=2)
        a.l('leath', 1, 2.4, 20, 34, 39, 46); belt(a, 46, 10.5, buckle='dgold')

    def head(self, a, p):
        a.S('hair', 18, 29, 18, 17, 26, 12, 37, 12, 42, 18, 41, 23, 24, 23, 23, 32, vol=2)
        face(a, p, brow='hair')
        a.S('hair', 20, 24, 23, 17, 40, 17, 35, 21, 30, 19, 26, 23, vol=1)
        a.S('leath', 17, 18, 19, 10, 29, 6, 39, 9, 42, 17, 30, 14.5, vol=2); a.S('leath', 15, 19, 29, 14, 43, 17, 42, 20, 29, 17.6, 16, 21.6, vol=1)
        a.l('leath', 4, 1, 22, 11, 30, 8.6)

    def weapon(self, a, p): bow(a, p, 18, 7, 'wood', 3, 1)

    def fx(self, a, p):                                              # просто меткий выстрел
        if 3 <= p.f <= 4: a.star(p.hand[0] + 6, p.hand[1] - 1, s=2 + p.f - 3)
        fly(a, p, self)


# ================================================================== арбалеты
class Arbaletchik(XBow):
    id, name, tier, skill = 'arbaletchik', 'Арбалетчик', 1, 'Бронебойный болт'
    size = .91; sleeve = 'blue'; cuff = 'leath'; glove = 'leath'; smear = 'ice'; fl = 'blue'; fl2 = 'navy'
    look = 'Стёганка замковой стражи, железная шапка, за плечом колчан с болтами. Арбалет пробивает броню.'

    def legs(self, a, p): legs(a, p, 'brown', 'leath', cuff='steel')
    def back(self, a, p): quiver(a, 13, 33, -24 + p.sway, 'leath', 'dgold', ('blue', 'white', 'blue'), 1.06)

    def body(self, a, p):
        torso(a, 'blue', 11); skirt(a, p, 'blue', w=13, hem=55, trim='steel')
        for x in (23, 28, 33, 38): a.l('blue', 1, 1, x, 35, x, 46)
        a.P('white', 26, 33, 36, 33, 35, 45, 27, 45, vol=1); a.l('red', 2, 2, 31, 34, 31, 44); a.l('red', 2, 2, 28, 38, 34, 38)
        belt(a, 46, 11); a.S('steel', 21, 33, 27, 31, 36, 31, 41, 33, 36, 36, 26, 36, vol=1)

    def head(self, a, p):
        a.S('grey', 17, 33, 17, 18, 42, 18, 42, 32, 36, 37, 24, 37, vol=2)
        face(a, p, brow='hair', evil=True)
        a.S('steel', 18, 18, 20, 9, 30, 5, 39, 8, 42, 17, 30, 15, vol=2); a.l('steel', 1, 1.2, 30, 6, 31, 14)
        a.S('steel', 12, 20, 30, 14, 47, 18, 45, 21, 30, 18.4, 14, 23, vol=1)

    def weapon(self, a, p): xbow(a, p, 12, 8, 15)

    def fx(self, a, p):
        if p.f <= 4: burst(a, *mz(p, 19), 4 + p.f, 'ice', 6, p.f * 15, 1.2)
        fly(a, p, self)
        if p.f in (5, 6): rings(a, p, 30 + 46 * (p.f - 5), 'ice')
        if p.f in (7, 8): burst(a, bows.tx(self) - 6, 34, 12, 'ice', 9, p.f * 20)


def mz(p, r):
    (hx, hy), q = getattr(p, 'aim', (p.hand, p.wa)); x, y = d(q); return hx + x * r, hy + y * r


def splash(p, u, i):
    """капли яда: вдоль полёта, а когда умение летит в любую сторону — вокруг цели"""
    if not getattr(p, 'cast', 0): return mz(p, 24 + i * 11)
    x, y = d(i * 45 + 20); r = 6 + 3 * (p.f - 6) + i % 2 * 4; return bows.tx(u) + x * r, 36 + y * r


def rings(a, p, r, mat, s=1):
    """кольца пробоя вокруг болта"""
    x, y = mz(p, r)
    with a.at(x, y, getattr(p, 'aim', (0, p.wa))[1] - 90): ring(a, 0, 0, 3 * s, 9 * s, mat, 4, 1.4); ring(a, -8, 0, 2 * s, 6 * s, mat, 3, 1.2)


# запас: щит снят с Тяжёлого арбалетчика по просьбе автора, пригодится другому бойцу
def pavise(a, s=1, mat='red', trim='steel', em='gold', mat2='white'):
    """павеза: ростовой щит с острым низом, поле поделено на красное и белое, посередине золотой орёл-ромб с умбоном: щит узнаётся даже за спиной"""
    with a.at(0, 0, 0, s):
        a.S(trim, -13, -16, -8, -19.4, 0, -21, 8, -19.4, 13, -16, 12.4, 6, 8, 16, 0, 23, -8, 16, -12.4, 6, vol=3)
        a.S(mat, -10.4, -14.6, -6, -17, 0, -18, 0, 19.4, -6.4, 14, -10, 5, vol=2, ink=False); a.S(mat2, 10.4, -14.6, 6, -17, 0, -18, 0, 19.4, 6.4, 14, 10, 5, vol=2, ink=False)
        a.l(trim, 1, 1.2, 0, -18, 0, 19)
        a.P(em, 0, -11, 7.6, -1.6, 0, 9, -7.6, -1.6, vol=2); a.E(trim, 0, -1.6, 3.6, 3.6, vol=2); a.tone('white', 4, -1, -2.6)
        for x, y in ((-9.6, -13.6), (9, -13.6), (-9, 5), (8.4, 5), (-.4, 18)): a.tone('white', 4, x, y)


class TyazhelyArbaletchik(XBow):
    id, name, tier, skill = 'tyazhely_arbaletchik', 'Тяжёлый арбалетчик', 2, 'Прицел с колена'
    size = .93; sleeve = 'steel'; cuff = 'gold'; glove = 'steel'; aw = 8; smear = 'ice'; fl = 'red'; fl2 = 'wine'; sk = 'kneel'; far = ()
    look = 'Кираса, железный шлем с золотым гребнем и плюмажем и воронёный подбородник. Тугой арбалет упирает в плечо, встаёт на колено и ждёт верного мига.'

    def legs(self, a, p): legs(a, p, 'steel', 'steel', wide=6, w=8, cuff='gold')

    def back(self, a, p):
        cape(a, p, 'red', 15, 50, trim='gold'); quiver(a, 12, 33, -24 + p.sway, 'leath', 'gold', ('red', 'white', 'red'), 1.12)

    def body(self, a, p):
        torso(a, 'steel', 12); skirt(a, p, 'blue', w=14, hem=55, trim='gold')
        a.S('steel', 20, 33, 30, 31, 41, 33, 41, 43, 31, 48, 20, 43, vol=3); a.l('steel', 1, 1.4, 31, 34, 31, 46); a.l('gold', 3, 1.4, 21, 43, 31, 47.6, 41, 43)
        belt(a, 48, 11.5, 'leath'); pads(a, 'steel', 'gold', 1.1)

    def head(self, a, p):
        a.S('grey', 13, 38, 15, 22, 24, 20, 40, 20, 44, 24, 45, 37, 38, 41, 22, 41, vol=2)          # кольчужный капюшон
        for y in range(25, 40, 3):
            for x in range(15 + y % 2 * 2, 21, 3): a.tone('grey', 4, x, y)
        a.S(K, 21, 19, 32, 18, 43, 19, 43, 28, 32, 30, 21, 28, vol=0, ink=False)
        face(a, p, brow='hair', evil=True)
        a.P('black', 20, 28.6, 27, 27.4, 35, 29, 43.5, 27.4, 44, 33, 40, 38, 35.4, 41, 27, 39, 21, 34.6, vol=2)  # воронёный подбородник
        a.L('steel', 1.8, 20.4, 28.4, 27, 27.6, 35, 29, 43.4, 27.6, vol=0); a.l('grey', 3, 1.2, 35, 30, 35, 40)
        for x in (25, 29, 39): a.l('grey', 4, 1, x, 32, x, 35)
        feather(a, 21, 9, -4, 'red', .82, p.sway)                                     # один плюмаж из трубки сзади
        a.S('steel', 17, 17, 18, 8, 24, 2, 31, .4, 38, 2.4, 43, 8, 44, 16, 31, 14, vol=4)      # железный купол
        a.l('steel', 1, 1.2, 23, 5, 22, 14); a.l('steel', 1, 1.2, 41, 6, 42, 14)
        a.P('gold', 30, -1, 35, 0, 37, 15, 33, 16, vol=1)                                       # гребень
        a.P('steel', 11, 20.4, 17, 14, 32, 15.4, 45, 13.6, 50.6, 18.4, 45, 20.6, 33, 18.4, 17, 21.8, vol=1)   # короткие кованые поля
        a.l('gold', 3, 1.4, 12, 20.4, 17, 21, 33, 17.8, 45, 19.8, 49.6, 18.2)
        for x, y in ((20, 16.4), (26, 16), (40, 15.6), (45, 15.6)): a.tone('gold', 3, x, y)
        a.E('gold', 21, 10, 2, 2, vol=1)

    def weapon(self, a, p): xbow(a, p, 14, 9, 17, 'leath', 'steel', 4.4, 'gold')

    def fx(self, a, p): sight(a, p)


def sight(a, p):
    """прицел с колена: перекрестие вдали сходится в точку, на острие болта загорается блик"""
    if not 2 <= p.f <= 8: return
    x, y = mz(p, 49); r = (0, 0, 11, 9.6, 8.4, 7.4, 6.6, 6.2, 6)[p.f]; q = 18 * (5 - min(5, p.f)); a.l('ruby', 3, 1, *mz(p, 25), x - r, y)
    for i in range(24):
        if i % 6 == 0: continue
        (u, v), (u1, v1) = d(q + i * 15), d(q + i * 15 + 15); a.l('gold', 3, 1.6, x + u * r, y + v * r, x + u1 * r, y + v1 * r)
    for i in range(4): u, v = d(q + i * 90); a.l('gold', 4, 1.6, x + u * (r - 3), y + v * (r - 3), x + u * (r + 4), y + v * (r + 4))
    if p.f >= 5: a.E('ruby', x, y, 2, 2, vol=0, ink=False)
    if p.f in (5, 6): a.star(*mz(p, 25), s=2)


class Snayper(XBow):
    id, name, tier, skill = 'snayper', 'Снайпер', 3, 'Выстрел издалека'
    far = (3,); beam = ('aqua', 7, 5)
    tall = True; size = .98; sleeve = 'navy'; cuff = 'gold'; glove = 'black'; smear = 'aqua'; fl = 'aqua'; fl2 = 'navy'; ahead = 'aqua'; amat = 'gold'; alen = 18; muzzle = 25; fore = 10; hand = (38, 45); wa = 52
    look = 'Капитанская шляпа, плащ с золотом, окуляр на глазу. Длинный арбалет с подзорной трубой, за плечом колчан с голубыми болтами.'

    def legs(self, a, p): legs(a, p, 'black', 'black', wide=6, cuff='gold')

    def back(self, a, p):
        cape(a, p, 'navy', 19, 59, trim='gold')
        quiver(a, 11, 32, -26 + p.sway, 'leath', 'gold', ('aqua', 'white', 'aqua'), 1.2)

    def body(self, a, p):
        torso(a, 'navy', 12); skirt(a, p, 'navy', w=16, hem=58, open_=3, trim='gold')
        a.S('steel', 23, 33, 31, 31, 39, 33, 39, 43, 31, 47, 23, 43, vol=3); a.gem('aqua', 31, 38, 2.4)
        a.l('gold', 3, 1.6, 23, 43, 31, 46.8, 39, 43); belt(a, 47, 12, 'black'); pads(a, 'steel', 'gold', 1.05)
        a.S('blue', 20, 34, 25, 31, 37, 31, 42, 34, 36, 37, 25, 37, vol=2)

    def head(self, a, p):
        a.S('coal', 17, 33, 17, 18, 42, 17, 42, 23, 24, 23, 24, 35, vol=2)
        face(a, p, brow='coal', evil=True, smile=0)
        a.S('coal', 27, 33, 33, 32, 38, 32.5, 34, 37, vol=1)
        a.E('gold', 37.6, 24.4, 4.4, 4.4, vol=1); a.E('aqua', 37.8, 24.4, 2.6, 2.6, vol=1); a.tone('white', 4, 36, 23); a.l('gold', 2, 1.4, 20, 21, 34, 22)
        a.S('navy', 18, 16, 21, 5, 31, 3, 40, 5, 42, 15, 30, 14, vol=2)
        a.S('navy', 9, 19, 15, 12, 21, 16, 31, 15, 42, 14, 48, 9, 51, 17, 44, 21, 30, 18.6, 17, 22, vol=2)
        a.l('gold', 3, 1.8, 11, 19.6, 18, 20.4, 30, 17.4, 43, 19.6, 50, 16); a.gem('aqua', 33, 10, 2.6)
        feather(a, 23, 11, 14, 'white', .8, p.sway)

    def weapon(self, a, p): xbow(a, p, 15, 10, 22, 'black', 'gold', 4, 'gold', 'aqua')

    def fx(self, a, p):
        if p.f <= 4:                                                  # луч прицела
            x, y = mz(p, 24); u, v = d(getattr(p, 'aim', (0, p.wa))[1]); n = 6 + p.f * (13 if getattr(p, 'cast', 0) else 29)
            a.l('ruby', 3, 1, x, y, x + u * n, y + v * n); a.star(x + u * n, y + v * n, 'ruby', 2)
            burst(a, *mz(p, 24), 3 + p.f * 1.5, 'aqua', 8, p.f * 12, 1.2)
        fly(a, p, self)
        if p.f == 7: burst(a, bows.tx(self) - 6, 33, 13, 'aqua', 10, 0)
        if p.f in (6, 7, 8) and not getattr(p, 'cast', 0):
            x, y = mz(p, 26); u, v = d(getattr(p, 'aim', (0, p.wa))[1]); w = (5, 3, 1.2)[p.f - 6]
            a.l('aqua', 2, w + 2, x, y, x + u * 108, y + v * 108); a.l('aqua', 4, w, x, y, x + u * 110, y + v * 110)
            rings(a, p, 36, 'aqua', 1.1); rings(a, p, 84, 'aqua', 1); rings(a, p, 118, 'aqua', .8)


# ================================================================== осадные арбалеты: вторая ветка Арбалетчика
def winch(a, p, back, trim):
    """ворот с ручкой у приклада"""
    q = 40 + 360 * p.draw + getattr(p, 'f', 0) * (55 if getattr(p, 'pull', False) else 0); x, z = d(q)
    a.E(trim, 0, back - 5, 3.6, 3.6, vol=1); a.l('black', 0, 1.2, 0, back - 5, x * 5.6, back - 5 + z * 5.6); a.E('leath', x * 6.2, back - 5 + z * 6.2, 1.6, 1.6, vol=1)


def ballista(a, p, W, back, fore, mat, prod, w, trim, drums, cord='linen', S=8.4):
    """баллиста со станка: одна поперечная балка, на её концах два барабана с жилами, из каждого торчит одно прямое плечо. Второй дуги нет, просвет между плечом и ложем видно даже издали"""
    k = p.draw; y = -fore + 5; sy = y + 2 + 11 * k if k else y + 2 + p.vib * .5
    ex, ey = W - 2.6 * k, y - 5 + 10 * k                                                          # конец плеча: взведено — оттянут к хозяину
    for s in (-1, 1): a.l(K, 0, 2.2, s * ex, ey, 0, sy)
    a.L(mat, 5, 0, back, 0, y - 6, vol=2); a.P(mat, -2.8, back - 4, 2.8, back - 4, 4, back + 4, -2, back + 4, vol=2); a.l('black', 1, 1.4, 0, 3, 0, y - 4)
    a.L(mat, 3.6, -S, y, S, y, vol=2)
    for s in (-1, 1):
        a.L(prod, w, s * S, y, s * (S + ex) / 2, (y + ey) / 2 - 1, s * ex, ey, vol=2); a.E(trim, s * ex, ey, 1.9, 1.9, vol=1)
        a.R(drums, s * S - 2.8, y - 4.4, 5.6, 8.8, vol=2); a.R(trim, s * S - 3.2, y - 5.6, 6.4, 2.2, vol=1); a.R(trim, s * S - 3.2, y + 3.6, 6.4, 2.2, vol=1); a.l(cord, 3, 1.2, s * S, y - 2.4, s * S, y + 2.4)
        a.l('linen', 4, 1.1, s * ex, ey, 0, sy)
    if p.bolt: p.u.arrow(a, y - 11, sy)
    a.R(trim, -3, y - 1.4, 6, 2.8, vol=1); winch(a, p, back, trim)


def knock(a, p, u, x, y, mat, i, s=1.):
    """болт ударил и толкнул: кольцо, осколки и пыль позади цели"""
    if not 0 <= i < 3: return
    burst(a, x, y, (9, 14, 17)[i] * s, mat, 9, i * 15, (3, 2.2, 1.2)[i]); [a.l(mat, 4 - i, (3, 2, 1.2)[i], x + 8 + i * 6, y - 7 + j * 7, x + (22 + i * 7) * s, y - 7 + j * 7) for j in range(3)]
    for j in range(5): a.E('linen', x + 4 + j * 5 + i * 5, 61 - (j % 3) * 2 - i * 2, 3.4 - i * .8, 2.4 - i * .5, ink=False, vol=1)


class OsadnyyStrelok(XBow):
    id, name, tier, skill = 'osadnyy_strelok', 'Осадный стрелок', 2, 'Осадный болт'
    size = .94; sleeve = 'blue'; cuff = 'leath'; glove = 'leath'; aw = 8; smear = 'amber'; fl = 'red'; fl2 = 'wine'; abig = 1.35; alen = 18; muzzle = 22; fore = 10; hand = (38, 45); wa = 54
    look = 'Кожаный шлем с защитными очками, рыжая борода, на поясе моток верёвки. Арбалет с воротом такой тугой, что болт валит с ног.'

    def legs(self, a, p): legs(a, p, 'brown', 'leath', wide=6, w=7.4, cuff='dgold')
    def back(self, a, p): quiver(a, 12, 33, -24 + p.sway, 'leath', 'dgold', ('red', 'white', 'red'), 1.16)

    def body(self, a, p):
        torso(a, 'blue', 11.6); skirt(a, p, 'brown', w=14, hem=55, trim='leath')
        a.S('leath', 21, 33, 27, 31.4, 36, 31.4, 41, 33, 40.4, 47, 31, 50, 21.6, 47, vol=3)                 # кожаный панцирь с пластинами
        for y in (37, 41.4): a.L('steel', 2.6, 23.4, y, 31, y + 1.6, 39, y, vol=1)
        [a.tone('dgold', 4, x, y) for y in (37, 41.4) for x in (24, 38)]; belt(a, 48, 11.6, 'dfur', 'dgold')
        a.E('linen', 22, 52, 4, 4.4, vol=1); a.E('brown', 22, 52, 1.6, 2, vol=0, ink=False, lift=-1); a.l('linen', 1, 1, 19.6, 50, 24, 54.6); pads(a, 'leath', 'dgold', 1)

    def head(self, a, p):
        a.S('leath', 16, 33, 16, 18, 21, 8, 31, 4.4, 40, 8, 44, 18, 43.6, 31, 37, 37, 23, 37, vol=3)
        face(a, p, brow='ginger', evil=True, smile=0)
        a.S('ginger', 21, 28, 27, 29.6, 33, 28.4, 39, 29.6, 43.4, 27, 42.4, 35, 36, 41.4, 31, 43, 25, 40, 20.6, 34, vol=3); a.l(K, 0, 1.2, 30, 32, 36, 32)
        a.S('leath', 17, 20, 18, 10, 24, 5, 32, 3.6, 40, 7, 43.6, 14, 43.8, 19, 31, 15.6, vol=3); a.l('leath', 1, 1.2, 31, 4, 31.6, 14); a.L('dgold', 2, 17.4, 19.4, 31, 15.8, 43.6, 18.6, vol=1)
        a.l('black', 1, 2, 18.4, 13.6, 42.6, 12.4)                                                           # очки подняты на лоб
        for x in (26.6, 37): a.E('dgold', x, 12, 4.4, 4.2, vol=1); a.E('aqua', x, 12, 2.7, 2.6, vol=1); a.tone('white', 4, x - 1, 11)

    def weapon(self, a, p): xbow(a, p, 17, 11, 19, 'wood', 'steel', 5.6, 'dgold'); winch(a, p, 11, 'dgold')      # одна толстая дуга и ворот

    def fx(self, a, p):
        if p.f <= 4: burst(a, *mz(p, 23), 4 + p.f * 1.6, 'amber', 7, p.f * 15, 1.3)
        fly(a, p, self); knock(a, p, self, bows.tx(self), 36, 'amber', p.f - 7)


class Ballistariy(XBow):
    id, name, tier, skill = 'ballistariy', 'Баллистарий', 3, 'Болт навылет'
    far = (2, 3); beam = ('ice', 7, 4)
    tall = True; size = .96; sleeve = 'steel'; cuff = 'dgold'; glove = 'grey'; aw = 8.4; smear = 'ice'; fl = 'blue'; fl2 = 'navy'; abig = 1.5; alen = 20; muzzle = 24; fore = 10; hand = (38, 45); wa = 54
    look = 'Глухой шлем с прорезью, латы и синий плащ. В руках снятая со станка баллиста: дуги тянут пучки жил в медных барабанах.'

    def legs(self, a, p): legs(a, p, 'steel', 'steel', wide=6.4, w=8.2, cuff='dgold')
    def back(self, a, p): cape(a, p, 'blue', 17, 56, trim='white'); quiver(a, 11, 33, -24 + p.sway, 'leath', 'dgold', ('blue', 'white', 'blue'), 1.24)

    def body(self, a, p):
        torso(a, 'steel', 12.4); skirt(a, p, 'blue', w=15, hem=56, trim='dgold')
        a.S('steel', 20, 33, 30, 31, 41.6, 33, 42, 43.6, 31, 49, 20, 43.6, vol=4); a.l('dgold', 3, 1.6, 20.6, 43.4, 31, 48.4, 41.6, 43.4); a.l('leath', 0, 3.2, 21, 33.6, 41, 45.4); a.l('dgold', 3, 1.2, 21.4, 33, 41, 44.6)
        belt(a, 49, 12, 'leath', 'dgold'); pads(a, 'steel', 'dgold', 1.18)

    def head(self, a, p):
        a.S('grey', 16, 32, 45, 32, 45, 39, 38, 43, 24, 43, 16.4, 38, vol=2); [a.tone('grey', 4, x, y) for y in (37, 39.6) for x in range(20, 43, 3)]
        feather(a, 23, 7, 2, 'blue', .92, p.sway)
        a.S('steel', 15.6, 30, 16.4, 15, 22, 6, 31, 2.6, 40, 5.6, 45.4, 14, 47, 24, 45, 33, 39, 38.4, 30, 39, 20, 36, vol=4)      # глухой шлем
        a.P(K, 21, 20.4, 33.6, 22.4, 46.4, 20, 46, 25, 33.6, 27, 21.6, 25.2, vol=0, ink=False)
        if not (p.blink or p.hurt): [a.l('ice', 3, 2.2, x - 1.5, 23.4, x + 1.5, 23.4) for x in (28, 39.6)]
        a.P('dgold', 19.4, 17.6, 33.6, 19.6, 46.6, 17.2, 47, 20.2, 33.6, 22.8, 20, 20.8, vol=1); a.P('dgold', 31.8, 3, 35, 3.4, 35.6, 20, 32.4, 20, vol=1)
        [a.l(K, 0, 1.2, x, 30, x, 34) for x in (29, 32.4, 37, 40.4)]; a.E('dgold', 20.4, 25, 2.2, 2.2, vol=1)

    def weapon(self, a, p): ballista(a, p, 23, 11, 23, 'leath', 'steel', 3.8, 'dgold', 'coal', S=11)

    def fx(self, a, p):
        if p.f <= 4: burst(a, *mz(p, 26), 4 + p.f * 2, 'ice', 8, p.f * 12, 1.4)
        i = p.f - 6; p.f == 5 and fly(a, p, self); solo = getattr(p, 'cast', 0)
        if 0 <= i < 3:
            if not solo:
                x, y = mz(p, 27); u, v = d(getattr(p, 'aim', (0, p.wa))[1]); a.l('ice', 2, (7, 4, 2)[i], x, y, x + u * 132, y + v * 132); a.l('ice', 4, (4, 2, 1)[i], x, y, x + u * 134, y + v * 134)
            knock(a, p, self, bows.tx(self), 35, 'ice', i)


class MasterBallisty(XBow):
    id, name, tier, skill = 'master_ballisty', 'Мастер баллисты', 4, 'Таранный залп'
    far = (2, 3); beam = ('amber', 13, 6)
    tall = True; size = .985; sleeve = 'navy'; cuff = 'gold'; glove = 'steel'; aw = 8.8; smear = 'amber'; fl = 'gold'; fl2 = 'red'; ahead = 'gold'; abig = 1.7; alen = 22; muzzle = 27; fore = 11; hand = (38, 45); wa = 53
    look = 'Седая борода, шлем с золотым бараньим лбом, плащ с меховым воротом. На носу баллисты бронзовая голова тарана: один залп пробивает весь строй.'

    def legs(self, a, p): legs(a, p, 'steel', 'steel', wide=6.6, w=8.4, cuff='gold')
    def back(self, a, p): cape(a, p, 'wine', 21, 60, trim='gold'); quiver(a, 9, 33, -26 + p.sway, 'leath', 'gold', ('gold', 'red', 'gold'), 1.34)

    def body(self, a, p):
        torso(a, 'navy', 12.8); skirt(a, p, 'navy', w=16, hem=57, open_=3, trim='gold')
        a.S('steel', 20, 33, 30, 31, 42, 33, 42.4, 44, 31, 50, 19.8, 44, vol=4); a.P('gold', 31, 36, 37, 41, 31, 47.6, 25, 41, vol=2); a.gem('amber', 31, 41.4, 2.6)
        a.l('gold', 3, 1.6, 20.4, 44, 31, 49.6, 42, 44); belt(a, 50, 12.4, 'leath', 'gold'); pads(a, 'steel', 'gold', 1.24)
        a.S('fur', 15, 37, 18, 31, 31, 34, 44, 31, 47.4, 37, 40, 40.6, 31, 38.6, 22, 40.6, vol=3); [a.l('fur', 1, 1.2, x, 35, x + (x - 31) * .1, 38.6) for x in (19, 24, 38, 43)]

    def head(self, a, p):
        a.S('grey', 16, 32, 16.6, 18, 45, 18, 45, 32, 38, 38, 23, 38, vol=2); face(a, p, brow='white', evil=True, smile=0)
        a.S('white', 20.6, 28, 27, 29.6, 33, 28, 39, 29.6, 44, 27, 43.6, 36, 38, 43, 32, 48.6, 26, 43, 20, 35, vol=4); a.l('white', 1, 1.2, 28, 34, 30, 43); a.l('white', 1, 1.2, 37, 34, 35, 43); a.l(K, 0, 1.2, 30, 31.6, 36, 31.6)
        a.S('steel', 15.6, 22, 17, 11, 23, 3.4, 32, .6, 40.6, 4, 45.6, 12, 46.4, 21, 38, 17.6, 31.6, 16.4, 24, 18, vol=4)
        a.S('gold', 26, 2, 32, -1.6, 38, 2, 38.4, 10, 34.8, 17.4, 32, 19.4, 29, 17.4, 25.6, 10, vol=3); [a.l(K, 0, 1.6, 32 + k * 2, 9, 32 + k * 4.4, 7.6) for k in (-1, 1)]; a.l('gold', 1, 1.2, 32, 11, 32, 16)      # бараний лоб
        for k in (-1, 1): X = lambda x: 32 + k * x; a.L('gold', 3.8, X(5), 2.6, X(10.4), 2, X(13.6), 7, X(11), 11.6, X(7.8), 9.4, vol=2); a.l('gold', 1, 1.1, X(9.6), .6, X(9), 3.6); a.l('gold', 1, 1.1, X(14.6), 5.4, X(11.8), 6.4)      # завитки прижаты к шлему
        a.L('gold', 2.4, 15.8, 21.4, 24, 18, 31.6, 20.6, 39, 17.8, 46.4, 20.6, vol=1)

    def weapon(self, a, p):
        ballista(a, p, 24, 10, 23, 'wood', 'steel', 4.4, 'gold', 'wine', S=12)
        with a.at(0, -27, 0, .76): a.S('gold', -4.6, 2, -4, -4, 0, -7, 4, -4, 4.6, 2, 2.6, 6, -2.6, 6, vol=2); [a.L('gold', 2.2, k * 4, -3, k * 7.4, -2.4, k * 7, 2.4, k * 5, 2, vol=1) for k in (-1, 1)]; [a.tone(K, 0, k * 2, -1) for k in (-1, 1)]

    def fx(self, a, p):
        if p.f <= 4:
            x, y = mz(p, 30); burst(a, x, y, 5 + p.f * 2.8, 'amber', 10, p.f * 12, 1.8)
            for i in range(4): u, v = d(p.f * 30 + i * 90); r = 22 - p.f * 4; a.E('glow', x + u * r, y + v * r, 1.8, 1.8, vol=0, ink=False)
        i = p.f - 5; solo = getattr(p, 'cast', 0); solo and i == 0 and fly(a, p, self)
        if 0 <= i < 4 and not solo:
            x, y = mz(p, 29); u, v = d(getattr(p, 'aim', (0, p.wa))[1]); w = (12, 9, 5, 2)[i]; a.l('amber', 2, w + 2, x, y, x + u * 140, y + v * 140); a.l('glow', 4, w * .55, x, y, x + u * 142, y + v * 142); [rings(a, p, r, 'amber', 1.3 - i * .2) for r in (44, 80, 116)]
        if p.f >= 6: [knock(a, p, self, bows.tx(self, n), 35, 'amber', p.f - 6 - n, 1.25) for n in ((0,) if solo else (0, 1))]


# ================================================================== вольные стрелки
class VolnyStrelok(Archer):
    id, name, tier, skill = 'volny_strelok', 'Вольный стрелок', 1, 'Двойной выстрел'
    size = .91; sleeve = 'green'; cuff = 'leath'; glove = 'leath'; smear = 'lime'; fl = 'red'; fl2 = 'wine'
    look = 'Зелёная шапка с красным пером, короткий плащ, гибкий тисовый лук. Пускает две стрелы разом.'

    def legs(self, a, p): legs(a, p, 'brown', 'leath', cuff='dfur')
    def back(self, a, p):
        cape(a, p, 'green', 13, 50); quiver(a, 14, 34, -22 + p.sway, fl=('red', 'white', 'red'))

    def body(self, a, p):
        torso(a, 'green', 10.5); skirt(a, p, 'green', w=13, hem=54, trim='lime')
        a.P('linen', 28, 32, 35, 32, 32, 39, vol=1); a.l('leath', 1, 2.6, 20, 34, 40, 46); a.l('leath', 4, 1, 20, 33, 40, 45)
        belt(a, 46, 10.5); pouch(a, 23, 49, .75, mark=False); scarf(a, 'green', 33)

    def head(self, a, p):
        a.S('ginger', 17, 31, 17, 18, 42, 18, 41, 23, 24, 23, 24, 34, vol=2)
        face(a, p, brow='ginger')
        a.S('ginger', 20, 24, 23, 17, 40, 17, 34, 21.4, 29, 19, 26, 23, vol=1)
        a.S('green', 16, 18, 20, 8, 30, 6, 38, 10, 50, 18, 42, 19, 30, 16, vol=2)
        a.S('green', 13, 19, 20, 13, 30, 15, 44, 17, 51, 19, 40, 20.6, 29, 18.8, 17, 22.6, vol=1, lift=1)
        feather(a, 24, 13, 20, 'red', .85, p.sway)

    def weapon(self, a, p): bow(a, p, 20, 7, 'wood', 3.2, 2.4, tip='linen')

    def fx(self, a, p):
        if p.f in (3, 4): a.star(p.hand[0] + 6, p.hand[1] - 4, 'lime', 2); a.star(p.hand[0] + 6, p.hand[1] + 4, 'lime', 2)
        if p.f == 4:
            with a.at(*p.hand, p.wa + 5): shaft(a, -9, 15, 24, fl='red')
        for k in (-1, 1): fly(a, p, self, ang=k * 3, off=k * 4)
        if p.f in (7, 8): burst(a, bows.tx(self) - 6, 34, 11, 'lime', 8, p.f * 20)


class LesnoyStrelok(Archer):
    id, name, tier, skill = 'lesnoy_strelok', 'Лесной стрелок', 2, 'Засада'
    size = .95; sleeve = 'olive'; cuff = 'leath'; glove = 'leath'; smear = 'lime'; fl = 'lime'; fl2 = 'green'; sk = 'cast'; far = ()
    cast = dict(hand=(47, 36), wa=86, lean=3, bob=8, off=(16, 44))
    look = 'Пятнистый плащ с рваным краем, глубокий капюшон, лицо закрыто платком. В кустах его не видно.'

    def legs(self, a, p): legs(a, p, 'brown', 'leath', cuff='olive')

    def back(self, a, p):
        s = p.sway * 1.6
        a.P('green', 18, 33, 42, 33, 47 + s, 50, 45 + s, 57, 41 + s, 53, 37 + s, 58, 32 + s, 54, 27 + s, 59, 22 + s, 54, 17 + s, 58, 14 + s, 53, 9 + s, 56, 13 + s, 44, vol=3)
        for x, y in ((14, 47), (21, 51), (41, 50)): a.flat('green', 1, x + s, y - 3, x + 4 + s, y - 1, x + 3 + s, y + 2, x - 1 + s, y + 1)
        quiver(a, 13, 34, -24 + p.sway, 'leath', 'olive', ('lime', 'white', 'lime'))

    def body(self, a, p):
        torso(a, 'olive', 11); skirt(a, p, 'olive', w=13, hem=54, open_=2)
        a.l('leath', 1, 2.8, 21, 37, 40, 46); a.l('leath', 3, 1, 21, 36, 40, 45); belt(a, 46, 11); pouch(a, 22, 50, .75, mark=False)
        a.P('green', 15, 39, 19, 32, 41, 32, 46, 39, 42, 38, 39, 43, 35, 39, 31, 44, 27, 39, 23, 43, 20, 38, vol=2)   # рваная накидка
        for x, y in ((21, 35), (35, 36)): a.flat('green', 1, x, y - 1, x + 4, y - 2, x + 5, y + 1, x + 1, y + 2)
        a.flat('lime', 2, 28, 34, 31, 33, 32, 35, 29, 36)

    def head(self, a, p):
        hoodback(a, 'green'); face(a, p, brow='brown', evil=True); mask(a, 'olive', 27)
        a.l('green', 3, 1.8, 17, 31, 18, 21, 24, 13, 34, 10.5, 42, 17)
        for x, y in ((22, 12), (36, 9), (15, 25)): a.flat('green', 1, x - 2, y - 1, x + 2, y - 2, x + 3, y + 1, x - 1, y + 2)      # пятна
        a.flat('lime', 2, 28, 8, 31, 7, 32, 9, 29, 10)

    def weapon(self, a, p):
        bow(a, p, 21, 8, 'wood', 3.6, 2, 'olive')
        for x in (-11, 11): a.L('olive', 4.2, x - 1.6, 2.4 + 2.4 * p.draw, x + 1.6, 2.6 + 2.4 * p.draw, vol=1)

    def fx(self, a, p):
        h = [0, .35, .8, 1, 1, 1, .9, .55, .2][p.f]                       # куст вырастает и прячет
        for i, (x, y, r) in enumerate(((20, 24, 10), (42, 25, 10), (31, 18, 9), (8, 40, 10), (53, 40, 10), (20, 38, 11), (42, 38, 11), (31, 46, 12), (2, 53, 8), (59, 53, 8), (18, 54, 9), (44, 54, 9))):
            a.E('green' if i % 2 else 'emer', x, 62 - (62 - y) * h, r * (.4 + .6 * h), r * (.4 + .6 * h), vol=3)
        if h > .7:
            leaves(a, [(12, 32, -40), (24, 14, -20), (38, 14, 20), (51, 32, 40), (26, 44, 0), (40, 46, 20), (10, 48, -30), (54, 48, 40), (31, 56, 10)], ('lime',))
        if 3 <= p.f <= 5:                                                  # из листвы видны только глаза
            a.S(K, 23, 30, 32, 27.6, 43, 29.6, 42, 35, 32, 36.6, 24, 35, vol=0, ink=False)
            for x in (26, 35): a.flat('glow', 3, x, 31, x + 4, 30.6 if x > 30 else 32, x + 4, 34, x, 34); a.tone(K, 0, x + 2, 32)
        if p.f == 6: a.star(60, 32, 'lime', 4)


class LesnoyAtaman(Archer):
    id, name, tier, skill = 'lesnoy_ataman', 'Лесной атаман', 3, 'Стрела сквозь строй'
    far = (2, 3); beam = ('gold', 6, 3)                                # пробивает двоих
    size = .98; sleeve = 'emer'; cuff = 'gold'; glove = 'leath'; aw = 8; smear = 'gold'; fl = 'gold'; fl2 = 'dgold'; ahead = 'gold'; hand = (54, 36); wa = 86
    look = 'Рыжая борода, шляпа с двумя перьями, кафтан с золотом с чужих плеч. Большой лук с золотыми рогами.'

    def legs(self, a, p): legs(a, p, 'leath', 'leath', w=8, cuff='gold')

    def back(self, a, p):
        cape(a, p, 'emer', 19, 59, trim='gold'); quiver(a, 12, 34, -24 + p.sway, 'leath', 'gold', ('gold', 'red', 'gold'), 1.1)

    def body(self, a, p):
        torso(a, 'emer', 12); skirt(a, p, 'emer', w=16, hem=57, open_=3, trim='gold')
        a.P('leath', 26, 32, 37, 32, 36, 47, 27, 47, vol=2)
        for y in (36, 40, 44): a.l('gold', 3, 1.4, 28, y, 35, y)
        a.l('leath', 0, 3.4, 20, 34, 41, 46); a.l('gold', 3, 1.4, 20, 33.6, 41, 45.6)
        belt(a, 47, 12, 'red'); pouch(a, 21, 51, .95); pouch(a, 41, 51, .75); pads(a, 'leath', 'gold', 1)
        furcollar(a, 'dfur', 13, 33, 3)

    def head(self, a, p):
        a.S('ginger', 16, 33, 16, 18, 42, 17, 42, 23, 24, 23, 24, 36, vol=2)
        face(a, p, 'tan', brow='ginger', evil=True); beard(a, 'ginger', 2); lip(a, p, 'tan')
        a.l('tan', 0, 1, 37, 26.5, 40, 30)
        a.S('emer', 18, 16, 20, 5, 30, 3, 40, 6, 42, 15, 30, 13.6, vol=2)
        a.S('emer', 9, 17, 16, 12, 30, 14, 44, 12, 53, 14, 46, 20, 30, 18.4, 16, 22, vol=2); a.l('gold', 3, 1.6, 11, 18, 17, 20.6, 30, 17.2, 45, 18.6, 51, 15)
        a.gem('ruby', 34, 10.6, 2.2)
        feather(a, 25, 11, 0, 'red', .85, p.sway); feather(a, 24, 9, 14, 'gold', .65, p.sway)

    def weapon(self, a, p):
        bow(a, p, 23, 8, 'leath', 4, 4, 'red', 'gold')
        for x in (-12, 12): a.L('gold', 4.4, x - 1, 2.8 + 2.6 * p.draw, x + 1, 2.8 + 2.6 * p.draw, vol=1)

    def fx(self, a, p):
        if p.f <= 4: burst(a, *mz(p, 8), 3 + p.f * 2, 'glow', 8, p.f * 12, 1.3)
        i = p.f - 6; fly(a, p, self) if p.f == 5 else None
        if 0 <= i < 3:
            x, y = mz(p, 10); u, v = d(getattr(p, 'aim', (0, p.wa))[1]); solo = getattr(p, 'cast', 0)
            if not solo: a.l('gold', 1, (6, 4, 2)[i], x, y, x + u * 148, y + v * 148); a.l('gold', 4, (3, 2, 1)[i], x, y, x + u * 150, y + v * 150)
            if i < 2 and not solo:
                with a.at(*mz(p, 0), 90): shaft(a, -74 - 66 * i, None, 26, 'gold', 'gold', 'red', big=1.5)
            for j in range(5): a.coin(bows.tx(self) - 12 + j * 6, 44 + ((j * 7 + i * 6) % 16) - 14 + i * 5, 2.6, math.cos(j + i))
        fallcoins = p.f - 8
        if fallcoins >= 0:
            for j in range(4): a.coin(bows.tx(self) - 12 + j * 8, 58 - (j % 2) * 3, 2.4)


class KorolLesa(Archer):
    id, name, tier, skill = 'korol_lesa', 'Король леса', 4, 'Вольница'
    size = .98; sleeve = 'emer'; cuff = 'gold'; glove = 'gold'; aw = 8; smear = 'aqua'; fl = 'lime'; fl2 = 'emer'; ahead = 'aqua'; amat = 'gold'; sk = 'cast'; far = ()
    hand = (54, 34); wa = 86; off = (13, 44)
    cast = dict(hand=(52, 28), wa=80, lean=-2, bob=-2, off=(8, 28))
    look = 'Корона из оленьих рогов, мантия из листьев и меха. Живой лук светится, вокруг кружат светлячки.'

    def legs(self, a, p): legs(a, p, 'emer', 'leath', w=8, cuff='gold', trim='aqua')

    def back(self, a, p):
        cape(a, p, 'green', 22, 60, trim='gold'); s = p.sway * 1.4
        leaves(a, [(7 + s, 49, 215), (10 + s, 54, 205), (17 + s, 55, 190), (25 + s, 56, 180), (35 + s, 55, 176), (43 + s, 54, 165), (50 + s, 51, 150)], ('lime', 'emer'))
        quiver(a, 12, 33, -26 + p.sway, 'emer', 'gold', ('lime', 'aqua', 'lime'), 1.1)

    def body(self, a, p):
        torso(a, 'emer', 12.5); skirt(a, p, 'emer', w=16, hem=58, open_=3, trim='gold')
        a.S('gold', 23, 34, 31, 32, 39, 34, 38, 43, 31, 47.5, 24, 43, vol=2); a.S('emer', 26, 36, 31, 34.6, 36.5, 36, 35.5, 42, 31, 45, 26.6, 42, vol=2)
        a.gem('aqua', 31, 39.4, 3); belt(a, 48, 12, 'gold', 'aqua', 3); a.gem('aqua', 32.5, 48, 2)
        pads(a, 'emer', 'gold', 1.15); leaves(a, [(13, 33, -70), (16, 30, -40), (47, 33, 70), (45, 30, 40)], ('lime',))
        furcollar(a, 'fur', 14, 33.5, 3.6)

    def head(self, a, p):
        for k in (-1, 1):                                              # рога
            with a.at(31, 12, 0, k, 1):
                a.L('wood', 3.4, 7, 1, 13, -3, 16, -8, 22, -11, vol=1); a.L('wood', 2.6, 13, -3, 20, -3, 25, -6, vol=1); a.L('wood', 2.4, 15.6, -7, 13, -12, vol=1)
        a.S('blond', 16, 36, 16, 18, 42, 17, 43, 23, 24, 23, 24, 38, vol=2)
        face(a, p, brow='dgold', evil=True, glow='aqua', smile=0)
        beard(a, 'blond', 3); lip(a, p, 'skin')
        a.P('gold', 17, 19, 19, 9, 24, 13.6, 27, 6, 31, 12.4, 35, 5, 38, 12.6, 43, 8, 43, 18, 31, 16.4, vol=2)
        a.l('dgold', 1, 1.4, 19, 17.4, 31, 14.8, 42, 16); a.gem('aqua', 32, 11.6, 2.6)
        leaves(a, [(19, 18, -80), (43, 17, 80)], ('lime',))

    def weapon(self, a, p):
        L, D = bow(a, p, 25, 9, 'gold', 4, 4.6, 'emer', None, 'aqua')
        leaves(a, [(-14, 1, -50), (-21, 6, -70), (14, 1, 50), (21, 6, 70)], ('lime', 'emer')); a.gem('aqua', 0, -1.6, 2.6)

    def aura(self, a, p):
        for i in range(6):
            q = (p.t + i / 6) * 360; x, y = d(q)
            a.E('lime' if i % 2 else 'aqua', 30 + x * (27 + i % 3 * 2), 32 + y * 24, 1.6, 1.6, ink=False, vol=0, lift=1)

    def fx(self, a, p):
        h = min(1, p.f / 4) if p.f < 7 else (1.7 - p.f * .14)
        ring(a, 30, 58, 34 * h + 2, 7 * h + 1, 'aqua', 3, 1.8)
        for i, x in enumerate((-12, 74, 0, 62)):                           # вокруг встаёт лес
            q = max(0, h - i * .1); a.use('fxback')
            a.L('wood', 5, x, 60, x, 60 - 14 * q, vol=1)
            for j in range(3): a.P('green' if j % 2 else 'emer', x - 13 * q + j * 2.6, 60 - 11 * q - j * 11 * q, x + 13 * q - j * 2.6, 60 - 11 * q - j * 11 * q, x, 60 - 33 * q - j * 12 * q, vol=2)
        a.use('fx')
        for i in range(9):
            q = i * 40 + p.f * 34; x, y = d(q); leaves(a, [(30 + x * 31 * h, 30 + y * 20 * h, q + 90)], ('lime' if i % 2 else 'aqua',))


# ================================================================== яд
class YadovityStrelok(Archer):
    id, name, tier, skill = 'yadovity_strelok', 'Ядовитый стрелок', 2, 'Ядовитая стрела'
    size = .95; sleeve = 'dusk'; cuff = 'lime'; glove = 'black'; smear = 'lime'; fl = 'purp'; fl2 = 'dusk'; ahead = 'lime'
    look = 'Фиолетовый капюшон и платок на лице. На поясе склянки, остриё каждой стрелы капает ядом.'

    def legs(self, a, p): legs(a, p, 'coal', 'black', cuff='purp')
    def back(self, a, p):
        cape(a, p, 'purp', 15, 54, trim='lime'); quiver(a, 13, 34, -22 + p.sway, 'black', 'lime', ('purp', 'lime', 'purp'))

    def body(self, a, p):
        torso(a, 'dusk', 11); skirt(a, p, 'dusk', w=14, hem=55, open_=2, trim='purp')
        a.l('black', 1, 3, 20, 34, 41, 46); a.l('purp', 3, 1, 20, 33, 41, 45)
        belt(a, 46, 11, 'black', 'silver'); vial(a, 22, 50, 'lime', .9); vial(a, 28, 51, 'viol', .8); vial(a, 41, 50, 'lime', .9); scarf(a, 'purp', 34)

    def head(self, a, p):
        hoodback(a, 'purp', trim='dusk'); face(a, p, brow='coal', evil=True); mask(a, 'dusk', 27); a.l('lime', 3, 1.2, 23, 29, 31, 29.8, 40, 28.6)

    def weapon(self, a, p): bow(a, p, 21, 7.5, 'coal', 3.6, 3, 'purp', 'lime', 'lime')
    def arrow(self, a, y0, y1=None):
        shaft(a, y0, y1, self.alen, 'black', 'lime', self.fl, self.fl2); a.tone('lime', 4, -1, y0 + 6, 1, y0 + 8)

    def fx(self, a, p):
        if p.f <= 4:
            x, y = mz(p, 4)
            for i in range(3): drip(a, p, x + i * 3, y + 2 + i, 'lime')
            a.E('lime', x, y, 1 + p.f * .9, 1 + p.f * .9, ink=False, vol=1)
        fly(a, p, self)
        if 6 <= p.f <= 9:
            for i in range(8): a.E('lime' if i % 2 else 'purp', *splash(p, self, i), *(2 * [max(.8, 5.6 - (7 - i) * .45 - (p.f - 6) * 1.1)]), ink=False, vol=1)


class Otravitel(Archer):
    id, name, tier, skill = 'otravitel', 'Отравитель', 3, 'Тройной выстрел'
    size = .98; sleeve = 'black'; cuff = 'lime'; glove = 'purp'; aw = 8; smear = 'lime'; fl = 'lime'; fl2 = 'green'; ahead = 'lime'; hand = (54, 36); wa = 86
    look = 'Маска-клюв со светящимися стёклами, чёрный плащ. За спиной бочонок яда, трубка тянется к колчану.'

    def legs(self, a, p): legs(a, p, 'coal', 'black', w=8, cuff='lime')

    def back(self, a, p):
        cape(a, p, 'black', 18, 58, trim='purp')
        with a.at(12, 36, -10 + p.sway):                                  # бочонок с ядом
            a.S('wood', -9, -12, 5, -12, 8, 0, 5, 13, -9, 13, -12, 0, vol=3)
            for y in (-8, 8): a.L('steel', 2.4, -9.6, y, 6, y, vol=1)
            a.E('lime', -3, 0, 5, 5.4, vol=2); a.tone('white', 4, -5, -2); a.E('lime', -1, 2 - 3 * abs(p.sway), 1, 1, ink=False, vol=0, lift=2)
        quiver(a, 18, 27, -8 + p.sway, 'black', 'lime', ('lime', 'purp', 'lime'), .85)
        a.L('lime', 2.4, 12, 22, 16, 17, 21, 21, vol=1)

    def body(self, a, p):
        torso(a, 'black', 12); skirt(a, p, 'black', w=16, hem=58, open_=3, trim='lime')
        a.P('purp', 27, 32, 36, 32, 35, 47, 28, 47, vol=2)
        a.l('leath', 1, 3.6, 20, 34, 41, 46)
        for i in range(3): vial(a, 24.5 + i * 6, 38 + i * 3.4, ('lime', 'ruby', 'aqua')[i], .8, -30)
        belt(a, 47, 12, 'leath', 'silver'); vial(a, 21, 52, 'lime', 1); vial(a, 42, 52, 'viol', 1); pads(a, 'coal', 'lime', 1)

    def head(self, a, p):
        a.S('black', 13, 35, 13, 19, 19, 9, 29, 6, 39, 8, 45, 17, 45, 31, 39, 37, 22, 38, vol=3)
        a.S('linen', 21, 24, 25, 17, 36, 16, 42, 20, 42, 26, 52, 33, 55, 38, 46, 36, 36, 34, 27, 34, 22, 30, vol=3)     # клюв
        a.l('linen', 1, 1, 40, 30, 51, 35); a.tone(K, 0, 46, 33, 48, 34); a.l('leath', 2, 1.6, 21, 29, 27, 31)
        for x in (28, 38): a.E('steel', x, 24, 4, 4, vol=1); a.E('lime', x, 24, 2.5, 2.5, vol=1, lift=0 if p.blink or p.hurt else 1); a.tone('white', 4, x - 1.4, 22.6)
        a.S('black', 19, 15, 21, 4, 31, 1, 40, 4, 42, 14, 30, 13, vol=2); a.S('black', 10, 18, 20, 12, 31, 13, 43, 12, 51, 16, 42, 19.6, 30, 17.4, 17, 21, vol=1); a.l('lime', 3, 2, 20, 12.6, 30, 11, 41, 12)

    def weapon(self, a, p):
        bow(a, p, 23, 8, 'black', 4, 4, 'lime', 'lime', 'lime')
        for x in (-12, 12): vial(a, x, 2 + 2.4 * p.draw, 'lime', .8, 0)
    arrow = YadovityStrelok.arrow

    def fx(self, a, p):
        if p.f <= 4:
            for k in (-1, 1):
                if p.f >= 2:
                    with a.at(*p.hand, p.wa + k * 9): shaft(a, 3 - p.f, 20, 24, 'black', 'lime', 'lime')
            burst(a, *mz(p, 6), 2 + p.f * 2, 'lime', 6, p.f * 14, 1.2)
        for k in (-1, 0, 1): fly(a, p, self, ang=k * 5, off=k * 2)
        if 7 <= p.f <= 9:
            t = p.f - 7
            for k in (-1, 0, 1):                                          # три ядовитых облачка
                x, y = bows.tx(self) - 4 * abs(k), mz(p, 0)[1] + k * 12
                for q in range(4):
                    u, v = d(q * 90 + 30 * k + p.f * 20); R = (1.5, 3.4, 3, 1.4)[t]
                    a.E(('lime', 'green', 'purp')[(q + k) % 3], x + u * (2 + t), y + v * (2 + t), R, R, ink=False, vol=1)


def snakehead(a, mat='green', eye='gold', belly='lime', mouth=0, horn=None):
    """змеиная голова, смотрит вперёд (-y)"""
    if mouth:
        a.S('ruby', -4, 0, -5, -9, 0, -13, 5, -9, 4, 0, vol=1)
        for s in (-1, 1): a.P('white', s * 3, -8, s * 4.6, -9, s * 4, -2, vol=0)
    for s in ((-1, 1) if mouth else (0,)):
        with a.at(0, 0, s * 26 * mouth): a.S(mat, -4.4, 2, -5.6, -4, -2.6, -11, 2.6, -11, 5.6, -4, 4.4, 2, vol=2)
    for s in (-1, 1): a.E(eye, s * 3, -5, 1.4, 1.6, vol=0); a.tone(K, 0, s * 3 - .5, -5.4)
    if horn:
        for s in (-1, 1): a.P(horn, s * 2.4, -1, s * 5, 0, s * 7, 7, vol=1)


def viper(a, x, y, L, jaw=1, ph=0):
    """летящая гадюка сбоку, голова смотрит вправо. x — шея, тело длиной L идёт за головой одной плавной волной и сходит в хвост"""
    U, D, B = [], [], []; n = 28
    for j in range(n + 1):
        t = j / n; amp = 6 * min(1, t * 1.7) * (1 - .25 * t); q = t * L / 58 * 1.45 * math.tau + ph * min(1, t * 2.5); cy = y - amp * math.sin(q); w = 4.7 * (1 - t ** 2.2) + .6
        slope = (-amp * math.cos(q) * 1.45 * math.tau / 58) * -1; m = math.hypot(1, slope); nx, ny = -slope / m, 1 / m; cx = x - L * t
        U.append((cx - nx * w, cy - ny * w)); D.append((cx + nx * w, cy + ny * w)); B.append((cx + nx * w * .45, cy + ny * w * .45))
    a.P('emer', *[v for p in U + D[::-1] for v in p], vol=2)
    a.l('lime', 3, 1.6, *[v for p in B[:-3] for v in p])
    for j in range(3, n - 4, 4): a.tone('gold', 3, U[j][0] * .7 + D[j][0] * .3, U[j][1] * .7 + D[j][1] * .3)
    with a.at(x - 1, y, 0, 1.4):
        with a.at(3, 1, 0): a.P('ruby', -1, -1, 10, -4 - jaw, 9, 5 + 2 * jaw, 0, 3, vol=0)                                      # пасть
        a.l('red', 3, 1.2, 8, 1.5, 15, 1.5, 18, -.5); a.l('red', 3, 1.2, 15, 1.5, 18, 3.4)                                      # язык
        with a.at(1, 1.6, 17 * jaw): a.S('emer', -3, -1.6, 4, -.6, 11, .4, 12, 2, 8, 3.4, 1, 3.4, -3, 2.4, vol=1); a.l('lime', 3, 1.2, 1, 2.2, 9, 2)
        with a.at(0, -.6, -13 * jaw):
            for fx in (10.4, 7.2): a.P('white', fx - 1.2, -.6, fx + 1.2, -.6, fx - .6, 4.6 if fx > 9 else 3, vol=0)              # клыки
            a.S('emer', -4, 2, -4.6, -3.4, 0, -7, 5, -6.6, 11, -4, 14, -1.6, 13, .4, 6, .8, 0, 2.4, vol=3)
            a.E('gold', 4.6, -3.4, 1.9, 1.7, vol=0); a.l(K, 0, 1, 4.9, -4.8, 4.9, -2.2); a.tone(K, 0, 12, -2)


def coil(a, pts, w=4.4, mat='slime', tail=1):
    """тело гадюки по точкам: тёмная спина, зигзаг, светлое брюхо; к хвосту сходит на нет"""
    n = len(pts) // 2
    a.L(mat, w, *pts, vol=2, lift=-1)
    if tail: a.L(mat, w * .55, *pts[-4:], pts[-2] * 2 - pts[-4], pts[-1] * 2 - pts[-3], vol=1, lift=-1)
    for i in range(n - 1):
        x, y, u, v = pts[2 * i:2 * i + 4]; a.tone(K, 0, (x + u) / 2, (y + v) / 2 - .8); a.tone(mat, 4, x, y - w * .26)


def serpent(a, x, y, q, jaw=0, s=1., mat='slime'):
    """голова гадюки сбоку, смотрит вправо: широкие скулы, жёлтый глаз, язык или раскрытая пасть"""
    with a.at(x, y, q, s):
        if jaw:
            a.P('ruby', 0, -1, 9, -4 * jaw, 8, 4 + 2 * jaw, 0, 3, vol=0)
            with a.at(0, 2, 24 * jaw): a.S(mat, -2, -1, 5, 0, 10, 1, 8, 3, 0, 3.6, vol=1, lift=-1)
        else: a.l('ruby', 3, 1, 9, 1, 13, 1.4); a.l('ruby', 3, 1, 13, 1.4, 15, 0); a.l('ruby', 3, 1, 13, 1.4, 15, 3)
        with a.at(0, 0, -20 * jaw):
            if jaw: [a.P('white', f - 1, 0, f + 1, 0, f - .4, 4.6, vol=0) for f in (8.6, 5.6)]
            a.S(mat, -5, 1, -4.4, -4, 0, -5.6, 5, -4.6, 10, -1.6, 10, .8, 5, 2, 0, 3.6, vol=2, lift=-1)
            a.E('amber', 4.6, -2.6, 1.3, 1.1, ink=False, vol=0, lift=1); a.tone(K, 0, 5, -2.6); a.tone(mat, 4, -1, -4); a.tone(K, 0, 9, -.6)


class Gadyuka(Archer):
    id, name, tier, skill = 'gadyuka', 'Гадюка', 4, 'Смертельный яд'
    size = .975; sleeve = 'coal'; cuff = 'slime'; glove = 'black'; aw = 8; smear = 'lime'; fl = 'lime'; fl2 = 'emer'; ahead = 'lime'; hand = (54, 34); wa = 86; off = (13, 45)
    look = 'Чёрный плащ и капюшон из змеиной кожи с двумя клыками, лицо закрыто платком. На плечах живёт гадюка: Гадюка спускает её на землю, и та сама ползёт к врагу.'

    def still(self):
        out = []
        for i in range(9):
            t = i / 9; w = math.sin(t * math.tau); k = dict(bows.idle(self)[0]); k.update(bob=.7 + .7 * w, hand=(self.hand[0], self.hand[1] + .8 * math.sin(t * math.tau - .7)), off=(self.off[0], self.off[1] + .8 * math.sin(t * math.tau - .7)), wa=self.wa + 1.5 * w, sway=w, hang=180 + 5 * w, blink=i == 6, t=t); out.append(k)
        return out

    def legs(self, a, p): legs(a, p, 'coal', 'black', w=8, cuff='slime')

    def back(self, a, p):
        cape(a, p, 'green', 20, 60, lining='black', trim='dgold'); quiver(a, 15, 31, -20 + p.sway, 'black', 'dgold', ('lime', 'emer', 'lime'), 1)

    def body(self, a, p):
        p.mt_ = a.mat; torso(a, 'coal', 11.5); skirt(a, p, 'black', w=14, hem=57, open_=3, trim='dgold')
        a.S('leath', 23, 35, 31, 33, 39, 35, 38, 45, 31, 47.6, 24, 45, vol=2); a.l('leath', 1, 1, 31, 35, 31, 46); a.l('dgold', 3, 1, 26, 38, 30, 41); a.l('dgold', 3, 1, 36, 38, 32, 41)
        belt(a, 48, 11.5, 'black', 'dgold'); vial(a, 41, 52, 'lime', .9)
        a.S('green', 15, 38, 18, 32, 31, 35.6, 44, 32, 47, 38, 40, 41, 31, 38.6, 22, 41, vol=2, lift=-1)      # пелерина капюшона
        if not getattr(p, 'loosed', 0):                                                       # гадюка обвила плечи, кольца перекатываются, кончик хвоста гуляет по груди
            q = p.t * math.tau; w = lambda i, r=1.5: r * math.sin(q - i * .9); coil(a, [38 + w(0, 3.4), 48 + w(1), 42 + w(1, 1.6), 42, 44, 37 + w(2), 38, 36.4 + w(3), 31, 39 + w(4), 23, 39 + w(5), 16, 36 + w(6), 12, 31 + w(7)], 5.2)

    def head(self, a, p):
        a.S('green', 13, 37, 12, 22, 16, 12, 24, 4, 35, 3, 43, 10, 46, 20, 45, 32, 39, 38, 22, 38, vol=3, lift=-1)
        a.S(K, 19, 29, 23, 18, 32, 13, 41, 17, 44, 28, 38, 36, 25, 36, vol=0, ink=False)
        face(a, p, 'skin', brow='wine', evil=True, glow='lime', smile=0)
        a.S('wine', 22, 25, 24, 18, 34, 15, 41, 19, 35, 19.6, 28, 21, 25, 30, 21, 36, vol=2); a.S('wine', 40, 19, 43, 24, 42, 34, 40, 38, 39.6, 28, vol=1)      # тёмно-рыжие волосы
        mask(a, 'black', 28); a.l('dgold', 2, 1, 24, 30, 31, 30.8, 40, 29.6)
        a.S('green', 17, 24, 17, 13, 24, 5, 35, 3.4, 43, 11, 45.6, 23, 41, 17, 33, 13.4, 24, 16.4, vol=2)
        a.l('dgold', 3, 1.4, 19, 25, 24.4, 17, 33, 13.8, 41, 17.4, 44, 24)
        for x, y in ((23, 11), (28, 8.4), (33, 7.4), (38, 9.4), (26, 12.6), (31, 10.8), (36, 11.4), (41, 13.6)): a.tone('green', 3, x, y, x + 1, y + .6)      # чешуя
        for x in (28, 37.4): a.P('white', x - 1.5, 14.6, x + 1.5, 14.4, x, 19.6, vol=0)      # два клыка по краю капюшона

    def offhand(self, a, p):
        if getattr(p, 'loosed', 0): fistshape(a, self.glove); return
        Archer.offhand(self, a, p)
        n = a.img; m = a.mat; a.use('off'); a.mat = p.mt_; q = p.t * math.tau; X = 2.6 * math.sin(q); Y = 2 * math.sin(2 * q + .6); hiss = p.pose == 'idle' and .55 < p.t < .8      # голова змеи у плеча описывает восьмёрку, раз за круг шипит
        coil(a, [13, 35, 7 - X * .5, 31 + Y * .4, 6 + X * .5, 25.6 + Y * .7], 4.8, tail=0); serpent(a, 8 + X + 2.4 * hiss, 21.8 + Y, 6 + 7 * math.sin(q + 1), .8 * hiss, 1.15); a.mat = m; a.img = n

    def weapon(self, a, p):
        bow(a, p, 22, 8, 'coal', 3.8, 3, 'dgold', 'dgold', 'lime')
    arrow = YadovityStrelok.arrow

    def aura(self, a, p):
        for i in range(4):
            t = (p.t + i / 4) % 1; a.E('slime', 4 + (i * 23) % 54, 60 - 24 * t, 2 * (1 - t) + .4, 2 * (1 - t) + .4, ink=False, vol=0)

    def fx(self, a, p):
        g = getattr(p, 'snake_', None)
        if g is not None:                                                                     # змея стекает по руке на землю и отползает
            (x, y), f = p.off, p.f
            if f == 1: coil(a, [x + 2, y - 2, x + 1, y + 5, x - 4, y + 9], 4.4); serpent(a, x + 3, y - 4, 10, 0, .95)
            elif f == 2: coil(a, [x + 6, y + 2, x + 1, y + 1, x - 2, y - 4, x - 7, y - 6], 4.4); serpent(a, x + 9, y + 4, 40, 0, .95)
            elif f == 3: coil(a, [x + 12, 57, x + 6, 58, x + 1, 54, x, y, x - 4, y - 5], 4.4); serpent(a, x + 15, 56, 8, 0, .95)
            return
        if p.f <= 4: burst(a, *mz(p, 6), 3 + p.f * 1.8, 'lime', 7, p.f * 12, 1.2)
        fly(a, p, self)
        if 7 <= p.f <= 9:
            for j in range(9): q = d(j * 40 + 12); r = p.f - 6; a.E('lime' if j % 2 else 'emer', bows.tx(self) - 4 + q[0] * (5 + j % 3 * 3) * r * .7, 36 + q[1] * (4 + j % 3 * 2) * r * .7, 3.4 - r * .6, 3.4 - r * .6, vol=1)


class Aspid(Archer):
    id, name, tier, skill = 'aspid', 'Аспид', 4, 'Неснимаемый яд'
    size = .99; sleeve = 'black'; cuff = 'ruby'; glove = 'black'; aw = 8; smear = 'ruby'; fl = 'ruby'; fl2 = 'wine'; ahead = 'ruby'; hand = (54, 35); wa = 86; off = (13, 45)
    look = 'Рогатый змеиный череп вместо шлема, чёрная чешуя, красный огонь в глазницах. Костяной лук и печати на цепях.'

    def legs(self, a, p): legs(a, p, 'black', 'wine', w=8, cuff='linen', trim='ruby')

    def back(self, a, p):
        cape(a, p, 'wine', 22, 60, trim='ruby'); s = p.sway
        for i in range(5):                                               # рваный край
            x = 10 + i * 10 + s; a.P('wine', x - 5, 55, x + 5, 55, x + s, 62, vol=1)
        for k in (-1, 1):
            with a.at(30, 36, 0, k, 1):
                for i in range(3): a.L('linen', 3, 11, 2 - i * 5, 19 + i, -3 - i * 7, 22 + i * 1.4, -11 - i * 7, vol=1)       # рёбра за спиной
        quiver(a, 11, 36, -26 + s, 'black', 'ruby', ('ruby', 'black', 'ruby'), 1.05)

    def body(self, a, p):
        torso(a, 'black', 12.5); skirt(a, p, 'black', w=16, hem=58, open_=3, trim='ruby')
        a.S('coal', 22, 34, 31, 32, 40, 34, 39, 45, 31, 49, 23, 45, vol=3)
        for y in (36, 39.6, 43): a.L('linen', 2, 25, y - 1, 31, y + 1, 37, y - 1, vol=1)
        a.gem('ruby', 31, 37.4, 2.8); belt(a, 48, 12, 'wine', 'gold'); chain(a, 20, 48, 27, 54, 'silver'); chain(a, 35, 54, 42, 48, 'silver')
        a.R('ruby', 27, 51.4, 8, 6, vol=1); ring(a, 31, 51, 2.6, 3, 'silver', 3, 1.2, (-90, 90)); a.tone(K, 0, 31, 54, 31, 55)       # замок
        pads(a, 'black', 'ruby', 1.2)
        for k in (-1, 1): a.P('linen', 30 + k * 14, 33, 30 + k * 18, 34, 30 + k * 21, 24, vol=1)

    def head(self, a, p):
        a.S('black', 14, 36, 14, 18, 20, 8, 31, 5, 41, 9, 45, 18, 45, 32, 39, 38, 22, 38, vol=3)
        for k in (-1, 1):
            with a.at(31, 14, 0, k, 1): a.S('linen', 8, 3, 14, 0, 19, -6, 18, -13, 24, -7, 22, 2, 12, 7, vol=2); a.l('linen', 1, 1, 13, 2, 17, 1); a.l('linen', 1, 1, 17, -1, 21, 0)
        a.S('linen', 18, 22, 20, 10, 31, 6, 41, 10, 45, 21, 41, 27, 38, 33, 32, 35, 26, 33, 21, 28, vol=3)
        for x, w in ((26, 5), (36.5, 5)):
            a.S(K, x - w / 2 - 1, 21, x, 18.6, x + w / 2 + 1, 20.6, x + 2, 26, x - 2, 26, vol=0, ink=False)
            if not (p.blink or p.hurt): a.E('ruby', x + .4, 22.4, 1.9, 1.9, vol=1, ink=False, lift=1); a.tone('white', 4, x, 21.6)
        a.tone(K, 0, 30, 28, 33, 28); a.l('linen', 0, 1, 24, 30.6, 31, 32, 39, 30.4)
        for x in (26, 30, 34, 38): a.P('white', x - 1.3, 31, x + 1.3, 31, x, 36.6 if x in (26, 38) else 34, vol=0)
        a.gem('ruby', 31.5, 12.6, 2.8); a.l('linen', 1, 1, 24, 14, 27, 16); a.l('linen', 1, 1, 39, 14, 36, 16)

    def weapon(self, a, p):
        L, D = bow(a, p, 25, 9, 'linen', 4, 5, 'wine', None, 'ruby')
        for s in (-1, 1):
            for i, t in enumerate((.35, .58, .8)): y = D * t ** 1.7; a.P('linen', s * t * L - 1.6, y - 1, s * t * L + 1.6, y - 1, s * (t * L + 1.4), y - 6.4 + i, vol=1)
        a.gem('ruby', 0, -2, 3)

    def arrow(self, a, y0, y1=None): shaft(a, y0, y1, self.alen, 'black', 'ruby', 'ruby', 'wine', 1.1); a.tone('ruby', 4, -1, y0 + 6, 1, y0 + 8)

    def aura(self, a, p):
        for i in range(7):
            t = (p.t + i / 7) % 1; a.E('ruby' if i % 2 else 'wine', 1 + (i * 27) % 59, 60 - 36 * t, 2.4 * (1 - t) + .5, 2.4 * (1 - t) + .5, ink=False, vol=0)

    def fx(self, a, p):
        if p.f <= 4: burst(a, *mz(p, 6), 3 + p.f * 2.4, 'ruby', 8, p.f * 12, 1.4)
        fly(a, p, self)
        i = p.f - 7
        if 0 <= i < 4:                                                  # печать со змеёй и цепями: яд не снять
            x, y = bows.tx(self), 36; r = (8, 13, 14, 11)[i]
            ring(a, x, y, r, r, 'ruby', 2, 3); ring(a, x, y, r, r, 'ruby', 4, 1)
            for k in range(4):
                u, v = d(45 + 90 * k + i * 10); chain(a, x + u * r * .55, y + v * r * .55, x + u * (r + 5), y + v * (r + 5), 'silver')
            if i:
                with a.at(x, y + 3, 0, 1 - .15 * (i == 3)):
                    a.R('ruby', -5.6, -3, 11.2, 9, vol=2); a.L('silver', 2, -3.4, -3, -3.4, -7, 0, -9, 3.4, -7, 3.4, -3, vol=1); a.flat(K, 0, -1, 0, 1, 0, 1, 3.4, -1, 3.4)


# ================================================================== охота
class Okhotnik(Archer):
    id, name, tier, skill = 'okhotnik', 'Охотник', 1, 'Охота'
    size = .91; sleeve = 'tan'; cuff = 'grey'; glove = 'skin'; smear = 'linen'; fl = 'brown'; fl2 = 'leath'; ahead = 'steel'
    look = 'Серая волчья шкура с ушами на голове, меховая безрукавка, клык на шее, нож на поясе. Знает, куда бить зверя.'

    def legs(self, a, p): legs(a, p, 'brown', 'leath', cuff='grey')
    def back(self, a, p): quiver(a, 13, 35, -20 + p.sway, 'leath', 'silver', ('tan', 'white', 'tan'))

    def body(self, a, p):
        torso(a, 'tan', 11); skirt(a, p, 'dfur', w=13, hem=54)
        a.S('grey', 18, 34, 26, 31, 29, 40, 27, 48, 19, 48, vol=2); a.S('grey', 36, 31, 43, 34, 42, 48, 35, 48, 34, 40, vol=2)
        for x, y in ((21, 38), (24, 43), (38, 37), (40, 43)): a.tone('grey', 4, x, y, x + 1, y + 1)
        belt(a, 46, 11); a.l('leath', 1, 1.2, 25, 34, 31, 39, 37, 34); a.P('white', 29.6, 38, 32.6, 38, 31, 43.4, vol=0)
        with a.at(22, 50, 20): a.R('leath', -1.8, -2, 3.6, 8, vol=1); a.R('wood', -1.4, -6, 2.8, 4, vol=1)

    def head(self, a, p):
        a.S('hair', 17, 30, 17, 18, 42, 18, 41, 23, 24, 23, 24, 34, vol=1)
        face(a, p, 'tan', brow='hair'); a.S('hair', 25, 29, 29, 32, 34, 32.4, 40, 29, 39, 33, 33, 36, 27, 34, vol=1); lip(a, p, 'tan')
        a.S('grey', 14, 32, 14, 18, 19, 8, 30, 5, 40, 8, 45, 17, 43, 21, 30, 17.6, 21, 21, 21, 33, vol=3)
        for k, x in ((-1, 20), (1, 38)): a.P('grey', x - 4, 9, x + k * 2, 0, x + 4, 8, vol=1); a.tone('red', 1, x, 5, x, 6)
        a.S('silver', 25, 17, 27, 12, 35, 12, 38, 16.6, 32, 18.4, vol=1); a.flat(K, 0, 30, 12.4, 33, 12.4, 32, 14.4)
        a.tone('gold', 3, 24, 11, 25, 11, 37, 11, 38, 11); a.P('white', 26, 17.6, 28.4, 17.6, 27.2, 21, vol=0); a.P('white', 35, 17.4, 37.4, 17.4, 36.2, 20.6, vol=0)

    def weapon(self, a, p): bow(a, p, 20, 8, 'leath', 3.6, 3, 'dfur')

    def fx(self, a, p):
        if p.f <= 4 and p.f >= 1: paw(a, bows.tx(self), 2, 'red', .7 + p.f * .2, 3); ring(a, bows.tx(self), 2, 4 + p.f * 1.8, 4 + p.f * 1.8, 'red', 3, 1.2)
        fly(a, p, self)
        if p.f in (7, 8): burst(a, bows.tx(self) - 4, 36, 12, 'red', 8, p.f * 14)


def owl(a, x, y, s, p, mat='dfur', eye='gold'):
    with a.at(x, y, 0, s):
        a.S(mat, -6, -6, 0, -9, 6, -6, 7, 3, 3, 9, -3, 9, -7, 3, vol=2); a.S('fur', -3, 0, 3, 0, 3, 6, 0, 8, -3, 6, vol=1)
        for k in (-1, 1):
            a.P(mat, k * 3, -8, k * 7, -12, k * 7, -5, vol=1); a.E('fur', k * 3, -3.4, 3, 3, vol=0); a.E(eye, k * 3, -3.4, 1.8, 1.8 if not p.blink else .6, vol=0, lift=1); a.tone(K, 0, k * 3 - .5, -4)
        a.P('gold', -1.2, -2, 1.2, -2, 0, 1.4, vol=0)


class Sledopyt(Archer):
    id, name, tier, skill = 'sledopyt', 'Следопыт', 2, 'Чутьё следопыта'
    size = .95; sleeve = 'dgold'; cuff = 'leath'; glove = 'leath'; smear = 'aqua'; fl = 'aqua'; fl2 = 'navy'; ahead = 'lime'; sk = 'cast'; far = ()
    cast = dict(hand=(48, 45), wa=86, lean=2, bob=4, off=(24, 22))
    look = 'Енотовая шапка с хвостом, охряный плащ, сова на плече. Видит ловушки и невидимок.'

    def legs(self, a, p): legs(a, p, 'leath', 'brown', cuff='dgold')
    def back(self, a, p):
        cape(a, p, 'dgold', 16, 55, trim='leath'); quiver(a, 14, 38, -26 + p.sway, 'leath', 'dgold', ('aqua', 'white', 'aqua'))

    def body(self, a, p):
        torso(a, 'leath', 11); skirt(a, p, 'dgold', w=14, hem=55, open_=2, trim='leath')
        a.l('dfur', 1, 3, 41, 34, 21, 46); a.l('dfur', 4, 1, 41, 33, 21, 45); belt(a, 46, 11, 'brown'); pouch(a, 23, 50, .8, 'aqua', False)
        a.L('gold', 1.4, 38, 47, 38, 50, vol=0); a.E('gold', 38, 52, 3.2, 3.2, vol=1); a.E('white', 38, 52, 1.8, 1.8, vol=0); a.l('ruby', 2, 1, 38, 52, 39, 51)   # компас
        a.S('dgold', 17, 37, 20, 32, 41, 32, 44, 37, 37, 39, 31, 41, 24, 39, vol=2); a.gem('aqua', 31, 36, 1.8)

    def head(self, a, p):
        s = p.sway
        a.L('dfur', 7, 17, 14, 9, 20, 6 + s, 29, vol=2); a.L('fur', 5, 11, 18.4, 9.4, 20, vol=1); a.L('fur', 5, 7.4 + s * .5, 24, 6.6 + s * .7, 26, vol=1); a.E('coal', 5.6 + s, 31, 3, 3, vol=1)
        a.S('hair', 17, 31, 17, 18, 42, 18, 41, 23, 24, 23, 24, 34, vol=1)
        face(a, p, 'tan', brow='hair', glow='aqua'); beard(a, 'hair', -1); lip(a, p, 'tan')
        a.S('dfur', 15, 20, 16, 9, 24, 4, 36, 4, 43, 9, 44, 18, 30, 15.4, vol=2)
        a.S('fur', 14, 20, 30, 14.6, 44, 17.4, 43, 20.4, 30, 18, 16, 23, vol=1); a.l('coal', 1, 2.4, 24, 10, 28, 11.6); a.l('coal', 1, 2.4, 39, 10, 35, 11.4); a.tone('gold', 3, 26, 10, 37, 10)

    def weapon(self, a, p): bow(a, p, 21, 7.5, 'wood', 3.6, 3, 'aqua', 'dgold'); a.l('aqua', 3, 1.4, -9, .6, -9, 3); a.l('aqua', 3, 1.4, 9, .6, 9, 3)
    def offhand(self, a, p):
        if p.pose == 'skill': fistshape(a, self.glove)
        else: Archer.offhand(self, a, p)

    def fx(self, a, p):
        eye(a, 31, -4, min(1, p.f / 3) if p.f < 8 else .5, 'aqua')
        ring(a, 34, 58, 8 + p.f * 4.6, 2 + p.f * .9, 'aqua', 3, 1.6)
        for i in range(4):                                              # проступают следы и капкан
            if p.f > 2 + i * .7: paw(a, 52 + i * 8, 58 + (i % 2) * 5, 'aqua', .8, 4)
        if p.f >= 5: trap(a, 82, 60, 1, 0)


def eye(a, x, y, s, mat, big=1):
    if s < .2: return
    with a.at(x, y, 0, s * big, s * big):
        a.S(mat, -13, 0, 0, -7, 13, 0, 0, 7, vol=1); a.S('white', -8, 0, 0, -4.4, 8, 0, 0, 4.4, vol=0); a.E(mat, 0, 0, 3.4, 4, vol=1); a.E(K, 0, 0, 1.2, 3, vol=0)


def trap(a, x, y, s=1, shut=0, mat='steel'):
    with a.at(x, y, 0, s):
        for k in (-1, 1):
            with a.at(0, 0, k * -(8 - 52 * shut)):
                a.L(mat, 2.4, 0, 0, k * 9, -1, vol=1)
                for i in range(3): a.P(mat, k * (3 + i * 3) - 1.2, -1, k * (3 + i * 3) + 1.2, -1, k * (3 + i * 3), -5, vol=0, lift=1)
        a.E('ruby', 0, 0, 2, 1.4, vol=0)


class Eger(Archer):
    id, name, tier, skill = 'eger', 'Егерь', 3, 'Чутьё егеря'; pet = 'owl'
    size = .98; sleeve = 'olive'; cuff = 'dfur'; glove = 'leath'; aw = 8; smear = 'aqua'; fl = 'white'; fl2 = 'leath'; ahead = 'lime'; hand = (54, 36); wa = 86; sk = 'cast'; far = ()
    cast = dict(hand=(53, 32), wa=84, lean=-1, bob=-1, off=(9, 24))
    look = 'Старый лесной смотритель: войлочная шляпа с пером, потёртая куртка, волчий воротник. Рог, моток верёвки, снятые капканы на поясе и белая сова на плече.'

    def legs(self, a, p): legs(a, p, 'leath', 'dfur', w=8, cuff='leath')
    def back(self, a, p):
        s = p.sway * 1.5
        a.P('leath', 17, 33, 43, 33, 48 + s, 50, 47 + s, 58, 40 + s, 56, 33 + s, 59, 26 + s, 56, 19 + s, 59, 11 + s, 57, 12 + s, 46, vol=3)
        a.l('leath', 1, 1.4, 20 + s, 44, 18 + s, 56); a.l('leath', 1, 1.4, 41 + s, 44, 43 + s, 55)
        quiver(a, 12, 38, -26 + p.sway, 'dfur', 'leath', ('white', 'dfur', 'white'), 1.05)

    def body(self, a, p):
        torso(a, 'olive', 12); skirt(a, p, 'olive', w=15, hem=56, open_=3)
        a.P('linen', 28, 32, 35, 32, 34, 40, 31, 42, 28, 39, vol=1); a.l('olive', 0, 1.2, 31, 41, 31, 47)
        for y in (43, 46): a.tone('fur', 3, 32, y, 33, y)
        a.R('leath', 21, 39, 5, 5, vol=1); a.l('leath', 1, 1, 21, 40, 26, 40)                    # заплата-карман
        a.l('leath', 0, 3.4, 41, 34, 21, 47); a.l('leath', 3, 1.2, 41, 33, 21, 46); belt(a, 47, 12, 'leath', 'steel')
        a.S('fur', 19, 50, 24, 48, 28, 51, 27, 56, 22, 56, 24, 53, vol=2); a.l('leath', 1, 1.6, 22, 49, 24, 51); a.E('leath', 20, 51, 2.2, 2.6, vol=1)     # охотничий рог
        with a.at(41, 52): ring(a, 0, 0, 3.6, 4.6, 'linen', 1, 3); ring(a, 0, 0, 3.6, 4.6, 'linen', 2, 1.4)                                                  # верёвка
        trap(a, 33, 54, .5); furcollar(a, 'grey', 14, 33.5, 3.6)

    def head(self, a, p):
        a.S('silver', 17, 32, 17, 18, 42, 17, 42, 23, 24, 23, 24, 34, vol=1)
        face(a, p, 'tan', brow='silver', evil=True, glow='aqua', smile=0); beard(a, 'silver', -1); lip(a, p, 'tan')
        a.l('tan', 0, 1, 24, 26, 27, 29)
        a.S('olive', 19, 16, 20, 7, 27, 3, 31, 5, 36, 3.4, 41, 8, 42, 15, 30, 13.6, vol=3); a.l('olive', 1, 1.4, 29, 5, 31, 9)      # мятая тулья
        a.P('leath', 18.6, 11.6, 30, 9.6, 42, 11.4, 42.4, 15, 30, 13.6, 18, 16, vol=1); a.P('white', 35, 9, 38, 9.4, 36, 15, vol=0)      # ремешок с клыком
        a.S('olive', 10, 21, 17, 14, 30, 13.6, 44, 13, 51, 17.6, 44, 20, 31, 18, 17, 22.4, vol=2)
        feather(a, 23, 11, 34, 'dfur', .6, p.sway)
        if self.pet and not getattr(p, 'nopet', 0): owl(a, 10, 22 + p.sway * .5, .95, p, 'white', 'aqua')

    def weapon(self, a, p):
        bow(a, p, 23, 8, 'leath', 4.2, 4, 'dfur', 'fur')
        for x in (-12, -9, 9, 12): a.l('fur', 2, 1.6, x, 1 + 2 * p.draw, x, 4 + 2 * p.draw)

    def fx(self, a, p):
        q = min(1, p.f / 3) if p.f < 8 else .5
        eye(a, 31, -8, q, 'aqua', 1.35); burst(a, 31, -8, 24 * q, 'aqua', 12, p.f * 6, 1.4, 3, .82)
        ring(a, 32, 58, 10 + p.f * 4.6, 2 + p.f, 'aqua', 3, 1.8); ring(a, 32, 58, 4 + p.f * 4.4, 1 + p.f * .9, 'aqua', 4, 1)
        for i, (x, y) in enumerate(((-16, 56), (72, 52), (84, 62), (2, 66))):      # все ловушки поля видны и захлопнуты
            if p.f > 2 + i * .5: trap(a, x, y, .9, min(1, max(0, p.f - 5)) , 'aqua')


class Lovchiy(Archer):
    id, name, tier, skill = 'lovchiy', 'Ловчий', 2, 'Пригвоздить'
    size = .95; sleeve = 'ginger'; cuff = 'leath'; glove = 'dfur'; smear = 'ginger'; fl = 'ginger'; fl2 = 'leath'; aw = 8; amat = 'steel'; abig = 1.35
    look = 'Рыжая куртка, шрам, сеть и капкан за спиной. Тяжёлые стрелы-гарпуны пришпиливают зверя к земле.'

    def legs(self, a, p): legs(a, p, 'leath', 'dfur', w=8, cuff='ginger')

    def back(self, a, p):
        s = p.sway
        with a.at(12, 38, -8 + s):                                         # свёрнутая сеть
            a.S('linen', -8, -8, 0, -11, 8, -8, 9, 6, 0, 13, -9, 8, vol=2)
            for i in (-6, -2, 2, 6): a.l('wood', 1, 1, i - 4, -8, i + 4, 9); a.l('wood', 1, 1, i + 4, -8, i - 4, 9)
        quiver(a, 16, 30, -26 + s, 'leath', 'steel', ('ginger', 'white', 'ginger'), 1.05)

    def body(self, a, p):
        torso(a, 'ginger', 11.5); skirt(a, p, 'leath', w=14, hem=55, open_=1)
        a.S('leath', 23, 33, 31, 32, 39, 33, 38, 45, 31, 48, 24, 45, vol=2)
        for y in (37, 41): a.l('steel', 3, 1.4, 25, y, 37, y)
        belt(a, 46, 11.5, 'dfur', 'steel'); trap(a, 23, 54, .62); chain(a, 20, 48, 23, 52, 'silver')
        pads(a, 'leath', 'steel', 1.05); a.P('steel', 13, 32, 17, 31, 13, 24, vol=1); a.P('steel', 44, 31, 48, 32, 49, 24, vol=1)
        scarf(a, 'red', 33)

    def head(self, a, p):
        a.S('coal', 17, 30, 17, 17, 23, 9, 38, 9, 43, 17, 41, 22, 24, 23, 24, 34, vol=2)
        face(a, p, 'tan', brow='coal', evil=True); a.S('coal', 24, 29, 29, 32, 34, 32.4, 40, 28.4, 39, 33, 33, 36.6, 26, 34, vol=1); lip(a, p, 'tan')
        a.l('tan', 0, 1.2, 25, 21, 29, 29)
        a.S('red', 16, 20, 18, 14.6, 30, 12, 42, 14, 43, 18, 30, 16, vol=1); a.S('red', 17, 17, 9, 17 + p.sway, 5, 22 + p.sway, 11, 21, vol=1)
        a.S('coal', 21, 12, 24, 4, 29, 8, 33, 2, 36, 8, 42, 6, 41, 13, 30, 11, vol=2)

    def weapon(self, a, p):
        bow(a, p, 21, 7, 'steel', 4.2, 3, 'leath', None)
        for s in (-1, 1): a.P('steel', s * 20 * (1 - .15 * p.draw), 3 + 5.5 * p.draw, s * 25 * (1 - .15 * p.draw), 5 * p.draw, s * 21 * (1 - .15 * p.draw), 7 + 5.5 * p.draw, vol=1)

    def fx(self, a, p):
        if p.f <= 4: burst(a, *mz(p, 6), 2 + p.f * 1.8, 'glow', 6, p.f * 14, 1.2)
        fly(a, p, self, ang=8); X = bows.tx(self)
        if p.f >= 7:
            with a.at(X, 60, 205): self.arrow(a, -4)                       # стрела в земле, цепь держит зверя
            chain(a, X, 58, X - 14, 64, 'silver'); chain(a, X, 58, X + 14, 64, 'silver'); trap(a, X, 65, 1.1, .5 if p.f < 8 else .9)
            if p.f == 7: burst(a, X, 58, 13, 'glow', 8, 10)


class MasterOkhoty(Archer):
    id, name, tier, skill = 'master_okhoty', 'Мастер охоты', 3, 'Большая охота'
    size = .98; sleeve = 'tan'; cuff = 'fur'; glove = 'dfur'; aw = 9; smear = 'red'; fl = 'red'; fl2 = 'wine'; ahead = 'white'; hand = (54, 36); wa = 86; abig = 1.3
    look = 'На плечах шкура медведя, пасть вместо шлема, боевая раскраска. Лук из бивней, ожерелье из клыков.'

    def legs(self, a, p): legs(a, p, 'leath', 'dfur', w=9, cuff='fur')

    def back(self, a, p):
        cape(a, p, 'brown', 21, 59); s = p.sway
        for x in (9, 17, 26, 35, 45): a.P('brown', x - 4 + s, 55, x + 4 + s, 55, x - 1 + s * 1.4, 62, vol=1)
        for k in (-1, 1):                                               # лапы
            with a.at(30 + k * 20, 51 + (k > 0) * -2, k * -14): a.S('brown', -4, -10, 4, -10, 5, 2, 0, 5, -5, 2, vol=2); [a.P('white', x - 1, 3, x + 1, 3, x, 8, vol=0) for x in (-3, 0, 3)]
        quiver(a, 12, 36, -26 + s, 'dfur', 'fur', ('red', 'white', 'red'), 1.1)

    def body(self, a, p):
        torso(a, 'tan', 12.5); skirt(a, p, 'dfur', w=15, hem=56)
        a.l('tan', 1, 1.2, 25, 40, 31, 41.6, 37, 40); a.l('tan', 1, 1, 31, 36, 31, 45)
        for y in (38, 43): a.l('red', 2, 1.8, 34, y, 40, y - 2)
        belt(a, 48, 12, 'leath', 'white', 4.4)
        with a.at(32.5, 49, 0, .62): a.S('white', -5, -5, 5, -5, 6, 1, 2.6, 5, -2.6, 5, -6, 1, vol=1); a.flat(K, 0, -3.4, -1.4, -.8, -1.4, -1, 1.4, -3.2, 1); a.flat(K, 0, 3.4, -1.4, .8, -1.4, 1, 1.4, 3.2, 1)
        a.S('brown', 13, 39, 15, 31, 22, 29, 40, 29, 47, 31, 49, 39, 41, 37, 37, 33, 25, 33, 21, 37, vol=2)
        a.l('leath', 0, 1.2, 23, 34, 31, 39, 39, 34)
        for i, x in enumerate((24, 27.4, 31, 34.6, 38)): y = 35.4 + (2 - abs(i - 2)) * 1.4; a.P('white', x - 1.4, y, x + 1.4, y, x, y + 4.6, vol=0)

    def head(self, a, p):
        a.S('brown', 12, 36, 12, 18, 18, 7, 31, 1, 43, 5, 48, 17, 47, 33, 40, 38, 21, 39, vol=3)
        a.S(K, 19, 28, 23, 19, 34, 16, 43, 20, 43, 30, 37, 36, 26, 36, vol=0, ink=False)
        face(a, p, 'tan', brow='coal', evil=True); beard(a, 'coal', 1); lip(a, p, 'tan')
        a.l('red', 2, 1.6, 26, 27.6, 29.6, 27.6); a.l('red', 2, 1.6, 36, 27.4, 39.6, 27.2)
        for k, x in ((-1, 18), (1, 43)): a.E('brown', x, 4.6, 5, 5, vol=2); a.E('dfur', x + k * -.4, 5, 2.4, 2.4, vol=0, ink=False)     # морда медведя
        a.S('brown', 18, 19, 20, 7, 31, 1.6, 43, 6, 46, 17, 39, 20, 31, 20.8, 23, 21, vol=3); a.S('dfur', 25, 17, 27, 10, 36, 9.6, 39, 16.4, 32, 19, vol=2, lift=1); a.S(K, 29, 11, 31.6, 9.4, 35, 10.6, 32, 13.4, vol=0)
        for x in (24, 38): a.flat('ruby', 3, x, 7.6, x + 3, 8, x + 2.6, 10, x + .4, 10)
        for x in (24, 29, 35, 40): a.P('white', x - 1.4, 19.6, x + 1.4, 19.6, x, 24.6 if x in (24, 40) else 22.6, vol=0)

    def weapon(self, a, p):
        L, D = bow(a, p, 23, 9, 'linen', 5.4, 5, 'linen', None, 'white')     # голый костяной лук: ни обмоток, ни подвесок, иначе он сливается со шкурой
        for i in (-6, -4, 4, 6): t = i / 8; a.l('linen', 1, 1, t * L - .4, D * abs(t) ** 1.7 - 1.4, t * L + .6, D * abs(t) ** 1.7 + 1.6)      # трещинки на бивнях

    def fx(self, a, p):
        if 1 <= p.f <= 5:                                                  # за спиной встаёт медведь-призрак
            a.use('fxback'); h = min(1, p.f / 3)
            with a.at(29, 4, 0, 1.6 * h):
                for k in (-1, 1): a.E('wine', k * 12, -15, 5.4, 5.4, vol=2); a.E('red', k * 12, -14.6, 2.6, 2.6, vol=1, ink=False)
                a.S('wine', -20, 28, -19, 0, -12, -15, 0, -18, 12, -15, 19, 0, 20, 28, vol=4)
                for k in (-1, 1): a.P('glow', k * 4, -8, k * 10, -11, k * 9, -6.6, vol=0)
                a.S('red', -5, -5, 0, -8, 5, -5, 6, 0, -6, 0, vol=2); a.E(K, 0, -6, 2.4, 1.6, vol=0)
                for k in (-1, 1): a.P('white', k * 15 - 1, 6, k * 21, 2, k * 25, 12, k * 19, 11, vol=1)
            a.use('fx')
        fly(a, p, self)
        i = p.f - 6
        if 0 < i < 4:
            x, y = bows.tx(self) - 4, 34
            for k in (-1, 0, 1):                                            # след когтей
                q = (.5, 1, 1, .7)[i]; u = x + k * 8; w = (3, 4, 3, 1.4)[i]
                a.l('ruby', 1, w + 2, u + 6, y - 16, u + 6 - 12 * q, y - 16 + 32 * q); a.l('ruby', 4, w * .6, u + 6, y - 16, u + 6 - 12 * q, y - 16 + 32 * q)


ALL = [Luchnik, Arbaletchik, TyazhelyArbaletchik, Snayper, OsadnyyStrelok, Ballistariy, MasterBallisty, VolnyStrelok, LesnoyStrelok, LesnoyAtaman, KorolLesa,
       YadovityStrelok, Otravitel, Gadyuka, Aspid, Okhotnik, Sledopyt, Eger, Lovchiy, MasterOkhoty]
PARENT = dict(arbaletchik='luchnik', tyazhely_arbaletchik='arbaletchik', snayper='tyazhely_arbaletchik', osadnyy_strelok='arbaletchik', ballistariy='osadnyy_strelok', master_ballisty='ballistariy', volny_strelok='luchnik', lesnoy_strelok='volny_strelok',
              lesnoy_ataman='lesnoy_strelok', korol_lesa='lesnoy_ataman', yadovity_strelok='volny_strelok', otravitel='yadovity_strelok', gadyuka='otravitel', aspid='otravitel',
              okhotnik='luchnik', sledopyt='okhotnik', eger='sledopyt', lovchiy='okhotnik', master_okhoty='lovchiy')
TITLE = 'Ветка Лучника'; START = 'korol_lesa'
LINES = [['Арбалеты', 'luchnik arbaletchik tyazhely_arbaletchik snayper'], ['Осадные арбалеты', 'luchnik arbaletchik osadnyy_strelok ballistariy master_ballisty'], ['Вольный лес', 'luchnik volny_strelok lesnoy_strelok lesnoy_ataman korol_lesa'], ['Яд: Гадюка', 'luchnik volny_strelok yadovity_strelok otravitel gadyuka'], ['Яд: Аспид', 'luchnik volny_strelok yadovity_strelok otravitel aspid'], ['Следопыты', 'luchnik okhotnik sledopyt eger'], ['Звероловы', 'luchnik okhotnik lovchiy master_okhoty']]
