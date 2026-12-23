"""Ветка Убийцы: Наёмник и 18 мастеров тихой работы. Четыре дороги: тень, увёртки, яд и клинок."""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton'), str(_A / 'spirit'), str(_A / 'sorcerer'), str(_A / 'jester')]
import engine, bows, rig
from engine import Fighter
from kit import d, ramp, M, INK, N
from units import face, beard, lip, torso, skirt, belt, cape, pads, furcollar, pouch, feather, burst, ring, legs, chain
from archers import scarf, mask, hoodback, vial, eye, viper, snakehead
from sorcerers import send
from jesters import blade2, twin, puffs
K = INK
M.update(night=ramp('0e1230', '1c2450', '303e7c', '5068b0', '8ca8e0'), ash=ramp('20202e', '3a3c4e', '5c6074', '8a90a4', 'c0c6d2'), ivory=ramp('7a6660', 'b8a490', 'ece0c8', 'fffaea', 'ffffff'), blood=ramp('3c0c1c', '7a1424', 'be2034', 'ec5048', 'ff9a80'), tox=ramp('163c20', '2a7a28', '66c42c', 'b0f040', 'f0ffa0'), moon=ramp('5a6c9c', '94acd8', 'ccdcfa', 'f2f8ff', 'ffffff'))


def dirk(a, L=18, mat='steel', w=2.4, grip='leath', guard='dgold', edge=None):
    """кинжал с листовидным клинком"""
    a.L(grip, 3, 0, 5, 0, -2, vol=0); a.E(guard, 0, 6, 1.8, 1.8, vol=1); a.S(mat, -w * .7, -3, -w, -L * .45, 0, -L, w, -L * .45, w * .7, -3, vol=2); a.l(mat, 4, 1, -.4, -5, -.4, -L * .8); a.L(guard, 2.4, -4, -2.6, 4, -2.6, vol=1); edge and a.l(edge, 3, 1.6, w * .6, -5, w * .8, -L * .5, .6, -L + 1)


def katana(a, L=26, mat='steel', grip='blood', guard='dgold', w=2):
    a.L(grip, 3, 0, 9, 0, -2, vol=0); [a.tone('white', 3, 0, y) for y in (7, 4, 1)]; a.E(guard, 0, -3, 3.6, 1.8, vol=1); a.S(mat, -w, -4, -w + .4, -L * .6, 2.4, -L, w + 1, -L * .6, w, -4, vol=2); a.l('white', 4, 1, -w + .8, -6, -w + 1.4, -L * .6, 1.6, -L + 3)


def cut(a, x, y, q, L, mat, w):
    """след от удара: светлая черта"""
    u, v = d(q); a.P(mat, x - u * L, y - v * L, x + v * w, y - u * w, x + u * L, y + v * L, x - v * w, y + u * w, vol=0, ink=False, lift=1); a.l('white', 4, max(1, w * .5), x - u * L * .7, y - v * L * .7, x + u * L * .7, y + v * L * .7)


def blooddrops(a, x, y, g, mat='ruby', n=6):
    for i in range(n): u, v = d(40 + i * 53); r = 8 + g * 6; g < 4 and a.E(mat, x + u * r, y + v * r * .7 + g * g, max(1, 2.6 - g * .4), max(1, 2.6 - g * .4), vol=0)


class Ubiytsa(Fighter):
    dies = 'fall'; fat = 10; size = .95; wlen = 19; swidth = 5; kind = 'thrust'; sleeve = 'ash'; glove = 'leath'; cuff = None; smear = 'moon'; sk = 'cast'; aw = 7; land = 4; hand = (48, 41); wa = 36; off = (14, 41)
    skill = ''; hide = None
    cast = dict(hand=(47, 28), wa=-10, off=(12, 28), lean=-2, bob=-1)
    def legs(self, a, p): legs(a, p, 'ash', 'black', wide=5.8, w=6.4)
    def tweak(self, k):
        """растворяется: боец просвечивает, пока держится умение"""
        if self.hide and k.get('pose') == 'skill': k['sheer'] = self.hide[min(9, k['f'])]


VANISH = (0, .2, .55, .85, 1, 1, 1, .8, .5, .2)


# ================================================================== начало
class Nayomnik(Ubiytsa):
    id, name, tier = 'ub_nayomnik', 'Наёмник', 0; size = .93; kind = 'swing'; swidth = 9; wlen = 24; sleeve = 'linen'; glove = 'leath'; cuff = 'leath'; smear = 'steel'; hand = (49, 42); wa = 28; offfree = True
    look = 'Небритый, в потёртой кожанке, через плечо скатка. Монету на шнурке носит вместо медали: первая честно заработанная.'
    def legs(self, a, p): legs(a, p, 'brown', 'leath', wide=5.8, w=6.4)
    def body(self, a, p): torso(a, 'linen', 11); a.S('leath', 20, 34, 26, 32, 31, 36, 36, 32, 41, 34, 41, 48, 31, 50, 20, 48, vol=3); skirt(a, p, 'leath', w=12.6, hem=53); [a.l('leath', 4, 1, x, 38, x, 46) for x in (24, 37)]; a.L('ash', 5, 20, 35, 40, 46, vol=2); [a.l('leath', 0, 1.6, x, y - 3, x - 2, y + 3) for x, y in ((26, 38), (35, 43))]; belt(a, 48, 11.6, 'brown', 'steel'); a.l('brown', 0, 1, 28, 33, 31, 38, 35, 33); a.coin(31, 39.4, 2.2)
    def head(self, a, p):
        a.S('hair', 18, 31, 18, 15, 25, 9, 38, 9, 44, 15, 43, 29, 40, 20, 24, 21, vol=2); face(a, p, 'skin', 'hair'); [a.l('hair', 1, 1, x, y, x + 1, y + 1) for x, y in ((25, 30), (28, 32), (32, 33.6), (36, 32), (39, 29.6), (30, 29), (36.6, 29.4))]; a.l('blood', 3, 1.3, 38.6, 24, 40, 29)
        a.S('leath', 18, 20, 20, 9, 31, 4, 42, 9, 44, 19, 31, 15.6, vol=3); a.L('steel', 2.4, 18, 20, 31, 16, 44, 19, vol=1); a.l('leath', 4, 1.4, 31, 5, 31, 14); [a.tone('steel', 4, x, y) for x, y in ((25, 10), (37, 10))]
    def weapon(self, a, p): blade2(a, 25, 'steel', 2.8, 'leath', 'rust')


# ================================================================== дорога тени
class Ten(Ubiytsa):
    id, name, tier, skill = 'ub_ten', 'Тень', 1, 'Скрытность'; size = .92; sleeve = 'ash'; glove = 'black'; wlen = 17; smear = 'ash'; hide = VANISH; offfree = True
    look = 'Серый капюшон, мягкие сапоги, короткий нож. Перед боем он стоял вот здесь. Или вам показалось.'
    def back(self, a, p): cape(a, p, 'ash', 15, 53)
    def body(self, a, p): torso(a, 'ash', 10.4); skirt(a, p, 'ash', w=11.6, hem=52); a.l('black', 2, 3, 22, 34, 38, 47); belt(a, 46.4, 10.6, 'black', 'steel'); a.S('ash', 18, 38, 20, 32, 31, 30, 42, 32, 44, 38, 31, 41, vol=3)
    def head(self, a, p): hoodback(a, 'ash', False); face(a, p, 'skin', 'hair', evil=True); mask(a, 'black', 28)
    def weapon(self, a, p): dirk(a, 17, 'steel', 2, 'black', 'ash')
    def fx(self, a, p): f = p.f; 1 <= f <= 5 and puffs(a, 31, 42, f - 1, 'ash', 8, 20); f >= 6 and [a.l('moon', 3, 1.4, 31 + k * 22, 26 + i * 12, 31 + k * 27, 26 + i * 12) for k in (-1, 1) for i in range(3)]


class Nindzya(Ubiytsa):
    id, name, tier, skill = 'ub_nindzya', 'Ниндзя', 2, 'Невидимость'; size = .95; sleeve = 'black'; glove = 'blood'; cuff = 'blood'; kind = 'swing'; swidth = 7; wlen = 26; hand = (48, 41); wa = 40; smear = 'blood'; hide = VANISH; offfree = True
    look = 'Чёрный костюм, алая повязка с длинными хвостами, прямой меч. Бросил дымовую шашку, и вы ищете его глазами, а он уже за спиной.'
    def back(self, a, p):
        with a.at(24, 38, -38): a.L('black', 4, 0, 14, 0, -16, vol=1); a.L('blood', 2, 0, -8, 0, -4, vol=0)
        s = p.sway; [a.S('blood', 21, 18 + i * 2, 11, 19 + i * 5 + s, 6 - i * 2, 27 + i * 8 + s * 1.8, 8 - i * 2, 31 + i * 8 + s * 1.8, 12, 24 + i * 5 + s, 21, 22 + i * 2, vol=2) for i in (0, 1)]
    def legs(self, a, p): legs(a, p, 'black', 'black', wide=6, w=7, cuff='blood')
    def body(self, a, p): torso(a, 'black', 11); a.P('ash', 27, 32, 35, 32, 31, 39, vol=0); a.S('black', 21, 34, 27, 32, 33, 42, 30, 47, 21, 47, vol=3); skirt(a, p, 'black', w=12, hem=52); a.L('blood', 4.4, 20.6, 46.4, 41, 46.4, vol=2); a.S('blood', 22, 47, 19 + p.sway, 56, 23 + p.sway, 57, 26, 47, vol=1); [a.star(x, 41, 'silver', 1) for x in (24, 38)]
    def head(self, a, p): face(a, p, 'skin', 'coal', evil=True); a.S('black', 17, 33, 16, 16, 24, 6, 38, 6, 46, 16, 45, 32, 39, 37, 23, 37, 20, 29, 31, 28, 42, 28, 42, 20, 31, 19, 21, 20, 20, 29, vol=4); a.S('blood', 18, 18, 31, 13.6, 44, 16.6, 44, 20.6, 31, 17.6, 18, 22, vol=2); a.S('steel', 26, 14.6, 31, 13.4, 37, 14.4, 37, 18.6, 31, 17.4, 26, 18.6, vol=2); a.tone(K, 0, 31, 16)
    def weapon(self, a, p): katana(a, 27, 'steel', 'blood', 'black', 1.8)
    def fx(self, a, p):
        f = p.f; f < 2 and a.E('black', 38 + f * 4, 44 + f * 8, 3, 3, vol=1)
        1 <= f <= 6 and puffs(a, 31, 44, f - 1, 'moon', 10, 24); 2 <= f <= 5 and [a.star(31 + 21 * math.sin(i * 2 + f), 38 + 18 * math.cos(i * 2 + f), 'glow', 1) for i in range(4)]


class Nochnoy(Ubiytsa):
    id, name, tier, skill = 'ub_nochnoy', 'Ночной убийца', 3, 'Удар в спину'; sk = 'blow'; far = (1,); land = 5; size = .97; sleeve = 'night'; glove = 'black'; cuff = 'silver'; wlen = 22; smear = 'night'; aw = 7.6
    look = 'Плащ цвета полуночи, на груди серп луны, в каждой руке по кинжалу. Лица его никто не видел: обычно он стоит у вас за спиной.'
    def back(self, a, p): s = p.sway; a.P('night', 18, 33, 44, 33, 49 + s, 50, 46 + s, 55, 43 + s, 51, 39 + s, 59, 34 + s, 53, 29 + s, 60, 24 + s, 53, 19 + s, 59, 16 + s, 51, 12 + s, 55, vol=3)
    def body(self, a, p): torso(a, 'black', 11.4); a.S('night', 22, 35, 31, 32, 40, 35, 39, 47, 31, 50, 23, 47, vol=3); a.S('moon', 34, 35, 28, 36, 26.6, 41, 30, 45, 35, 45, 31, 42.6, 30.6, 38, vol=1); [a.l('silver', 2, 1.4, 23, y, 26, y) for y in (38, 42)]; belt(a, 47.6, 11.6, 'black', 'silver'); [dirk_small(a, x, 50, q) for x, q in ((22, 200), (40, 160))]; pads(a, 'night', 'silver', 1.05)
    def head(self, a, p): hoodback(a, 'night', False, 'silver'); face(a, p, 'ash', 'black', evil=True, glow='moon'); mask(a, 'black', 27); a.P('night', 26, 9, 31, 5, 36, 9, 31, 18, vol=2); a.tone('moon', 3, 31, 12)
    def weapon(self, a, p): dirk(a, 22, 'moon', 2.6, 'black', 'silver')
    def offhand(self, a, p):
        with a.at(0, 0, -30): dirk(a, 18, 'moon', 2.2, 'black', 'silver')
        self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and 0 <= g <= 4: a.S('moon', X + 12, -14, X - 2, -11, X - 5, -2, X + 2, 6, X + 13, 7, X + 4, 1, X + 3, -8, vol=1); [cut(a, X + 6 * k, 34, 90 + k * 38, 25 + g, 'night', max(1, 5 - g * 1.4)) for k in (-1, 1)]; blooddrops(a, X, 34, g)


def dirk_small(a, x, y, q):
    with a.at(x, y, q, .62): dirk(a, 14, 'steel', 2, 'black', 'silver')


class UbPrizrak(Ubiytsa):
    id, name, tier, skill = 'ub_prizrak', 'Призрак', 4, 'Растворение'; size = 0.945; sleeve = 'teal'; glove = 'moon'; cuff = 'aqua'; wlen = 25; smear = 'aqua'; aw = 8; hide = VANISH
    look = 'Белая маска без рта, плащ рвётся в туман ещё до того, как он шагнул. Клинки светятся. Кого он убил, те уверены, что в комнате никого не было.'
    def back(self, a, p):
        s = p.sway * 1.4; a.P('teal', 17, 33, 45, 33, 52 + s, 48, 48 + s, 52, 51 + s * 1.3, 58, 42 + s, 55, 39 + s, 61, 33 + s, 55, 27 + s, 62, 22 + s, 55, 15 + s, 60, 15 + s, 53, 9 + s, 54, vol=3); [a.l('aqua', 3, 1.4, x, 44, x + (x - 31) * .2 + s, 55) for x in (17, 24, 38, 45)]
    def legs(self, a, p): legs(a, p, 'black', 'teal', wide=5.8, w=6.4)
    def body(self, a, p): torso(a, 'black', 11.6); a.S('teal', 21, 36, 31, 32, 41, 36, 38, 44, 31, 49, 24, 44, vol=3); a.P('aqua', 31, 36, 35, 41, 31, 46, 27, 41, vol=1); belt(a, 48, 11.4, 'black', 'aqua', 3); a.S('teal', 15, 38, 19, 31, 31, 33, 43, 31, 47, 38, 40, 37, 31, 40, 22, 37, vol=3); a.S('moon', 10, 34, 15, 30, 23, 32, 21, 38, 14, 39, vol=2); a.S('moon', 52, 34, 47, 30, 39, 32, 41, 38, 48, 39, vol=2)
    def head(self, a, p):
        a.S('teal', 11, 37, 11, 18, 18, 7, 29, 2, 27, -5 + p.sway * .5, 37, 3, 47, 10, 51, 22, 50, 37, 40, 39, 22, 39, vol=4); a.S(K, 19, 30, 20, 18, 31, 12, 43, 18, 44, 30, 38, 37, 25, 37, vol=0, ink=False); a.S('moon', 21, 19, 31, 15, 42, 19, 42, 28, 37, 35, 32, 37, 26, 34, 21, 27, vol=2)
        for x, k in ((27, -1), (37, 1)): a.S(K, x - 3.4 * 1, 23 + k * .6, x, 20.4, x + 3.4, 23 - k * .6, x, 27, vol=0, ink=False); p.blink or p.hurt or a.S('aqua', x - 2, 23.6, x, 21.8, x + 2, 23.4, x, 25.4, vol=0, ink=False, lift=1)
        [a.l('ash', 2, 1, x, 31, x, 34) for x in (29, 32, 35)]; a.l('aqua', 3, 1.4, 31.6, 15.4, 31.6, 19)
    def weapon(self, a, p): dirk(a, 26, 'aqua', 3, 'teal', 'moon'); a.l('white', 4, 1.4, 0, -5, 0, -21)
    def offhand(self, a, p):
        with a.at(0, 0, -34): dirk(a, 21, 'aqua', 2.6, 'teal', 'moon')
        self.palm(a)
    def aura(self, a, p):
        if p.pose in ('idle', 'walk'):
            for i in range(6): t = (p.t + i / 6) % 1; a.E('aqua', 14 + (i * 13) % 38 + 3 * math.sin(t * 6), 62 - 22 * t, 2.8 * (1 - t) + .6, 2.8 * (1 - t) + .6, vol=0, ink=False, lift=i % 2)
    def fx(self, a, p):
        f = p.f
        for i in range(10): w = i * 36 + f * 26; t = min(1, f / 5); u, v = d(w); r = 26 * (1 - t) + 8; a.E('aqua', 31 + u * r, 56 - 46 * t * (i % 3 + 1) / 3 + v * 6, 3 * (1 - t * .6), 3 * (1 - t * .6), vol=0, ink=False, lift=i % 2)
        ring(a, 31, 60, 21, 6.6, 'aqua', 3, 2); f >= 4 and [a.S('aqua', 40 + i * 13, 61, 45 + i * 13, 58.6, 49 + i * 13, 61, 45 + i * 13, 63.4, vol=1) for i in range(min(3, f - 3))]


class Lovets(Ubiytsa):
    id, name, tier, skill = 'ub_lovets', 'Ловец теней', 3, 'Глаз тени'; size = .97; sleeve = 'purp'; glove = 'leath'; cuff = 'gold'; wlen = 20; smear = 'glow'; aw = 8; off = (13, 36); cast = dict(hand=(48, 36), wa=20, off=(12, 20), lean=0, bob=-2)
    look = 'Широкополая шляпа, на глазу линза, в руке фонарь, от которого тени разбегаются. Раз сам когда-то прятался, знает, где искать.'
    def back(self, a, p): cape(a, p, 'purp', 18, 57, trim='gold')
    def legs(self, a, p): legs(a, p, 'coal', 'leath', wide=5.8, w=6.6)
    def body(self, a, p): torso(a, 'coal', 11.4); skirt(a, p, 'purp', w=14, hem=55, open_=3, trim='gold'); [a.l('leath', 2, 3, *q) for q in ((22, 34, 39, 46), (40, 34, 23, 46))]; a.E('gold', 31, 40, 3.4, 3.4, vol=1); a.E(K, 31, 40, 1.4, 1.8, vol=0, ink=False); belt(a, 47, 11.8, 'leath', 'gold'); scarf(a, 'purp', 33)
    def head(self, a, p):
        a.S('hair', 18, 33, 18, 17, 43, 17, 44, 32, 40, 22, 24, 23, vol=2); face(a, p, 'skin', 'hair', evil=True); mask(a, 'purp', 28); a.l('leath', 1, 1.8, 20, 21, 42, 20); a.E('gold', 37.4, 23.6, 4.8, 4.8, vol=1); a.E('glow', 37.4, 23.6, 3, 3, vol=1); a.tone(K, 0, 38, 23, 38, 24); a.tone('white', 4, 36, 22)
        a.S('purp', 7, 20, 18, 13, 31, 14, 44, 13, 56, 19, 45, 21, 31, 18.6, 18, 22, vol=2); a.S('purp', 20, 15, 23, 4, 31, 1, 38, 4, 42, 14, 31, 13, vol=3); a.l('gold', 3, 2, 21, 14, 31, 11.6, 41, 13)
    def weapon(self, a, p): dirk(a, 21, 'steel', 2.6, 'purp', 'gold')
    def offhand(self, a, p):
        a.l('gold', 2, 1.6, 0, 0, 0, 3); w = p.sway * .6; a.P('gold', -4 + w, 5, 0 + w, 2, 4 + w, 5, vol=1); a.R('glow', -4 + w, 5, 8, 8, vol=1); a.l('gold', 1, 1.2, w, 5, w, 13); a.R('gold', -5 + w, 13, 10, 2.4, vol=1); a.E('white', w, 9, 1.8, 2.4, vol=0, ink=False); self.palm(a)
    def fx(self, a, p): f = p.f; q = min(1, (f + 1) / 3) * (1 if f < 8 else .6); burst(a, 31, -9, 24 * q, 'glow', 12, f * 7, 2); eye(a, 31, -9, 1.9 * q, 'glow'); ring(a, 31, 60, 14 + (f * 7) % 32, 4.6 + (f * 7) % 32 * .3, 'glow', 3, 2)


class OkoNochi(Ubiytsa):
    id, name, tier, skill = 'ub_oko', 'Око ночи', 4, 'Ночное око'; far = (2,); size = .98; sleeve = 'night'; glove = 'gold'; cuff = 'gold'; wlen = 24; smear = 'glow'; aw = 8.4; kind = 'swing'; swidth = 9; cast = dict(hand=(50, 24), wa=0, off=(11, 24), lean=0, bob=-3)
    look = 'Маска филина с горящими глазами, плащ из совиных перьев, и на каждом пере ещё по глазу. Ночью для него светло, а спрятаться негде.'
    def back(self, a, p):
        s = p.sway
        for r, (y, n, w) in enumerate(((58, 7, 20), (50, 6, 18), (42, 5, 16))):
            for i in range(n):
                x = 31 - w + 2 * w * i / (n - 1) + s * (1 - r * .3); a.S('night' if (i + r) % 2 else 'purp', x - 4, y - 14, x + 4, y - 14, x + 4, y - 3, x, y + 3, x - 4, y - 3, vol=2); r < 2 and a.E('glow', x, y - 4, 1.8, 1.8, vol=0); r < 2 and a.tone(K, 0, x, y - 4)
    def legs(self, a, p): legs(a, p, 'night', 'gold', wide=5.8, w=6.6)
    def body(self, a, p): torso(a, 'night', 12); skirt(a, p, 'night', w=14, hem=56, open_=3, trim='gold'); a.S('gold', 22, 35, 31, 33, 40, 35, 37, 43, 31, 47, 25, 43, vol=2); eye(a, 31, 39, .86, 'glow'); belt(a, 48, 12, 'gold', 'aqua', 3.4); [a.S('purp', 31 + k * 9, 36, 31 + k * 12, 29, 31 + k * 22, 27, 31 + k * 24, 34, 31 + k * 18, 39, vol=3) for k in (-1, 1)]
    def head(self, a, p):
        a.S('night', 14, 36, 13, 16, 9, 2, 21, 7, 31, 5, 41, 7, 53, 2, 49, 16, 48, 36, 39, 39, 23, 39, vol=4); a.S('purp', 17, 20, 23, 14, 31, 19, 39, 14, 45, 20, 43, 31, 31, 37, 19, 31, vol=2)
        for x in (24, 38): a.E('gold', x, 22, 7, 7, vol=1); p.blink or p.hurt or (a.E('glow', x, 22, 5, 5, vol=1, lift=1), a.E(K, x + .6, 22, 1.8, 2.4, vol=0, ink=False), a.tone('white', 4, x - 2, 20)); (p.blink or p.hurt) and (a.E('purp', x, 22, 5, 5, vol=1), a.l(K, 0, 1.4, x - 4, 23, x + 4, 23))
        a.P('gold', 28, 25, 34, 25, 31, 33, vol=2); a.P('gold', 31, 6, 35, 12, 31, 17, 27, 12, vol=1); a.gem('aqua', 31, 11.6, 1.8)
    def weapon(self, a, p): a.L('night', 3.2, 0, 8, 0, -3, vol=1); a.S('gold', -6, -3, 0, -5, 6, -3, 4, 0, 0, -1, -4, 0, vol=1); a.S('moon', -3, -5, -4, -15, 1, -25, 4, -27, 3.4, -14, 2.4, -5, vol=2); a.E('glow', 0, -10, 1.6, 1.6, vol=0)
    def offhand(self, a, p): [a.P('moon', x - 1.6, 1, x + 1.6, 1, x * 1.6 - 2, 10, vol=1) for x in (-3, 0, 3)]; self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2: q = min(1, (p.f + 1) / 3) * (1 if p.f < 8 else .7); burst(a, 31, -12, 30 * q, 'glow', 16, p.f * 5, 2.2); eye(a, 31, -12, 2.6 * q, 'glow'); [ring(a, 31, 60, 12 + (p.f * 6 + i * 15) % 40, 4 + (p.f * 6 + i * 15) % 40 * .3, 'glow', 3, 2) for i in range(2)]
        if p.cast != 1 and f >= 0:                              # цель раскрыта: луч сверху и прицел вокруг
            [a.l('glow', 3, 1.6, X + x * .35, -24, X + x, 58) for x in (-20, -10, 10, 20) if (f + x // 10) % 2]; [a.l('glow', 3, 2.4, X + k * 24, 34 + j * 26 - j * 8, X + k * 24, 34 + j * 26, X + k * 15, 34 + j * 26) for k in (-1, 1) for j in (-1, 1)]; ring(a, X, 60, 22, 7, 'glow', 3, 2)


# ================================================================== дорога увёрток
class Uskolzayushchiy(Ubiytsa):
    id, name, tier, skill = 'ub_uskolzayushchiy', 'Ускользающий', 2, 'Отскок'; size = .94; sleeve = 'olive'; glove = 'linen'; cuff = 'linen'; wlen = 18; smear = 'lime'; offfree = True; ground = True; ghost = 'lime'
    look = 'Болотный плащ, бинты на руках, шарф в полтора роста. Ловить его всё равно что ловить рыбу руками.'
    def back(self, a, p): s = p.sway; [a.S('lime', 22, 32 + i, 10, 32 + i * 5 + s, 0 - i, 41 + i * 7 + s * 2, 3 - i, 45 + i * 7 + s * 2, 13, 38 + i * 4 + s, 23, 37 + i, vol=2) for i in (0, 1)]
    def legs(self, a, p): legs(a, p, 'olive', 'linen', wide=5.8, w=6)
    def body(self, a, p): torso(a, 'olive', 10.6); a.S('leath', 23, 36, 31, 34, 39, 36, 38, 46, 31, 48, 24, 46, vol=2); skirt(a, p, 'olive', w=11.6, hem=51); [a.l('linen', 3, 1.6, *q) for q in ((23, 40, 39, 44), (39, 40, 23, 44))]; belt(a, 47, 10.6, 'linen', 'steel'); scarf(a, 'lime', 33)
    def head(self, a, p): a.S('ginger', 18, 31, 17, 15, 25, 7, 38, 7, 45, 15, 43, 29, 40, 20, 24, 21, vol=2); face(a, p, 'skin', 'ginger', evil=True); mask(a, 'lime', 28.6); a.S('ginger', 21, 19, 19, 10, 26, 11, 27, 4, 33, 9, 40, 5, 40, 11, 46, 12, 42, 19, 36, 15, 28, 17, vol=2)
    def weapon(self, a, p): dirk(a, 18, 'steel', 2.2, 'olive', 'steel')
    def tweak(self, k):
        if k.get('pose') != 'skill': return
        f = k['f']; t = (0, .1, .55, 1, 1, 1, .9, .5, .2, 0)[f]; k['dx'] = -36 * t; k['dy'] = -9 * math.sin(math.pi * min(1, f / 3.4)) if f < 4 else 0; k['lean'] = -7 if f < 4 else 5 if f < 7 else 0; k['stride'] = .7 if 1 < f < 4 else 0
        if f in (4, 5) and self.tier > 1: k['hand'] = (56, 40); k['wa'] = 90; k['mouth'] = 1
    def fx(self, a, p):
        f = p.f; a.use('fxback'); f < 6 and p.dx < -8 and twin(a, self, 31, 60, self.ghost, p, 150 - f * 14); a.use('fx')
        1 <= f <= 5 and [a.l(self.ghost, 3, 1.8, 38 - i * 5, 28 + i * 9, 12 - i * 5, 28 + i * 9) for i in range(4)]; 2 <= f <= 4 and [a.E('dfur', 20 + i * 8, 61, 3.4 - f * .5, 2.6 - f * .4, vol=1, ink=False, lift=1) for i in range(3)]
        4 <= f <= 6 and (cut(a, 44 + (f - 4) * 9, 36, 90, 18, self.ghost, 4 - (f - 4)))


class Neulovimyy(Uskolzayushchiy):
    id, name, tier, skill = 'ub_neulovimyy', 'Неуловимый', 3, 'Отскок с ударом'; size = .97; sleeve = 'aqua'; glove = 'black'; cuff = 'silver'; wlen = 22; smear = 'aqua'; ghost = 'aqua'; offfree = False; aw = 7.6
    look = 'Лёгкие серебряные латы, крылатый шлем, на сапогах крылышки. Он не быстрее ветра, просто ветер вежливо уступает дорогу.'
    def back(self, a, p): s = p.sway; [a.S('aqua', 24 + i * 4, 34, 15 + i, 40 + i * 4 + s, 3 + i * 4, 49 + i * 4 + s * 2, 7 + i * 4, 52 + i * 3 + s * 2, 20 + i * 2, 47 + i * 3 + s, 31 + i * 4, 38, vol=2) for i in range(3)]
    def legs(self, a, p):
        legs(a, p, 'black', 'silver', wide=5.8, w=6.2)
        for k in (-1, 1): x = 30 + k * 5.8 + p.stride * k * 9; a.S('moon', x - 3, 54, x - 10, 49, x - 11, 53, x - 8, 56, x - 4, 58, vol=1)
    def body(self, a, p): torso(a, 'black', 11); a.S('silver', 22, 35, 31, 32.6, 40, 35, 38, 43, 31, 47, 24, 43, vol=3); a.l('aqua', 3, 1.6, 24, 41, 31, 37, 38, 41); a.gem('aqua', 31, 41, 2); [a.S('aqua', x, 46, x + 5, 46, x + 4 + p.sway, 53, x + 1 + p.sway, 53, vol=1) for x in (21, 26, 31, 36)]; belt(a, 47, 11, 'silver', 'aqua', 3); pads(a, 'silver', 'aqua', 1)
    def head(self, a, p):
        a.S('black', 19, 31, 18, 16, 43, 16, 43, 30, vol=1); face(a, p, 'skin', 'coal', evil=True, glow='aqua'); mask(a, 'black', 28); a.S('silver', 17, 24, 18, 11, 27, 5, 36, 5, 43, 11, 45, 23, 40, 19, 32, 21, 24, 20, vol=4); a.P('silver', 30, 17, 34, 17, 32.4, 27, vol=1); a.l('aqua', 3, 1.8, 31, 6, 31.6, 16)
        for k in (-1, 1): [a.S('moon', 31 + k * 12, 16 - i, 31 + k * (19 + i * 2), 10 - i * 5 + p.sway * .5, 31 + k * (24 + i * 1), 4 - i * 3 + p.sway * .5, 31 + k * (18 + i), 4 - i * 3, 31 + k * 12, 10 - i, vol=1) for i in range(2)]
    def sai(self, a, L): a.L('black', 3, 0, 6, 0, -2, vol=0); a.S('silver', -7, -9, -6, -3, 0, -1, 6, -3, 7, -9, 4, -5, 0, -4, -4, -5, vol=1); a.L('silver', 2.4, 0, -3, 0, -L + 4, vol=1); a.P('silver', -1.4, -L + 5, 1.4, -L + 5, 0, -L, vol=0); a.l('aqua', 3, 1, 0, -6, 0, -L + 5)
    def weapon(self, a, p): self.sai(a, 24)
    def offhand(self, a, p):
        with a.at(0, 0, -30): self.sai(a, 19)
        self.palm(a)


# ================================================================== дорога яда
class UbOtravitel(Ubiytsa):
    id, name, tier, skill = 'ub_otravitel', 'Отравитель', 1, 'Отравленный клинок'; sk = 'blow'; far = (1,); land = 5; size = .92; kind = 'swing'; swidth = 7; sleeve = 'green'; glove = 'leath'; wlen = 19; smear = 'tox'; offfree = True
    look = 'Фартук в зелёных пятнах, на поясе пузырьки, серп лоснится от яда. Перчатки не снимает даже за едой, особенно за едой.'
    edge = 'tox'
    def legs(self, a, p): legs(a, p, 'brown', 'leath', wide=5.6, w=6)
    def body(self, a, p): torso(a, 'green', 10.6); a.S('leath', 24, 35, 38, 35, 39, 53, 31, 55, 23, 53, vol=3); [a.E('tox', x, y, r, r, vol=0, ink=False) for x, y, r in ((28, 42, 1.4), (35, 48, 1.8), (30, 51, 1))]; belt(a, 46, 11, 'brown', 'dgold'); [vial(a, x, 49.6, m, .76) for x, m in ((22, 'tox'), (40, 'purp'))]; scarf(a, 'tox', 33)
    def head(self, a, p): hoodback(a, 'green'); face(a, p, 'skin', 'hair', evil=True); mask(a, 'linen', 28); a.E('tox', 34, 31, 1.4, 1.4, vol=0, ink=False)
    def weapon(self, a, p): a.L('wood', 3.2, 0, 7, 0, -5, vol=1); a.S('steel', -1.6, -5, -1, -11, 4, -18, 11, -18, 14, -12, 9, -14.6, 4.6, -12, 2, -5, vol=2); a.l(self.edge, 3, 1.8, 3, -7, 5.6, -12.6, 9, -15.4, 13, -13)
    def aura(self, a, p):
        if p.pose == 'idle': a.use('fxfront'); t = (p.t * 1.5) % 1; a.E('tox', 58, 32 + 24 * t * t, 1.5, 2, vol=0, ink=False, lift=1); a.use('fxback')
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and 0 <= g <= 4: cut(a, X, 34, 58, 24, 'tox', max(1, 5 - g * 1.3)); [a.E('tox', X + (i - 3) * 6, 26 + (i * 7) % 11 + g * 6, max(1, 3 - g * .4), max(1, 3.6 - g * .4), vol=1) for i in range(7)]


class NaemnyyUbiytsa(Ubiytsa):
    id, name, tier, skill = 'ub_naemnyy', 'Наёмный убийца', 2, 'Добить раненого'; sk = 'blow'; far = (1,); land = 5; size = .95; sleeve = 'brown'; glove = 'black'; cuff = 'leath'; wlen = 21; smear = 'blood'; aw = 7.6
    look = 'Длинное кожаное пальто с поднятым воротником, шрам через бровь, на перевязи зарубки. Берётся только за то, что уже наполовину сделано.'
    def back(self, a, p): s = p.sway; a.S('brown', 19, 36, 43, 36, 47 + s, 58, 38 + s, 60, 31 + s, 56, 23 + s, 60, 15 + s, 58, vol=3)
    def legs(self, a, p): legs(a, p, 'black', 'leath', wide=5.6, w=6.4)
    def body(self, a, p): torso(a, 'ash', 11); a.S('brown', 18, 34, 26, 32, 28, 46, 26 + p.sway, 57, 15 + p.sway, 56, vol=3); a.S('brown', 44, 34, 36, 32, 34, 46, 36 + p.sway, 57, 47 + p.sway, 56, vol=3); a.l('blood', 2, 3.4, 25, 34, 38, 46); [a.tone('white', 3, x, y) for x, y in ((28, 37), (30, 39), (32, 41), (34, 43))]; belt(a, 47, 9, 'leath', 'gold'); [a.S('brown', 31 + k * 4, 35, 31 + k * 9, 26, 31 + k * 16, 24, 31 + k * 15, 35, vol=2) for k in (-1, 1)]
    def head(self, a, p): a.S('coal', 17, 30, 16, 14, 24, 7, 38, 6, 45, 14, 44, 26, 39, 17, 26, 18, vol=3); face(a, p, 'skin', 'coal', evil=True); a.l('blood', 3, 1.4, 35, 18.6, 39, 28); [a.l('coal', 1, 1, x, y, x + 1, y + 1) for x, y in ((26, 31), (30, 33), (34, 33), (37, 31))]; a.S('coal', 20, 20, 20, 12, 30, 9, 40, 11, 43, 17, 34, 13, 26, 20, vol=2); [a.S('brown', 31 + k * 13, 38, 31 + k * 11, 30, 31 + k * 17, 25, 31 + k * 17, 36, vol=2) for k in (-1, 1)]
    def weapon(self, a, p): dirk(a, 22, 'steel', 2.8, 'black', 'gold', 'blood')
    def offhand(self, a, p):
        with a.at(0, 0, -30): dirk(a, 16, 'steel', 2.2, 'black', 'gold')
        self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and 0 <= g <= 4:                         # полоска здоровья рубится пополам
            a.R(K, X - 18, -9, 36, 8, vol=0); a.R('blood', X - 16, -7, 15 - g * 3, 4, vol=0, ink=False, lift=1) if g < 4 else None; cut(a, X, 32, 90, 27, 'blood', max(1, 6 - g * 1.5)); cut(a, X, 32, 0, 18, 'blood', max(1, 4 - g)); blooddrops(a, X, 34, g, 'ruby', 9)


def mark(a, X, y, s, f, mat='blood'):
    """метка смерти: красный знак с перечёркнутым глазом"""
    ring(a, X, y, 15 * s, 15 * s, mat, 3, 3); [a.P(mat, X + u * 19 * s, y + v * 19 * s, X + v * 3 * s + u * 11 * s, y - u * 3 * s + v * 11 * s, X - v * 3 * s + u * 11 * s, y + u * 3 * s + v * 11 * s, vol=1) for u, v in (d(q + f * 0) for q in (0, 90, 180, 270))]; a.S(mat, X - 6 * s, y - 1 * s, X - 5 * s, y - 6 * s, X, y - 8 * s, X + 5 * s, y - 6 * s, X + 6 * s, y - 1 * s, X + 3 * s, y + 2 * s, X + 3 * s, y + 6 * s, X - 3 * s, y + 6 * s, X - 3 * s, y + 2 * s, vol=1); [a.E(K, X + k * 2.6 * s, y - 2 * s, 1.6 * s, 1.8 * s, vol=0, ink=False) for k in (-1, 1)]


class Assasin(Ubiytsa):
    id, name, tier, skill = 'ub_assasin', 'Ассасин', 3, 'Метка смерти'; far = (2,); size = .97; sleeve = 'ivory'; glove = 'leath'; cuff = 'steel'; wlen = 20; smear = 'blood'; aw = 7.8; offfree = True; cast = dict(hand=(53, 32), wa=70, off=(12, 40), lean=3, bob=0)
    look = 'Светлый капюшон с острым клювом, алый кушак, из-под рукава выходит клинок. Он уже выбрал вас, просто вы ещё не знаете.'
    def back(self, a, p): s = p.sway; [a.P('ivory', 31 + k * 2, 44, 31 + k * 12, 44, 31 + k * 15 + s, 56, 31 + k * 8 + s, 62, vol=2) for k in (-1, 1)]; a.S('blood', 22, 46, 13 + s, 51, 8 + s * 2, 60, 13 + s * 2, 61, 19 + s, 55, 26, 49, vol=2)
    def legs(self, a, p): legs(a, p, 'ivory', 'leath', wide=5.6, w=6.4)
    def body(self, a, p): torso(a, 'ivory', 11); skirt(a, p, 'ivory', w=12, hem=54, open_=4); a.L('blood', 6, 21, 45.6, 41, 45.6, vol=3); a.l('leath', 2, 3, 22, 33, 38, 43); a.S('steel', 27, 44, 31, 42, 35, 44, 34, 49, 31, 51, 28, 49, vol=2); a.P(K, 31, 44.6, 33, 48, 29, 48, vol=0, ink=False); a.S('ivory', 17, 39, 20, 32, 31, 31, 42, 32, 45, 39, 31, 42, vol=2)
    def head(self, a, p): a.S('ivory', 12, 36, 12, 19, 19, 9, 31, 5, 42, 9, 49, 19, 49, 35, 40, 38, 22, 38, vol=4); a.S(K, 19, 30, 21, 20, 31, 17, 42, 20, 44, 30, 38, 36, 25, 36, vol=0, ink=False); face(a, p, 'skin', 'coal', evil=True); a.S('ivory', 17, 25, 19, 14, 30, 11, 43, 14, 46, 24, 38, 19.6, 33, 25, 28, 20, vol=2); a.l('blood', 3, 1.4, 20, 21, 27, 17.4, 33, 21.6, 38, 17.4, 44, 21)
    def weapon(self, a, p): a.R('steel', -2.8, -4, 5.6, 7, vol=1); a.P('steel', -2, -4, 2, -4, 1.4, -17, 0, -21, -1.4, -17, vol=2); a.l('white', 4, 1, 0, -6, 0, -17)
    def offhand(self, a, p): a.R('steel', -3, -3, 6, 3, vol=1); self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2 and 2 <= p.f <= 6: burst(a, p.hand[0] + 14, p.hand[1] - 5, 10, 'blood', 7, p.f * 15, 2)
        if p.cast != 1 and f >= 0: mark(a, X, 33, min(1, (f + 1) / 2) * (1.05 if f % 2 else .96), f); f < 2 and ring(a, X, 33, 30 - f * 8, 30 - f * 8, 'blood', 3, 2)


class MasterGildii(Assasin):
    id, name, tier, skill = 'ub_master_gildii', 'Мастер гильдии', 4, 'Приговор'; size = .98; sleeve = 'black'; glove = 'gold'; cuff = 'gold'; wlen = 25; smear = 'gold'; aw = 8.6; offfree = False; off = (12, 40); cast = dict(hand=(53, 24), wa=20, off=(11, 34), lean=-1, bob=-2)
    look = 'Чёрный шёлк с золотом, маска черепа, на плечах вороны. В левой руке свиток с приговором. Имена в нём вычёркивают один раз.'
    def back(self, a, p): cape(a, p, 'blood', 20, 60, trim='gold'); s = p.sway; [a.P('black', 31 + k * 13, 33, 31 + k * 19, 34, 31 + k * 25 + s, 50, 31 + k * 20 + s, 48, 31 + k * 21 + s, 57, 31 + k * 15 + s, 53, vol=2) for k in (-1, 1)]
    def legs(self, a, p): legs(a, p, 'black', 'black', wide=5.8, w=7, trim='gold')
    def body(self, a, p): torso(a, 'black', 12); skirt(a, p, 'black', w=14, hem=57, open_=4, trim='gold'); a.S('blood', 26, 34, 36, 34, 34, 46, 31, 49, 28, 46, vol=2); [a.l('gold', 3, 1.5, *q) for q in ((23, 35, 28, 46), (39, 35, 34, 46))]; a.L('gold', 4.4, 20, 47, 42, 47, vol=2); mini(a, 31, 47.4)
    def pauldron(self, a, k):
        x = 31 + k * 16; a.S('black', x - 7, 38, x - 6, 30, x, 27, x + 6, 30, x + 7, 38, vol=3); a.l('gold', 3, 1.5, x - 6, 37, x, 34.6, x + 6, 37)
    def head(self, a, p):
        [self.pauldron(a, k) for k in (-1, 1)]
        a.S('coal', 6, 27, 9, 19, 15, 18, 17, 23, 14, 29, 9, 33, vol=2); a.P('gold', 9, 20, 3, 22, 9, 24, vol=0); a.tone('ruby', 3, 11, 21)              # ворон на плече
        a.S('black', 13, 37, 12, 18, 19, 8, 31, 3, 43, 8, 50, 18, 49, 36, 40, 39, 22, 39, vol=4); a.S(K, 19, 30, 21, 18, 31, 13, 42, 18, 44, 30, 38, 37, 25, 37, vol=0, ink=False); a.S('ivory', 21, 20, 31, 15.6, 42, 20, 42, 27, 38, 30, 37, 35, 27, 35, 25, 30, 21, 27, vol=2)
        for x in (27, 37): a.S(K, x - 3, 22, x, 20.4, x + 3, 22, x + 2.4, 26, x - 2.4, 26, vol=0, ink=False); p.blink or p.hurt or a.E('ruby', x + .3, 23.4, 1.6, 1.6, vol=0, ink=False, lift=1)
        a.P(K, 32, 26.4, 33.6, 29, 30.4, 29, vol=0, ink=False); [a.l(K, 0, 1, x, 31, x, 35) for x in (29, 32, 35)]; a.S('gold', 15, 20, 31, 8.6, 47, 20, 45, 23, 31, 13, 17, 23, vol=2); a.P('gold', 31, 0, 35, 8, 31, 15, 27, 8, vol=2); a.gem('ruby', 31, 8, 2)
    def weapon(self, a, p): a.L('black', 3, 0, 7, 0, -2, vol=1); a.gem('ruby', 0, 8, 1.8); a.S('gold', -7, -6, -3, -2, 0, -4, 3, -2, 7, -6, 4, 1, 0, 0, -4, 1, vol=1); a.S('steel', -3, -4, -2, -10, -3.6, -15, -1.4, -20, 0, -27, 1.4, -20, 3.6, -15, 2, -10, 3, -4, vol=2); a.l('blood', 3, 1.2, 0, -6, 0, -22)
    def offhand(self, a, p): a.R('ivory', -5, -4, 10, 14, vol=1); a.L('gold', 2.4, -6, -4, 6, -4, vol=1); a.L('gold', 2.4, -6, 10, 6, 10, vol=1); [a.l('coal', 1, 1, -3, y, 3, y) for y in (-1, 1.6, 4.2)]; a.l('blood', 3, 1.4, -4, 7, 4, 7); self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2 and p.f >= 1: q = min(1, p.f / 3) * (1 if p.f < 8 else .7); burst(a, 31, -13, 22 * q, 'gold', 10, p.f * 8, 1.8, 3, .8); a.R('ivory', 31 - 11 * q, -13 - 12 * q, 22 * q, 24 * q, vol=1); [a.l('coal', 1, 1.2, 31 - 7 * q, -13 + y * q, 31 + 7 * q, -13 + y * q) for y in (-7, -2, 7)]; p.f >= 3 and a.l('blood', 3, 3, 31 - 10 * q, -13 + 6 * q, 31 + 10 * q, -13 - 0 * q)
        if p.cast != 1 and f >= 0: q = min(1, (f + 1) / 2); [a.l('gold', 3, 2, X + v * 26 * q, 33 + w * 26 * q, X + v * 32 * q, 33 + w * 32 * q) for v, w in (d(i * 30 + f * 9) for i in range(12))]; mark(a, X, 33, 1.25 * q, f); f >= 2 and cut(a, X, 33, 60, 34, 'gold', max(1, 6 - f))


def mini(a, x, y): a.E('ivory', x, y, 3, 2.8, vol=1); a.tone(K, 0, x - 1, y, x + 1, y); a.tone('ivory', 1, x, y + 2)


def flask(a, y0, s=1.5, mat='tox'):
    with a.at(0, y0 + 7, 180, s): a.S(mat, -4, -2, 4, -2, 5, 3, 0, 5, -5, 3, vol=2); a.R('moon', -1.6, -6, 3.2, 4, vol=1); a.R('wood', -1.8, -8, 3.6, 2.4, vol=0); a.tone('white', 4, -2, 0)


def poisoncloud(a, X, f, r=1, mat='tox', y=46):
    """ядовитое облако стелется по земле"""
    q = min(1, (f + 1) / 2)
    for i in range(9): u, v = d(i * 40 + f * 14); a.E(mat, X + u * 25 * q * r, y + v * 13 * q * r, (8 - i % 3) * q, (6.4 - i % 3) * q, vol=1, ink=False, lift=(i + f) % 2 - 1)
    a.E(mat, X, y, 13 * q, 9 * q, vol=1, ink=False); [a.E(mat, X + (i * 17) % 41 - 20, y - 6 - (f * 6 + i * 9) % 26, 1.8, 1.8, vol=0, lift=1) for i in range(5)]


class Alkhimik(Ubiytsa):
    id, name, tier, skill = 'ub_alkhimik', 'Алхимик ядов', 2, 'Ядовитое облако'; kind = 'throw'; sk = 'shot'; far = (2,); size = .95; sleeve = 'coal'; glove = 'leath'; cuff = 'tox'; alen = 16; muzzle = 2; smear = 'tox'; hand = (51, 44); wa = 16; off = (13, 42); land = 7
    look = 'Маска с длинным клювом, полный пояс склянок. Лечит так же, как калечит: быстро и с пузырьками.'
    def legs(self, a, p): legs(a, p, 'coal', 'leath', wide=5.6, w=6)
    def body(self, a, p): torso(a, 'coal', 11); skirt(a, p, 'coal', w=14.6, hem=58, trim='tox'); a.l('leath', 2, 3.6, 22, 34, 39, 47); [vial(a, x, y, m, .76) for x, y, m in ((26, 38, 'tox'), (31, 41, 'purp'), (36, 44.6, 'jyel'))]; belt(a, 48, 11.6, 'leath', 'dgold'); [vial(a, x, 52, m, .84) for x, m in ((22, 'blood'), (28, 'tox'), (40, 'aqua'))]; a.S('coal', 17, 39, 20, 32, 31, 31, 42, 32, 45, 39, 31, 42, vol=2)
    def head(self, a, p):
        a.S('coal', 16, 36, 16, 17, 24, 8, 38, 8, 46, 17, 45, 35, 38, 38, 23, 38, vol=3); a.S('ivory', 21, 20, 30, 17, 39, 19, 42, 25, 52, 32, 57, 39, 47, 36, 38, 34, 26, 33, 21, 27, vol=3); a.l('leath', 1, 1.2, 39, 28, 48, 34); [a.tone('leath', 1, x, y) for x, y in ((40, 31), (44, 34))]
        for x, r in ((27.6, 3.6), (36.6, 4)): a.E('leath', x, 24, r, r, vol=1); a.E('tox', x, 24, r - 1.6, r - 1.6, vol=1, lift=1) if not (p.blink or p.hurt) else a.l('tox', 1, 1.4, x - 2, 24, x + 2, 24)
        a.S('coal', 9, 19, 20, 13, 31, 14, 43, 13, 54, 18, 44, 21, 31, 18, 19, 22, vol=2); a.S('coal', 21, 15, 22, 5, 31, 3, 40, 5, 41, 15, 31, 13, vol=3); a.l('tox', 2, 2.2, 21, 13, 31, 10.6, 41, 13)
    def weapon(self, a, p): flask(a, -15, 1.35)
    def arrow(self, a, y0, y1=None): flask(a, y0 + 2, 1.35)
    def offhand(self, a, p): vial(a, 0, -4, 'purp', 1.4); self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7; send(a, p, self, lambda a, y: (flask(a, y + 2, 1.9), a.E('tox', -3, y + 21, 2, 2, vol=0), a.E('tox', 3, y + 26, 1.6, 1.6, vol=0)), 24)
        if p.cast != 1 and f >= 0: poisoncloud(a, X, f); f == 0 and burst(a, X, 40, 24, 'moon', 9, 10, 2)


class MasterYadov(Alkhimik):
    id, name, tier, skill = 'ub_master_yadov', 'Мастер ядов', 3, 'Противоядие'; sk = 'cast'; far = (); size = .98; sleeve = 'purp'; glove = 'tox'; cuff = 'gold'; aw = 8.6; smear = 'tox'; cast = dict(hand=(48, 25), wa=0, off=(12, 26), lean=0, bob=-2); alen = 18
    look = 'За спиной стеклянные колбы с бурлящим зельем, на плечах живая гадюка, капюшон в чешуе. Каждый яд пробовал на себе, поэтому знает, от какого есть лекарство.'
    def back(self, a, p):
        for k, m in ((-1, 'tox'), (1, 'aqua')):
            x = 31 + k * 14; a.S('moon', x - 6, 12, x + 6, 12, x + 7, 24, x + 6, 40, x - 6, 40, x - 7, 24, vol=2); y = 18 + 1.4 * math.sin(p.t * 6.28 + k); a.S(m, x - 5, y, x + 5, y + 1, x + 5.6, 39, x - 5.6, 39, vol=1, ink=False); a.L('gold', 3, x - 6, 11, x + 6, 11, vol=1); [a.E(m, x - 2 + i * 3, 36 - (p.t * 16 + i * 8) % 16, 1.4, 1.4, vol=0, ink=False, lift=2) for i in range(2)]
        cape(a, p, 'purp', 17, 58, trim='tox')
    def body(self, a, p): torso(a, 'purp', 11.8); skirt(a, p, 'purp', w=15, hem=59, trim='tox'); a.S('green', 24, 34, 38, 34, 36, 56, 31, 59, 26, 56, vol=3); [a.l('tox', 2, 1.2, 27, y, 31, y + 2.4, 35, y) for y in (37, 41, 51, 54)]; belt(a, 47, 12, 'gold', 'tox', 4); [vial(a, x, 52, m, .9) for x, m in ((21, 'blood'), (41, 'jyel'))]; pads(a, 'green', 'gold', 1.15)
    def head(self, a, p):
        a.S('green', 13, 37, 12, 18, 20, 7, 31, 3, 42, 7, 50, 18, 49, 36, 39, 39, 23, 39, vol=4); [a.S('tox', x - 2.4, y, x, y - 3, x + 2.4, y, x, y + 2.4, vol=0, lift=-1) for x, y in ((17, 18), (22, 11), (31, 8), (40, 11), (45, 18), (15, 26), (47, 26))]; a.S(K, 19, 30, 21, 19, 31, 14.6, 42, 19, 44, 30, 38, 36, 25, 36, vol=0, ink=False); face(a, p, 'lime', 'black', evil=True, glow='jyel'); a.S('black', 23, 28, 31, 26.6, 41, 28, 39, 35, 32, 37.6, 25, 35, vol=2); [a.E('gold', x, 32, 3, 3, vol=1) for x in (27, 38)]; [a.tone(K, 0, x, 32) for x in (27, 38)]
        s = p.sway * .6; a.L('tox', 5, 47, 38, 53, 34 + s, 52, 26 + s, 46, 24 + s, vol=2); a.S('tox', 47, 27 + s, 40 + 1, 26 + s, 39, 22.6 + s, 44, 19.6 + s, 50, 21 + s, 51, 25 + s, vol=2); a.tone('ruby', 3, 44, 22 + s); a.l('ruby', 3, 1, 40, 24.6 + s, 36, 25 + s)
    def weapon(self, a, p): flask(a, -17, 1.6)
    def arrow(self, a, y0, y1=None): flask(a, y0 + 2, 1.6)
    def offhand(self, a, p): vial(a, 0, -5, 'aqua', 1.7); self.palm(a)
    def fx(self, a, p):
        f = p.f; q = min(1, (f + 1) / 3)
        for i in range(3): r = 10 + (f * 5 + i * 14) % 42; ring(a, 31, 60, r, r * .32, ('aqua', 'moon', 'aqua')[i], 3, 2.4)
        with a.at(31, -10, 0, 1.5 * q): a.S('moon', -6, -7, 6, -7, 7, 3, 0, 9, -7, 3, vol=1); a.L('aqua', 3.4, 0, -4, 0, 5, vol=0, ink=False); a.L('aqua', 3.4, -4, 0, 4, 0, vol=0, ink=False)
        for i in range(7): t = (f / 7 + i / 7) % 1; x = 31 + (i - 3) * 9; a.L('aqua', 2, x, 58 - 38 * t - 3, x, 58 - 38 * t + 3, vol=0, ink=False, lift=1); a.L('aqua', 2, x - 3, 58 - 38 * t, x + 3, 58 - 38 * t, vol=0, ink=False, lift=1)


# ================================================================== дорога клинка
def rapier(a, L=28, guard='gold', mat='steel', grip='leath'): a.L(grip, 2.8, 0, 7, 0, -1, vol=0); a.S(guard, -4.6, 1, -5, -3, 0, -5, 5, -3, 4.6, 1, 3, -1, 0, -2, -3, -1, vol=1); a.l(guard, 3, 1.4, 4, -1, 4.6, 5, 0, 8); a.L(mat, 2, 0, -5, 0, -L + 4, vol=1); a.P(mat, -1, -L + 5, 1, -L + 5, 0, -L, vol=0)


class Duelyant(Ubiytsa):
    id, name, tier, skill = 'ub_duelyant', 'Дуэлянт', 1, 'Парирование'; size = .92; sleeve = 'white'; glove = 'leath'; wlen = 27; smear = 'white'; offfree = True; off = (14, 38); wa = 40; far = (1,); land = 5; cast = dict(hand=(48, 32), wa=-14, off=(12, 30), lean=-3, bob=0)
    look = 'Белая рубаха с кружевом, хвостик на затылке, рапира отца. Вызывает на дуэль за косой взгляд, а смотрят на него часто.'
    def back(self, a, p): s = p.sway; a.S('blond', 20, 22, 12, 25 + s, 8, 34 + s * 1.6, 13, 33 + s, 21, 28, vol=2)
    def legs(self, a, p): legs(a, p, 'brown', 'black', wide=5.4, w=5.8, cuff='tan')
    def body(self, a, p): torso(a, 'white', 10.6); a.S('white', 28, 32, 34, 32, 35, 38, 31, 41, 27, 38, vol=1); a.l('linen', 1, 1, 31, 34, 31, 39); a.S('brown', 20, 41, 41, 41, 41, 48, 31, 50, 20, 48, vol=2); [a.l('gold', 3, 1, 28, y, 34, y) for y in (43, 45.6)]; belt(a, 48, 10.4, 'leath', 'gold')
    def head(self, a, p): a.S('blond', 18, 30, 17, 14, 25, 6, 38, 6, 45, 14, 43, 25, 39, 17, 26, 18, vol=3); face(a, p, 'skin', 'blond'); a.S('blond', 20, 21, 19, 12, 29, 7, 41, 10, 44, 18, 36, 14, 27, 20, vol=2); a.L('blood', 2.4, 18, 22, 21, 25, vol=1)
    def weapon(self, a, p): rapier(a, 28)
    par = 'moon'; pw = 1
    def fx(self, a, p):
        X = bows.tx(self); f = p.f
        if p.cast != 2 and 1 <= f <= 4: x, y = p.hand[0] + 2, p.hand[1] - 14; burst(a, x, y, 16 * self.pw, 'glow', 9, f * 14, 2); a.S(self.par, 57, 10, 65, 22, 66, 38, 58, 52, 61, 38, 61, 23, vol=0, ink=False, lift=1); a.l('white', 4, 2.4, 72 - f * 2, 24, 62, 30)
        if p.cast != 1 and 5 <= f <= 8: g = f - 5; cut(a, X, 34, 90, 24 * self.pw, self.par, max(1, 4 - g)); burst(a, X, 34, 10 + g * 5, 'white', 7, g * 14, max(1, 3 - g))


class Fekhtovalshchik(Ubiytsa):
    id, name, tier, skill = 'ub_fekhtovalshchik', 'Фехтовальщик', 2, 'Выпад'; sk = 'blow'; far = (1,); land = 5; size = .95; sleeve = 'white'; glove = 'white'; cuff = 'blue'; wlen = 29; smear = 'blue'; offfree = True; off = (13, 37); wa = 42; aw = 7.6; lunge = 'blue'; lw = 1
    look = 'Синий плащ, шляпа с белым пером, ботфорты. Шаг, укол, поклон. Противник обычно успевает только на поклон.'
    def back(self, a, p): cape(a, p, 'blue', 17, 56, trim='gold')
    def legs(self, a, p): legs(a, p, 'coal', 'leath', wide=5.8, w=6.4, cuff='tan')
    def body(self, a, p): torso(a, 'white', 11); a.P('blue', 24, 32.4, 38, 32.4, 38, 54, 31, 56, 24, 54, vol=3); a.P('gold', 31, 35, 33, 39, 37, 40, 33, 42, 31, 47, 29, 42, 25, 40, 29, 39, vol=0); belt(a, 48, 11, 'leath', 'gold'); a.S('white', 25, 32, 37, 32, 36, 36, 31, 38, 26, 36, vol=1)
    def head(self, a, p): a.S('hair', 17, 36, 17, 17, 43, 17, 45, 34, 40, 36, 39, 24, 24, 25, 23, 37, vol=3); face(a, p, 'skin', 'hair', evil=True); a.S('hair', 32, 28.6, 26, 29, 22, 26, 27, 26.8, 32.6, 27, vol=0, ink=False); a.S('hair', 34.6, 28.6, 39, 29, 43.6, 25.6, 39, 26.8, 34, 27, vol=0, ink=False); a.P('hair', 32, 33, 35, 33, 33.6, 38, vol=1); a.S('blue', 9, 18, 18, 13, 31, 14, 43, 12, 55, 15, 45, 20, 31, 18, 18, 22, vol=2); a.S('blue', 20, 15, 21, 6, 31, 4, 40, 6, 42, 14, 31, 13, vol=3); a.l('gold', 3, 1.8, 21, 13, 31, 11, 41, 13); feather(a, 24, 10, -62, 'white', .9, p.sway)
    def weapon(self, a, p): rapier(a, 30, 'gold')
    def tweak(self, k):
        if k.get('pose') == 'skill' and 3 < k['f'] < 7: k['dx'] = k.get('dx', 0) * 1.6 + 0; k['stride'] = 1.15
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5; w = self.lw
        if p.cast != 1 and 0 <= g <= 4: a.P(self.lunge, X - 58 + g * 14, 34, X - 4, 34 - (5 - g) * w, X + 26 + g * 2, 34, X - 4, 34 + (5 - g) * w, vol=0, ink=False, lift=1); g < 4 and a.l('white', 4, max(1, 3 - g) * w, X - 40 + g * 14, 34, X + 24, 34); burst(a, X + 4, 34, 12 * w + g * 5, 'white', 8, g * 11, max(1, 3 - g))


class MasterKlinka(Fekhtovalshchik):
    id, name, tier, skill = 'ub_master_klinka', 'Мастер клинка', 3, 'Смертельный выпад'; size = 0.95; kind = 'swing'; swidth = 8; sleeve = 'navy'; glove = 'skin'; cuff = 'silver'; wlen = 32; smear = 'moon'; wa = 30; off = (14, 41); aw = 8.4; lunge = 'blood'; lw = 1.5; offfree = True
    look = 'Широкие штаны, плетёная шляпа, меч длиннее руки. Молчит весь бой, а потом один раз двигается.'
    def back(self, a, p):
        with a.at(20, 46, -64): a.L('black', 4, 0, 10, 0, -16, vol=1); a.L('gold', 3, 0, -13, 0, -15, vol=0)
        s = p.sway; a.S('navy', 18, 34, 44, 34, 47 + s, 50, 40 + s, 53, 31 + s, 50, 22 + s, 53, 15 + s, 50, vol=2)
    def legs(self, a, p):
        s = p.stride * 6
        for k in (-1, 1): x = 30 + k * 6 + s * k; a.P('ash', 30 + k * .5, 46, 30 + k * 11, 46, x + 7.4, 58, x - 7.4, 58, vol=3); [a.l('ash', 1, 1, 30 + k * (3 + i * 3), 48, x + (i - .5) * 5, 57) for i in range(2)]; a.S('linen', x - 5, 58, x + 5.4, 58, x + 7, 61, x - 5, 61, vol=1)
    def body(self, a, p): torso(a, 'navy', 11.4); a.P('white', 26, 32, 36, 32, 31, 41, vol=0); a.S('navy', 20, 34, 27, 32, 35, 46, 21, 47, vol=3); a.S('navy', 42, 34, 36, 32, 31, 40, 35, 46, 41, 47, vol=3); a.L('blood', 4.4, 20, 46.6, 42, 46.6, vol=2); [a.E('white', x, 38, 2, 2, vol=0, ink=False) for x in (23, 39)]; [a.S('silver', 31 + k * 9, 36, 31 + k * 13, 30, 31 + k * 21, 32, 31 + k * 22, 40, 31 + k * 15, 40, vol=2) for k in (-1, 1)]; [a.l('navy', 1, 1.2, 31 + k * 13, y, 31 + k * 21, y + 1) for k in (-1, 1) for y in (34, 37)]
    def head(self, a, p): a.S('silver', 19, 35, 18, 17, 43, 17, 44, 34, 40, 26, 23, 27, vol=2); face(a, p, 'skin', 'silver', evil=True); a.S('silver', 33, 28.4, 27, 29, 25, 35, 28, 33, 33, 30.4, 38, 33, 41, 35, 39, 29, vol=1); a.S('silver', 31, 33, 36, 33, 34, 41, vol=1); a.S('wood', 4, 21, 18, 12, 31, 2, 44, 12, 58, 20, 44, 21, 31, 18.6, 18, 22.6, vol=3); [a.l('wood', 4, 1, 31, 4, x, 19) for x in (12, 21, 41, 50)]; [a.l('wood', 1, 1, 31 - w, y, 31, y - 1.6, 31 + w, y) for y, w in ((9, 7), (13, 13))]
    def weapon(self, a, p): katana(a, 34, 'steel', 'navy', 'gold', 2.2)
    def fx(self, a, p):
        Fekhtovalshchik.fx(self, a, p); X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and 1 <= g <= 4: cut(a, X, 34, 58, 30, 'blood', max(1, 6 - g * 1.2)); [a.S('pink', X + (i * 13) % 50 - 24, 10 + (i * 11) % 30 + g * 5, X + (i * 13) % 50 - 21, 8 + (i * 11) % 30 + g * 5, X + (i * 13) % 50 - 20, 12 + (i * 11) % 30 + g * 5, vol=0) for i in range(6)]


class Tantsuyushchiy(Ubiytsa):
    id, name, tier, skill = 'ub_tantsuyushchiy', 'Танцующий клинок', 4, 'Стальной танец'; far = (1,); land = 4; size = .98; kind = 'swing'; swidth = 11; sleeve = 'tan'; glove = 'gold'; cuff = 'gold'; wlen = 28; smear = 'gold'; wa = 4; off = (12, 38); aw = 7.8; cast = dict(hand=(54, 34), wa=90, off=(6, 34), lean=0, bob=-2)
    look = 'Алые шелка, золотая корона-полумесяц, две изогнутые сабли. Это не драка, а танец, и вокруг падают те, кто встал слишком близко.'
    def back(self, a, p):
        s = p.sway; [a.S('blood', 31 + k * 8, 33, 31 + k * 20, 38 + s * k, 31 + k * 27, 50 + s, 31 + k * 24, 60 + s * .6, 31 + k * 19, 51 + s, 31 + k * 9, 42, vol=2) for k in (-1, 1)]; [a.S('gold', 31 + k * 10, 45, 31 + k * 15 + s, 52, 31 + k * 13 + s * 1.4, 61, 31 + k * 8 + s, 53, vol=1) for k in (-1, 1)]; a.S('coal', 18, 20, 11, 28 + s, 8, 42 + s * 1.5, 14, 44 + s * 1.2, 19, 32, vol=2)
    def legs(self, a, p): legs(a, p, 'blood', 'gold', wide=6.6, w=9, cuff='gold')
    def body(self, a, p): torso(a, 'tan', 10.4); a.S('blood', 21, 34, 31, 33, 41, 34, 39, 40, 31, 42, 23, 40, vol=3); a.l('gold', 3, 1.8, 22, 39.4, 31, 42, 40, 39.4); a.gem('aqua', 31, 38, 2.2); skirt(a, p, 'blood', w=14, hem=55, open_=5, trim='gold'); a.L('gold', 4, 21, 46.6, 41, 46.6, vol=2); [a.coin(x, 50 + abs(x - 31) * -.12, 1.8) for x in (23, 27, 31, 35, 39)]
    def head(self, a, p):
        a.S('coal', 17, 32, 16, 14, 24, 6, 38, 6, 46, 14, 44, 30, 40, 19, 24, 20, vol=3); face(a, p, 'tan', 'coal', evil=True, glow='gold'); a.S('blood', 21, 28, 31, 27, 42, 27.6, 41, 34, 33, 40, 24, 35, vol=1); a.l('gold', 3, 1.4, 21, 28, 31, 27, 42, 27.4); [a.coin(x, 18.6 - abs(x - 31) * -.1, 1.5) for x in (24, 28, 32, 36, 40)]; a.S('gold', 18, 18, 31, 12.6, 44, 17, 44, 20, 31, 16, 18, 21, vol=1)
        a.S('gold', 19, 4, 23, 11, 31, 13.6, 39, 11, 43, 4, 41, 14, 31, 18, 21, 14, vol=2); a.gem('ruby', 31, 14, 2.2)
    def sabre(self, a, L): a.L('black', 3, 0, 6, 0, -2, vol=1); a.L('gold', 2.6, -4, -2, 4, -2, vol=1); a.S('steel', -1.6, -3, -2, -L * .5, 3, -L * .85, 10, -L, 6, -L * .72, 3, -L * .42, 2, -3, vol=2); a.l('white', 4, 1, -.6, -6, -.4, -L * .5, 4, -L * .82); a.L('blood', 1.6, 0, 7, 3 , 13, vol=0)
    def weapon(self, a, p): self.sabre(a, 29)
    def offhand(self, a, p):
        with a.at(0, 0, -6, -1, 1): self.sabre(a, 26)
        self.palm(a)
    def tweak(self, k):
        if k.get('pose') != 'skill': return
        f = k['f']
        if 1 <= f <= 7: q = f * 80; k['sq'] = [1, .72, .4, .72, 1, .72, .4, .8][f]; k['bob'] = -2 + math.sin(f)
    def fx(self, a, p):
        f = p.f; X = bows.tx(self); g = f - 4
        if p.cast != 2 and 1 <= f <= 8:
            for i in range(3): w = f * 52 + i * 120; [(a.use('fxback' if d(w + q)[1] < 0 else 'fx'), a.E(('gold', 'blood', 'steel')[i], 31 + d(w + q)[0] * 31, 40 + d(w + q)[1] * 14, 3.4 - q * .025, 2.8 - q * .02, vol=0, ink=False, lift=1)) for q in range(0, 100, 6)]
            a.use('fx'); 2 <= f <= 5 and burst(a, 58, 28, 13, 'glow', 8, f * 13, 2)
        if p.cast != 1 and 0 <= g <= 4: [cut(a, X, 34, q, 24 + g, m, max(1, 5 - g * 1.2)) for q, m in ((50, 'gold'), (130, 'blood'))]


ALL = [Nayomnik, Ten, Nindzya, Nochnoy, UbPrizrak, Lovets, OkoNochi, Uskolzayushchiy, Neulovimyy, UbOtravitel, NaemnyyUbiytsa, Assasin, MasterGildii, Alkhimik, MasterYadov, Duelyant, Fekhtovalshchik, MasterKlinka, Tantsuyushchiy]
_s = lambda s: ' '.join('ub_' + i for i in s.split())
LINES = [['Начало', 'ub_nayomnik'], ['Дорога тени', _s('ten nindzya nochnoy prizrak lovets oko')], ['Дорога увёрток', _s('uskolzayushchiy neulovimyy')], ['Дорога яда', _s('otravitel naemnyy assasin master_gildii alkhimik master_yadov')], ['Дорога клинка', _s('duelyant fekhtovalshchik master_klinka tantsuyushchiy')]]
PARENT = {'ub_' + a: 'ub_' + b for a, b in dict(ten='nayomnik', nindzya='ten', nochnoy='nindzya', prizrak='nochnoy', lovets='nindzya', oko='lovets', uskolzayushchiy='ten', neulovimyy='uskolzayushchiy', otravitel='nayomnik', naemnyy='otravitel', assasin='naemnyy', master_gildii='assasin', alkhimik='otravitel', master_yadov='alkhimik',
          duelyant='nayomnik', fekhtovalshchik='duelyant', master_klinka='fekhtovalshchik', tantsuyushchiy='master_klinka').items()}
TITLE, START = 'Убийца', 'ub_nayomnik'
