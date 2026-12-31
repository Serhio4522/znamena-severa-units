"""Ветка Великана-шамана из Долины великанов: 15 бойцов (31.12). Старики-великаны: тело как у великанов (giant/giants.py), бьют чарами на 2–3 клетки.
Камень и лечение — рунный камень и котёл, бубен — звук, вьюга — лёд. Посох у каждого из целого дерева."""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'giant'), str(_A / 'boss'), str(_A / 'sorcerer'), str(_A / 'spirit')]
import bows, bosses
from giants import *
from giants import K, M, OWN
from kit import OX, OY
from units import furcollar
from spirits import flake, icicle, waves, rimeburst
from sorcerers import dart, shard, rod
OWN.update({k: M[k] for k in 'granite rune oldiron ashen mantle lichen'.split()})
M.update(pine=ramp('241a1c', '46302a', '745038', '9e7650', 'c8a272'), needle=ramp('10241e', '1e4030', '34644a', '5a8e64', '92ba88'), herb=ramp('18301c', '2f5a2a', '58903a', '9ac85a', 'dcf0a0'), hidew=ramp('3a2c30', '66504a', '988070', 'c6b098', 'ece0c8'), frostb=ramp('26406c', '4a78a8', '88b6d8', 'c4e4f2', 'ffffff'), frosts=ramp('303c60', '56688e', '88a0be', 'bcd2e0', 'ecf8fc'), warp=ramp('2c1018', '5e1a1e', 'a02e28', 'd4583c', 'f4a070'))
OWN.update({k: M[k] for k in 'pine needle herb hidew frostb frosts warp'.split()})


# ------------------------------------------------------------------ общие вещи стариков
def coat(a, p, mat, w=16, hem=57, trim=None, n=7, top=30):
    """меховая рубаха до колен с рваным низом"""
    s = p.sway * 1.3 - p.stride * 1.6; e = []
    for i in range(n * 2 + 1): z = i / (n * 2); e += [31 + w + 2 - (2 * w + 4) * z + s, hem - (4.4 if i % 2 else 0) + i * 5 % 3]
    a.S(mat, 31 - w - 1, 36, 31 - w + 4, top, 25, top - 3, 37, top - 3, 31 + w - 4, top, 31 + w + 1, 36, 31 + w, 46, 31 - w, 46, vol=5); a.P(mat, 31 - w, 43, 31 + w, 43, *e, vol=4)
    if trim: a.l(trim, 3, 2, 31 - w - 1 + s, hem - 6, 31 + s, hem - 5, 31 + w + 1 + s, hem - 6)
    [a.l(mat, 1, 1.3, x, 44, x + s * .8, hem - 6) for x in (22, 28, 35, 41)]


def cloak(a, p, mat, w=22, hem=60, trim=None): tatter(a, p, mat, w, hem, n=7, tw=17, trim=trim)
def yoke(a, mat, w=21, y=31, h=7):
    """шкура на плечах, лежит поверх рук"""
    with over(a):
        for k in (-1, 1):
            X = lambda x: 31 + k * x
            a.S(mat, X(1), y - 4, X(9), y - 8, X(w - 4), y - 7, X(w + 2), y, X(w), y + h, X(w - 5), y + h - 3, X(w - 9), y + h + 1, X(9), y + h - 4, X(3), y + 2, vol=4); [a.l(mat, 1, 1.3, X(x), y - 1, X(x + 1.4), y + 4) for x in (8, 13, 18)]; a.l(mat, 4, 1.3, X(8), y - 6, X(w - 5), y - 5)


def teethline(a, y=40, n=5, mat='bone', r=9):
    for i in range(n): x = 31 + (i - (n - 1) / 2) * r * 2 / (n - 1); v = y + 4 - abs(i - (n - 1) / 2) * 1.4; a.P(mat, x - 1.7, v - 1, x + 1.7, v - 1, x, v + 5, vol=1)


def masked(a, p, mask, glow, x, y, gap=5):
    """прорези каменной личины: стоят целыми точками, как глаза у остальных шаманов, и моргают так же, веком"""
    u, v = (int(math.floor(c)) for c in a.tr(x, y)); im = a.img
    for k in (-gap, gap - 2):
        im[v - 1:v + 3, u + k - 1:u + k + 4] = (M[mask][1] if p.blink or p.hurt else INK) + (255,)
    eyes(a, p, glow, x, y, gap)


def rune(a, p, x, y, s=1, mat='rune'):
    """руна светится ровно"""
    q = [x - 2.4 * s, y + 3 * s, x, y - 3.6 * s, x + 2.4 * s, y + 3 * s]; a.l(K, 0, 2.8, *q); a.l(mat, 3, 1.8, *q); a.l(mat, 4, 1, x, y - 3 * s, x, y + 1 * s)


def old(a, p, skin, hair, eye=None, L=54, w=11, mad=False):
    """старое лицо: косматые брови, седая борода"""
    mug(a, p, skin, hair, eye=eye, mad=mad, teeth=1); bigbeard(a, hair, L, w, p.sway); p.mouth and a.S(K, 28, 32, 38, 32, 37, 36.6, 29, 36.6, vol=0, ink=False)


def pebble(a, x, y, s=1, q=0):
    """камешек с руной: тот же, что повисает над головой"""
    with a.at(x, y, q, s): a.P('granite', -4.6, -2, -2, -5.6, 3, -5, 5, -.6, 3.4, 4.6, -2.4, 5, vol=2); a.l('rune', 3, 1.6, -1.6, 2.6, 0, -2.6, 1.8, 2.6)


def tree(a, u, up=26, lo=18, mat='pine', knots=True, w=4.4):
    """посох из целой ели: комель внизу, сучки обломаны"""
    a.L(mat, w, 0, lo, 0, -up, vol=2); a.P(mat, -w * .7, lo - 1, w * .7, lo - 1, w * .9, lo + 4, 1, lo + 2, -w * .8, lo + 5, vol=1)
    if knots: [a.L(mat, 2.2, 0, y, k * 5, y - 4, vol=1) for y, k in ((8, 1), (-7, -1), (-13, 1))]
    a.l(mat, 1, 1.2, -1, lo - 3, -1, -up + 5)


class Elder(Giant):
    kind = 'magic'; skill = ''; maul = 0; sk = 'cast'; far = (); hand = (52, 44); wa = 4; off = (9, 47); wlen = 28; alen = 14; muzzle = 0; swidth = 8; offfree = False; smear = 'rune'; skin = sleeve = glove = 'hidew'; aw = 10; size = .9; tall = 4; long = 5; hairs = 'mantle'
    cast = dict(hand=(51, 26), wa=0, off=(9, 30), lean=0, bob=-1)
    def legs(self, a, p): glegs(a, p, self.skin, 'dfur', w=9.4, wrap='leath')
    def arrow(self, a, y0, y1=None): dart(a, self.smear, y0, self.alen)
    def wind(self, k): pass


# ================================================================== тир 0
class Shaman0(Elder):
    id, name, tier = 'velikan_shaman', 'Великан-шаман', 0; size = .86; tall = 3; smear = 'herb'
    look = 'Старик из племени великанов: сутулый, косматый, посох выломал из молодой ели прямо с хвоей. Помнит все горы по именам.'
    def body(self, a, p): coat(a, p, 'leath', 15, 56); a.L('pine', 3, 17, 45, 45, 45, vol=1); a.S('hidew', 40, 45, 46, 46, 45, 53, 40, 52, vol=2); yoke(a, 'dfur', 18, 32, 5); teethline(a, 38, 3)
    def head(self, a, p):
        with hd(a, .8, 1): old(a, p, 'hidew', 'mantle', L=50); a.S('dfur', 16, 20, 15.6, 9, 23, 2, 32, 0, 41, 2, 47, 9, 46.6, 19, 40, 14, 31, 16, 23, 14, vol=4); [a.L('pine', 3, 31 + k * 11, 4, 31 + k * 17, -3, 31 + k * 16, -8, vol=1) for k in (-1, 1)]
    def weapon(self, a, p): tree(a, self, 20); [a.S('needle', -s * 1.9, y + 5, 0, y - 6, s * 1.9, y + 5, s * .8, y + 3.4, 0, y + 6, -s * .8, y + 3.4, vol=2) for y, s in ((-19, 4.6), (-24, 3.6), (-29, 2.4))]


# ================================================================== камень
class Stone(Elder):
    """чары камня: летит камешек с руной"""
    smear = 'rune'; alen = 13
    def arrow(self, a, y0, y1=None): pebble(a, 0, y0 + 6, 1.15); [a.l('rune', 3, 1.4, k * 2.4, y0 + 13, k * 1.6, y0 + 20) for k in (-1, 1)]
    def ally(self): return ()
    def fx(self, a, p):
        """камешек собирается из осколков у посоха и поднимается"""
        q = min(1, p.f / 4); x, y = p.hand[0] - 2, 8
        if p.cast == 2: return
        for i in range(6): u, v = d(i * 60 + p.f * 14); r = 17 * (1 - q); r > 2 and a.P('granite', x + u * r - 2, y + v * r + 2, x + u * r, y + v * r - 2.4, x + u * r + 2.4, y + v * r + 1.6, vol=1)
        if q > .5: pebble(a, x, y, .6 + .7 * q); p.f in (4, 5) and burst(a, x, y, 14 + 3 * (p.f - 4), 'rune', 9, 8, 1.6)


class Kamni(Stone):
    id, name, tier, skill = 'govoryashchiy_s_kamnyami', 'Говорящий с камнями', 1, 'Каменный оберег'; size = .89
    look = 'На шее связка камней из родного ущелья, в посохе камень с руной. Прикладывает ухо к скале и долго кивает.'
    def body(self, a, p): coat(a, p, 'hideb' if 'hideb' in M else 'leath', 15.4, 57, 'rune'); a.L('leath', 4, 16, 46, 46, 46, vol=1); yoke(a, 'mantle', 19, 31.6, 6); [pebble(a, x, y, .72) for x, y in ((22, 38.6), (31, 42), (40, 38.6))]
    def head(self, a, p):
        with hd(a, .8, 1): old(a, p, 'hidew', 'ashen', L=52); a.S('ashen', 16, 19, 16, 9, 23, 3, 32, 1, 41, 3, 46.4, 9, 46.4, 18, 40, 12, 31, 13, 23, 12, vol=4); a.L('leath', 3.4, 16.6, 13.6, 31, 9.6, 46, 13, vol=1); pebble(a, 32, 9.4, .82)
    def weapon(self, a, p): tree(a, self, 18); [a.L('pine', 3, 0, -16, k * 7, -22, k * 6.4, -30, k * 3, -33, vol=1) for k in (-1, 1)]; pebble(a, 0, -26, 1.25)


class Kamenny(Stone):
    id, name, tier, skill = 'kamenny_shaman', 'Каменный шаман', 2, 'Общий оберег'; size = .92; tall = 5; skin = sleeve = glove = 'ashen'; aw = 11
    look = 'Полвека прожил в пещере, и плечи у него обросли камнем. Лицо закрыл каменной личиной: так духи скал узнают своего.'
    def legs(self, a, p): glegs(a, p, 'ashen', 'granite', w=10, plate='granite')
    def body(self, a, p):
        coat(a, p, 'leath', 16, 57, 'rune'); a.P('granite', 22, 33, 31, 30, 40, 33, 38, 43, 31, 46, 24, 43, vol=3); rune(a, p, 31, 38.4, 1.2); a.L('oldiron', 4, 16, 47.4, 46, 47.4, vol=1)
        for k in (-1, 1):
            with over(a), a.at(31 + k * 17, 29, 0, k, 1): a.P('granite', -8, 5, -9, -3, -3, -9, 5, -8, 10, -1, 9, 6, 2, 8.6, vol=4); a.l('granite', 1, 1.4, -3, -5, 1, 0, 0, 6); a.S('lichen', -7, -4, -3, -9.6, 3, -8.6, 1, -5, -3, -3, vol=1, ink=False)
    def head(self, a, p):
        with hd(a, .82, 1):
            old(a, p, 'ashen', 'mantle', L=54); a.S('mantle', 15, 22, 15, 9, 22, 2, 32, 0, 42, 2, 47.4, 9, 47, 22, 41, 12, 23, 12, vol=4)
            a.P('granite', 18.6, 27, 18, 12, 24, 7, 32, 5, 40, 7, 46, 12, 45.4, 27, 40, 30, 36, 24.6, 31, 24.6, 26, 30, vol=4); rune(a, p, 32, 11.6, .9); masked(a, p, 'granite', 'rune', 32, 20.6)
    def weapon(self, a, p):
        tree(a, self, 18, knots=False); a.L('oldiron', 3, -3, -14, 3, -14, vol=1); a.P('granite', -7, -17, -8.4, -26, -4, -34, 3, -35, 8, -28, 7, -18, 2, -14, -3, -14, vol=4); a.l('granite', 4, 1.3, -5, -30, -2, -33, 2, -33); rune(a, p, 0, -24.6, 1.3)


class Khranitel(Stone):
    id, name, tier, skill = 'khranitel_gor', 'Хранитель гор', 3, 'Оберег племени'; size = .95; tall = 7; skin = sleeve = glove = 'ashen'; aw = 12; wlen = 31
    look = 'На плечах у него лежат две настоящие вершины со снегом, вместо посоха стоячий камень с рунами. Горы слушаются его, как старшего брата.'
    def legs(self, a, p): glegs(a, p, 'ashen', 'granite', w=11, plate='granite')
    def back(self, a, p): cloak(a, p, 'granite', 22, 60)
    def body(self, a, p):
        coat(a, p, 'oldiron', 16.6, 57, 'rune'); a.P('granite', 20, 33, 31, 29, 42, 33, 40, 44, 31, 48, 22, 44, vol=4); [rune(a, p, x, y, 1) for x, y in ((26, 38), (36, 38))]; a.gem('rune', 31, 43.6, 2.6); a.L('gold', 3, 15.6, 48.4, 46.4, 48.4, vol=1)
        for k in (-1, 1):
            with over(a), a.at(31 + k * 18, 28, 0, k, 1): a.P('granite', -8, 7, -8, 0, -4, -4, -.4, -9, 3, -4.4, 6, -6, 10, 1, 9.6, 7, 2, 9, vol=4); a.P('white', -2.6, -5.6, -.4, -9, 2, -5.4, .4, -3.6, -.8, -5, vol=1, ink=False); a.l('granite', 1, 1.4, 0, -2, 1.6, 2, 0, 6)
    def head(self, a, p):
        with hd(a, .82, 2):
            old(a, p, 'ashen', 'mantle', eye='rune', L=60, w=13); a.S('mantle', 15, 22, 15, 10, 22, 5, 41, 5, 47.4, 10, 47, 22, 42, 13, 21, 13, vol=3)
            a.P('granite', 15, 14, 15.6, 7, 20, 2, 23, 5, 27.6, -2, 31.6, -5, 35.6, -2, 40, 5, 43, 2, 47.4, 7, 47.6, 14, 31, 10.6, vol=4); a.P('white', 28.6, -1.6, 31.6, -5, 34.8, -1.6, 32.4, .4, 30, -.8, vol=1, ink=False); a.gem('rune', 31.6, 5.4, 2.6)
    def weapon(self, a, p):
        a.L('granite', 5.4, 0, 20, 0, -10, vol=2); a.P('granite', -6.4, -8, -8.6, -24, -6, -38, 1, -43, 7.4, -37, 9, -22, 6.6, -8, vol=5); a.l('granite', 1, 1.4, -4, -34, -2, -28, -5, -20); a.S('lichen', -7, -34, -3, -40, 2, -42, 0, -37, -4, -32, vol=1, ink=False); a.L('gold', 3, -7, -10, 7, -10, vol=1); rune(a, p, .6, -30, 1.3); rune(a, p, .6, -19, 1.3)


# ------------------------------------------------------------------ лечение
def pot(a, x, y, s, p, mat='oldiron', brew='herb'):
    """котелок с отваром, над ним живой пар"""
    with a.at(x, y, 0, s):
        for i in range(3): t = (p.t + i / 3) % 1; r = 3.4 * (1 - t) + .8; a.E(brew, math.sin(t * 5 + i * 2) * 3, -5 - 13 * t, r, r, vol=1, ink=False, lift=1)
        a.S(mat, -7.4, -4, -8, 2, -4, 7, 4, 7, 8, 2, 7.4, -4, vol=3); a.E(brew, 0, -4, 6.8, 2, vol=0, lift=1); a.L(mat, 2.4, -8, -4.4, 8, -4.4, vol=1)


class Heal(Elder):
    smear = 'herb'
    def arrow(self, a, y0, y1=None):
        for i, (x, y, q) in enumerate(((0, 0, 0), (-3.4, 6, 24), (3.4, 6, -24), (0, 11, 0))):
            with a.at(x, y0 + y + 3, q): a.S('herb', 0, -5, 2.8, 0, 0, 5, -2.8, 0, vol=1); a.l('herb', 4, 1, 0, -3, 0, 3)
    def fx(self, a, p):
        """зелёный пар поднимается и расходится листьями"""
        if p.cast == 2: return
        q = min(1, p.f / 4) if p.f < 7 else 1 - (p.f - 6) * .3
        for i in range(7): t = (p.f / 9 + i / 7) % 1; u = d(i * 51 + p.f * 16)[0]; x, y = 31 + u * 27 * q, 58 - 50 * t; self.leaf(a, x, y, i * 50 + p.f * 30, 1 - .4 * t)
        ring(a, 31, 60, 30 * q, 7 * q, 'herb', 3, 2)
    def leaf(self, a, x, y, q, s):
        with a.at(x, y, q, s): a.S('herb', 0, -4.4, 2.6, 0, 0, 4.4, -2.6, 0, vol=1); a.l('herb', 4, 1, 0, -2, 0, 3)


class Kostoprav(Heal):
    id, name, tier, skill = 'kostoprav', 'Костоправ', 2, 'Горные травы'; size = .91
    look = 'Вправит плечо одним рывком, а потом даст пожевать горькой травы. На поясе связки сушёных корней, на посохе пучки зверобоя.'
    def body(self, a, p):
        coat(a, p, 'hidew', 15.6, 57, 'herb'); a.P('linen', 25, 31, 37, 31, 39, 50, 23, 50, vol=2); a.L('leath', 4, 16, 46, 46, 46, vol=1)
        for x in (20, 41): a.L('leath', 1.8, x, 46, x, 49, vol=0); [a.L('herb', 2.4, x, 49, x + q, 56, vol=1) for q in (-3, 0, 3)]
        yoke(a, 'dfur', 18, 31.6, 5); a.L('bone', 2.6, 25, 38, 37, 38, vol=1); [a.E('bone', x, y, 1.8, 1.8, vol=1) for x in (24.4, 37.6) for y in (36.8, 39.2)]
    def head(self, a, p):
        with hd(a, .8, 1): old(a, p, 'hidew', 'hidew', L=50); a.S('linen', 16, 19, 16, 8, 24, 2, 38, 2, 46.6, 8, 46.6, 18, 31, 14.6, vol=3); a.l('linen', 1, 1.3, 17, 13, 31, 9, 46, 12); [a.S('herb', 20 + i * 5, 9, 17 + i * 5.6, 0, 21 + i * 5.6, -4, 24 + i * 5, 7, vol=1) for i in range(3)]
    def weapon(self, a, p):
        tree(a, self, 24); a.L('leath', 2.6, -4, -20, 4, -20, vol=1)
        for q in (-34, -12, 12, 34):
            with a.at(0, -20, q): a.L('herb', 2.6, 0, 0, 0, -13, vol=1); [a.E('herb', k * 2.2, y, 2, 2.6, vol=1, lift=1) for y in (-9, -14) for k in (-1, 1)]


class Lekar(Heal):
    id, name, tier, skill = 'lekar_plemeni', 'Лекарь племени', 3, 'Крепкий отвар'; size = .94; tall = 6; skin = sleeve = glove = 'clay'; aw = 11
    look = 'Котелок с отваром висит прямо на посохе и никогда не остывает. Пахнет так, что раненые выздоравливают, лишь бы не добавили.'
    def back(self, a, p): cloak(a, p, 'herb', 20, 59)
    def body(self, a, p):
        coat(a, p, 'hidew', 16, 57, 'herb'); a.L('leath', 5, 15, 46.6, 47, 46.6, vol=2); a.E('gold', 31, 46.8, 3.4, 3.2, vol=2)
        for x, m in ((19.4, 'ruby'), (24.6, 'herb'), (38, 'aqua'), (43, 'gold')): a.S(m, x - 2.4, 50, x + 2.4, 50, x + 2.8, 56, x - 2.8, 56, vol=1); a.L('leath', 2, x - 1.4, 49, x + 1.4, 49, vol=0)
        yoke(a, 'needle', 20, 31, 7); teethline(a, 39, 5)
    def head(self, a, p):
        with hd(a, .82, 1): old(a, p, 'clay', 'mantle', L=56); a.S('needle', 14.6, 22, 14, 9, 22, 0, 32, -2.4, 42, 0, 48.6, 9, 48, 22, 42, 13, 31, 15, 21, 13, vol=4); [a.l('needle', 1, 1.4, *z) for z in ((20, 6, 22, 12), (31, 1, 31, 9), (42, 6, 41, 12))]; a.gem('herb', 31.6, 10, 2.8)
    def weapon(self, a, p):
        tree(a, self, 27); a.L('pine', 4, 0, -25, 6, -31, 13, -30, vol=2); s = p.sway * 6 - p.wa + (0 if p.pose in ('attack', 'skill') else 0)
        with a.at(13, -29, max(-70, min(70, s))): a.l('oldiron', 3, 1.8, 0, 0, 0, 9); pot(a, 0, 15, .92, p)


class Otets(Heal):
    id, name, tier, skill = 'otets_plemeni', 'Отец племени', 4, 'Котёл на всех'; size = .97; tall = 8; skin = sleeve = glove = 'clay'; aw = 12.4; wlen = 31
    look = 'Самый старый великан долины. Борода в косах, за спиной белая шкура первого мамонта. Из его котла хватает всем, даже тем, кто уже попрощался.'
    def legs(self, a, p): glegs(a, p, 'clay', 'mantle', w=11, wrap='gold')
    def back(self, a, p): cloak(a, p, 'mantle', 24, 60)
    def body(self, a, p):
        coat(a, p, 'warp', 16.6, 58, 'gold'); a.P('hidew', 25, 32, 37, 32, 38.6, 58, 23.4, 58, vol=2); [a.l('warp', 2, 1.6, 27, y, 31, y - 3, 35, y) for y in (53, 56.6)]; a.L('gold', 4.4, 14.6, 48, 47.4, 48, vol=2); a.gem('herb', 31, 48, 3.4)
        yoke(a, 'mantle', 22, 30, 9); [a.P('ivory' if 'ivory' in M else 'bone', x - 2, 37, x + 2, 37, x + (x - 31) * .2, 46, vol=1) for x in (20, 25, 37, 42)]
    def head(self, a, p):
        s = p.sway
        with hd(a, .84, 2):
            old(a, p, 'clay', 'mantle', L=66, w=14)
            for k in (-1, 1): x = 31.6 + k * 9; a.L('mantle', 5, x, 36, x + k * 2, 48, x + k * 1 + s, 62, vol=2); [a.L('gold', 2.6, x + k - 3.4 + s * z, y, x + k + 3.4 + s * z, y, vol=1) for y, z in ((46, .3), (58, .9))]
            a.S('mantle', 14.6, 23, 14, 9, 21, 2, 42, 2, 49, 9, 48.4, 23, 42, 12, 21, 12, vol=3)
            for i, q in enumerate((-52, -34, -16, 0, 16, 34, 52)):                    # венец из листьев и золота
                with a.at(31.6, 26, q): a.S('gold' if i % 2 else 'herb', -3, -14, 0, -30 if i % 2 else -27, 3, -14, vol=2)
            a.L('gold', 4, 16, 13.4, 31.6, 9.4, 47, 13, vol=2); a.gem('ruby', 31.6, 9.6, 2.8)
    def weapon(self, a, p):
        tree(a, self, 30, mat='pine', w=5.4); a.L('gold', 3, -4, -24, 4, -24, vol=1); a.L('pine', 4.6, 0, -29, 7, -36, 16, -34, vol=2); a.L('pine', 3, 0, -29, -6, -37, vol=1); [a.S('herb', x - 2.6, y, x, y - 6, x + 2.6, y, x, y + 2, vol=1) for x, y in ((-7, -37), (-3, -34), (4, -36))]
        with a.at(16, -33, max(-70, min(70, p.sway * 6 - p.wa))): a.l('gold', 3, 2, 0, 0, 0, 9); pot(a, 0, 17, 1.2, p, 'gold')


# ================================================================== бубен
def drum(a, r, rim, skin_, mark, p, tusks=0, beads=None):
    b = 1.08 if p.pose in ('attack', 'skill') and p.f in (4, 5, 6) and (p.pose == 'attack' or p.f % 2) else 1
    with a.at(0, 0, 0, b):
        for i in range(tusks): u, v = d(-60 + i * 300 / max(1, tusks - 1) - 90); a.P('bone', u * r * .92 - v * 2, v * r * .92 + u * 2, u * r * .92 + v * 2, v * r * .92 - u * 2, u * (r + 6), v * (r + 6), vol=1)
        a.E(rim, 0, 0, r, r, vol=3); a.E(skin_, 0, 0, r - 2.6, r - 2.6, vol=2); ring(a, 0, 0, r - 5, r - 5, mark, 2, 1.5)
        if beads: [a.E(beads, *(v * (r - .8) for v in d(q)), 1.5, 1.5, vol=1) for q in range(20, 380, 60)]


class Drummer(Elder):
    """бубен в левой руке, колотушка в правой: к врагу летит звук"""
    kind = 'beat'; wlen = 15; hand = (50, 42); off = (12, 45); wa = 10; smear = 'warp'; smear2 = 'gold'; r = 11; far = ()
    cast = dict(hand=(34, 34), wa=-66, off=(17, 40), lean=0, bob=0)
    def mark(self, a): a.l('warp', 2, 2, -4, 3, 0, -4, 4, 3)
    def offhand(self, a, p): drum(a, self.r, 'pine', 'hidew', 'warp', p, 0, 'bone'); self.mark(a)
    def weapon(self, a, p): a.L('pine', 3.4, 0, 8, 0, -11, vol=1); a.S('hidew', -5, -12, 0, -9, 5, -12, 5.4, -18, 0, -21, -5.4, -18, vol=2); a.L('leath', 2, -3, -11, 3, -11, vol=0)
    def beatfx(self, a, p): waves(a, p, self.smear, self.smear2, 1.1 + .08 * self.tier)
    def fx(self, a, p):
        if p.cast == 2: return
        for i in range(2 + (self.tier > 2)): r = 12 + (p.f * 7 + i * 13) % (30 + 3 * self.tier); ring(a, p.off[0] + 3, p.off[1], r, r, self.smear if i % 2 else self.smear2, 3, 2 - r / 40)


class Bubenshchik(Drummer):
    id, name, tier, skill = 'bubenshchik', 'Бубенщик', 1, 'Боевой бубен'; size = .89; skin = sleeve = glove = 'clay'
    look = 'Бубен натянул сам из шкуры первого своего медведя. Стучит негромко, но руки у соседей сами сжимаются в кулаки.'
    def body(self, a, p): trunk(a, 'clay', 17, 1); a.S('dfur', 16, 31, 23, 27, 30, 32, 39, 42, 43, 48, 31, 51, 20, 49, 15, 40, vol=3); loin(a, p, 'leath', 14, belt='warp', buckle='bone'); a.l('warp', 2, 2, 37, 32, 43, 35); a.l('warp', 2, 2, 37, 36, 42, 39); teethline(a, 36, 3)
    def head(self, a, p):
        with hd(a, .8, 1): old(a, p, 'clay', 'hidew', L=48, mad=True); a.S('hidew', 16, 19, 16, 8, 23, 1, 32, -1, 41, 1, 47, 8, 46.6, 18, 38, 11, 25, 11, vol=4); a.L('warp', 3.6, 16.4, 14, 31, 10, 46.4, 13.4, vol=1); feather(a, 42, 11, 62, 'warp', .8, p.sway); a.l('warp', 2, 2, 23, 27, 27, 28.6); a.l('warp', 2, 2, 38, 28.6, 43, 27)


class Barabanshchik(Drummer):
    id, name, tier, skill = 'barabanshchik_voyny', 'Барабанщик войны', 2, 'Гром барабанов'; size = .92; tall = 5; r = 12.6; skin = sleeve = glove = 'clay'; aw = 11.4
    look = 'Рогатый шлем, полоса красной глины через лицо, барабан с воловью голову. Когда он бьёт, стрелы на столе подпрыгивают.'
    def legs(self, a, p): glegs(a, p, 'clay', 'dfur', w=10.4, wrap='warp')
    def body(self, a, p):
        trunk(a, 'clay', 18, 1); a.L('leath', 4.4, 17, 31, 44, 47, vol=1); a.L('leath', 4.4, 45, 31, 18, 47, vol=1); smallskull(a, 31, 39, 1.05); loin(a, p, 'warp', 15, belt='oldiron', buckle='gold'); yoke(a, 'dfur', 20, 30.6, 6)
    def head(self, a, p):
        with hd(a, .82, 1):
            [horn(a, k, 31.4 + k * 12, 8, 1.25, 'obone') for k in (-1, 1)]; old(a, p, 'clay', 'coal', L=48, mad=True); [a.l('warp', 2, 2.2, *z) for z in ((21, 27.4, 26, 29.4), (22, 31, 26.4, 32), (39.6, 29.4, 44.6, 27.4), (39.6, 32, 43.6, 31))]
            a.S('oldiron', 16, 17, 16, 6, 23, -1, 32, -3, 41, -1, 47, 6, 47, 17, 31, 13, vol=4); a.L('gold', 3, 16.4, 16, 31, 12, 46.6, 15.4, vol=1); a.L('gold', 2.6, 31.4, -2, 31.4, 12, vol=1)
    def mark(self, a): a.l('warp', 2, 2.2, -5, -3, 5, -3); a.l('warp', 2, 2.2, -4, 4, 0, -3, 4, 4)


class Yarost(Drummer):
    id, name, tier, skill = 'budyashchiy_yarost', 'Будящий ярость', 3, 'Ещё раз!'; size = .95; tall = 6; r = 13.4; skin = sleeve = glove = 'ash'; aw = 12; smear = 'flame'
    look = 'Медвежья голова вместо шапки, барабан раскрашен огнём. Стоит ему ударить дважды, и тот, кто уже сел отдохнуть, вскакивает снова.'
    def legs(self, a, p): glegs(a, p, 'ash', 'dfur', w=11, wrap='bone')
    def back(self, a, p): cloak(a, p, 'dfur', 21, 60)
    def body(self, a, p):
        trunk(a, 'ash', 18.4, 1); [a.l('flame', 1, 2.4, *z) or a.l('flame', 3, 1.3, *z) for z in ((20, 34, 26, 38, 22, 43), (42, 34, 36, 38, 40, 43))]; loin(a, p, 'dfur', 15, belt='warp', buckle='gold'); teethline(a, 36, 5, r=11); yoke(a, 'dfur', 21, 30.4, 8)
    def head(self, a, p):
        with hd(a, .84, 1):
            old(a, p, 'ash', 'warp', eye='flame', L=52, mad=True); a.S('dfur', 13, 25, 13, 4, 20, -7, 32, -11, 43, -7, 50, 4, 50, 25, 45, 11, 38, 9.4, 25, 9.4, 18, 11, vol=5)      # медвежья морда козырьком
            [a.E('dfur', 31.6 + k * 13, -9, 4.4, 4.4, vol=2) for k in (-1, 1)]; a.S('hidew', 25, 4, 32, -.6, 39, 4, 38, 9, 32, 10.6, 26, 9, vol=3); a.E(K, 32, 3.6, 3, 2.1, vol=1); [a.E('flame', 31.6 + k * 8, -2, 1.9, 1.6, vol=0, lift=1) for k in (-1, 1)]; [a.P('white', x - 1.6, 9.6, x + 1.6, 9.6, x, 13.6, vol=0) for x in (24, 40)]
    def mark(self, a): a.S('flame', -5, 5, -6, -1, -2.6, 1, 0, -7, 2.6, 1, 6, -1, 5, 5, 0, 7, vol=1, ink=False)
    def weapon(self, a, p): a.L('bone', 3.8, 0, 8, 0, -11, vol=1); a.S('warp', -5.6, -12, 0, -9, 5.6, -12, 6, -19, 0, -22, -6, -19, vol=2); a.L('gold', 2.4, -4, -11.4, 4, -11.4, vol=0)


class Golos(Drummer):
    id, name, tier, skill = 'golos_voyny', 'Голос войны', 4, 'Поступь великанов'; size = .97; tall = 8; r = 15; skin = sleeve = glove = 'ash'; aw = 13; smear = 'warp'; smear2 = 'gold'; cuff = 'gold'; hand = (51, 41); off = (12, 45)
    look = 'Череп мамонта на голове, барабан окован клыками. Говорят, он молчит уже сорок лет: за него говорит барабан, и его слышат за перевалом.'
    def legs(self, a, p): glegs(a, p, 'ash', 'oldiron', w=11.6, plate='oldiron')
    def back(self, a, p): cloak(a, p, 'warp', 24, 60)
    def body(self, a, p):
        trunk(a, 'ash', 19, 1); a.S('oldiron', 17, 33, 24, 27, 38, 27, 45, 33, 43, 44, 31, 48, 19, 44, vol=4); a.l('gold', 3, 1.8, 19, 34, 31, 38, 43, 34); smallskull(a, 31, 40, 1.05, 0, 'gold'); loin(a, p, 'warp', 16, top=47, hem=57, belt='gold', buckle='ruby'); yoke(a, 'mantle', 22, 30, 8)
    def head(self, a, p):
        with hd(a, .86, 2):
            for k in (-1, 1):                                                    # бивни мамонтова черепа
                with a.at(31.4 + k * 15, 11, 0, k, 1): a.S('bone', -4, -5, 6, -5, 16, 2, 20, 12, 17, 25, 13.6, 12, 8, 6, -3, 5, vol=3); a.L('gold', 3.4, 5, -5.4, 3.6, 5.4, vol=1)
            old(a, p, 'ash', 'mantle', eye='flame', L=62, w=13, mad=True); a.S('bone', 14, 20, 13, 5, 19, -9, 32, -14, 44, -9, 50, 5, 49, 20, 42, 15, 37, 17, 31.6, 15, 26, 17, 21, 15, vol=5); a.S(K, 26, 3, 28, -2.6, 31.6, -4, 35.4, -2.6, 37.4, 3, 34.4, 6.4, 31.6, 4, 29, 6.4, vol=0, ink=False); [a.S(K, 31.6 + k * 11, 10, 31.6 + k * 12.6, 6, 31.6 + k * 16, 7, 31.6 + k * 15, 11, vol=0, ink=False) or a.tone('flame', 3, 31.6 + k * 13.4, 8) for k in (-1, 1)]; a.l('bone', 1, 1.3, 30, -13, 28.6, -8, 31, -6); a.l('gold', 3, 2, 17.6, -2, 31.6, -10, 46, -2)
    def offhand(self, a, p): drum(a, self.r, 'oldiron', 'hidew', 'warp', p, 6, 'gold'); smallskull(a, 0, 0, 1, 0, 'warp')
    def weapon(self, a, p): a.L('oldiron', 4, 0, 9, 0, -11, vol=1); a.S('warp', -6.6, -12, 0, -8.4, 6.6, -12, 7, -20, 0, -23.4, -7, -20, vol=3); [a.L('gold', 2.6, -5.6, y, 5.6, y, vol=1) for y in (-11.6, -19)]


# ================================================================== вьюга
class Frost(Elder):
    smear = 'frostb'; skin = sleeve = glove = 'frosts'; alen = 16
    def arrow(self, a, y0, y1=None): a.P('frostb', 0, y0, 4, y0 + 7, 1.6, y0 + 17, -1.6, y0 + 17, -4, y0 + 7, vol=2); a.l('white', 4, 1.3, -1, y0 + 4, -.6, y0 + 13); [a.tone('white', 4, k * 5, y0 + 13, k * 3, y0 + 18) for k in (-1, 1)]
    def fx(self, a, p):
        """снег закручивается вокруг посоха"""
        if p.cast == 2: return
        q = min(1, p.f / 3) if p.f < 7 else 1 - (p.f - 6) * .3; x, y = p.hand[0], 10
        for i in range(9): u, v = d(i * 40 + p.f * 34); r = (10 + 13 * (i % 3) / 2) * q; X, Y = x + u * r, y + v * r * .7; flake(a, X, Y, 3.6, p.f * 20 + i * 30, w=1.2) if i % 3 == 0 else a.E('white', X, Y, 1.4, 1.4, vol=0, ink=False)


class Veter(Frost):
    id, name, tier, skill = 'zovushchiy_veter', 'Зовущий ветер', 1, 'Порыв ветра'; size = .89; skin = sleeve = glove = 'hidew'; sk = 'shot'; far = (1,); land = 6
    look = 'Перья горного орла в волосах, на посохе ленты. Они всегда летят в одну сторону, даже когда ветра нет.'
    def body(self, a, p): coat(a, p, 'leath', 15, 56, 'frostb'); a.S('frostb', 17, 32, 25, 28, 31, 33, 37, 28, 45, 32, 40, 40, 31, 44, 22, 40, vol=3); a.L('frostb', 3.4, 16, 47, 46, 47, vol=1); s = p.sway * 3; a.S('frostb', 17, 47, 21, 47, 16 - s, 57, 11 - s, 60, 13 - s, 54, vol=2); teethline(a, 38, 3)
    def head(self, a, p):
        with hd(a, .8, 1): old(a, p, 'hidew', 'mantle', L=50); s = p.sway; a.S('mantle', 17, 24, 12 - s, 20, 8 - s, 24, 10 - s * 1.4, 12, 16, 5, 24, 0, 37, 0, 46, 8, 46, 17, 38, 10, 25, 11, vol=4); a.L('leath', 3, 16.4, 13, 31, 9.4, 46.4, 12.6, vol=1); [feather(a, x, 9, q, m, .84, s) for x, q, m in ((21, 24, 'white'), (17.6, 4, 'frostb'))]
    def weapon(self, a, p):
        tree(a, self, 25); s = p.sway * 3; a.L('leath', 2.4, -3, -19, 3, -19, vol=1)
        for y, m, L in ((-20, 'frostb', 20), (-24, 'white', 16)): a.S(m, 0, y - 1.6, 5, y - 4 + s * .4, 10, y - 1 - s, L * .8, y - 4 + s, L * .76, y + 1 + s, 10, y + 2.4 - s, 5, y + .6, 0, y + 2, vol=1)
        a.S('mantle', -3, -26, 0, -36, 4, -26, vol=2); feather(a, 1, -27, 118, 'white', .7, p.sway)
    def fx(self, a, p):
        """ветер: длинные белые струи несутся к врагу и загибаются"""
        g = p.f - 5; X = bows.tx(self)
        if p.cast == 1 or not 0 <= g <= 4: return
        for i in range(5):
            y = 16 + i * 10; x0 = X - 34 + g * 9 + (i * 13) % 17; L = (20, 34, 36, 26, 14)[g]; w = 2.6 - .3 * g; z = -1 if i % 2 else 1; pts = []
            for k in range(9): t = k / 8; pts += [x0 - L * (1 - t), y + math.sin(t * 5 + g + i) * 2.4]
            a.l('frostb', 2, w + 1.4, *pts); a.l('white', 4, max(1, w), *pts)
            if g > 1: e = [c for q in range(0, 250, 25) for c in (x0 + math.sin(math.radians(q)) * 5, y + z * (5 - math.cos(math.radians(q)) * 5))]; a.l('frostb', 2, w + 1, *e); a.l('white', 4, max(1, w - .4), *e)


class Snezhny(Frost):
    id, name, tier, skill = 'snezhny_shaman', 'Снежный шаман', 2, 'Снежная буря'; size = .92; tall = 5; aw = 11
    look = 'Белый мех до глаз, в бороде сосульки. Там, где он остановился отдохнуть, снег лежит до июня.'
    def body(self, a, p): coat(a, p, 'frosts', 16, 57, 'white'); a.L('leath', 4, 15.6, 46.4, 46.4, 46.4, vol=1); a.E('frostb', 31, 46.6, 3.6, 3.4, vol=2); flake(a, 31, 53, 4.4, 0, 'white', 1.3); yoke(a, 'white', 20, 31, 8)
    def head(self, a, p):
        with hd(a, .82, 1): old(a, p, 'frosts', 'mantle', eye='ice', L=52); [icicle(a, x, y, 8, 0, 'frostb', 1.7) for x, y in ((27, 44), (32, 48), (37, 43))]; a.S('white', 13, 27, 12.6, 9, 20, -1, 32, -4.4, 43, -1, 50.4, 9, 50, 27, 44, 30, 44, 15, 38, 11.4, 25, 11.4, 19.4, 15, 19, 30, vol=5); [a.l('white', 1, 1.5, *z) for z in ((17, 8, 19, 13), (26, 0, 27, 6), (37, 0, 36, 6), (46, 8, 44, 13))]
    def weapon(self, a, p): tree(a, self, 21); a.L('leath', 2.4, -3, -18, 3, -18, vol=1); [icicle(a, x, y, 7, 0, 'frostb', 1.6) for x, y in ((5, -12), (-5, -6))]; [a.l(K, 0, 6.6, -u * 12, -30 - v * 12, u * 12, -30 + v * 12) for u, v in (d(i * 60) for i in range(3))]; flake(a, 0, -30, 11.4, 0, 'frostb', 4.4); flake(a, 0, -30, 11, 0, 'white', 1.6); a.E('frostb', 0, -30, 3.6, 3.6, vol=2, lift=1)


class Vladyka(Frost):
    id, name, tier, skill = 'vladyka_meteli', 'Владыка метели', 3, 'Великая вьюга'; size = .95; tall = 6; aw = 11.6; wlen = 31
    look = 'Рога у него ледяные и растут каждую зиму. Плащ метёт за ним снег, и следов он не оставляет.'
    def legs(self, a, p): glegs(a, p, 'frosts', 'white', w=11, wrap='frostb')
    def back(self, a, p): cloak(a, p, 'frostb', 23, 60)
    def body(self, a, p):
        coat(a, p, 'frosts', 16.4, 57, 'white'); a.P('frostb', 24, 31, 31, 28.4, 38, 31, 36, 45, 31, 49, 26, 45, vol=3); flake(a, 31, 37.4, 5.4, 0, 'white', 1.4); a.L('silver', 3.6, 15, 48, 47, 48, vol=1); yoke(a, 'white', 21, 30.4, 9); [icicle(a, 31 + k * x, 37.4, 6, 0, 'frostb', 1.6) for k in (-1, 1) for x in (12, 17)]
    def head(self, a, p):
        with hd(a, .84, 2):
            for k in (-1, 1):
                X = lambda x: 31.6 + k * x
                a.L('frostb', 4, X(10), 6, X(16), -3, X(24), -7, X(26), -16, vol=2); a.L('frostb', 3, X(16), -3, X(14), -13, vol=1); a.L('frostb', 3, X(23), -7, X(30), -8, vol=1); a.l('white', 4, 1.2, X(11), 4, X(16), -4, X(23), -8)
            old(a, p, 'frosts', 'white', eye='ice', L=58, w=13); a.S('white', 14, 22, 14, 8, 21, 0, 32, -2.4, 42, 0, 49, 8, 48.6, 22, 42, 13, 31, 15, 21, 13, vol=4); a.L('silver', 3, 16, 13.6, 31.6, 10, 47, 13.4, vol=1); a.gem('frostb', 31.6, 9.6, 3)
    def weapon(self, a, p):
        tree(a, self, 22, mat='frosts', knots=False); a.L('silver', 3, -4, -16, 4, -16, vol=1)
        for x, y, h, w in ((-6, -18, 14, 3), (6, -18, 16, 3), (0, -18, 25, 4.6)): a.P('frostb', x * .5 - w * .6, y, x - w, y - h * .6, x * 1.15, y - h, x + w, y - h * .55, x * .5 + w * .6, y, vol=2); a.l('white', 4, 1.3, x - w * .4, y - h * .3, x * 1.1 - .6, y - h * .85)


class Starets(Frost):
    id, name, tier, skill = 'zimniy_starets', 'Зимний старец', 4, 'Вечная зима'; size = .98; tall = 8; aw = 12.6; wlen = 33; mist = 1
    look = 'Старше его в долине только ледник. Борода примёрзла к земле ещё при первом Вожаке, и с тех пор зима ходит за ним, как собака.'
    def legs(self, a, p): glegs(a, p, 'frostb', 'frostb', w=11.6, plate='frostb')
    def back(self, a, p): cloak(a, p, 'white', 25, 61)
    def body(self, a, p):
        coat(a, p, 'frostb', 17, 58, 'white'); a.L('silver', 4.4, 14.6, 48, 47.4, 48, vol=2); a.gem('ice', 31, 48, 3.4); 
        for k in (-1, 1):
            with over(a), a.at(31 + k * 17, 27, 0, k, 1): [a.P('frostb', x - 3, 2, x + q, y, x + 3, 2, vol=2) or a.l('white', 4, 1.2, x - .6, 0, x + q, y + 3) for x, y, q in ((-4, -9, -1), (2, -16, 3), (8, -9, 6))]
        yoke(a, 'white', 22, 30, 9)
    def head(self, a, p):
        s = p.sway * .6
        with hd(a, .86, 2):
            old(a, p, 'frosts', 'white', eye='ice', L=60, w=14); a.S('white', 19, 30, 25, 34, 31, 33, 39, 34, 45, 30, 47, 42, 42, 54, 37 + s, 62, 32 + s, 72, 27 + s, 62, 21, 54, 17, 42, vol=5); [a.l('frostb', 2, 1.5, *z) for z in ((25, 38, 27, 56), (32, 38, 32 + s, 66), (39, 38, 37, 56))]; [icicle(a, x, y, 9, 0, 'frostb', 1.8) for x, y in ((23, 53), (41, 53))]
            p.mouth and a.S(K, 28, 32, 38, 32, 37, 36.6, 29, 36.6, vol=0, ink=False); a.S('white', 14, 23, 14, 9, 21, 3, 42, 3, 49.4, 9, 49, 23, 42, 13, 21, 13, vol=3)
            for x, h, w in ((17, 9, 3), (24, 15, 3.4), (31.6, 25, 4.4), (39.4, 16, 3.4), (46.4, 9, 3)): v = 11 - abs(x - 31.6) * -.12; a.P('frostb', x - w, v + 2, x - w * .7, v - h * .5, x + (x - 31.6) * .16, v - h, x + w * .8, v - h * .45, x + w, v + 2, vol=2); a.l('white', 4, 1.3, x - w * .3, v - 1, x + (x - 31.6) * .1, v - h * .8)
            a.L('silver', 3.6, 15.4, 14.6, 31.6, 11, 47.8, 14.4, vol=2); a.gem('ice', 31.6, 11, 3)
    def weapon(self, a, p):
        tree(a, self, 27, mat='frosts', w=5); [a.S('frostb', -s * 2, y + 6, 0, y - 7, s * 2, y + 6, s, y + 4, 0, y + 7.6, -s, y + 4, vol=3) or a.l('white', 4, 1.6, -s, y + 2, 0, y - 5, s * .8, y + 1) for y, s in ((-19, 5.4), (-26, 4.4), (-33, 3.2))]; [icicle(a, x, y, 6, 0, 'white', 1.4) for x, y in ((-8, -13.6), (8, -13.6), (-6, -21), (6, -21))]
    def aura(self, a, p): pass


ALL = [Shaman0, Kamni, Kamenny, Khranitel, Kostoprav, Lekar, Otets, Bubenshchik, Barabanshchik, Yarost, Golos, Veter, Snezhny, Vladyka, Starets]
PARENT = dict(govoryashchiy_s_kamnyami='velikan_shaman', kamenny_shaman='govoryashchiy_s_kamnyami', khranitel_gor='kamenny_shaman', kostoprav='govoryashchiy_s_kamnyami', lekar_plemeni='kostoprav', otets_plemeni='lekar_plemeni', bubenshchik='velikan_shaman', barabanshchik_voyny='bubenshchik',
              budyashchiy_yarost='barabanshchik_voyny', golos_voyny='budyashchiy_yarost', zovushchiy_veter='velikan_shaman', snezhny_shaman='zovushchiy_veter', vladyka_meteli='snezhny_shaman', zimniy_starets='vladyka_meteli')
TITLE, START = 'Ветка Великана-шамана', 'zimniy_starets'
LINES = [('Камень', 'velikan_shaman govoryashchiy_s_kamnyami kamenny_shaman khranitel_gor'), ('Лекарь', 'govoryashchiy_s_kamnyami kostoprav lekar_plemeni otets_plemeni'), ('Бубен', 'velikan_shaman bubenshchik barabanshchik_voyny budyashchiy_yarost golos_voyny'), ('Вьюга', 'velikan_shaman zovushchiy_veter snezhny_shaman vladyka_meteli zimniy_starets')]
