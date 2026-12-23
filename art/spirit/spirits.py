"""Ветка Духа: 18 бойцов. Тело из дымки без ног, хвост тает в воздухе; предмет в руке настоящий."""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton')]
from engine import Fighter
from kit import d, INK
from units import belt, pads, chain, feather, burst, ring, crown
import bows
from skeletons import flames, horn, runner, bonepads
K = INK


# ------------------------------------------------------------------ детали
def tail(a, p, mat, w=11, L=62, curl=9, forks=1, top=44):
    """хвост призрака: от пояса сужается и волной уходит в завиток"""
    s = p.sway * 2.4 - p.stride * 3
    for i in reversed(range(forks)):
        k = i - (forks - 1) / 2; q = math.sin(p.t * 6.28 + i * 2) * 1.8; W = w * (1 if forks == 1 else .8); x = 30 + k * 8
        a.S(mat, x - W, top, x + W, top, x + W * .86 + 1, top + 6, x + W * .5 + 2 + s * .3, L - 7, x - curl * .3 + s * .7, L - 2, x - curl - 3 + s + q, L, x - curl - 7 + s + q, L - 3.4,
            x - curl - 3 + s + q, L - 3.6, x - curl * .7 + s * .7, L - 6, x - W * .75, top + 9, vol=3)


def torso(a, p, mat, w=12, y=32, lo=48, lt=None):
    a.S(mat, 30 - w, y + 3, 30 - w * .5, y - 1, 31 + w * .5, y - 1, 31 + w, y + 3, 31 + w * .9, lo, 31, lo + 3, 30 - w * .9, lo, vol=3)
    if lt: a.l(lt, 3, 1.2, 25, y + 3, 28, lo - 4, 26, lo + 1); a.l(lt, 1, 1.2, 36, y + 4, 35, lo - 2)


def robe(a, p, mat, w=12, wide=18, lo=60, trim=None, top=32, n=4):
    s = p.sway * 1.8; e = []
    for i in range(n * 2 + 1): t = i / n / 2; e += [31 + wide - 2 * wide * t + s, lo - (9 if i % 2 else 0) - abs(t - .5) * 7 + (i * 5 % 3)]
    a.P(mat, 30 - w, top + 2, 26, top - 1, 36, top - 1, 31 + w, top + 2, *e, vol=4)
    if trim: a.l(trim, 3, 1.4, *e)


def gface(a, p, eye='white', mouth='o', look='sad', s=1, y=0):
    """лицо призрака: тёмные провалы и горящие зрачки"""
    with a.at(33, 22 + y, 0, s), a.at(-33, -22):
        for k, x in ((-1, 27), (1, 39)):
            if p.blink or p.hurt: a.l(K, 0, 1.6, x - 2.6, 22 + (k if look == 'mad' else 0), x + 2.6, 22 - (k if look == 'mad' else 0)); continue
            if look == 'mad': a.P(K, x - 3.4, 19 + k * 1.6, x + 3.4, 19 - k * 1.6, x + 2.8, 25, x - 2.8, 25, vol=0, ink=False)
            elif look == 'sad': a.S(K, x - 3, 20 - k, x, 18, x + 3, 20 + k, x + 2.6, 25, x - 2.6, 25, vol=0, ink=False)
            else: a.E(K, x, 21.6, 3.4, 4, vol=0, ink=False)
            a.E(eye, x + .8, 22, 1.7, 1.9, vol=0, ink=False, lift=2)
        m = 4.4 if p.mouth else 1.6 if p.hurt else 0
        if mouth == 'o': a.E(K, 33, 30 + m * .3, 2.6 + m * .2, 1.8 + m, vol=0, ink=False)
        elif mouth == 'grin': a.S(K, 26, 28, 33, 30, 40.6, 27, 38, 31 + m, 33, 32.6 + m, 28, 31 + m, vol=0, ink=False); [a.P('white', x, 29.2, x + 2, 29.2, x + 1, 31.2, vol=0, ink=False) for x in (28, 32, 36)]
        elif mouth == 'scream': a.S(K, 28.6, 28, 33, 26.8, 37.6, 28, 38, 33 + m, 33, 36 + m, 28.4, 33 + m, vol=0, ink=False); a.S('wine', 30.4, 32 + m, 33, 31 + m, 35.8, 32 + m, 33, 34.6 + m, vol=0, ink=False)
        elif mouth == 'line': a.l(K, 0, 1.6 + m, 30, 30, 36.6, 29.6)


def ghead(a, mat, y=0, w=1, peak=0, side=-1):
    """голова-капля"""
    with a.at(31, 21 + y, 0, w, 1), a.at(-31, -21):
        if peak: a.P(mat, 23, 9, 27, 3, 31 + side * 6, 1 - peak, 31 + side * 14, -1 - peak + 3, 31 + side * 11, 5, 31 + side * 12, 13, vol=2)
        a.S(mat, 17, 22, 18.6, 11, 26, 5.4, 36, 5.4, 43.6, 11, 45.4, 22, 43, 31, 36, 36.4, 26, 36.4, 19, 31, vol=4)


def ghair(a, p, mat, L=16, n=5, wild=0, top=8):
    """пряди позади головы"""
    for i in range(n):
        k = i / (n - 1) * 2 - 1; q = math.sin(p.t * 6.28 + i * 1.7) * 1.8; x = 31 + k * 13
        a.S(mat, x - 4, top + 8, 31 + k * 9, top, x + 4, top + 8, x + 3 + k * wild + q, 26 + L * .6, x + k * (4 + wild * 1.8) + q * 1.6, 30 + L + abs(k) * -3 - wild * 1.2, x - 3 + k * wild + q, 26 + L * .6, vol=2)


def icicle(a, x, y, L, q=0, mat='ice', w=2.2):
    with a.at(x, y, q): a.P(mat, -w, 0, w, 0, .4, L, vol=1); a.l(mat, 4, 1, -w * .4, 1, 0, L * .6)


def flake(a, x, y, r, q=0, mat='ice', w=1.6):
    for i in range(3):
        u, v = d(q + i * 60); a.l(mat, 4, w, x - u * r, y - v * r, x + u * r, y + v * r)
        for k in (-1, 1):
            for j in (-1, 1): m, n = d(q + i * 60 + j * 45 + (180 if k < 0 else 0)); a.l(mat, 3, 1, x + u * r * .55 * k, y + v * r * .55 * k, x + u * r * .55 * k + m * r * .3, y + v * r * .55 * k + n * r * .3)


def snow(a, p, r=25, lanes=6, m=3):
    """снег медленно кружит и падает вокруг самого бойца, не выходя за его клетку; ближние снежинки проходят перед ним.
    На каждой дорожке m одинаковых снежинок: за цикл каждая доходит до места следующей, поэтому повтор не виден"""
    for i in range(lanes * m):
        k = i % lanes; t = ((p.t + i // lanes) / m + k * .39) % 1; q = k * 6.28 / lanes + t * 2.6
        x = 31 + r * (.6 + .4 * min(1, t * 2.5)) * math.cos(q); y = -12 + 71 * t + 3 * math.sin(q); a.use('fxfront' if math.sin(q) > 0 else 'fxback')
        if t > .94: a.tone('white', 3, x - 1, y, x + 1, y)              # легла на землю и тает
        elif k % 3 == 0: flake(a, x, y, 2.6, q * 40, w=1)
        elif k % 3 == 1: a.star(x, y, 'white', 1)
        else: a.tone('white', 4, x, y, x + 1, y)
    a.use('fxback')


def zigzag(a, x, y, x2, y2, mat='glow', n=4, w=2.4, seed=0):
    pts = []
    for i in range(n + 1): t = i / n; k = 0 if i in (0, n) else (4 if (i + seed) % 2 else -4); q = math.hypot(x2 - x, y2 - y) or 1; pts += [x + (x2 - x) * t - (y2 - y) / q * k, y + (y2 - y) * t + (x2 - x) / q * k]
    a.l(mat, 2, w + 1.4, *pts); a.l(mat, 4, w * .6, *pts)


def thing(a, i, x, y, q=0, s=1):
    """домашняя утварь, которой швыряются духи"""
    with a.at(x, y, q, s):
        i %= 8
        if i == 0: a.S('rust', -4, -3, 4, -3, 5.4, 2, 3, 6, -3, 6, -5.4, 2, vol=2); a.L('rust', 2, -4, -4, 4, -4, vol=1)            # горшок
        elif i == 1: a.L('wood', 1.8, -3, -6, -3, 6, vol=1); a.L('wood', 1.8, 3, 0, 3, 6, vol=1); a.L('wood', 2.4, -3, 0, 4, 0, vol=1); a.L('wood', 1.8, -3, -5, -3, -1, vol=0)   # стул
        elif i == 2: a.P('red', -5, -4, 4, -4, 5, 4, -4, 4, vol=1); a.l('paper', 3, 1.4, -4, 3, 4, 3); a.tone('gold', 3, -1, -1, 1, -1)                       # книга
        elif i == 3: a.E('silver', 0, 0, 5, 5, vol=1); a.E('silver', 0, 0, 2.6, 2.6, vol=1)                                                              # тарелка
        elif i == 4: a.L('steel', 1.8, 0, 6, 0, -3, vol=0); a.E('steel', 0, -5, 2.4, 3, vol=1)                                                           # ложка
        elif i == 5: a.S('green', -2.4, -1, -1.4, -3, -1.4, -7, 1.4, -7, 1.4, -3, 2.4, -1, 2.6, 6, -2.6, 6, vol=1)                                       # бутыль
        elif i == 6: a.P('dfur', -6, -3, 5, -5, 6, 3, -4, 5, vol=2); a.l('dfur', 1, 1.2, -3, 0, 3, -1)                                                   # обломок
        else: a.L('wood', 3.4, -8, 2, 8, -2, vol=1); a.P('wood', 8, -4, 11, -3, 8, 0, vol=0)                                                             # доска


def orbit(a, p, ids, r=30, ry=9, y=34, s=1, sp=1, front=True, back=True):
    for i, k in enumerate(ids):
        q = 6.28 * (p.t * sp + i / len(ids)); z = math.sin(q)
        if (z >= 0 and front) or (z < 0 and back): thing(a, k, 31 + r * math.cos(q), y + ry * z + 3 * math.sin(q * 2 + i), q * 57 + i * 40, s * (1 + .16 * z))


def circle(a, p, k, r=26, ry=10, y=44, s=.85, n=3):
    """n одинаковых вещей спокойно ходят полным кругом: спереди видны, сзади прячутся за бойца. За цикл каждая доходит
    до места следующей, поэтому круг не прерывается"""
    if p.pose == 'skill': return                              # в умении кружит уже всё подряд
    for i in range(n):
        q = 6.283 * (p.t + i) / n; z = math.sin(q); a.use('fxfront' if z > 0 else 'fxback'); thing(a, k, 31 + r * math.cos(q), y + ry * z, q * 57.3, s * (1 + .15 * z))
    a.use('fxback')


class Ghost(Fighter):
    hover = 3; dies = 'dissolve'; arm = 'wisp'; aw = 8; mat = 'mist'; eye = 'white'; sleeve = 'mist'; glove = 'mist'; smear = 'mist'; fade = 54; offfree = True; kind = 'punch'
    hand = (47, 50); off = (14, 50); wa = 0; wlen = 8; reach = 13; tw = 11; forks = 1; curl = 9; tl = 63; blend = True
    def palm(self, a):
        a.S(self.glove, -4, -2, 0, -4, 4, -2, 4.4, 2, 1, 4, -3.6, 3, vol=2); a.l(self.glove, 1, 1, 1, -2, 1, 1)
    def fist(self, a, p): self.openhand(a, p.fh - p.wa) if self.kind == 'punch' and p.pose != 'attack' else self.palm(a)
    def legs(self, a, p): tail(a, p, self.mat, self.tw, self.tl, self.curl, self.forks)
    def back(self, a, p): pass


def neck(a, mat, y=33, w=8):
    """голова без шва переходит в тело, как у простыни"""
    a.S(mat, 31 - w, y, 31, y + 1, 31 + w, y, 31 + w + 1, y + 6, 31, y + 9, 30 - w, y + 6, vol=0, ink=False)


def claws(a, mat, n=3, L=5):
    for i in range(n): k = i - (n - 1) / 2; a.P(mat, k * 2.6 - 1.2, -2, k * 2.6 + 1.2, -2, k * 3.6, -2 - L, vol=0)


# ================================================================== тир 0
class Ogonyok(Ghost):
    id, name, tier, skill = 'ogonyok', 'Огонёк', 0, 'Бесплотный'
    size = .87; mat = 'aqua'; sleeve = 'aqua'; glove = 'aqua'; smear = 'aqua'; aw = 6.6; arm = 'mitt'; offfree = False; hand = (47, 45); off = (15, 45); so = (20, 38); sh = (41, 38); fade = 54; hover = 6
    look = 'Блуждающий огонёк, самый маленький призрак. Круглые глаза, язычок пламени вместо макушки, завитой хвостик. Стены и чужие спины ему не помеха.'

    fist = Fighter.fist
    def legs(self, a, p): pass
    def body(self, a, p):
        s = p.sway * 2 - p.stride * 3; q = math.sin(p.t * 6.28) * 1.6
        a.S('aqua', 19, 30, 31, 27, 43, 30, 42, 41, 38, 50, 29 + s * .5, 57, 19 + s + q, 60, 13 + s + q, 57, 18 + s + q, 56, 22 + s * .6, 51, 20, 42, vol=4)
    def head(self, a, p):
        q = math.sin(p.t * 6.28) * 1.6
        a.S('aqua', 15.6, 26, 17, 16, 23, 10, 27, 3, 25 + q, -4, 33, 0, 39, 8, 45, 15, 46.6, 26, 43, 35, 36, 39, 26, 39, 19, 35, vol=5); neck(a, 'aqua', 34, 9)
        a.S('white', 28, 8, 29 + q * .5, 1, 34, 6, 35, 11, 31, 13, vol=1, ink=False, lift=0)
        for x in (26.6, 38.6):
            if p.blink or p.hurt: a.l(K, 0, 1.8, x - 3, 23, x + 3, 23)
            else: a.E(K, x, 22, 3.5, 5, vol=0, ink=False); a.E('white', x + 1, 20, 1.4, 1.8, vol=0, ink=False); a.tone('aqua', 3, x - 2, 25, x - 1, 25)
        a.E(K, 33, 31, 2, 1.6 + (3 if p.mouth else 0), vol=0, ink=False); a.l('white', 3, 1.8, 20, 28, 22, 28); a.l('white', 3, 1.8, 42.6, 28, 44.4, 28)
    def aura(self, a, p):
        for i in range(4): t = (p.t + i / 4) % 1; a.star(8 + i * 15, 34 - 26 * t, 'aqua', 1)
    def tweak(self, k): f = k['f']; k['dx'] = (0, -2, 8, 24, 40, 54, 40, 20, 4, 0)[f]; k['diss'] = (0, .1, .25, .3, .3, .1, .25, .2, .06, 0)[f]
    def fx(self, a, p):                                         # проходит сквозь чужого бойца
        with a.at(-p.dx * .6, 0):
            x = 60; a.L('brown', 2.6, x - 2, 52, x - 3, 60, vol=1); a.L('brown', 2.6, x + 3, 52, x + 4, 60, vol=1); a.R('wine', x - 5, 40, 11, 13, vol=2); a.E('skin', x, 34, 6, 6, vol=2); a.S('steel', x - 7, 33, x - 5, 27, x, 25, x + 5, 27, x + 7, 33, vol=2)
            a.tone(K, 0, x - 3, 35, x + 1, 35) if p.f in (3, 4, 5, 6) else a.l(K, 0, 1, x - 4, 35, x - 2, 35); a.star(x + 8, 24, 'aqua', 2) if 3 <= p.f <= 6 else None


# ================================================================== мороз
class Prizrak(Ghost):
    id, name, tier, skill = 'prizrak', 'Призрак', 1, 'Ледяное касание'; sk = 'blow'; far = (1,); land = 5
    size = .92; mat = 'white'; sleeve = 'white'; glove = 'white'; smear = 'ice'; halo = 'ice'; aw = 8; arm = 'mitt'; offfree = False; hand = (48, 45); off = (13, 45); so = (19, 38); sh = (42, 38); fade = 55
    look = 'Настоящий призрак в старой простыне: пустые глазницы, рваный край, завитой хвост. От его руки стынет кровь.'
    cast = dict(hand=(54, 34), wa=0, off=(12, 43), lean=4, bob=0)

    fist = Fighter.fist
    def legs(self, a, p): tail(a, p, 'white', 11, 63, 9)
    def body(self, a, p):
        s = p.sway * 1.6 - p.stride * 2
        a.P('white', 20, 30, 42, 30, 45, 42, 48 + s, 55, 43 + s, 52, 40 + s, 58, 35 + s * .8, 53, 30 + s * .8, 59, 26 + s * .8, 53, 20 + s, 57, 18 + s, 51, 13 + s, 53, 17, 42, vol=5)
        for x0, x1 in ((25, 22), (31, 31), (38, 41)): a.l('white', 1, 1.4, x0, 42, x1 + s * .6, 52)
    def head(self, a, p):
        a.S('white', 16.6, 27, 17.4, 15, 24, 6.4, 33, 4.4, 41, 7.6, 46, 16, 46.6, 28, 43, 36, 31, 39, 20, 36, vol=5); neck(a, 'white', 33, 11)
        for x, w in ((26.4, 3.5), (39, 3.8)):
            if p.blink or p.hurt: a.l(K, 0, 1.8, x - 3, 22, x + 3, 22)
            else: a.S(K, x - w, 21, x - 1, 15.6, x + w - .6, 18, x + w, 25, x, 28, x - w, 26, vol=0, ink=False); a.E('ice', x + .6, 21.6, 1.3, 1.6, vol=0, ink=False, lift=1)
        m = 4 if p.mouth else 0; a.S(K, 30, 30, 33, 28.6, 36, 30, 36, 34 + m, 33, 36 + m, 30, 34 + m, vol=0, ink=False)
        a.l('white', 1, 1.2, 21, 11, 24, 9); a.l('white', 1, 1.2, 41, 30, 44, 28)
    def fx(self, a, p):
        if p.f < 5 and a.nofolk != 2: x, y = p.hand; flake(a, x + 2, y - 1, 4 + p.f * 2, p.f * 14)
        chill(a, p, self, 5, .9)


class MorozPrizrak(Ghost):
    id, name, tier, skill = 'moroznyy_prizrak', 'Морозный призрак', 2, 'Стужа'; sk = 'blow'; far = (1,); land = 5
    size = .95; mat = 'ice'; sleeve = 'ice'; glove = 'white'; smear = 'ice'; aw = 8.6; kind = 'thrust'; hand = (48, 42); wa = 14; wlen = 18; off = (13.5, 50)
    cast = dict(hand=(51, 28), wa=-10, off=(9, 28), lean=-1, bob=-1)
    look = 'Саван обледенел, с капюшона свисают сосульки. В руке ледяной шип, изо рта идёт морозный пар.'

    def back(self, a, p): robe(a, p, 'blue', 12, 17, 59, 'ice')
    def body(self, a, p):
        torso(a, p, 'ice', 12, lt='white'); a.S('white', 17, 36, 20, 31, 31, 34, 42, 31, 45, 36, 40, 39, 36, 37, 31, 41, 26, 37, 22, 39, vol=2)
        for x, L in ((20, 6), (24, 4), (29, 7), (35, 5), (41, 7)): icicle(a, x, 38, L)
    def head(self, a, p):
        a.S('blue', 14, 28, 15, 14, 22, 5, 34, 2, 43, 7, 47.4, 18, 46, 31, 40, 38, 23, 38, vol=4); ghead(a, 'ice', 2, .84); gface(a, p, 'white', 'o', 'mad', .95, 1)
        a.S('white', 15, 18, 20, 8, 31, 4, 42, 8, 47, 18, 41, 14.6, 31, 12.6, 21, 15, vol=2)
        for x, L in ((18, 8), (22.6, 4), (27, 5), (36, 4), (40, 6), (44, 9)): icicle(a, x, 15, L)
    def weapon(self, a, p): a.P('ice', -2.4, 7, 2.4, 7, 3.2, -4, 0, -20, -3.2, -4, vol=2); a.l('white', 4, 1, -1, 4, -1, -12); a.P('ice', 2, -4, 7, -9, 3, -9, vol=1)
    def fx(self, a, p):
        if p.f < 5 and a.nofolk != 2:
            for i in range(6): u, v = d(i * 60 + p.f * 20); k = 24 - p.f * 4; flake(a, p.hand[0] + u * k, p.hand[1] + v * k, 2.8 + i % 2, i * 20 + p.f * 12, w=1.2)
        chill(a, p, self, 8, 1.1)


def iceblade(a, L=26, w=3.4):
    a.L('navy', 3, 0, 7, 0, -3, vol=1); a.P('ice', -w, -4, w, -4, w + 1, -L * .6, 1, -L, -w + .6, -L * .7, vol=2); a.l('white', 4, 1.2, -1.4, -6, -1, -L * .75); a.P('ice', w, -10, w + 5, -15, w, -16, vol=1); a.P('ice', -w, -13, -w - 4, -18, -w, -19, vol=1)
    a.P('white', -7, -6, 0, -4.4, 7, -6, 4, -2, -4, -2, vol=1)


class LedPrizrak(Ghost):
    id, name, tier, skill = 'ledyanoy_prizrak', 'Ледяной призрак', 3, 'Холодный след'
    size = .97; mat = 'mist'; sleeve = 'navy'; cuff = 'ice'; glove = 'ice'; smear = 'ice'; aw = 8.6; kind = 'swing'; hand = (50, 43); wa = 12; wlen = 26; swidth = 11; off = (12.5, 50.5); sh = (44.5, 38); so = (16.5, 38); arm = 'sleeve'
    cast = dict(hand=(50, 34), wa=30, off=(9, 38), lean=5, bob=0)
    look = 'Рыцарь, замёрзший в горах: латы изо льда, шлем с ледяными рогами, морозный клинок. За ним стелется скользкая корка.'

    def back(self, a, p): robe(a, p, 'navy', 13, 19, 60, 'ice', n=5)
    def body(self, a, p):
        torso(a, p, 'navy', 12.6); a.S('ice', 19, 34, 31, 32, 43, 34, 41, 42, 31, 48, 21, 42, vol=3); a.l('white', 4, 1.4, 31, 34, 31, 46); a.l('ice', 1, 1.4, 22, 39, 31, 43, 40, 39)
        belt(a, 48, 11.4, 'navy', 'ice')
        for k in (-1, 1):
            with a.at(30 + k * 12, 34, 0, k, 1): a.P('ice', 1, -3, 4, -2, 3, -13, vol=1); a.P('ice', 5, -2, 8, 0, 11, -10, vol=1); a.S('ice', -4, -2, 1, -5, 7, -2, 8, 3, 4, 5, -4, 3, vol=2)
    def head(self, a, p):
        for k, x in ((-1, 20), (1, 43)): horn(a, k, x, 13, .9, 'ice')
        a.S('navy', 17, 32, 17, 18, 23, 10, 40, 10, 45, 18, 45, 32, 38, 37, 24, 37, vol=2); gface(a, p, 'ice', None, 'mad', 1, 1)
        a.S('ice', 16.4, 19, 18, 9, 25, 3.4, 34, 2.4, 42, 6, 46, 16, 45, 20, 39, 16.6, 33.6, 17, 33, 28, 31, 28, 30, 17.4, 23, 17, vol=3); a.l('white', 4, 1.4, 21, 9, 27, 5.4)
        a.P('ice', 17, 26, 24, 30, 30, 31, 38, 30, 45, 26, 44, 34, 38, 38, 25, 38, 18, 34, vol=2)
        for x, L in ((23, 6), (27, 9), (32, 11), (37, 8), (41, 5)): icicle(a, x, 35.6, L, 0, 'white', 2)
    def weapon(self, a, p): iceblade(a, 27, 3.4)
    def tweak(self, k): k['dx'] = (0, -3, 6, 16, 26, 32, 28, 16, 4, 0)[k['f']]
    def fx(self, a, p):
        with a.at(-p.dx * .6, 0):
            n = min(6, p.f + 1)
            for i in range(n):
                x = 8 + i * 13; a.S('ice', x - 8, 61, x - 3, 58.6, x + 5, 59, x + 9, 61.4, x + 3, 63.6, x - 5, 63.4, vol=1, lift=1)
                if i % 2: icicle(a, x, 59, -6 - i % 3 * 3)
            for i in range(5): a.star(10 + i * 15, 48 - (p.f * 3 + i * 7) % 16, 'ice', 1)


class DukhZimy(Ghost):
    id, name, tier, skill = 'dukh_zimy', 'Дух зимы', 4, 'Вьюга'
    size = .95; mat = 'ice'; sleeve = 'blue'; cuff = 'white'; glove = 'ice'; smear = 'ice'; aw = 9.4; kind = 'swing'; hand = (51, 42); wa = 6; wlen = 28; swidth = 14; off = (12, 50.5); sh = (46, 39); so = (15.5, 38); arm = 'sleeve'; forks = 3; tw = 13
    cast = dict(hand=(50, 24), wa=-4, off=(6, 24), lean=-1, bob=-2)
    look = 'Сам Дед Мороз из страшных сказок: корона из ледяных клинков, борода-сугроб, посох со снежинкой. Приносит вьюгу с собой.'

    def back(self, a, p):
        robe(a, p, 'blue', 15, 23, 61, 'ice', n=6)
        for k in (-1, 1):
            for i in range(3): icicle(a, 30 + k * (11 + i * 4), 34 + i * 2, -24 + i * 6, k * (14 + i * 14), 'ice', 3)
    def body(self, a, p):
        torso(a, p, 'blue', 14, lo=50); a.P('white', 28, 33, 35, 33, 35.6, 55, 27.4, 55, vol=2); belt(a, 48, 13, 'silver', 'ice', 3.4)
        for y in (38, 43): a.star(22, y, 'white', 1); a.star(41, y, 'white', 1)
        for k in (-1, 1): a.S('white', 31 + k * 4, 35, 31 + k * 9, 30, 31 + k * 18, 31, 31 + k * 20, 36, 31 + k * 14, 39, 31 + k * 7, 38, vol=3)
    def head(self, a, p):
        a.S('white', 14, 32, 16, 14, 24, 7, 40, 7, 47, 15, 48, 32, 40, 38, 22, 38, vol=3); a.S('ice', 20, 14, 30, 11, 43, 14, 44, 25, 38, 31, 26, 31, 20, 25, vol=2)
        gface(a, p, 'white', None, 'mad', .96, 0); s = p.sway
        a.S('white', 17, 24, 22, 27, 28, 26, 33, 28, 38, 26, 43, 26.6, 46, 23, 45, 34, 40, 42, 36 + s, 51, 31 + s, 55, 28 + s, 48, 21, 41, 17, 33, vol=4)
        for pts in ((24, 31, 27, 38, 28 + s, 45), (33, 31, 33, 40, 32 + s, 49), (40, 31, 38, 38, 36 + s, 45)): a.l('mist', 1, 1.4, *pts)
        if p.mouth: a.S(K, 29, 29, 37, 29, 35.6, 34, 30.6, 34, vol=0, ink=False)
        a.P('ice', 16, 16, 12, 4, 18.6, 8, 20, -1, 26, 6, 31.6, -4, 37, 6, 43, -1, 44.6, 8, 51, 4, 47, 16, 39, 12.6, 31.6, 12, 24, 13, vol=3); a.gem('blue', 32, 8.6, 2.6); a.l('white', 4, 1.2, 31.4, -1, 30, 5)
    def weapon(self, a, p):
        a.L('silver', 3, 0, 18, 0, -20, vol=1); a.l('blue', 2, 1.2, -1.4, 12, 1.4, 8, -1.4, 4, 1.4, 0, -1.4, -4, 1.4, -8, -1.4, -12)
        for i in range(6): u, v = d(i * 60); a.L('ice', 2.2, 0, -24, u * 9, -24 + v * 9, vol=1)
        flake(a, 0, -24, 8.4, 0, 'white', 1.2)
        a.gem('blue', 0, -24, 3)
    def aura(self, a, p): snow(a, p)
    def fx(self, a, p):
        h = min(1, p.f / 3) if p.f < 7 else 1 - (p.f - 6) * .3
        for i in range(3): r = 18 + i * 10; ring(a, 31, 58 - i * 13, r * h + 6, (4 + i) * h + 2, 'ice', 4 - i, 1.8, (p.f * 50 + i * 90, p.f * 50 + i * 90 + 230))
        for i in range(12):
            q = i * .9 + p.f * .55; r = 24 + (i * 11) % 22; x, y = 31 + r * math.cos(q) * h, 32 + (i * 13) % 34 - 12 + 4 * math.sin(q); flake(a, x, y, 2.4 + i % 3, q * 40, w=1.2)


# ================================================================== плач
class Plakalshchitsa(Ghost):
    id, name, tier, skill = 'plakalshchitsa', 'Плакальщица', 2, 'Плач'
    size = .95; mat = 'dusk'; sleeve = 'black'; glove = 'lilac'; smear = 'lilac'; aw = 7.6; hand = (38, 45); off = (22, 45); tw = 12
    cast = dict(hand=(42, 34), wa=0, off=(22, 34), lean=2, bob=2)
    look = 'Вдова в чёрной вуали с белым платочком. Слёзы капают без остановки, и от них опускаются руки у врагов.'

    def back(self, a, p): a.S('black', 13, 28, 18, 8, 31, 3, 44, 8, 49, 28, 51 + p.sway, 54, 42 + p.sway, 50, 31 + p.sway, 56, 20 + p.sway, 50, 11 + p.sway, 54, vol=3)
    def body(self, a, p):
        torso(a, p, 'black', 10.6); robe(a, p, 'dusk', 9, 15, 59, n=4, top=42); a.S('lilac', 25, 33, 31, 38, 37, 33, 35, 41, 31, 43, 27, 41, vol=1); a.gem('silver', 31, 41, 1.8)
    def head(self, a, p):
        ghead(a, 'lilac', 1, .86); gface(a, p, 'white', 'o', 'sad', .94, 0)
        a.S('silver', 17, 24, 19, 11, 26, 13, 31, 9, 38, 12, 44, 11, 46, 24, 42, 17, 33, 14.6, 24, 17, vol=2)
        a.S('black', 13, 30, 14, 13, 22, 4, 34, 1.6, 43, 6, 48, 17, 48.6, 32, 45, 24, 43, 13.6, 32, 9.6, 21, 13.6, 18, 26, vol=3); a.l('lilac', 2, 1.2, 14, 29, 17, 16, 23, 11, 32, 8.4, 43, 11.6, 46, 22)
        for i, x in enumerate((26, 39)): t = (p.t * 2 + i * .5) % 1; a.l('ice', 3, 1.6, x, 25, x - .6, 28); a.E('ice', x - .6, 27 + 10 * t, 1.5, 2, vol=0, ink=False, lift=1)
    def fist(self, a, p): self.openhand(a, -60 - p.wa) if p.pose != 'attack' else self.palm(a)
    def offhand(self, a, p): s = p.sway * 2; a.S('white', -2, 0, 3, 0, 5 + s, 6, 3 + s, 12, 0 + s, 9, -3 + s, 12, -4 + s, 6, vol=1); self.palm(a)
    def fx(self, a, p):
        for r in (0, 1, 2):
            q = p.f * 6 - r * 8
            if q > 4: ring(a, 31, 59, q, q * .24, 'mist', 3, 1.8)
        for i in range(8): t = (p.f / 8 + i * .37) % 1; x = 4 + (i * 19) % 58 + (30 if i % 3 == 0 else 0); a.S('mist', x, 18 + 40 * t, x + 1.8, 23 + 40 * t, x, 25 + 40 * t, x - 1.8, 23 + 40 * t, vol=1)


class Banshi(Ghost):
    id, name, tier, skill = 'banshi', 'Банши', 3, 'Вопль'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .94; mat = 'ecto'; sleeve = 'white'; glove = 'ecto'; smear = 'ecto'; aw = 7.6; hand = (48, 48); off = (13, 48); tw = 11; eye = 'red'; forks = 2; tl = 63
    cast = dict(hand=(53, 26), wa=0, off=(7, 26), lean=3, bob=-2)
    look = 'Белые волосы дыбом, рот до пояса, когтистые руки. Кричит так, что бойцы забывают, чей сейчас ход.'

    def back(self, a, p): ghair(a, p, 'white', 24, 7, 6, 4)
    def body(self, a, p): torso(a, p, 'white', 10.6, lt='ecto'); robe(a, p, 'white', 9, 14, 60, 'ecto', top=42); a.S('ecto', 25, 32, 37, 32, 34, 39, 31, 41, 28, 39, vol=1); a.l('ecto', 1, 1.4, 22, 47, 40, 47)
    def head(self, a, p):
        ghead(a, 'ecto', 1, .84); gface(a, p, 'red', 'scream', 'mad', 1.02, -1)
        q = math.sin(p.t * 6.28) * 1.4
        a.P('white', 15, 26, 12 - q, 10, 18, 12, 15 + q, -1, 24, 6, 27, -4 - q, 32, 5, 39, -4 + q, 40, 6, 49 + q, 0, 45, 12, 51 - q, 11, 47, 27, 43, 16, 37, 13, 33, 17, 28, 12, 22, 17, 19, 25, vol=3)
    def openhand(self, a, ang):
        with a.at(0, 0, ang), a.at(0, -2): claws(a, 'white', 3, 5)
        Ghost.openhand(self, a, ang)
    def palm(self, a): claws(a, 'white', 3, 5); Ghost.palm(self, a)
    def fx(self, a, p):
        for r in range(4):
            q = p.f * 8 - r * 9
            if 10 < q < 62: ring(a, 36, 30, q, q * .8, 'ecto', 4 if r % 2 else 3, 2.2, (52, 128))
        if p.f >= 4: runner(a, 84 + (p.f - 4) * 3, 60, p.f)


def scythe(a, mat, glow, L=26):
    a.L('black', 3.4, 0, 18, 0, -L, vol=1); a.L('silver', 2, -2, -L + 4, 2, -L + 4, vol=0); a.L('silver', 2, -2, 6, 2, 6, vol=0)
    a.P(mat, -2, -L - 3, 6, -L - 5, 13, -L - 1, 17, -L + 7, 18, -L + 15, 14, -L + 8, 9, -L + 4, 1, -L + 2, vol=2); a.l(glow, 3, 1.4, 3, -L + 1, 9, -L + 3, 14, -L + 7, 17, -L + 14)


class VestnitsaSmerti(Ghost):
    id, name, tier, skill = 'vestnitsa_smerti', 'Вестница смерти', 4, 'Предвестие'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .92; mat = 'purp'; sleeve = 'black'; cuff = 'ruby'; glove = 'white'; smear = 'ruby'; aw = 8; kind = 'swing'; hand = (48, 40); wa = 4; wlen = 30; swidth = 14; off = (14, 50.5); tw = 12; forks = 2; arm = 'sleeve'
    cast = dict(hand=(50, 26), wa=-6, off=(10, 26), lean=-1, bob=-2)
    look = 'Вороньи крылья, белая маска с кровавой слезой, серп луны над головой и коса. На кого укажет, тому недолго осталось.'

    def back(self, a, p):
        q = 4 * math.sin(p.t * 6.28) if p.pose in ('idle', 'walk') else -6 * p.charge
        for k in (-1, 1):
            with a.at(30 + k * 6, 36, k * q, k, 1):
                for i in range(6): a.S('black' if i % 2 else 'dusk', 0, 0, 8 + i, -13 + i * 5, 21 - i * 1.4, -21 + i * 8, 22 - i * 1.6, -14 + i * 8.6, 9, 2 + i * 2, vol=2)
                a.L('black', 4, 0, 0, 9, -14, 19, -23, vol=2); a.P('silver', 17, -24, 22, -28, 21, -21, vol=1)
        robe(a, p, 'black', 11, 17, 60, 'ruby', n=5)
    def body(self, a, p):
        torso(a, p, 'black', 11); a.P('ruby', 28.4, 32, 34, 32, 33, 52, 31, 56, 29, 52, vol=1); belt(a, 47, 9.6, 'silver', 'ruby'); chain(a, 23, 36, 39, 36, 'silver')
        for k in (-1, 1): a.S('black', 31 + k * 5, 34, 31 + k * 9, 30, 31 + k * 16, 31, 31 + k * 18, 36, 31 + k * 13, 38, vol=2); a.P('silver', 31 + k * 12, 31, 31 + k * 16, 31, 31 + k * 18, 24, vol=1)
    def head(self, a, p):
        a.S('black', 15, 34, 14, 17, 21, 7, 32, 3, 43, 7, 48, 17, 47, 34, 41, 40, 22, 40, vol=4); ghead(a, 'white', 2, .78); gface(a, p, 'red', 'line', 'sad', .92, 1)
        a.l('red', 2, 2, 27.6, 26, 27.6, 31); a.tone('red', 2, 27, 33); a.S('black', 18, 22, 21, 11, 31, 7, 42, 11, 45, 22, 38, 16, 33, 17.6, 30, 15, 23, 17, vol=2)
        a.S('silver', 20, 4, 24, -3, 24.6, 2, 31.6, 5.6, 39, 2, 40, -3, 44, 4, 40, 10, 32, 12, 24, 10, vol=2); a.gem('ruby', 32, 8.6, 2.6)
    def weapon(self, a, p): scythe(a, 'silver', 'ruby')
    def aura(self, a, p):
        for i in range(5): t = (p.t + i / 5) % 1; x = (i * 29) % 62; a.S('black', x, 8 + 48 * t, x + 4, 10 + 48 * t + math.sin(t * 9) * 2, x + 1, 12 + 48 * t, vol=0)
    def fx(self, a, p):
        for r in range(3):
            q = p.f * 8 - r * 10
            if 10 < q < 60: ring(a, 36, 28, q, q * .8, 'ruby', 3, 2, (54, 126))
        h = min(1, p.f / 3) * (1 if p.f < 7 else 1.2 - (p.f - 6) * .3); x, y = 88, 22                       # метка смерти над врагом
        if h > .1:
            with a.at(x, y, 0, h): a.S('ruby', -8, -1, -6, -8, 0, -10, 6, -8, 8, -1, 5, 3, 4, 7, -4, 7, -5, 3, vol=2); [a.E(K, k * 3.4, -1.6, 2.2, 2.4, vol=0, ink=False) for k in (-1, 1)]; ring(a, 0, -1, 13, 13, 'ruby', 3, 1.4)
            a.l('ruby', 3, 1.4, x, y + 15 * h, x, y + 28 * h); a.P('ruby', x - 3, y + 26 * h, x + 3, y + 26 * h, x, y + 31 * h, vol=0)


# ================================================================== полтергейст
class Thrower(Ghost):
    kind = 'throw'; reach = 12; wlen = 12; muzzle = 0; alen = 12; item = 0
    def weapon(self, a, p): thing(a, self.item, 0, -7, 0, 1.15)
    def arrow(self, a, y0, y1=None): thing(a, self.item, 0, y0 + 6, 0, 1.15)


class Poltergeyst(Thrower):
    id, name, tier, skill = 'poltergeyst', 'Полтергейст', 1, 'Швыряние'
    size = .91; mat = 'ecto'; sleeve = 'ecto'; glove = 'ecto'; smear = 'ecto'; hand = (47, 38); off = (14, 41); wa = 10; aw = 7
    cast = dict(hand=(50, 24), wa=0, off=(9, 26), lean=-2, bob=-1)
    offfree = False; far = (2,); land = 8                             # на каком кадре умения вещь долетает
    look = 'Зелёный проказник с ухмылкой до ушей и ночным колпаком. Швыряет горшки, стулья и всё, что плохо лежит.'

    def body(self, a, p): a.S('ecto', 19, 35, 25, 31, 37, 31, 43, 35, 43, 45, 37, 50, 25, 50, 19, 45, vol=4); a.S('white', 25, 38, 31, 36, 38, 38, 37, 46, 31, 48, 26, 46, vol=1, ink=False, lift=0)
    def head(self, a, p):
        for k, x in ((-1, 18), (1, 44)): a.S('ecto', x, 17, x + k * 9, 13, x + k * 10, 17, x + k * 2, 25, vol=2)
        ghead(a, 'ecto'); gface(a, p, 'gold', 'grin', 'round', 1); s = p.sway * 2
        a.S('wine', 17, 15, 22, 6, 31, 1, 41, 4, 45, 13, 31, 11, vol=2); a.S('wine', 24, 6, 16, 2, 9 + s, 8, 7 + s, 14, 12, 12, 18, 11, vol=2); a.E('white', 8 + s, 16, 3, 3, vol=1); a.L('white', 4, 17, 15, 31, 11.6, 45, 14, vol=1)
    def offhand(self, a, p):                                                # про запас
        with a.at(0, 0, -16): a.L('steel', 2, 0, 5, 0, -9, vol=0); a.E('steel', 0, -12, 3, 4, vol=1)
        self.palm(a)
    def tweak(self, k): k['gone'] = k['f'] >= 4 and k['f'] < 9
    def fx(self, a, p):
        q = p.f - 4
        if q < 0: ring(a, *p.hand, 9, 9, 'ecto', 3, 1.4)
        elif q < 5:
            x = 58 + (bows.tx(self) - 64) * q / 4; y = 26 + q * 3 - 5 * q * (4 - q) / 2; thing(a, 0, x, y, q * 70, 1.4)
            for i in range(3): a.l('ecto', 3, 1.4, x - 9 - i * 3, y - 4 + i * 4, x - 19 - i * 3, y - 5.4 + i * 4)
        if q == 4: burst(a, bows.tx(self) - 4, 36, 11, 'glow', 8, 0)


class BuynyyDukh(Thrower):
    id, name, tier, skill = 'buynyy_dukh', 'Буйный дух', 2, 'Вихрь вещей'
    size = .95; mat = 'lime'; sleeve = 'lime'; glove = 'lime'; smear = 'lime'; hand = (47, 40); off = (12, 40); wa = 10; aw = 9; item = 0; tw = 13; kind = 'swing'; wlen = 19; swidth = 12
    cast = dict(hand=(50, 22), wa=0, off=(8, 22), lean=0, bob=-2)
    offfree = False
    look = 'Раздулся от злости и вооружился сковородкой. На голове кастрюля, вокруг кружат тарелки, а в умении летит всё подряд.'

    def aura(self, a, p): circle(a, p, 3)
    def body(self, a, p): a.S('lime', 17, 36, 23, 30, 39, 30, 45, 36, 45, 46, 38, 52, 24, 52, 17, 46, vol=5); a.l('lime', 1, 1.4, 24, 45, 31, 47.4, 38, 45); a.S('linen', 23, 38, 39, 38, 40, 51, 31, 54, 22, 51, vol=2); a.l('linen', 1, 1.2, 22, 34, 25, 38); a.l('linen', 1, 1.2, 41, 34, 38, 38); a.E('red', 28, 44, 2, 1.4, vol=0, ink=False); a.E('red', 35, 47, 1.5, 1.2, vol=0, ink=False)
    def head(self, a, p):
        ghead(a, 'lime', 1, 1.06); gface(a, p, 'red', 'grin', 'mad', 1.06, 1)
        a.L('black', 2.6, 44, 6, 55, 2, vol=1); a.S('steel', 17.6, 14, 18, 2, 21, -2, 41, -2, 44, 2, 44.4, 14, 31, 16, vol=3); a.S('steel', 18, 0, 31, -4, 44, 0, 31, 2, vol=1, lift=1); a.l('steel', 1, 1.4, 19, 10, 31, 12, 43, 10); a.flat(K, 0, 36, 4, 40, 5, 38, 8)
    def offhand(self, a, p):                                                # крышка от кастрюли вместо щита
        a.E('steel', 0, 0, 9.6, 9.6, vol=3); a.E('steel', 0, 0, 6.4, 6.4, vol=1, lift=0); a.L('wood', 3, -2.4, 0, 2.4, 0, vol=1); a.flat(K, 0, 5, -7, 8, -4, 6, -3)
    def weapon(self, a, p): a.L('wood', 3.2, 0, 7, 0, -8, vol=1); a.E('black', 0, -16, 7.6, 7.6, vol=2); a.E('steel', 0, -16, 5.2, 5.2, vol=1); a.E('white', 1, -16, 3, 2.6, vol=0, ink=False); a.E('gold', 1, -16, 1.3, 1.3, vol=0, ink=False)
    def fx(self, a, p):
        h = min(1, (p.f + 1) / 3) if p.f < 7 else 1 - (p.f - 6) * .22; p2 = type(p)(**{**p.__dict__, 't': p.f / 9})
        for i in range(3): ring(a, 31, 24 + i * 16, 34 * h, 9 * h, 'lime', 3, 1.4, (p.f * 60 + i * 120, p.f * 60 + i * 120 + 160))
        orbit(a, p2, (0, 1, 2, 3, 4, 5, 6), 38 * h, 13, 38, 1.15, 2)


def shackle(a, p, x, y, L=10, ball=True):
    s = p.sway * 1.6; chain(a, x, y, x + s, y + L)
    if ball: a.E('black', x + s, y + L + 4, 5, 5, vol=2); a.tone('steel', 4, x + s - 2, y + L + 2)


class Neupokoennyy(Ghost):
    id, name, tier, skill = 'neupokoennyy', 'Неупокоенный', 3, 'Вселение'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .97; mat = 'mist'; sleeve = 'grey'; cuff = 'rust'; glove = 'mist'; smear = 'mist'; aw = 8.4; kind = 'swing'; hand = (48, 41); wa = 10; wlen = 24; swidth = 12; off = (14, 48); tw = 12; arm = 'sleeve'
    cast = dict(hand=(53, 32), wa=60, off=(44, 30), lean=5, bob=0)
    look = 'Каторжник, умерший в цепях: петля на шее, кандалы, ядро на цепи вместо кистеня, на спине собственное надгробие.'

    def back(self, a, p): 
        with a.at(24, 34, -14): a.S('grey', -13, 16, -13, -12, -8, -20, 0, -23, 8, -20, 13, -12, 13, 16, vol=3); a.l('grey', 1, 2, 0, -18, 0, -6); a.l('grey', 1, 2, -5, -13, 5, -13); a.l('green', 2, 2, -12, 8, -10, 2, -11, -3)
        robe(a, p, 'grey', 12, 16, 59, n=4)
    def body(self, a, p):
        torso(a, p, 'grey', 12)
        for y in (37, 42, 47): a.l('paper', 2, 2, 20, y, 31, y + 1.6, 42, y)
        a.L('rust', 3, 21, 34, 41, 47, vol=1); a.L('rust', 3, 41, 34, 21, 47, vol=1); a.R('rust', 28, 38, 7, 7, vol=2); a.tone(K, 0, 31, 40, 31, 42)
        a.L('wood', 3, 23, 33, 31, 35.4, 39, 33, vol=1); a.L('wood', 2, 36, 34, 37 + p.sway, 42, vol=0)
    def head(self, a, p):
        ghead(a, 'mist', 0, .95); gface(a, p, 'gold', 'scream', 'sad', .98)
        a.S('black', 17, 20, 18, 9, 25, 4, 36, 3.6, 43, 8, 45, 17, 41, 12, 37, 15, 34, 10.6, 30, 15, 27, 11, 23, 16, 20, 14, vol=2)
    def offhand(self, a, p): a.L('rust', 3.4, -4, 2.4, 4, 2.4, vol=1); chain(a, 0, 4, p.sway * 2, 11, 'silver'); self.openhand(a, p.fo - p.oa)
    def weapon(self, a, p):
        a.L('rust', 3, 0, 5, 0, -5, vol=1); chain(a, 0, -5, 0, -14, 'silver'); a.E('black', 0, -20, 6.4, 6.4, vol=3); a.tone('steel', 4, -3, -23)
        for i in range(5): u, v = d(-110 + i * 55); a.P('steel', u * 6 - v * 1.6, -20 + v * 6 + u * 1.6, u * 6 + v * 1.6, -20 + v * 6 - u * 1.6, u * 10, -20 + v * 10, vol=0)
    def fx(self, a, p): possess(a, p, next_x(self) if a.nofolk else 82, 'mist')


def next_x(u):
    """середина соседней клетки"""
    return 30 + 62 / u.size


def chill(a, p, u, n, s=1):
    """ледяной удар: враг покрывается инеем и примерзает ногами к земле. n — сколько сосулек"""
    f = p.f - 5; X = next_x(u)
    if f < 0 or a.nofolk == 1: return
    if f < 3: flake(a, X - 5, 33, (15, 19, 22)[f] * s, f * 16, w=(3, 2.2, 1.4)[f]); burst(a, X - 5, 33, (13, 20, 26)[f] * s, 'ice', 10, f * 12, (2.4, 1.8, 1)[f])
    g = min(1, (f + 1) / 3)
    for i in range(n): x = X + (i - (n - 1) / 2) * 34 / n; icicle(a, x, 61 + i % 2 * 2, -(9 + i * 5 % 7) * g * s, (i - (n - 1) / 2) * 5, 'ice', 3)
    for i in range(6): q = f * 5; a.star(X - 20 + i * 8, 14 + (i * 11 + q) % 40, 'white', 1)


def possess(a, p, x, mat, y=60):
    """дух влетает во врага, тот светится чужими глазами"""
    t = min(1, p.f / 4)
    if t < 1: X = 50 + (x - 50) * t; a.S(mat, X + 7, 34, X + 2, 28, X - 5, 30, X - 20, 38, X - 6, 41, X + 3, 40, vol=2); a.tone(K, 0, X + 1, 33, X + 5, 33)
    if a.nofolk:                                                           # настоящий враг стоит на своей клетке: над ним чужие глаза и дымка
        if p.f >= 4: [a.S(mat, x + k * 13, y - 34, x + k * 17, y - 42 - p.f % 2 * 3, x + k * 9, y - 39, vol=1) for k in (-1, 1)]; a.S(mat, x - 5, y - 40, x, y - 52 + p.f % 2 * 3, x + 5, y - 40, vol=1); ring(a, x, y - 1, 21, 5, mat, 4, 2)
        return
    s = 1 if p.f < 4 or p.f % 2 else -1; m = 'brown' if p.f < 4 else mat
    a.L('brown', 2.8, x - 2, y - 8, x - 3 - s, y, vol=1); a.L('brown', 2.8, x + 3, y - 8, x + 4 + s, y, vol=1); a.R('green', x - 5, y - 20, 11, 13, vol=2); a.E('skin' if p.f < 4 else mat, x, y - 26, 6, 6, vol=2); a.S('steel', x - 7, y - 27, x - 5, y - 33, x, y - 35, x + 5, y - 33, x + 7, y - 27, vol=2)
    if p.f < 4: a.tone(K, 0, x - 3, y - 25, x + 1, y - 25)
    else:
        for k in (-3, 1): a.R('red', x + k, y - 26, 2, 2, ink=False, vol=0)
        for k in (-1, 1): a.L('skin', 2.4, x + k * 5, y - 17, x + k * 10, y - 22 + k * s * 2, vol=0)
        flames(a, x, y - 34, .9, mat, p.t, 5)


class OderzhimyyDukh(Ghost):
    id, name, tier, skill = 'oderzhimyy_dukh', 'Одержимый дух', 4, 'Одержимость'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .96; mat = 'viol'; sleeve = 'purp'; cuff = 'rust'; glove = 'viol'; smear = 'viol'; aw = 9; hand = (49, 48); off = (10, 38); tw = 13; forks = 3; kind = 'punch'; reach = 14; wlen = 11
    cast = dict(hand=(53, 24), wa=0, off=(6, 24), lean=0, bob=-2)
    offfree = False
    look = 'Рогатый кукловод: на плечах маски тех, в кого вселялся, порванные цепи летают сами, от когтей тянутся нити.'

    def back(self, a, p):
        robe(a, p, 'purp', 14, 20, 60, 'viol', n=5)
        for k in (-1, 1):
            q = math.sin(p.t * 6.28 + k) * 3; pts = [(30 + k * 10, 40), (30 + k * 22, 42 + q), (30 + k * 27, 28 - q), (30 + k * 20, 16 + q)]
            for (x, y), (X, Y) in zip(pts, pts[1:]): chain(a, x, y, X, Y, 'steel')
            a.P('steel', 30 + k * 17, 17 + q, 30 + k * 23, 17 + q, 30 + k * 20, 8 + q, vol=1)
    def body(self, a, p):
        torso(a, p, 'purp', 13); a.S(K, 26, 36, 31, 34, 36, 36, 35, 45, 31, 48, 27, 45, vol=0, ink=False); a.E('viol', 31, 41, 3.4 + math.sin(p.t * 6.28) * .5, 4.4, vol=1, ink=False, lift=1); a.tone(K, 0, 31, 39, 31, 40, 31, 41, 31, 42)
        for k, m in ((-1, 'white'), (1, 'gold')):
            with a.at(31 + k * 14, 34, k * 10): a.S(m, -6, -5, 0, -7, 6, -5, 5, 3, 0, 7, -5, 3, vol=2); [a.E(K, j * 2.6, -1.4, 1.4, 1.2, vol=0, ink=False) for j in (-1, 1)]; a.l(K, 0, 1.4, -2, 3 if k > 0 else 2.4, 0, 2 if k > 0 else 4, 2, 3 if k > 0 else 2.4)
    def head(self, a, p):
        for k, x in ((-1, 20), (1, 43)): horn(a, k, x, 13, 1.02, 'black')
        ghead(a, 'viol', 0, .96); gface(a, p, 'red', 'grin', 'mad', 1.04)
        a.S('white', 32.6, 6, 41, 8, 45, 16, 45, 24, 42, 31, 36, 35, 33, 35.6, 34, 28, 32, 22, 34, 15, vol=2); a.S(K, 36, 19, 42, 17, 42, 24, 37, 24, vol=0, ink=False); a.E('red', 39.6, 21.4, 1.7, 1.7, vol=0, ink=False, lift=1); a.l(K, 0, 1.4, 35, 29.6, 38, 28.4, 42, 28); a.l('red', 2, 1.6, 39, 9, 39, 15); a.gem('viol', 27, 11, 2)
    def offhand(self, a, p):                                                # вага с куклой на нитях
        q = p.sway * 1.6
        if p.pose in ('idle', 'walk', 'hurt'):
            for x in (-5, 0, 5): a.l('white', 2, 1, x, -4, x * .5 + q, 9)
            a.L('wood', 1.8, -1.6 + q, 17, -2.4 + q, 21, vol=0); a.L('wood', 1.8, 1.6 + q, 17, 2.4 + q, 21, vol=0); a.R('wine', -3 + q, 12, 6, 6, vol=1); a.L('wood', 1.6, -3 + q, 13, -5 + q, 10, vol=0); a.L('wood', 1.6, 3 + q, 13, 5 + q, 10, vol=0); a.E('linen', q, 9.4, 2.8, 2.8, vol=1); a.tone(K, 0, q - 2, 9, q + 1, 9)
        a.L('wood', 2.2, -7, -3, 7, -5, vol=1); a.L('wood', 2.2, -1, -8, 1, 0, vol=1); self.palm(a)
    def openhand(self, a, ang):
        with a.at(0, 0, ang), a.at(0, -2): claws(a, 'white', 3, 6)
        Ghost.openhand(self, a, ang)
    def palm(self, a): claws(a, 'white', 3, 7); Ghost.palm(self, a)
    def aura(self, a, p):
        for i in range(6): t = (p.t + i / 6) % 1; r = 3 * (1 - t) + .5; a.E('purp' if i % 2 else 'viol', (i * 27) % 62, 60 - 34 * t, r, r, ink=False, vol=1)
    def fx(self, a, p):
        for x, y in ((next_x(self), 60),) if a.nofolk else ((74, 62), (96, 55)): possess(a, p, x, 'viol', y)
        if p.f >= 4:
            for x, y in ((74, 28), (96, 21)): a.l('white', 3, 1, *p.hand, x - 8, y + 10); a.l('white', 3, 1, *p.hand, x + 6, y + 8)
        ring(a, 31, 59, 12 + p.f * 3, 3 + p.f * .5, 'viol', 3, 1.8)


class GnevnyyDukh(Ghost):
    id, name, tier, skill = 'gnevnyy_dukh', 'Гневный дух', 3, 'Буря обломков'
    size = .95; mat = 'wrath'; sleeve = 'wrath'; glove = 'wrath'; smear = 'flame'; halo = 'flame'; hand = (49, 42); off = (12, 43); wa = 8; aw = 9.4; kind = 'swing'; wlen = 27; swidth = 14; forks = 1; so = (17, 36); sh = (44, 36); fade = 56
    cast = dict(hand=(50, 24), wa=-8, off=(8, 24), lean=0, bob=-2)
    offfree = False
    look = 'Призрак, которого разбудили: вместо волос живое пламя, горящие щели глаз, раскалённая пасть. Дерётся вырванной балкой, во второй руке держит булыжник.'

    def legs(self, a, p): tail(a, p, 'wrath', 14, 64, 11)
    def body(self, a, p):
        s = p.sway * 1.6 - p.stride * 2
        a.P('wrath', 19, 30, 43, 30, 48, 36, 47, 44, 49 + s, 53, 43 + s, 50, 39 + s, 57, 34 + s, 51, 28 + s, 58, 24 + s, 51, 17 + s, 56, 15 + s, 49, 11 + s, 51, 14, 42, 13, 36, vol=5)
        for pts in ((31, 40, 28.6, 44, 33, 47, 30 + s * .5, 52), (21, 41, 23, 45, 20.6 + s * .5, 49), (41, 41, 39, 45, 42 + s * .5, 49)): a.l('flame', 1, 2.8, *pts); a.l('flame', 3, 1.2, *pts)
    def head(self, a, p):
        w = lambda i: math.sin(p.t * 6.28 + i * 1.9) * 1.6
        for m, k, y0 in (('wrath', 1, 0), ('flame', .8, 2.4)):                       # грива из пламени растёт из головы
            pts = [31 - 15.4 * k, 26]
            for i, (x, y) in enumerate(((-17, 9), (-9.6, 0), (-1, -4), (8, .6), (16, 8))): pts += [31 + x * k + w(i) - 1.6, y + y0 + (4 if m == 'flame' else 0), 31 + (x + 5) * k, 13 + abs(x) * .16 + y0]
            a.P(m, *pts[:-2], 31 + 15.4 * k, 26, 31, 30, vol=2, lift=1 if m == 'wrath' else 0, ink=m == 'wrath')
        a.S('wrath', 15.6, 28, 17, 18, 23, 13.4, 31, 15.6, 39, 13, 45.6, 18, 47, 28, 43, 36, 31, 39, 19, 36, vol=4); neck(a, 'wrath', 34, 11)
        for i, (x, y) in enumerate(((21, 11), (27, 8), (33.6, 7), (40, 10))): a.P('flame', x - 3, 17, x + w(i) * .6, y, x + 3, 17, x, 20, vol=0, ink=False, lift=1 if i % 2 else 0)   # чёлка
        if p.blink or p.hurt: a.l(K, 0, 2, 22, 22, 29, 25); a.l(K, 0, 2, 44, 21, 36, 25)
        else:
            for pts in ((20.6, 19, 30.4, 24, 28, 28, 22.4, 26.4), (45, 18, 35, 24, 37, 28, 43, 26)): a.P(K, *pts, vol=0, ink=False)
            a.P('flame', 22.6, 22, 28.4, 25, 26.6, 26.6, 23.6, 25.6, vol=0, ink=False, lift=1); a.P('flame', 43, 21.4, 36.6, 25, 38, 26.8, 41.8, 25.4, vol=0, ink=False, lift=1); a.tone('white', 4, 25, 24, 40, 24)
        m = 3.4 if p.mouth else 0                                                  # раскалённая пасть
        a.P(K, 23.4, 30, 28, 31.6, 33, 30.4, 38, 31.6, 42.4, 29.4, 40.6, 35 + m, 33, 37.4 + m, 26, 35.4 + m, vol=0, ink=False); a.P('flame', 26, 33, 33, 34, 40, 32.6, 38.6, 34.4 + m, 33, 36 + m, 27.6, 34.6 + m, vol=0, ink=False, lift=0)
        for x in (26.4, 30.4, 35, 39): a.P('white', x - 1.4, 30.6, x + 1.4, 30.6, x, 33.6, vol=0, ink=False)
    def offhand(self, a, p):
        if p.pose == 'skill' and 2 <= p.f <= 7: self.openhand(a, p.fo - p.oa); return
        a.P('grey', -6, -8, 1, -10.4, 6.4, -7, 6, -1, 1, 2, -5, 0, vol=2); a.l('grey', 1, 1.2, -1, -8, 1, -5, -1, -3); self.palm(a)
    def weapon(self, a, p):
        a.P('wood', -3, 10, 3, 9, 4.4, -24, 1, -27, 0, -23, -3, -28, -4.4, -22, vol=2); a.l('wood', 1, 1.2, 0, 6, 1, -18); a.L('rust', 2.4, -4, -8, 4, -9, vol=1)
        for x, y in ((4, -15), (4.4, -21), (-4, -18)): a.L('steel', 1.4, x * .6, y, x * 2, y - 1, vol=0)
    def aura(self, a, p):
        circle(a, p, 6)
        for i in range(5): t = (p.t + i / 5) % 1; a.tone('flame', 4 - int(t * 3), 4 + (i * 23) % 56, 56 - 48 * t, 5 + (i * 23) % 56, 56 - 48 * t)
    def fx(self, a, p):
        h = min(1, (p.f + 1) / 3) if p.f < 7 else 1 - (p.f - 6) * .22; p2 = type(p)(**{**p.__dict__, 't': p.f / 9})
        for i in range(2): ring(a, 31, 34 + i * 18, 40 * h, 12 * h, 'flame', 2 + i, 2, (p.f * 70 + i * 180, p.f * 70 + i * 180 + 170))
        orbit(a, p2, (6, 7, 6, 6, 7, 6, 7, 6), 42 * h, 17, 40, 1.45, 2)


class DukhBuri(Ghost):
    id, name, tier, skill = 'dukh_buri', 'Дух бури', 4, 'Смерч'
    size = .93; mat = 'storm'; sleeve = 'storm'; cuff = 'gold'; glove = 'mist'; smear = 'glow'; aw = 9.4; kind = 'thrust'; hand = (50, 39); wa = 6; wlen = 24; off = (10, 40); fade = 55; reach = 12
    cast = dict(hand=(53, 24), wa=-4, off=(7, 24), lean=0, bob=-1)
    offfree = False
    look = 'Грозовая туча с молниями вместо усов, ниже пояса живой смерч. В руке молния, в воронке кружат обломки.'

    def funnel(self, a, p, s=1, sp=1, top=43):
        for i in range(5):
            y = 61 - i * (61 - top) / 4; w = (3 + i * 3.6) * s; x = 30 + 2.4 * math.sin(p.t * 6.28 * sp + i * 1.1) * (1 - i / 5)
            a.E('storm' if i % 2 else 'mist', x, y, w, 3.2 * s, vol=2); a.l('white', 4 if i % 2 else 3, 1.2, *sum(([x + w * .8 * math.cos(q / 5 + p.t * 6.28 * sp + i), y + 1.6 * math.sin(q / 5 + p.t * 6.28 * sp + i)] for q in range(0, 9, 2)), []))
    def legs(self, a, p):
        self.funnel(a, p, 1.05)
        q = p.t * 6.28; thing(a, 6, 30 + 15 * math.cos(q), 53 + 3 * math.sin(q), q * 57, .7); thing(a, 7, 30 - 13 * math.cos(q), 56 - 3 * math.sin(q), -q * 57, .5)
    def back(self, a, p):
        for x, y, r in ((12, 32, 8), (50, 31, 8), (18, 25, 8), (45, 24, 8)): a.E('storm', x, y + math.sin(p.t * 6.28 + x) * .8, r, r * .86, vol=3)
    def body(self, a, p):
        a.S('storm', 14, 36, 20, 29, 42, 29, 48, 36, 44, 45, 31, 49, 18, 45, vol=4); None
        for x, y, r in ((13, 35, 6.6), (49, 34, 6.6), (20, 32, 5), (42, 32, 5)): a.E('mist', x, y, r, r * .8, vol=2)
        a.L('gold', 2.6, 19, 46, 31, 48.6, 43, 46, vol=1); a.gem('glow', 31, 48.4, 2.6)
    def head(self, a, p):
        ghead(a, 'storm', 0, 1); gface(a, p, 'glow', None, 'mad', 1.06, -1); q = math.sin(p.t * 6.28)
        for x, y, r in ((18, 10, 6), (25, 5, 7), (34, 3 + q * .6, 8), (42, 8, 6.6), (46, 15, 4.6), (15, 17, 4.6)): a.E('mist', x, y, r, r * .8, vol=2)
        for x, y, r in ((19.6, 27, 4), (43.6, 27, 4), (22, 32, 5), (41.4, 32, 5), (27, 37, 5.4), (37, 37, 5.4), (32, 41 + q * .4, 5.4), (31.4, 46 + q * .7, 3.4)): a.E('mist', x, y, r, r * .86, vol=2)      # борода из облаков
        a.S('mist', 24, 30, 31, 28, 40, 30, 39, 37, 32, 41, 25, 37, vol=3, ink=False); a.l('mist', 1, 1.2, 28, 36, 30, 38, 33, 37); a.l('mist', 1, 1.2, 35, 40, 33, 42)
        for k in (-1, 1): a.S('white', 32, 28.4, 32 + k * 5, 27.4, 32 + k * 10, 29.4, 32 + k * 13, 27 + q * .4, 32 + k * 12, 31.6, 32 + k * 6, 32, vol=1)
        a.S(K, 29.6, 32, 32, 31.4, 34.6, 32, 33.6, 33.4 + (3.4 if p.mouth else 0), 30.6, 33.4 + (3.4 if p.mouth else 0), vol=0, ink=False)
        a.P('gold', 22, 8, 20, 0, 27, 3, 32, -2.6, 37, 3, 44, 0, 42, 8, 32, 5.6, vol=2); a.gem('glow', 32, 4, 2)
    def offhand(self, a, p):                                                # шаровая молния в ладони
        self.palm(a); r = 4.4 + .8 * math.sin(p.t * 12.6); a.E('glow', 0, -7, r, r, vol=1); a.E('white', 0, -7, 2, 2, vol=0, ink=False)
        for i in range(4): u, v = d(p.t * 720 + i * 90); a.l('glow', 1, 1.2, u * (r + 1), -7 + v * (r + 1), u * (r + 3), -7 + v * (r + 3))
    def weapon(self, a, p): a.P('glow', 1, 12, 5, -2, 1, -2, 6, -13, 1.4, -13, 3, -25, -5, -10, -1, -10, -5, 1, -1, 1, vol=1); a.l('white', 4, 1.2, 0, -8, 1, -18)
    def tweak(self, k): f = k['f']; k['dx'] = (0, -4, 4, 18, 34, 44, 34, 16, 0, 0)[f]
    def aura(self, a, p):
        for i in range(3):
            if int(p.t * 6 + i) % 3 == 0: zigzag(a, 6 + i * 23, 22, 4 + i * 25, 44, 'glow', 3, 1.2, i)
    def fx(self, a, p):
        self.funnel(a, type(p)(**{**p.__dict__, 't': p.f / 5}), 2 * min(1, (p.f + 1) / 3) if p.f < 7 else 1.3, 2, 14); p2 = type(p)(**{**p.__dict__, 't': p.f / 9})
        orbit(a, p2, (6, 7, 1, 6, 0), 27, 9, 34, 1.1, 3)
        if p.f in (3, 4, 5, 6): zigzag(a, 44, -8, 52 + p.f, 60, 'glow', 6, 3, p.f)


# ================================================================== предки
class DukhKhranitel(Ghost):
    id, name, tier, skill = 'dukh_khranitel', 'Дух-хранитель', 1, 'Оберег'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .91; mat = 'amber'; sleeve = 'amber'; glove = 'amber'; smear = 'amber'; aw = 7.4; hand = (48, 43); off = (14, 43); wa = 12; kind = 'beat'; wlen = 13
    cast = dict(hand=(53, 34), wa=0, off=(12, 40), lean=2, bob=0)
    offfree = False
    look = 'Тёплый домашний дух в деревянной маске. Стучит колотушкой в оберег-бубен, и звуковые кольца разлетаются во врага. Этим же бубном прикрывает соседа.'

    def body(self, a, p): torso(a, p, 'amber', 11, lt='white'); a.S('white', 26, 37, 31, 35, 36, 37, 35, 44, 31, 46, 27, 44, vol=1, ink=False, lift=1); a.L('red', 2.6, 21, 46.4, 31, 49, 41, 46.4, vol=1)
    def head(self, a, p):
        ghead(a, 'amber', 0, 1, 1); a.S('wood', 21, 13, 32, 9.6, 43.6, 13, 44, 24, 39, 33, 32.6, 36, 26, 33, 21, 24, vol=3)
        for x in (27.4, 38.4):
            a.S(K, x - 3, 21, x, 19, x + 3, 21, x, 23.6, vol=0, ink=False)
            if not (p.blink or p.hurt): a.tone('amber', 4, x - 1, 21, x, 21)
        a.l('wood', 1, 1.4, 32.8, 17, 32.4, 27); a.l('red', 2, 1.8, 24, 15.6, 32.6, 13.4, 41, 15.6); a.l('white', 3, 1.4, 24, 27, 27, 29); a.l('white', 3, 1.4, 41.4, 27, 38.4, 29); a.l(K, 0, 1.6 + (2 if p.mouth else 0), 30, 31, 35.6, 31)
        a.S('green', 27, 11, 25, 4, 31, 7, vol=1); a.S('green', 33, 10, 38, 3, 38, 10, vol=1)
    def offhand(self, a, p): amulet(a, 0, 0, 1 + (.12 if p.pose == 'attack' and p.f == 4 else 0))
    def weapon(self, a, p): a.L('wood', 2.6, 0, 6, 0, -10, vol=1); a.E('red', 0, -12.4, 3.6, 3.4, vol=2); a.L('white', 1.8, -2, -9, 2, -9, vol=0)
    def beatfx(self, a, p): waves(a, p, 'amber', 'white')
    def fx(self, a, p):
        h = min(1, p.f / 3) if p.f < 7 else 1 - (p.f - 6) * .3; x = next_x(self) if a.nofolk else 80
        buddy(a, x, 60); ring(a, x, 46, 17 * h, 20 * h, 'amber', 3, 2.2); ring(a, x, 46, 14 * h, 17 * h, 'amber', 4, 1); amulet(a, x, 20, .8 * h) if h > .2 else None


def waves(a, p, m1, m2, s=1):
    """звук бубна: кольца летят от бубна к врагу"""
    if not 4 <= p.f <= 6: return
    x, y = p.off; f = p.f - 4; u, v = d(p.th); a0 = p.th - 90
    if f == 0: burst(a, x, y, 17 * s, m1, 10, 8, 1.5)
    for i in range(3):
        R = (12 + f * 13 - i * 7) * s
        if R > 6:
            with a.at(x, y, p.th): a.l(m1 if i % 2 else m2, 3 if i % 2 else 4, 2.4 - i * .4, *[c for q in range(-40, 41, 8) for c in (R * math.sin(math.radians(q)) * 1.05, -R * math.cos(math.radians(q)))])
    for i in range(3): R = (16 + f * 13) * s; q = d(p.th - 26 + i * 26); a.star(x + q[0] * R, y + q[1] * R, m1, 1 + (i == 1))


def buddy(a, x, y, mat='blue', ghost=False):
    if a.nofolk: return
    a.L('brown', 2.8, x - 3, y - 8, x - 3, y, vol=1); a.L('brown', 2.8, x + 3, y - 8, x + 3, y, vol=1); a.R(mat, x - 5, y - 20, 11, 13, vol=2); a.E('skin', x, y - 26, 6, 6, vol=2); a.S('steel', x - 7, y - 27, x - 5, y - 33, x, y - 35, x + 5, y - 33, x + 7, y - 27, vol=2); a.tone(K, 0, x - 2, y - 25, x + 2, y - 25)


def amulet(a, x, y, s=1, mat='wood'):
    with a.at(x, y, 0, s):
        a.E(mat, 0, 0, 9.4, 9.4, vol=2); a.E('paper', 0, 0, 6.8, 6.8, vol=1)
        for i in range(4): u, v = d(i * 90 + 45); a.l('red', 2, 1.6, 0, 0, u * 6, v * 6)
        a.gem('amber', 0, 0, 2.4)
        for k in (-1, 0, 1): a.S('white', k * 5 - 1.4, 9, k * 5 + 1.4, 9, k * 6 + .6, 15, k * 6 - 1, 15, vol=0)


class Predok(Ghost):
    id, name, tier, skill = 'predok', 'Предок', 2, 'Защита предков'
    size = .95; mat = 'amber'; sleeve = 'brown'; cuff = 'fur'; glove = 'amber'; smear = 'amber'; aw = 8.2; kind = 'swing'; hand = (49, 41); wa = 4; wlen = 24; swidth = 9; off = (14, 50.5); arm = 'sleeve'
    cast = dict(hand=(51, 28), wa=-4, off=(9, 30), lean=-1, bob=-1)
    look = 'Мудрый старик с длинной седой бородой, в шкуре и с посохом, на котором перья и рысий череп. Рядом с ним никто не трусит.'

    def back(self, a, p): robe(a, p, 'fur', 13, 16, 59, n=4)
    def body(self, a, p): torso(a, p, 'brown', 12); a.S('fur', 17, 37, 20, 31, 42, 31, 45, 37, 40, 40, 31, 38, 22, 40, vol=3); belt(a, 48, 11, 'red', 'amber'); [a.E('white', x, 40 + abs(x - 31) * -.2, 1.5, 1.5, vol=0) for x in (24, 28, 34, 38)]
    def head(self, a, p):
        s = p.sway; a.S('silver', 15, 34, 16, 17, 22, 8, 41, 8, 46, 17, 46, 34, 40, 38, 22, 38, vol=3); ghead(a, 'amber', 1, .84); gface(a, p, 'white', None, 'sad', .92)
        a.S('silver', 20, 24, 26, 28, 33, 26.6, 39, 28, 44, 24, 43, 34, 38, 42, 34 + s, 52, 31 + s, 53, 27, 43, 21, 35, vol=3); a.l('silver', 1, 1.4, 29, 33, 30, 41, 31 + s, 48); a.l('silver', 1, 1.4, 37, 33, 35, 41, 33 + s, 47); a.l(K, 0, 1.6 + (2 if p.mouth else 0), 30, 30, 36, 30)
        for x in (26.6, 39): a.L('silver', 2.4, x - 3, 17.6, x + 3, 16.8, vol=0)
        a.L('red', 3.4, 17, 14, 31, 10.6, 45, 13, vol=1); a.gem('amber', 32, 10.8, 1.8); feather(a, 24, 10, -22, 'white', .7, s); feather(a, 28, 8, -8, 'red', .7, s)
    def weapon(self, a, p):
        a.L('wood', 3.2, 0, 17, 0, -18, vol=1); a.S('paper', -5, -20, -5, -25, 0, -27, 5, -25, 5, -20, 2, -16, -2, -16, vol=2); [a.E(K, k * 2.2, -21, 1.5, 1.6, vol=0, ink=False) for k in (-1, 1)]; a.P('paper', -5, -24, -3, -25, -6, -30, vol=1); a.P('paper', 5, -24, 3, -25, 6, -30, vol=1)
        a.L('red', 2.4, -2, -13, 2, -13, vol=0); feather(a, 1, -12, 165, 'white', .7, p.sway); feather(a, -2, -12, 205, 'red', .7, p.sway)
    def fx(self, a, p):
        h = min(1, p.f / 4) if p.f < 7 else 1 - (p.f - 6) * .3
        ring(a, 31, 60, 46 * h, 9 * h, 'amber', 3, 2); ring(a, 31, 60, 46 * h, 60 * h, 'amber', 4, 1.6, (270, 450)); ring(a, 31, 60, 42 * h, 55 * h, 'amber', 2, 1, (270, 450))
        for i in range(5): u, v = d(-70 + i * 35); a.star(31 + u * 46 * h, 60 + v * 60 * h, 'amber', 2)


class DukhRoda(Ghost):
    id, name, tier, skill = 'dukh_roda', 'Дух рода', 3, 'Возвращение'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .94; mat = 'amber'; sleeve = 'emer'; cuff = 'gold'; glove = 'amber'; smear = 'amber'; aw = 8.6; kind = 'beat'; hand = (49, 40); wa = 8; wlen = 18; swidth = 9; off = (13, 42); arm = 'sleeve'; tw = 12
    cast = dict(hand=(30, 34), wa=-62, off=(18, 40), lean=0, bob=0)
    offfree = False
    look = 'Хранительница рода с шаманским бубном и колотушкой. Рысьи уши на капюшоне, косы с бусинами, бубен будит павших.'

    def back(self, a, p):
        robe(a, p, 'emer', 13, 19, 60, 'gold', n=5)
        for k in (-1, 1): a.L('ginger', 4.4, 31 + k * 13, 26, 31 + k * 16, 40, 31 + k * 15 + p.sway * 2, 51, vol=2); [a.L('gold', 2, 31 + k * 13, y, 31 + k * 18, y, vol=0) for y in (36, 46)]
    def body(self, a, p):
        torso(a, p, 'emer', 12); a.P('paper', 27.6, 33, 35, 33, 34, 52, 31, 55, 28.4, 52, vol=2); [a.l('red', 2, 1.4, 29, y, 31, y - 2, 33.4, y) for y in (40, 44, 48)]
        belt(a, 47.4, 11, 'gold', 'emer'); a.S('fur', 17, 37, 20, 31, 42, 31, 45, 37, 38, 38, 31, 40, 24, 38, vol=2); a.gem('amber', 31, 37, 2.6); [a.P('white', x - 1, 38.6, x + 1, 38.6, x, 42.6, vol=0) for x in (24, 27.6, 34.6, 38)]
    def head(self, a, p):
        for k, x in ((-1, 21), (1, 42)): a.P('fur', x - 5, 11, x + 5, 10, x + k * 4, -3, vol=2); a.P('ginger', x - 2, 9, x + 2, 9, x + k * 3, 1, vol=0, ink=False)
        a.S('fur', 14, 30, 15, 14, 23, 5, 40, 5, 47, 14, 47.6, 30, 41, 38, 21, 38, vol=4); a.S('ginger', 20, 24, 21, 13, 31, 9, 42, 13, 43, 24, 38, 17, 31, 16, 25, 18, vol=2); ghead(a, 'amber', 3, .76)
        gface(a, p, 'emer', 'line', 'round', .84, 2); a.S('ginger', 20.6, 23, 22, 14, 31, 11, 41, 14, 43, 23, 37, 17.4, 31, 18.6, 26, 17, vol=2)
        a.l('red', 2, 1.6, 23.4, 27.6, 26.4, 28.6); a.l('red', 2, 1.6, 41.4, 27.6, 38.6, 28.6); a.gem('emer', 31.4, 11, 2.2)
        for x in (24, 28, 35, 39): a.P('white', x - 1, 6.4, x + 1, 6.4, x, 10, vol=0)
    def offhand(self, a, p):
        a.E('wood', 0, 0, 12, 12, vol=2); a.E('paper', 0, 0, 9.6, 9.6, vol=2); ring(a, 0, 0, 7, 7, 'red', 2, 1.4); a.l('red', 1, 1.4, 0, -4, 0, 4); a.l('red', 1, 1.4, -4, 0, 4, 0); a.l('red', 1, 1.2, -3, -3, 0, 0, 3, -3)
        for k in (-1, 0, 1): feather(a, k * 6, 11, 180 + k * 14, 'white' if k else 'red', .6, p.sway)
    def weapon(self, a, p): a.L('wood', 3, 0, 8, 0, -11, vol=1); a.S('red', -4.4, -12, 0, -10, 4.4, -12, 5, -17, 0, -20, -5, -17, vol=2); a.L('gold', 2, -3.4, -11.4, 3.4, -11.4, vol=0); feather(a, 1, 7, 165, 'white', .6, p.sway)
    def beatfx(self, a, p): waves(a, p, 'amber', 'white', 1.25)
    def fx(self, a, p):
        for r in (0, 1): q = (p.f * 6 + r * 14) % 30; ring(a, p.off[0], p.off[1], 12 + q, 12 + q, 'amber', 3, 1.3)
        rise(a, p, next_x(self) if a.nofolk else 82, 60, 'amber')


def rise(a, p, x, y, mat):
    """павший поднимается в столбе света"""
    h = min(1, max(0, (p.f - 1) / 4)); w = 11 * min(1, (p.f + 1) / 3) * (1 if p.f < 7 else .6)
    for k in (-1, 1): a.l(mat, 3, 2, x + k * w, y + 1, x + k * w * .8, y - 56)
    for i in range(6): t = (p.f / 6 + i / 6) % 1; a.star(x - 8 + (i * 7) % 17, y - 52 * t, mat, 1 + i % 2)
    with a.at(x + 14 * (1 - h), y - 4 * (1 - h), -82 * (1 - h)): buddy(a, 0, 0, 'red')
    ring(a, x, y + 1, w + 4, 4, mat, 4, 1.8)


class VelikiyPredok(Ghost):
    id, name, tier, skill = 'velikiy_predok', 'Великий предок', 4, 'Зов рода'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .9; mat = 'amber'; sleeve = 'wine'; cuff = 'gold'; glove = 'gold'; smear = 'amber'; aw = 9.4; kind = 'swing'; hand = (49, 41); wa = 4; wlen = 28; swidth = 13; off = (12.5, 51); arm = 'sleeve'; tw = 13; forks = 3
    cast = dict(hand=(51, 25), wa=-4, off=(6, 25), lean=-1, bob=-2)
    look = 'Прародитель: золотая маска, огромный убор из перьев, рога оленя и тотем вместо посоха. Рядом бегут духи волка и ворона.'

    def back(self, a, p):
        for i in range(11):                                              # венец из перьев
            q = -80 + i * 16
            with a.at(31, 22, q + p.sway * 2): a.S(('red', 'white', 'teal')[i % 3], -3, -12, -3.6, -22, 0, -29 + abs(i - 5) * .5, 3.6, -22, 3, -12, vol=2); a.l('gold', 3, 1, 0, -13, 0, -24)
        robe(a, p, 'wine', 15, 22, 61, 'gold', n=6)
    def body(self, a, p):
        torso(a, p, 'wine', 14, lo=50); a.P('gold', 27, 33, 36, 33, 35.6, 54, 31.4, 58, 27.6, 54, vol=2); a.gem('teal', 31.4, 41, 2.6); a.gem('red', 31.4, 52, 2); a.l('gold', 1, 1.2, 28, 45, 31.4, 47, 35, 45)
        belt(a, 48.6, 13, 'fur', 'gold', 3.4); a.S('gold', 16, 37, 20, 31, 43, 31, 47, 37, 40, 40, 31, 43, 23, 40, vol=3); [a.gem(('red', 'teal')[i % 2], 21 + i * 5, 37 + (2 - abs(i - 2)) * 1.3, 1.6) for i in range(5)]
        for k in (-1, 1): a.S('fur', 31 + k * 9, 34, 31 + k * 13, 29, 31 + k * 20, 31, 31 + k * 21, 37, 31 + k * 14, 38, vol=3)
    def head(self, a, p):
        for k in (-1, 1):                                                # рога
            with a.at(31 + k * 11, 11, 0, k, 1): a.L('fur', 3, 0, 0, 7, -5, 11, -14, vol=1); a.L('fur', 2.4, 7, -5, 14, -5, 17, -10, vol=1); a.L('fur', 2, 10, -10, 6, -15, vol=1)
        ghead(a, 'amber', 0, 1); s = p.sway
        a.S('gold', 19, 12, 32, 8, 44, 12, 44.6, 24, 40, 34, 32.6, 39, 25, 34, 19, 24, vol=4)
        for k, x in ((-1, 27), (1, 38.6)):
            a.P(K, x - 3.6, 19.4 + k, x + 3.6, 19.4 - k, x + 2.6, 24, x - 2.6, 24, vol=0, ink=False)
            if not (p.blink or p.hurt): a.E('teal', x + .4, 21.8, 1.7, 1.5, vol=0, ink=False, lift=2)
        a.P('gold', 31, 16, 34.6, 16, 35.6, 27, 30, 27, vol=1); a.S(K, 28, 30, 33, 29, 38, 30, 36, 33 + (3 if p.mouth else 0), 30, 33 + (3 if p.mouth else 0), vol=0, ink=False); a.l('red', 2, 1.8, 21, 25, 25, 29); a.l('red', 2, 1.8, 43, 25, 40, 29); a.l('teal', 2, 1.6, 26, 13.6, 32.6, 11, 40, 13.6)
        a.P('gold', 17, 13, 32, 7, 46, 12, 45, 16, 32, 11.6, 18, 17, vol=2); a.gem('red', 32.4, 9.6, 2.4)
    def weapon(self, a, p):
        a.L('wood', 3.6, 0, 18, 0, -8, vol=1); a.R('red', -5, -14, 10, 8, vol=2); a.R('gold', -5.4, -22, 10.8, 8, vol=2); a.R('teal', -5, -29, 10, 7, vol=2)
        for y in (-11, -19, -26): a.tone(K, 0, -3, y, 2, y); a.l('white', 3, 1, -2, y + 2, 2, y + 2)
        for k in (-1, 1): a.S('white', k * 5, -26, k * 10, -31, k * 11, -25, k * 5, -22, vol=1)
        a.P('gold', -2, -28.6, 2, -28.6, 0, -34, vol=1)
    def aura(self, a, p):
        for i in range(6): t = (p.t + i / 6) % 1; a.star((i * 27) % 64, 58 - 50 * t, 'amber', 1 + i % 2)
    def fx(self, a, p):
        for x, y in ((next_x(self), 60),) if a.nofolk else ((76, 62), (98, 54)): rise(a, p, x, y, 'amber')
        ring(a, 31, 60, 10 + p.f * 4, 3 + p.f * .6, 'amber', 3, 2)
        q = min(1, (p.f + 1) / 3) if p.f < 7 else .6                               # духи-звери
        with a.at(-14, 30, 0, q):                                          # голова волка
            a.S('amber', -12, 12, -10, -2, -4, -8, 4, -7, 9, -2, 17, 1, 17, 5, 9, 8, 4, 14, -4, 18, vol=3); a.P('amber', -8, -5, -8, -17, -1, -8, vol=1); a.P('amber', -1, -8, 2, -17, 6, -6, vol=1)
            a.E('teal', 4, -1, 1.6, 1.6, vol=0, ink=False, lift=1); a.tone(K, 0, 16, 1, 17, 1); a.l(K, 0, 1.4, 9, 5, 16, 5); a.P('white', 11, 5, 13, 5, 12, 8, vol=0, ink=False)
        w = -7 if p.f % 2 else 6                                          # ворон
        with a.at(31 + 12 * math.cos(p.f), -20, 0, q):
            a.S('amber', 11, 0, 7, -3, 0, -2, -9, 2, -13, 6, -4, 5, 5, 4, vol=2); a.S('amber', 3, -1, -1, w, -10, w * 1.6, -5, w * .3, -4, 1, vol=1); a.P('red', 10, -1, 14, 1, 10, 2, vol=0); a.tone(K, 0, 7, -1)


ALL = [Ogonyok, Prizrak, MorozPrizrak, LedPrizrak, DukhZimy, Plakalshchitsa, Banshi, VestnitsaSmerti, Poltergeyst, BuynyyDukh, Neupokoennyy, OderzhimyyDukh, GnevnyyDukh, DukhBuri, DukhKhranitel, Predok, DukhRoda, VelikiyPredok]
PARENT = dict(prizrak='ogonyok', moroznyy_prizrak='prizrak', ledyanoy_prizrak='moroznyy_prizrak', dukh_zimy='ledyanoy_prizrak', plakalshchitsa='prizrak', banshi='plakalshchitsa', vestnitsa_smerti='banshi',
              poltergeyst='ogonyok', buynyy_dukh='poltergeyst', neupokoennyy='buynyy_dukh', oderzhimyy_dukh='neupokoennyy', gnevnyy_dukh='buynyy_dukh', dukh_buri='gnevnyy_dukh', dukh_khranitel='ogonyok', predok='dukh_khranitel', dukh_roda='predok', velikiy_predok='dukh_roda')
TITLE = 'Ветка Духа'
LINES = [('Мороз', 'ogonyok prizrak moroznyy_prizrak ledyanoy_prizrak dukh_zimy'), ('Плач', 'ogonyok prizrak plakalshchitsa banshi vestnitsa_smerti'), ('Вселение', 'ogonyok poltergeyst buynyy_dukh neupokoennyy oderzhimyy_dukh'),
         ('Буря', 'ogonyok poltergeyst buynyy_dukh gnevnyy_dukh dukh_buri'), ('Предки', 'ogonyok dukh_khranitel predok dukh_roda velikiy_predok')]
START = 'dukh_zimy'
