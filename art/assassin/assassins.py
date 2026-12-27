"""Ветка Убийцы: Наёмник и 18 мастеров тихой работы. Четыре дороги: тень, увёртки, яд и клинок."""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton'), str(_A / 'spirit'), str(_A / 'sorcerer')]
import engine, bows, rig
from engine import Fighter
from kit import d, ramp, M, INK, N, OX, OY
from units import face, beard, lip, torso, skirt, belt, cape, pads, furcollar, pouch, feather, burst, ring, legs, chain
from archers import scarf, mask, hoodback, vial, eye, viper, snakehead
from sorcerers import send
from blades import W, OFF
K = INK
M.update(night=ramp('0e1230', '1c2450', '303e7c', '5068b0', '8ca8e0'), ash=ramp('20202e', '3a3c4e', '5c6074', '8a90a4', 'c0c6d2'), ivory=ramp('7a6660', 'b8a490', 'ece0c8', 'fffaea', 'ffffff'), blood=ramp('3c0c1c', '7a1424', 'be2034', 'ec5048', 'ff9a80'), tox=ramp('163c20', '2a7a28', '66c42c', 'b0f040', 'f0ffa0'), umoss=ramp('141c1c', '26342a', '44563a', '6a7c4c', '9cac74'), uiron=ramp('1a1e2c', '363e50', '606c80', '94a2b2', 'd6e0e6'), glass=ramp('2c4a60', '5c8ca4', '9cc8d8', 'cdeaf2', 'ffffff'), cuprum=ramp('4a1e24', '8a3e2c', 'c86e3c', 'f0a060', 'ffd8a4'), tox_=ramp('66c42c', 'b0f040', 'e0ffa0', 'f8ffdc', 'ffffff'), mist_=ramp('148890', '30d0c8', '84fff0', 'c8fff8', 'ffffff'), umbra=ramp('160c2c', '2a1848', '4a2c78', '7048a8', 'a484d8'), moon=ramp('5a6c9c', '94acd8', 'ccdcfa', 'f2f8ff', 'ffffff'))


def blade2(a, L, mat='steel', w=2.4, grip='leath', guard='dgold'): a.L(grip, 3, 0, 5, 0, -2, vol=0); a.P(mat, -w, -3, w, -3, w, -L + 5, 0, -L, -w, -L + 5, vol=1); a.l(mat, 4, 1, -.6, -5, -.6, -L + 5); a.L(guard, 2.4, -4, -2.6, 4, -2.6, vol=1)


def puffs(a, x, y, g, mat='lilac', n=8, r=20):
    """клуб дыма"""
    k = min(1, (g + 1) / 3)
    for i in range(n): u, v = d(i * 360 / n + g * 9); q = r * k; s = max(1, 8 * (1 - g / 7)); a.E(mat, x + u * q, y + v * q * .8, s, s, vol=1, ink=False, lift=i % 2)


def twin(a, u, x, y, mat, p, al=150):
    """двойник: настоящий силуэт самого бойца, только прозрачный и в цвет чар"""
    from sorcerers import shape
    import numpy as np
    m, dx, H, dy = shape(type(u)); px, py = a.tr(x, y); x0 = round(px + dx); y0 = round(py + dy - H); R = np.array([sum(c) for c in M[mat]]); C = np.array(M[mat], np.uint8)
    for r in range(m.shape[0]):
        v = y0 + r
        if not 0 <= v < N or (r + p.f) % 5 == 0: continue
        for c in range(m.shape[1]):
            w = x0 + c
            if 0 <= w < N and m[r, c, 3]: a.img[v, w] = (*C[min(4, int(m[r, c, :3].sum()) // 150)], al)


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
        self.wind(k)
        if self.hide and k.get('pose') == 'skill': k['sheer'] = self.hide[min(9, k['f'])]


def aside(self, k):
    """на замахе кулак уходит к плечу, а не на лицо"""
    x, y = k['hand']
    if k['f'] < (4 if k['pose'] == 'skill' else 3) and 22 < x < 45 and y < 38: k['hand'] = (x + (45 - x) * (.6 if k['f'] == 0 else 1), y)


def outside(self, k):
    """колба на замахе поднимается справа от маски, рука идёт за головой: клюв и стёкла видны всегда"""
    if 'th' not in k:                                           # умение без броска
        if k['hand'][1] < self.hand[1] - 6: k['away'] = True
        return
    j = (0, 1, 2, 2, 3, 4, 5, 5, 6, 7)[k['f']] if k['pose'] == 'skill' else k['f']; right = d(k['th'])[0] > 0
    if j < 3 or j == 3 and right: k.update(hand=((58, 46), (60, 36), (59, 28), (60, 31))[j], away=j > 0)
    elif j == 3: k.update(hand=(50, 14), away=True)
    elif j in (4, 5) and d(k['th'])[1] < -.5: x, y = k['hand']; k.update(hand=(max(x, 57), min(y, 20)) if right else (x, y - 5), away=True)      # вверх: кисть над полями шляпы, а не перед лицом
    elif j == 6: k['hand'] = (max(k['hand'][0], 50), max(k['hand'][1], 47))


VANISH = (0, .2, .55, .85, 1, 1, 1, .8, .5, .2)


# ================================================================== начало
class Nayomnik(Ubiytsa):
    id, name, tier = 'ub_nayomnik', 'Наёмник', 0; size = .93; kind = 'swing'; swidth = 9; wlen = 24; sleeve = 'linen'; glove = 'leath'; cuff = 'leath'; smear = 'steel'; hand = (49, 42); wa = 28; offfree = True
    look = 'Небритый, в потёртой кожанке, через плечо скатка. Монету на шнурке носит вместо медали: первая честно заработанная.'
    def legs(self, a, p): legs(a, p, 'brown', 'leath', wide=5.8, w=6.4)
    def body(self, a, p): torso(a, 'linen', 11); a.S('leath', 20, 34, 26, 32, 31, 36, 36, 32, 41, 34, 41, 48, 31, 50, 20, 48, vol=3); skirt(a, p, 'leath', w=12.6, hem=53); [a.l('leath', 4, 1, x, 38, x, 46) for x in (24, 37)]; a.L('ash', 5, 20, 35, 40, 46, vol=2); [a.l('leath', 0, 1.6, x, y - 3, x - 2, y + 3) for x, y in ((26, 38), (35, 43))]; belt(a, 48, 11.6, 'brown', 'steel'); a.l('brown', 0, 1, 28, 33, 31, 38, 35, 33); a.coin(31, 39.4, 2.2)
    def head(self, a, p):
        a.S('hair', 18, 31, 18, 15, 25, 9, 38, 9, 44, 15, 43, 29, 40, 20, 24, 21, vol=2); face(a, p, 'skin', 'hair'); [a.l('hair', 1, 1, x, y, x + 1, y + 1) for x, y in ((25, 30), (28, 32), (32, 33.6), (36, 32), (39, 29.6), (30, 29), (36.6, 29.4))]; a.l('blood', 3, 1.3, 38.6, 24, 40, 29)
        a.S('uiron', 16.6, 20, 18, 10.4, 24, 5, 31.6, 1.4, 38.6, 5, 44, 10.4, 45.6, 19.4, 31, 16.6, vol=4); a.l('uiron', 1, 1.2, 31.8, 3, 31.8, 14); a.l('uiron', 1, 1.4, 22, 9.6, 24.6, 11.4, 23, 13.4); [a.l('rust', 2, 1.6, *q) for q in ((37, 8, 39, 10), (40.6, 12, 41, 14), (26, 5.6, 27, 6.4))]        # старый помятый шлем
        a.L('uiron', 3, 16.6, 19.6, 31, 16.6, 45.6, 19, vol=1); a.P('uiron', 30.8, 17, 34.4, 17, 33.8, 27.6, 31.4, 27.6, vol=1); [a.tone('rust', 3, x, y) for x, y in ((21, 18), (27, 17), (38, 17), (42, 18))]
    def weapon(self, a, p): blade2(a, 25, 'steel', 2.8, 'leath', 'rust')


# ================================================================== дорога тени
class Ten(Ubiytsa):
    id, name, tier, skill = 'ub_ten', 'Тень', 1, 'Скрытность'; size = .92; sleeve = 'ash'; glove = 'black'; wlen = 23; smear = 'ash'; hide = VANISH; offfree = True
    look = 'Серый капюшон, мягкие сапоги, короткий нож. Перед боем он стоял вот здесь. Или вам показалось.'
    def back(self, a, p): cape(a, p, 'ash', 15, 53)
    def body(self, a, p): torso(a, 'ash', 10.4); skirt(a, p, 'ash', w=11.6, hem=52); a.l('black', 2, 3, 22, 34, 38, 47); belt(a, 46.4, 10.6, 'black', 'steel'); a.S('ash', 18, 38, 20, 32, 31, 30, 42, 32, 44, 38, 31, 41, vol=3)
    def head(self, a, p): hoodback(a, 'ash', False); face(a, p, 'skin', 'hair', evil=True); mask(a, 'black', 28)
    def weapon(self, a, p): W['ub_ten'](a, p, self)
    def fx(self, a, p): f = p.f; 1 <= f <= 5 and puffs(a, 31, 42, f - 1, 'ash', 8, 20); f >= 6 and [a.l('moon', 3, 1.4, 31 + k * 22, 26 + i * 12, 31 + k * 27, 26 + i * 12) for k in (-1, 1) for i in range(3)]


class Nindzya(Ubiytsa):
    id, name, tier, skill = 'ub_nindzya', 'Ниндзя', 2, 'Невидимость'; size = .95; sleeve = 'black'; glove = 'blood'; cuff = 'blood'; kind = 'swing'; swidth = 7; wlen = 32; hand = (48, 41); wa = 40; smear = 'blood'; hide = VANISH; offfree = True
    look = 'Чёрный костюм, алая повязка с длинными хвостами, прямой меч. Бросил дымовую шашку, и вы ищете его глазами, а он уже за спиной.'
    def back(self, a, p):
        with a.at(24, 38, -38): a.L('black', 4, 0, 14, 0, -16, vol=1); a.L('blood', 2, 0, -8, 0, -4, vol=0)
        s = p.sway; [a.S('blood', 21, 18 + i * 2, 11, 19 + i * 5 + s, 6 - i * 2, 27 + i * 8 + s * 1.8, 8 - i * 2, 31 + i * 8 + s * 1.8, 12, 24 + i * 5 + s, 21, 22 + i * 2, vol=2) for i in (0, 1)]
    def legs(self, a, p): legs(a, p, 'black', 'black', wide=6, w=7, cuff='blood')
    def body(self, a, p): torso(a, 'black', 11); a.P('ash', 27, 32, 35, 32, 31, 39, vol=0); a.S('black', 21, 34, 27, 32, 33, 42, 30, 47, 21, 47, vol=3); skirt(a, p, 'black', w=12, hem=52); a.L('blood', 4.4, 20.6, 46.4, 41, 46.4, vol=2); a.S('blood', 22, 47, 19 + p.sway, 56, 23 + p.sway, 57, 26, 47, vol=1); [a.star(x, 41, 'silver', 1) for x in (24, 38)]
    def head(self, a, p): face(a, p, 'skin', 'coal', evil=True); a.S('black', 17, 33, 16, 16, 24, 6, 38, 6, 46, 16, 45, 32, 39, 37, 23, 37, 20, 29, 31, 28, 42, 28, 42, 20, 31, 19, 21, 20, 20, 29, vol=4); a.S('blood', 18, 18, 31, 13.6, 44, 16.6, 44, 20.6, 31, 17.6, 18, 22, vol=2); a.S('steel', 26, 14.6, 31, 13.4, 37, 14.4, 37, 18.6, 31, 17.4, 26, 18.6, vol=2); a.tone(K, 0, 31, 16)
    def weapon(self, a, p): W['ub_nindzya'](a, p, self)
    def fx(self, a, p):
        f = p.f; f < 2 and a.E('black', 38 + f * 4, 44 + f * 8, 3, 3, vol=1)
        1 <= f <= 6 and puffs(a, 31, 44, f - 1, 'moon', 10, 24); 2 <= f <= 5 and [a.star(31 + 21 * math.sin(i * 2 + f), 38 + 18 * math.cos(i * 2 + f), 'glow', 1) for i in range(4)]


class Nochnoy(Ubiytsa):
    id, name, tier, skill = 'ub_nochnoy', 'Ночной убийца', 3, 'Удар в спину'; sk = 'blow'; far = (1,); land = 5; size = .97; sleeve = 'night'; glove = 'black'; cuff = 'silver'; wlen = 26; smear = 'night'; aw = 7.6
    look = 'Плащ цвета полуночи, на груди серп луны, в каждой руке по кинжалу. Лица его никто не видел: обычно он стоит у вас за спиной.'
    def back(self, a, p): s = p.sway; a.P('night', 18, 33, 44, 33, 49 + s, 50, 46 + s, 55, 43 + s, 51, 39 + s, 59, 34 + s, 53, 29 + s, 60, 24 + s, 53, 19 + s, 59, 16 + s, 51, 12 + s, 55, vol=3)
    def body(self, a, p): torso(a, 'black', 11.4); a.S('night', 22, 35, 31, 32, 40, 35, 39, 47, 31, 50, 23, 47, vol=3); a.S('moon', 34, 35, 28, 36, 26.6, 41, 30, 45, 35, 45, 31, 42.6, 30.6, 38, vol=1); [a.l('silver', 2, 1.4, 23, y, 26, y) for y in (38, 42)]; belt(a, 47.6, 11.6, 'black', 'silver'); [dirk_small(a, x, 50, q) for x, q in ((22, 200), (40, 160))]; pads(a, 'night', 'silver', 1.05)
    def head(self, a, p): hoodback(a, 'night', False, 'silver'); face(a, p, 'ash', 'black', evil=True, glow='moon'); mask(a, 'black', 27); a.P('night', 26, 9, 31, 5, 36, 9, 31, 18, vol=2); a.tone('moon', 3, 31, 12)
    def weapon(self, a, p): W['ub_nochnoy'](a, p, self)
    def offhand(self, a, p):
        with a.at(0, 0, -30): OFF['ub_nochnoy'](a, p, self)
        self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and 0 <= g <= 4: a.S('moon', X + 12, -14, X - 2, -11, X - 5, -2, X + 2, 6, X + 13, 7, X + 4, 1, X + 3, -8, vol=1); [cut(a, X + 6 * k, 34, 90 + k * 38, 25 + g, 'night', max(1, 5 - g * 1.4)) for k in (-1, 1)]; blooddrops(a, X, 34, g)


def dirk_small(a, x, y, q):
    with a.at(x, y, q, .62): dirk(a, 14, 'steel', 2, 'black', 'silver')


class UbPrizrak(Ubiytsa):
    id, name, tier, skill = 'ub_prizrak', 'Призрак', 4, 'Растворение'; size = 0.945; sleeve = 'teal'; glove = 'moon'; cuff = 'aqua'; wlen = 30; smear = 'aqua'; aw = 8; hide = VANISH
    look = 'Белая маска без рта, плащ рвётся в туман ещё до того, как он шагнул. Клинки светятся. Кого он убил, те уверены, что в комнате никого не было.'
    def back(self, a, p):
        s = p.sway * 1.4; a.P('teal', 17, 33, 45, 33, 52 + s, 48, 48 + s, 52, 51 + s * 1.3, 58, 42 + s, 55, 39 + s, 61, 33 + s, 55, 27 + s, 62, 22 + s, 55, 15 + s, 60, 15 + s, 53, 9 + s, 54, vol=3); [a.l('aqua', 3, 1.4, x, 44, x + (x - 31) * .2 + s, 55) for x in (17, 24, 38, 45)]
    def legs(self, a, p): legs(a, p, 'black', 'teal', wide=5.8, w=6.4)
    def body(self, a, p): torso(a, 'black', 11.6); a.S('teal', 21, 36, 31, 32, 41, 36, 38, 44, 31, 49, 24, 44, vol=3); a.P('aqua', 31, 36, 35, 41, 31, 46, 27, 41, vol=1); belt(a, 48, 11.4, 'black', 'aqua', 3); a.S('teal', 15, 38, 19, 31, 31, 33, 43, 31, 47, 38, 40, 37, 31, 40, 22, 37, vol=3); a.S('moon', 10, 34, 15, 30, 23, 32, 21, 38, 14, 39, vol=2); a.S('moon', 52, 34, 47, 30, 39, 32, 41, 38, 48, 39, vol=2)
    def head(self, a, p):
        a.S('teal', 11, 37, 11, 18, 18, 7, 29, 2, 27, -5 + p.sway * .5, 37, 3, 47, 10, 51, 22, 50, 37, 40, 39, 22, 39, vol=4); a.S(K, 19, 30, 20, 18, 31, 12, 43, 18, 44, 30, 38, 37, 25, 37, vol=0, ink=False); a.S('moon', 21, 19, 31, 15, 42, 19, 42, 28, 37, 35, 32, 37, 26, 34, 21, 27, vol=2)
        for x, k in ((27, -1), (37, 1)): a.S(K, x - 3.4 * 1, 23 + k * .6, x, 20.4, x + 3.4, 23 - k * .6, x, 27, vol=0, ink=False); p.blink or p.hurt or a.S('aqua', x - 2, 23.6, x, 21.8, x + 2, 23.4, x, 25.4, vol=0, ink=False, lift=1)
        [a.l('ash', 2, 1, x, 31, x, 34) for x in (29, 32, 35)]; a.l('aqua', 3, 1.4, 31.6, 15.4, 31.6, 19)
    def weapon(self, a, p): W['ub_prizrak'](a, p, self)
    def offhand(self, a, p):
        with a.at(0, 0, -34): OFF['ub_prizrak'](a, p, self)
        self.palm(a)
    def aura(self, a, p):
        if p.pose in ('idle', 'walk'):
            for i in range(6): t = (p.t + i / 6) % 1; a.E('aqua', 14 + (i * 13) % 38 + 3 * math.sin(t * 6), 62 - 22 * t, 2.8 * (1 - t) + .6, 2.8 * (1 - t) + .6, vol=0, ink=False, lift=i % 2)
    def fx(self, a, p):
        f = p.f
        for i in range(10): w = i * 36 + f * 26; t = min(1, f / 5); u, v = d(w); r = 26 * (1 - t) + 8; a.E('aqua', 31 + u * r, 56 - 46 * t * (i % 3 + 1) / 3 + v * 6, 3 * (1 - t * .6), 3 * (1 - t * .6), vol=0, ink=False, lift=i % 2)
        ring(a, 31, 60, 21, 6.6, 'aqua', 3, 2); f >= 4 and [a.S('aqua', 40 + i * 13, 61, 45 + i * 13, 58.6, 49 + i * 13, 61, 45 + i * 13, 63.4, vol=1) for i in range(min(3, f - 3))]


class Lovets(Ubiytsa):
    id, name, tier, skill = 'ub_lovets', 'Ловец теней', 3, 'Глаз тени'; size = .97; sleeve = 'purp'; glove = 'leath'; cuff = 'gold'; wlen = 26; smear = 'glow'; aw = 8; off = (13, 36); cast = dict(hand=(48, 36), wa=20, off=(12, 20), lean=0, bob=-2)
    look = 'Широкополая шляпа, на глазу линза, в руке фонарь, от которого тени разбегаются. Раз сам когда-то прятался, знает, где искать.'
    def back(self, a, p): cape(a, p, 'purp', 18, 57, trim='gold')
    def legs(self, a, p): legs(a, p, 'coal', 'leath', wide=5.8, w=6.6)
    def body(self, a, p): torso(a, 'coal', 11.4); skirt(a, p, 'purp', w=14, hem=55, open_=3, trim='gold'); [a.l('leath', 2, 3, *q) for q in ((22, 34, 39, 46), (40, 34, 23, 46))]; a.E('gold', 31, 40, 3.4, 3.4, vol=1); a.E(K, 31, 40, 1.4, 1.8, vol=0, ink=False); belt(a, 47, 11.8, 'leath', 'gold'); scarf(a, 'purp', 33)
    def head(self, a, p):
        a.S('hair', 18, 33, 18, 17, 43, 17, 44, 32, 40, 22, 24, 23, vol=2); face(a, p, 'skin', 'hair', evil=True); mask(a, 'purp', 28); a.l('leath', 1, 1.8, 20, 21, 42, 20); a.E('gold', 37.4, 23.6, 4.8, 4.8, vol=1); a.E('glow', 37.4, 23.6, 3, 3, vol=1); a.tone(K, 0, 38, 23, 38, 24); a.tone('white', 4, 36, 22)
        a.S('purp', 7, 20, 18, 13, 31, 14, 44, 13, 56, 19, 45, 21, 31, 18.6, 18, 22, vol=2); a.S('purp', 20, 15, 23, 4, 31, 1, 38, 4, 42, 14, 31, 13, vol=3); a.l('gold', 3, 2, 21, 14, 31, 11.6, 41, 13)
    def weapon(self, a, p): W['ub_lovets'](a, p, self)
    def offhand(self, a, p):
        a.l('gold', 2, 1.6, 0, 0, 0, 3); w = p.sway * .6; a.P('gold', -4 + w, 5, 0 + w, 2, 4 + w, 5, vol=1); a.R('glow', -4 + w, 5, 8, 8, vol=1); a.l('gold', 1, 1.2, w, 5, w, 13); a.R('gold', -5 + w, 13, 10, 2.4, vol=1); a.E('white', w, 9, 1.8, 2.4, vol=0, ink=False); self.palm(a)
    def fx(self, a, p): f = p.f; q = min(1, (f + 1) / 3) * (1 if f < 8 else .6); burst(a, 31, -9, 24 * q, 'glow', 12, f * 7, 2); eye(a, 31, -9, 1.9 * q, 'glow'); ring(a, 31, 60, 14 + (f * 7) % 32, 4.6 + (f * 7) % 32 * .3, 'glow', 3, 2)


class OkoNochi(Ubiytsa):
    id, name, tier, skill = 'ub_oko', 'Око ночи', 4, 'Ночное око'; far = (2,); size = .98; sleeve = 'umbra'; glove = 'leath'; cuff = 'gold'; wlen = 32; smear = 'glow'; aw = 8.4; kind = 'swing'; swidth = 9; off = (11, 34); hand = (47, 41); cast = dict(hand=(51, 38), wa=30, off=(6, 6), lean=-2, bob=-3)
    wind = aside
    look = 'Тот же ловец теней, состарившийся в темноте. Фонарь стал больше, шляпа шире, а глаза он однажды зажёг от того же огня: теперь в самую чёрную ночь ему светло, как днём.'
    def back(self, a, p):
        s = p.sway * 1.4; a.P('umbra', 18, 33, 44, 33, 51 + s, 50, 50 + s, 60, 45 + s, 55, 41 + s, 60.6, 35 + s, 57, 30 + s, 60.6, 24 + s, 57, 19 + s, 60.6, 15 + s, 55, 10 + s, 60, 11 + s, 48, vol=3); [a.l('gold', 2, 1.2, 31 + k * 13.4, 38, 31 + k * 18 + s, 51) for k in (-1, 1)]
    def legs(self, a, p): legs(a, p, 'black', 'leath', wide=5.8, w=6.6)
    def body(self, a, p):
        torso(a, 'black', 12); skirt(a, p, 'umbra', w=14.6, hem=57, open_=3, trim='gold'); [a.l('leath', 2, 3, *q) for q in ((22, 34, 39, 46), (40, 34, 23, 46))]; a.S('moon', 34, 37, 29.6, 36.6, 27.6, 40.4, 30, 44.4, 34.6, 44, 31.4, 42.4, 31, 39.6, vol=1); belt(a, 47.6, 12, 'leath', 'gold', 3.6); pads(a, 'umbra', 'gold', 1.1)
    def head(self, a, p):
        s = p.sway; [a.S('silver', 31 + k * 12, 18, 31 + k * 15, 22, 31 + k * 15.4 + s * .4, 32, 31 + k * 13 + s * .6, 39, 31 + k * 10.6, 34, 31 + k * 10, 22, vol=2) for k in (-1, 1)]      # седые волосы до плеч
        a.S(K, 19.6, 29, 20, 18, 43, 18, 43, 29, 38, 36, 25, 36, vol=0, ink=False); a.S('dusk', 22.6, 20, 31, 18, 40, 19.4, 41, 25, 39, 30, 25, 30, 22, 26, vol=2, ink=False, lift=-1)      # лицо в тени шляпы
        if p.fall > .4 or p.blink or p.hurt: [a.l('glow', 0, 1.2, x, 25, x + 4, 25) for x in (25, 34.6)]
        else:                                                   # оба глаза горят тем же огнём, что фонарь
            for x, k in ((26.8, 1), (36.8, -1)): a.P('flame', x - 3.4, 23.4 - .8 * k, x + 3.4, 23.4 + .8 * k, x + 2.4, 27, x - 2.4, 27, vol=0, ink=False); a.R('glow', x - 1.8, 23.8, 3.8, 2.4, vol=0, ink=False, lift=1)
        a.S('umbra', 20.6, 29, 31, 30, 42, 28.6, 42, 33, 38, 37.4, 33, 40, 26, 38, 20.6, 34, vol=2); a.l('gold', 3, 1.3, 21, 29.8, 31, 31, 41.6, 29.4)      # тот же платок до носа, с каймой
        a.S('silver', 27, 37, 31.6, 38.4, 37, 36.6, 35.6, 42, 32.4 + s * .4, 47, 29 + s * .3, 42, vol=2)      # из-под него седая борода
        a.P('umbra', 2, 20.6, 9, 17.4, 18, 12.6, 31, 14, 44, 12, 55, 16, 62, 20, 56.6, 20.8, 54, 23, 49.6, 21, 45, 22, 31, 18.6, 18, 22.4, 12.6, 21.4, 9, 24, 7, 21, vol=2)      # поля шире прежних, истрёпаны
        a.S('umbra', 19, 15, 20.4, 4.6, 24, -1.6, 28.6, -2, 31.6, .4, 35, -2.4, 39.6, -1.2, 42, 5, 43.4, 14, 31, 13, vol=3); a.l('umbra', 1, 1.4, 31.6, 1.4, 31, 7); a.S('gold', 20.4, 11.6, 31, 9, 42, 10.6, 42.6, 14.4, 31, 13, 19.8, 15.4, vol=1); a.E('gold', 33, 11.4, 3.2, 3.2, vol=1); a.E('flame', 33, 11.4, 1.5, 1.5, vol=0, ink=False, lift=1)
    def weapon(self, a, p): W['ub_oko'](a, p, self)
    def offhand(self, a, p):
        """фонарь Ловца теней, только больше: кованая клетка, четыре стекла, внутри живой огонь"""
        w = p.sway * .5; h = p.pose == 'skill'; q = p.k if h else 0; a.l(K, 0, 2.6, 0, 0, w, 5); a.l('gold', 2, 1.4, 0, 0, w, 5)
        a.S('gold', w - 7, 9, w - 4, 5.4, w, 3, w + 4, 5.4, w + 7, 9, vol=1); a.P('glow', w - 5.6, 9, w + 5.6, 9, w + 6.6, 14, w + 5, 21, w - 5, 21, w - 6.6, 14, vol=1, lift=0); a.S('flame', w - 3, 18.6, w - 3, 14, w, 9.4, w + 3, 14, w + 3, 18.6, w, 20, vol=0, ink=False); a.S('glow', w - 1.4, 18, w, 13, w + 1.4, 18, vol=0, ink=False, lift=2)
        [a.l('gold', 1, 1.3, w + k * 5.4, 9, w + k * 6.4, 14, w + k * 4.8, 21) for k in (-1, 1)]; a.P('gold', w - 6, 20, w + 6, 20, w + 7, 23.4, w - 7, 23.4, vol=1); a.E('gold', w, 24.6, 1.6, 1.6, vol=0); self.palm(a)
    def lamp(self, p): return p.off[0] - 1, p.off[1] + 14.5
    def fx(self, a, p):
        X = bows.tx(self); f = p.f
        if p.cast != 2 and f < 9:                               # поднял фонарь: лучи во все стороны, по земле расходится круг света
            q = min(1, (f + 1) / 3) * (1 if f < 8 else .6); x, y = self.lamp(p); a.use('fxback')
            for i in range(12):
                u, v = d(i * 30 + f * 7); L = (30 if i % 2 else 21) * q; a.P('glow', x + v * 1.4 + u * 9, y - u * 1.4 + v * 9, x + u * L, y + v * L, x - v * 1.4 + u * 9, y + u * 1.4 + v * 9, vol=0, ink=False, lift=i % 2)
            for i in range(2): r = 12 + (f * 6 + i * 15) % 40; ring(a, 31, 60, r, r * .32, 'glow', 3 if r < 34 else 1, 2.4)
            a.use('fx'); ring(a, x, y, 13 * q, 13 * q, 'glow', 4, 1.4)
        g = f - 4
        if p.cast != 1 and g >= 0:                              # свет упал на цель: тьма, в которой она пряталась, рвётся клочьями
            w = (10, 17, 20, 20, 18, 14)[g]; [a.P('glow', X + x * w / 20 * .8 - 1.2, -46 + abs(x) + g * 3, X + x * w / 20 * .8 + 1.2, -46 + abs(x) + g * 3, X + x * w / 20 + (1.6 if g < 4 else .8), 22 - abs(x) * .4, X + x * w / 20 - (1.6 if g < 4 else .8), 22 - abs(x) * .4, vol=0, ink=False, lift=(g < 4) - (abs(x) > 12)) for x in (-20, -9, 4, 16)]      # лучи фонаря сверху
            ring(a, X, 60, w * 1.25, w * .4, 'glow', 3, 2.2)
            for i in range(9):
                u, v = d(i * 40 + 12); r = 9 + g * 7; s = (8.4, 7.4, 6, 4.4, 2.8, 1.2)[g]; a.S('umbra', X + u * r - s, 32 + v * r * .9, X + u * r, 32 + v * r * .9 - s * .8, X + u * r + s, 32 + v * r * .9, X + u * r + u * s * 1.4, 32 + v * r * .9 + s * .8, vol=1, ink=False, lift=-1 + i % 2)
            if g >= 1: [a.l('glow', 4 if g < 4 else 3, 2, X + k * 23, 30 + j * 24 - j * 8, X + k * 23, 30 + j * 24, X + k * 14, 30 + j * 24) for k in (-1, 1) for j in (-1, 1)]


# ================================================================== дорога увёрток
class Uskolzayushchiy(Ubiytsa):
    id, name, tier, skill = 'ub_uskolzayushchiy', 'Ускользающий', 2, 'Отскок'; size = .94; sleeve = 'olive'; glove = 'linen'; cuff = 'linen'; wlen = 23; smear = 'lime'; offfree = True; ground = True; ghost = 'lime'
    look = 'Болотная куртка, бинты на руках, на шее старый зелёный платок. Ловить его всё равно что ловить рыбу руками.'
    def back(self, a, p): s = p.sway; a.S('lime', 22, 30, 15, 27.6 + s * .4, 8.6, 29.6 + s, 6.6, 34 + s, 11, 33.4 + s, 16, 33 + s * .5, 22, 35, vol=2)
    def legs(self, a, p): legs(a, p, 'olive', 'linen', wide=5.8, w=6)
    def body(self, a, p): torso(a, 'olive', 10.6); a.S('leath', 23, 36, 31, 34, 39, 36, 38, 46, 31, 48, 24, 46, vol=2); skirt(a, p, 'olive', w=11.6, hem=51); [a.l('linen', 3, 1.6, *q) for q in ((23, 40, 39, 44), (39, 40, 23, 44))]; belt(a, 47, 10.6, 'linen', 'steel')
    def head(self, a, p): a.S('ginger', 18, 31, 17, 15, 25, 7, 38, 7, 45, 15, 43, 29, 40, 20, 24, 21, vol=2); face(a, p, 'skin', 'ginger', evil=True); mask(a, 'lime', 28.6); a.S('ginger', 21, 19, 19, 10, 26, 11, 27, 4, 33, 9, 40, 5, 40, 11, 46, 12, 42, 19, 36, 15, 28, 17, vol=2)
    def weapon(self, a, p): W['ub_uskolzayushchiy'](a, p, self)
    def tweak(self, k):
        if k.get('pose') != 'skill': return
        f = k['f']; t = (0, .1, .55, 1, 1, 1, .9, .5, .2, 0)[f]; k['dx'] = -36 * t; k['dy'] = -9 * math.sin(math.pi * min(1, f / 3.4)) if f < 4 else 0; k['lean'] = -7 if f < 4 else 5 if f < 7 else 0; k['stride'] = .7 if 1 < f < 4 else 0
        if f in (4, 5) and self.tier > 1: k['hand'] = (56, 40); k['wa'] = 90; k['mouth'] = 1
    def fx(self, a, p):
        f = p.f; a.use('fxback'); f < 6 and p.dx < -8 and twin(a, self, 31, 60, self.ghost, p, 150 - f * 14); a.use('fx')
        1 <= f <= 5 and [a.l(self.ghost, 3, 1.8, 38 - i * 5, 28 + i * 9, 12 - i * 5, 28 + i * 9) for i in range(4)]; 2 <= f <= 4 and [a.E('dfur', 20 + i * 8, 61, 3.4 - f * .5, 2.6 - f * .4, vol=1, ink=False, lift=1) for i in range(3)]
        4 <= f <= 6 and (cut(a, 44 + (f - 4) * 9, 36, 90, 18, self.ghost, 4 - (f - 4)))


class Neulovimyy(Uskolzayushchiy):
    id, name, tier, skill = 'ub_neulovimyy', 'Неуловимый', 3, 'Отскок с ударом'; size = .97; sleeve = 'olive'; glove = 'leath'; cuff = 'leath'; wlen = 27; smear = 'moon'; ghost = 'ash'; offfree = False; aw = 7.6
    wind = aside
    look = 'Рыжий вор в рваном плаще, из-под капюшона торчат чуб и бородка. На поясе срезанные кошельки, в каждой руке по ножу. За его голову дают золото, и половину этого золота он уже украл.'
    def back(self, a, p):
        s = p.sway * 1.4; a.P('umoss', 18, 33, 44, 33, 48 + s, 48, 45 + s, 58, 40 + s, 53, 35 + s, 60, 28 + s, 54, 20 + s, 61, 17 + s, 54, 7 + s * 1.4, 59, 8 + s, 50, 1 + s * 1.6, 48, 11 + s * .6, 41, vol=3)
    def legs(self, a, p): legs(a, p, 'black', 'leath', wide=5.8, w=6.2, cuff='brown')
    def body(self, a, p):
        torso(a, 'black', 11); a.S('leath', 21, 35, 31, 33, 40, 35, 39.6, 46, 31, 49, 22, 46, vol=3); [a.tone('steel', 4, x, y) for x, y in ((25, 38), (30, 38), (35, 38), (27, 42), (33, 42))]; skirt(a, p, 'leath', w=11.6, hem=52); belt(a, 47, 11, 'brown', 'steel', 3)
        for x, m in ((23.6, 'tan'), (39, 'wine')): a.S(m, x - 1.4, 48, x + 1.4, 48, x + 3.2, 52, x, 55, x - 3.2, 52, vol=1); a.l('gold', 3, 1.2, x - 1.4, 49, x + 1.4, 49)      # чужие кошельки
        a.S('umoss', 17, 38, 20, 31.6, 31, 32, 42, 31.6, 45, 38, 38, 38.6, 31, 41.6, 24, 38.6, vol=2); a.E('steel', 31, 37.4, 2, 2, vol=1)
    def head(self, a, p):
        a.P('umoss', 14.6, 35, 13.6, 24, 15.4, 15, 19.6, 8.6, 25, 4, 27, -1.6, 33, 3.4, 39.6, 7, 44.4, 13, 46.8, 21, 46, 30, 43.6, 36, 38, 38.6, 31, 37, 24, 39, vol=4); a.S(K, 20, 29, 20.6, 20, 27, 15, 34, 13.6, 42, 18, 43.4, 28, 38.6, 35, 25.6, 35, vol=0, ink=False); face(a, p, 'skin', 'ginger', evil=True)
        a.S('ginger', 26.6, 29.4, 32, 28.4, 38.6, 29.2, 38, 33, 33.4, 39, 28.4, 33, vol=1); a.l(K, 0, 1.2, 31, 31, 35, 31); a.l('blood', 2, 1.3, 24, 26.4, 26, 31)      # бородка и шрам на щеке
        a.P('ginger', 21, 25, 21.4, 19, 27, 15.6, 34, 14.6, 41.6, 18, 42.4, 22, 38.6, 19.4, 36, 22, 32, 18.6, 28, 21.6, 25, 19.6, vol=1); a.l('umoss', 3, 1.6, 19, 30, 19.4, 20, 26.4, 13.8, 34, 12.4, 42, 16.4)
    def knife(self, a, L): a.L('leath', 3, 0, 6, 0, -2, vol=0); a.E('steel', 0, 6.6, 1.7, 1.7, vol=1); a.L('steel', 2.4, -4, -2.6, 4, -2.6, vol=1); a.P('steel', -2, -4, 2.2, -4, 2.2, -L * .66, -1.4, -L, vol=1); a.l('white', 4, 1, -1, -6, -1, -L * .8)
    def weapon(self, a, p): W['ub_neulovimyy'](a, p, self)
    def offhand(self, a, p):
        with a.at(0, 0, -30): OFF['ub_neulovimyy'](a, p, self)
        self.palm(a)


# ================================================================== дорога яда
class UbOtravitel(Ubiytsa):
    id, name, tier, skill = 'ub_otravitel', 'Отравитель', 1, 'Отравленный клинок'; sk = 'blow'; far = (1,); land = 5; size = .92; kind = 'swing'; swidth = 7; sleeve = 'green'; glove = 'leath'; wlen = 24; smear = 'tox'; offfree = True
    look = 'Фартук в зелёных пятнах, на поясе пузырьки, серп лоснится от яда. Перчатки не снимает даже за едой, особенно за едой.'
    edge = 'tox'
    def legs(self, a, p): legs(a, p, 'brown', 'leath', wide=5.6, w=6)
    def body(self, a, p): torso(a, 'green', 10.6); a.S('leath', 24, 35, 38, 35, 39, 53, 31, 55, 23, 53, vol=3); [a.E('tox', x, y, r, r, vol=0, ink=False) for x, y, r in ((28, 42, 1.4), (35, 48, 1.8), (30, 51, 1))]; belt(a, 46, 11, 'brown', 'dgold'); [vial(a, x, 49.6, m, .76) for x, m in ((22, 'tox'), (40, 'purp'))]; scarf(a, 'tox', 33)
    def head(self, a, p): hoodback(a, 'green'); face(a, p, 'skin', 'hair', evil=True); mask(a, 'linen', 28); a.E('tox', 34, 31, 1.4, 1.4, vol=0, ink=False)
    def weapon(self, a, p): W['ub_otravitel'](a, p, self)
    def aura(self, a, p):
        if p.pose == 'idle': a.use('fxfront'); t = (p.t * 1.5) % 1; a.E('tox', 58, 32 + 24 * t * t, 1.5, 2, vol=0, ink=False, lift=1); a.use('fxback')
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and 0 <= g <= 4: cut(a, X, 34, 58, 24, 'tox', max(1, 5 - g * 1.3)); [a.E('tox', X + (i - 3) * 6, 26 + (i * 7) % 11 + g * 6, max(1, 3 - g * .4), max(1, 3.6 - g * .4), vol=1) for i in range(7)]


class NaemnyyUbiytsa(Ubiytsa):
    id, name, tier, skill = 'ub_naemnyy', 'Наёмный убийца', 2, 'Добить раненого'; sk = 'blow'; far = (1,); land = 5; size = .95; sleeve = 'brown'; glove = 'black'; cuff = 'leath'; wlen = 27; smear = 'blood'; aw = 7.6
    look = 'Длинное кожаное пальто с поднятым воротником, шрам через бровь, на перевязи зарубки. Берётся только за то, что уже наполовину сделано.'
    def back(self, a, p): s = p.sway; a.S('brown', 19, 36, 43, 36, 47 + s, 58, 38 + s, 60, 31 + s, 56, 23 + s, 60, 15 + s, 58, vol=3)
    def legs(self, a, p): legs(a, p, 'black', 'leath', wide=5.6, w=6.4)
    def body(self, a, p): torso(a, 'ash', 11); a.S('brown', 18, 34, 26, 32, 28, 46, 26 + p.sway, 57, 15 + p.sway, 56, vol=3); a.S('brown', 44, 34, 36, 32, 34, 46, 36 + p.sway, 57, 47 + p.sway, 56, vol=3); a.l('blood', 2, 3.4, 25, 34, 38, 46); [a.tone('white', 3, x, y) for x, y in ((28, 37), (30, 39), (32, 41), (34, 43))]; belt(a, 47, 9, 'leath', 'gold'); [a.S('brown', 31 + k * 4, 35, 31 + k * 9, 26, 31 + k * 16, 24, 31 + k * 15, 35, vol=2) for k in (-1, 1)]
    def head(self, a, p): a.S('coal', 17, 30, 16, 14, 24, 7, 38, 6, 45, 14, 44, 26, 39, 17, 26, 18, vol=3); face(a, p, 'skin', 'coal', evil=True); a.l('blood', 3, 1.4, 35, 18.6, 39, 28); [a.l('coal', 1, 1, x, y, x + 1, y + 1) for x, y in ((26, 31), (30, 33), (34, 33), (37, 31))]; a.S('coal', 20, 20, 20, 12, 30, 9, 40, 11, 43, 17, 34, 13, 26, 20, vol=2); [a.S('brown', 31 + k * 13, 38, 31 + k * 11, 30, 31 + k * 17, 25, 31 + k * 17, 36, vol=2) for k in (-1, 1)]
    def weapon(self, a, p): W['ub_naemnyy'](a, p, self)
    def offhand(self, a, p):
        with a.at(0, 0, -30): OFF['ub_naemnyy'](a, p, self)
        self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and 0 <= g <= 4:                         # полоска здоровья рубится пополам
            a.R(K, X - 18, -9, 36, 8, vol=0); a.R('blood', X - 16, -7, 15 - g * 3, 4, vol=0, ink=False, lift=1) if g < 4 else None; cut(a, X, 32, 90, 27, 'blood', max(1, 6 - g * 1.5)); cut(a, X, 32, 0, 18, 'blood', max(1, 4 - g)); blooddrops(a, X, 34, g, 'ruby', 9)


def mark(a, X, y, s, f, mat='blood'):
    """метка смерти: красный знак с перечёркнутым глазом"""
    ring(a, X, y, 15 * s, 15 * s, mat, 3, 3); [a.P(mat, X + u * 19 * s, y + v * 19 * s, X + v * 3 * s + u * 11 * s, y - u * 3 * s + v * 11 * s, X - v * 3 * s + u * 11 * s, y + u * 3 * s + v * 11 * s, vol=1) for u, v in (d(q + f * 0) for q in (0, 90, 180, 270))]; a.S(mat, X - 6 * s, y - 1 * s, X - 5 * s, y - 6 * s, X, y - 8 * s, X + 5 * s, y - 6 * s, X + 6 * s, y - 1 * s, X + 3 * s, y + 2 * s, X + 3 * s, y + 6 * s, X - 3 * s, y + 6 * s, X - 3 * s, y + 2 * s, vol=1); [a.E(K, X + k * 2.6 * s, y - 2 * s, 1.6 * s, 1.8 * s, vol=0, ink=False) for k in (-1, 1)]


class Assasin(Ubiytsa):
    id, name, tier, skill = 'ub_assasin', 'Ассасин', 3, 'Метка смерти'; far = (2,); size = .97; sleeve = 'ivory'; glove = 'leath'; cuff = 'steel'; wlen = 24; smear = 'blood'; aw = 7.8; offfree = True; cast = dict(hand=(53, 32), wa=70, off=(12, 40), lean=3, bob=0)
    wind = aside
    look = 'Светлый капюшон с острым клювом сидит по голове, на шее узкий алый платок, из-под рукава выходит клинок. Он уже выбрал вас, просто вы ещё не знаете.'
    def back(self, a, p): s = p.sway; [a.P('ivory', 31 + k * 2, 44, 31 + k * 12, 44, 31 + k * 15 + s, 56, 31 + k * 8 + s, 62, vol=2) for k in (-1, 1)]
    def legs(self, a, p): legs(a, p, 'ivory', 'leath', wide=5.6, w=6.4)
    def body(self, a, p): torso(a, 'ivory', 11); skirt(a, p, 'ivory', w=12, hem=54, open_=4); a.L('blood', 5, 21, 45.8, 41, 45.8, vol=3); a.l('leath', 2, 3, 22, 34, 38, 43); a.S('steel', 27, 44, 31, 42, 35, 44, 34, 49, 31, 51, 28, 49, vol=2); a.P(K, 31, 44.6, 33, 48, 29, 48, vol=0, ink=False); s = p.sway * .5; a.P('blood', 23.6, 36, 27.6, 37, 26.6 + s, 44.6, 24.4 + s, 42.8, 22 + s, 44, vol=1)      # короткий конец платка
    def head(self, a, p):
        a.S('blood', 21.6, 34.4, 26, 33, 37, 33, 41.4, 34.4, 40, 38, 31.6, 39.6, 23, 38, vol=1)      # платок по шее
        a.S('ivory', 16.6, 32, 16, 19, 20.6, 10, 30, 5.6, 40, 8.6, 45.6, 17, 45.4, 30, 41, 35, 24, 35.6, 19.6, 35, vol=3); a.S(K, 20.6, 29, 21.6, 20, 31, 17, 41.4, 19, 42.6, 28, 38.6, 34, 26, 34.4, vol=0, ink=False); face(a, p, 'skin', 'coal', evil=True)
        a.P('ivory', 18.6, 22.4, 20.4, 14, 30, 9.6, 41, 13, 44.6, 21.4, 38, 18.6, 33, 24.6, 27, 19, vol=2); a.l('blood', 3, 1.3, 20.4, 20.4, 27, 17.4, 33, 22.4, 38.2, 17, 43, 19.4); a.l('ivory', 1, 1.2, 31.6, 8, 32.4, 14)
    def weapon(self, a, p): W['ub_assasin'](a, p, self)
    def offhand(self, a, p): a.R('steel', -3, -3, 6, 3, vol=1); self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2 and 2 <= p.f <= 6: burst(a, p.hand[0] + 14, p.hand[1] - 5, 10, 'blood', 7, p.f * 15, 2)
        if p.cast != 1 and f >= 0: mark(a, X, 33, min(1, (f + 1) / 2) * (1.05 if f % 2 else .96), f); f < 2 and ring(a, X, 33, 30 - f * 8, 30 - f * 8, 'blood', 3, 2)


class MasterGildii(Assasin):
    id, name, tier, skill = 'ub_master_gildii', 'Мастер гильдии', 4, 'Приговор'; size = .98; tall = True; sleeve = 'black'; glove = 'gold'; cuff = 'gold'; wlen = 34; smear = 'gold'; aw = 8.6; offfree = False; off = (12, 40); cast = dict(hand=(53, 24), wa=20, off=(11, 34), lean=-1, bob=-2)
    wind = Fighter.wind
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
    def weapon(self, a, p): W['ub_master_gildii'](a, p, self)
    def offhand(self, a, p): a.R('ivory', -5, -4, 10, 14, vol=1); a.L('gold', 2.4, -6, -4, 6, -4, vol=1); a.L('gold', 2.4, -6, 10, 6, 10, vol=1); [a.l('coal', 1, 1, -3, y, 3, y) for y in (-1, 1.6, 4.2)]; a.l('blood', 3, 1.4, -4, 7, 4, 7); self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2 and p.f >= 1: q = min(1, p.f / 3) * (1 if p.f < 8 else .7); burst(a, 31, -13, 22 * q, 'gold', 10, p.f * 8, 1.8, 3, .8); a.R('ivory', 31 - 11 * q, -13 - 12 * q, 22 * q, 24 * q, vol=1); [a.l('coal', 1, 1.2, 31 - 7 * q, -13 + y * q, 31 + 7 * q, -13 + y * q) for y in (-7, -2, 7)]; p.f >= 3 and a.l('blood', 3, 3, 31 - 10 * q, -13 + 6 * q, 31 + 10 * q, -13 - 0 * q)
        if p.cast != 1 and f >= 0: q = min(1, (f + 1) / 2); [a.l('gold', 3, 2, X + v * 26 * q, 33 + w * 26 * q, X + v * 32 * q, 33 + w * 32 * q) for v, w in (d(i * 30 + f * 9) for i in range(12))]; mark(a, X, 33, 1.25 * q, f); f >= 2 and cut(a, X, 33, 60, 34, 'gold', max(1, 6 - f))


def mini(a, x, y): a.E('ivory', x, y, 3, 2.8, vol=1); a.tone(K, 0, x - 1, y, x + 1, y); a.tone('ivory', 1, x, y + 2)


def flask(a, x=0, y=0, s=1, mat='tox', ang=0, t=0, tilt=0):
    """стеклянная колба с ядом: круглое прозрачное дно, горлышко, пробка. x, y — середина дна; tilt — насколько жидкость накренилась"""
    with a.at(x, y, ang, s):
        a.R('wood', -2.2, -13.4, 4.4, 3.4, vol=1); a.R('glass', -1.8, -10.4, 3.6, 6, vol=0, lift=1); a.R('glass', -2.8, -10.6, 5.6, 1.6, vol=0, lift=2)
        a.E('glass', 0, 0, 6.6, 6.6, vol=0, lift=1); P = []
        for q in range(-84, 85, 12): u, v = d(180 + q); P += [u * 5.4, v * 5.4]
        a.P(mat, *P, vol=1, ink=False); a.L(mat, 1.5, -5.2, -.6 - tilt, 5.2, -.6 + tilt, vol=0, ink=False, lift=1)      # яд налит до половины
        a.E('coal', -1.2 + math.sin(t * 6), 3, 1, 1, vol=0, ink=False, lift=-1); a.E(mat, 2.4, 2.2 - 2 * (t % 1), 1.1, 1.1, vol=0, ink=False, lift=2); a.E(mat, -.4, .4 - 1.4 * (t % 1), .9, .9, vol=0, ink=False, lift=2)
        a.l('white', 4, 1.6, -3.8, -3.2, -4.4, -.6); a.tone('white', 4, -2, -5)


def hurl(a, y0, s=1.2, mat='tox', f=0):
    """колба в полёте дном вперёд, за ней капли и зелёный дымок"""
    [a.E(mat, x, y0 + y * s, r, r, vol=0, lift=1) for x, y, r in ((2.6, 24.6, 2.2), (-2.4, 28.6, 1.7), (1.6, 32, 1.2))]; flask(a, 0, y0 + 7 * s, s, mat, 180, .3 + f * .4, 1.4)


def smash(a, X, f, y=34, mat='tox', s=1):
    """колба разбилась: осколки стекла и брызги яда во все стороны"""
    if f == 0: a.S(mat, *[c for i in range(16) for c in (X + d(i * 22.5)[0] * (19 if i % 2 else 10) * s, y + d(i * 22.5)[1] * (17 if i % 2 else 9) * s)], vol=1, ink=False, lift=1); a.E('white', X, y, 6 * s, 6 * s, vol=0, ink=False)
    if f < 3:
        for i in range(9):
            u, v = d(i * 40 + 14); r = (15 + f * 8 + i % 3 * 3) * s; z = y + v * r * .8 + f * f * 2.4
            with a.at(X + u * r, z, i * 71 + f * 50, s): a.P('glass', -2.6, 2.4, .4, -4, 2.8, 2, vol=0, lift=1 + i % 2); a.l('white', 4, 1, -1, 1, .4, -2)
            i % 2 and a.E(mat, X + u * r * .7, y + v * r * .6 + f * f * 2, 2.4 - f * .5, 2.4 - f * .5, vol=1, lift=1)


def poisoncloud(a, X, f, r=1, mat='tox', y=46):
    """ядовитый туман: низкие рваные пласты стелются по земле, над ними поднимается череп из пара"""
    q = min(1, (f + 1) / 2) * r
    for t, L in ((-1, ((-15, 3, 15, 5.4), (13, 1, 16, 5.6), (0, 9, 20, 5.6), (-3, -4, 13, 7))), (0, ((-14, 1.6, 12, 3), (14, -.4, 12, 3.2), (2, 7.4, 15, 3), (-3, -5.4, 10, 5))), (1, ((-15, .6, 7, 1.3), (15, -1.4, 6.4, 1.4), (4, 6.4, 8, 1.2)))):
        for i, (u, v, w, h) in enumerate(L):
            z = X + (u + math.sin(f * 1.3 + i * 2) * 2.4) * q; k = y + v * q; w *= q; h *= q; a.S(mat, z - w, k + h * .5, z - w * .6, k - h * .5, z - w * .1, k - h, z + w * .5, k - h * .6, z + w * 1.1, k + h * .1, z + w * .5, k + h * .9, z - w * .3, k + h * .8, vol=0, ink=False, lift=t)
    for i, x in enumerate((-17, 18, -8, 9)): s = math.sin(f * 1.6 + i * 2) * 2; a.L(mat, 2.4 - i % 2, X + x * q, y - 3, X + x * q + s, y - 10 - i * 2, X + x * q - s, y - 17 - f * 2 - i, vol=0, ink=False, lift=i % 2)      # струйки пара
    if f >= 1:
        with a.at(X + math.sin(f) * 1.2, y - 9 - f * 2, 0, .95 * r): a.S(mat, -8.6, -2, -7, -10, 0, -12.4, 7, -10, 8.6, -2, 5, 3.4, 3, 9, 0, 6, -3, 10, -5, 3.4, vol=0, ink=False); a.S('tox_', -7, -2, -5.6, -8, 0, -10, 5.6, -8, 7, -2, 4.4, 2, 3.6, 6, -3.6, 6, -4.4, 2, vol=0, ink=False, lift=1); [a.E(K, k * 3, -2, 2, 2.4, vol=0, ink=False) for k in (-1, 1)]; a.P(K, 0, .6, 1.2, 3, -1.2, 3, vol=0, ink=False); [a.l(K, 0, 1, x, 4, x, 7) for x in (-1.6, 1.4)]


class Alkhimik(Ubiytsa):
    id, name, tier, skill = 'ub_alkhimik', 'Алхимик ядов', 2, 'Ядовитое облако'; kind = 'throw'; sk = 'shot'; far = (2,); size = .95; sleeve = 'coal'; glove = 'leath'; cuff = 'tox'; alen = 16; muzzle = 2; smear = 'tox'; hand = (54, 54); wa = 16; off = (13, 42); land = 7
    look = 'Маска с птичьим клювом, полный пояс склянок. Лечит так же, как калечит: быстро и с пузырьками.'
    fl = 1; brew = 'tox'
    wind = outside
    def legs(self, a, p): legs(a, p, 'coal', 'leath', wide=5.6, w=6)
    def body(self, a, p): torso(a, 'coal', 11); skirt(a, p, 'coal', w=14.6, hem=58, trim='tox'); a.l('leath', 2, 3.6, 22, 34, 39, 47); [vial(a, x, y, m, .76) for x, y, m in ((26, 38, 'tox'), (31, 41, 'purp'), (36, 44.6, 'jyel'))]; belt(a, 48, 11.6, 'leath', 'dgold'); [vial(a, x, 52, m, .84) for x, m in ((22, 'blood'), (28, 'tox'), (40, 'aqua'))]; a.S('coal', 17, 39, 20, 32, 31, 31, 42, 32, 45, 39, 31, 42, vol=2)
    def head(self, a, p):
        a.S('coal', 16, 36, 16, 17, 24, 8, 38, 8, 46, 17, 45, 35, 38, 38, 23, 38, vol=3); a.S('ivory', 21.6, 20.6, 30, 18, 38, 19.6, 41, 24.4, 46.4, 29, 50, 35, 44, 33.2, 37, 31.6, 27, 31, 22, 26.6, vol=3); a.l('leath', 1, 1.2, 39, 27, 45, 31.2); [a.tone('leath', 1, x, y) for x, y in ((39, 30), (42, 32))]
        for x, r in ((27.6, 3.3), (36, 3.6)): a.E('leath', x, 24, r, r, vol=1); a.E('tox', x, 24, r - 1.6, r - 1.6, vol=1, lift=1) if not (p.blink or p.hurt) else a.l('tox', 1, 1.4, x - 2, 24, x + 2, 24)
        a.S('coal', 9, 19, 20, 13, 31, 14, 43, 13, 54, 18, 44, 21, 31, 18, 19, 22, vol=2); a.S('coal', 21, 15, 22, 5, 31, 3, 40, 5, 41, 15, 31, 13, vol=3); a.l('tox', 2, 2.2, 21, 13, 31, 10.6, 41, 13)
    def weapon(self, a, p):
        """колба всегда стоит горлышком вверх, как бы ни шла рука"""
        q = -p.wa + (0 if p.pose in ('idle', 'walk') else 18 if p.pose != 'death' else 0)
        with a.at(0, 0, q): flask(a, 1, -7.6 * self.fl + (0 if p.pose != 'turn' else 7 if p.f in (1, 2) else 4), self.fl, self.brew, 0, p.t)
    def arrow(self, a, y0, y1=None): hurl(a, y0, self.fl, self.brew)
    def offhand(self, a, p): vial(a, 0, -4, 'purp', 1.4); self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7; send(a, p, self, lambda a, y: hurl(a, y, 1.3, self.brew, p.f), 26)
        if p.cast != 1 and f >= 0: poisoncloud(a, X, f); smash(a, X, f, 40)


class MasterYadov(Alkhimik):
    id, name, tier, skill = 'ub_master_yadov', 'Мастер ядов', 3, 'Противоядие'; sk = 'cast'; far = (); size = .98; sleeve = 'dusk'; glove = 'leath'; cuff = 'cuprum'; aw = 8.6; smear = 'tox'; cast = dict(hand=(59, 34), wa=0, off=(10, 14), lean=0, bob=-2); alen = 18; hand = (54, 56); off = (12, 44); fl = 1.04
    look = 'За спиной перегонный куб: яд булькает в большой колбе и по медной трубке стекает прямо в маску. Он дышит им столько лет, что сам стал противоядием.'
    def back(self, a, p):
        s = p.sway * 1.4; a.P('dusk', 17, 33, 45, 33, 50 + s, 50, 48 + s, 60, 42 + s, 56, 37 + s, 61, 31 + s, 57, 24 + s, 61, 19 + s, 56, 13 + s, 60, 11 + s, 49, vol=3)
        x, y = 8, 21                                            # большая колба на спине, над ней пар
        a.R('cuprum', x - 5, y + 9, 10, 9, vol=1); a.R('glass', x - 2.6, y - 14, 5.2, 8, vol=0, lift=1); a.E('glass', x, y, 9.6, 9.6, vol=0, lift=1); P = []
        for q in range(-94, 95, 12): u, v = d(180 + q); P += [x + u * 8.4, y + v * 8.4]
        w = math.sin(p.t * math.tau) * .7; a.P('tox', *P, vol=2, ink=False); a.L('tox', 1.6, x - 8, y + w, x + 8, y - w, vol=0, ink=False, lift=1); [a.E('tox', x - 4 + i * 4, y + 6 - ((p.t + i / 3) % 1) * 6, 1.3, 1.3, vol=0, ink=False, lift=2) for i in range(3)]; a.l('white', 4, 1.8, x - 5.6, y - 5, x - 6.8, y - 1.4)
        a.L('cuprum', 3.2, x, y - 14, x + 1, y - 19, x + 6, y - 21, x + 14, y - 18, vol=1); a.L('cuprum', 2.6, x - 4, y - 12.6, x + 4, y - 12.6, vol=1)      # трубка уходит под шляпу
    def body(self, a, p):
        torso(a, 'dusk', 12); skirt(a, p, 'dusk', w=15, hem=59, trim='tox'); a.S('leath', 23, 36, 39, 36, 38, 54, 31, 58, 24, 54, vol=3); [a.E('tox', x, y, r, r, vol=0, ink=False, lift=-1) for x, y, r in ((27, 51, 1.6), (34.6, 54, 1.4))]; a.l('leath', 0, 4.4, 41, 34, 22, 47); a.l('leath', 2, 2.6, 41, 34, 22, 47); belt(a, 48, 12, 'black', 'cuprum', 4)
        [flask(a, x, 55.6, .52, m) for x, m in ((21, 'viol'), (41, 'blood'))]; mini(a, 32, 48)      # колбы на ремнях, череп на пряжке
    def head(self, a, p):
        s = p.sway * .5; [a.S('silver', 31 + k * 11, 22, 31 + k * 15, 24, 31 + k * 16 + s, 33, 31 + k * 13.6 + s, 40, 31 + k * 11, 33, vol=1) for k in (-1, 1)]; a.S('black', 15.6, 36, 16, 17, 24, 9, 38, 9, 46.4, 17, 45.6, 35, 38, 39, 23, 39, vol=3)
        a.S('ivory', 20.4, 20.4, 30, 17.4, 39, 19, 42, 24, 48.4, 29, 52.4, 36.4, 50.4, 36.2, 44.4, 34.6, 37.4, 33.4, 27, 32.4, 21, 27, vol=3); a.l('ivory', 0, 1.3, 40, 28.2, 45.6, 31, 50, 35); [a.l('leath', 0, 1.2, x, y, x + 1.2, y - 2) for x, y in ((40.4, 32.6), (43.4, 33.6), (46.2, 34.4))]; a.l('leath', 0, 1.1, 41, 26.6, 39.2, 28.6, 39.4, 31); a.l('ivory', 0, 1.1, 22.6, 28.4, 25.6, 29.6, 27, 31.6)      # костяной клюв на медном обруче, прошит нитками
        for x, r in ((27, 4), (35.6, 4.3)):
            a.E('cuprum', x, 24, r, r, vol=1); a.E('coal', x, 24, r - 1.4, r - 1.4, vol=0, ink=False, lift=-1)
            if not (p.blink or p.hurt): a.E('tox', x + .4, 24, r - 2, r - 2, vol=0, ink=False, lift=1); a.tone('white', 4, x, 22.6)
            else: a.l('tox', 1, 1.4, x - 2, 24, x + 2, 24)
        a.P('black', 5, 20, 12, 15.6, 20, 12.4, 31, 13.6, 43, 12.4, 53, 15, 60, 20.6, 53, 20.4, 44, 21, 31, 17.6, 18, 21.8, 11, 21, vol=2); a.S('black', 19.6, 15, 21, 4.6, 25, -1.2, 31, -1.8, 38.6, -1.2, 41.4, 4.6, 43, 15, 31, 13, vol=3); a.S('cuprum', 20, 11.4, 31, 9, 42.4, 11, 42.8, 14.4, 31, 12.6, 19.6, 15, vol=1)
        with a.at(24, 7, -14, .42): flask(a, 0, 0, 1, 'tox')
        with a.at(29, 8, 8, .42): flask(a, 0, 0, 1, 'viol')      # пробирки за лентой шляпы
    def offhand(self, a, p):
        with a.at(0, 0, 0):
            if p.pose == 'skill' and p.k > .3: flask(a, 0, -8, 1.1, 'aqua', 0, p.t)
            else: vial(a, 0, -4, 'aqua', 1.5)
        self.palm(a)
    def fx(self, a, p):
        f = p.f; q = min(1, (f + 1) / 3); x, y = p.off[0], p.off[1] - 8
        if 2 <= f <= 7: burst(a, x, y, 17, 'aqua', 8, f * 13, 2); [a.S('mist_', x + math.sin(f + i * 1.7) * 6 - 4, y - 14 - i * 5, x + math.sin(f + i * 1.7) * 6, y - 18 - i * 5, x + math.sin(f + i * 1.7) * 6 + 4, y - 14 - i * 5, x + math.sin(f + i * 1.7) * 6, y - 11 - i * 5, vol=1, ink=False) for i in range(3)]
        for i in range(3): r = 10 + (f * 5 + i * 14) % 42; ring(a, 31, 60, r, r * .32, ('aqua', 'moon', 'aqua')[i], 3, 2.4)
        with a.at(40, -17, 0, 1.3 * q): a.S('moon', -6, -7, 6, -7, 7, 3, 0, 9, -7, 3, vol=1); a.L('aqua', 3.4, 0, -4, 0, 5, vol=0, ink=False); a.L('aqua', 3.4, -4, 0, 4, 0, vol=0, ink=False)
        for i in range(7): t = (f / 7 + i / 7) % 1; x = 31 + (i - 3) * 9; a.L('aqua', 2, x, 58 - 38 * t - 3, x, 58 - 38 * t + 3, vol=0, ink=False, lift=1); a.L('aqua', 2, x - 3, 58 - 38 * t, x + 3, 58 - 38 * t, vol=0, ink=False, lift=1)


# ================================================================== дорога клинка
def rapier(a, L=28, guard='gold', mat='steel', grip='leath'): a.L(grip, 2.8, 0, 7, 0, -1, vol=0); a.S(guard, -4.6, 1, -5, -3, 0, -5, 5, -3, 4.6, 1, 3, -1, 0, -2, -3, -1, vol=1); a.l(guard, 3, 1.4, 4, -1, 4.6, 5, 0, 8); a.L(mat, 2, 0, -5, 0, -L + 4, vol=1); a.P(mat, -1, -L + 5, 1, -L + 5, 0, -L, vol=0)


class Duelyant(Ubiytsa):
    id, name, tier, skill = 'ub_duelyant', 'Дуэлянт', 1, 'Парирование'; size = .92; sleeve = 'white'; glove = 'leath'; wlen = 27; smear = 'white'; offfree = True; off = (14, 38); wa = 40; far = (1,); land = 5; cast = dict(hand=(48, 32), wa=-14, off=(12, 30), lean=-3, bob=0)
    look = 'Белая рубаха с кружевом, хвостик на затылке, рапира отца. Вызывает на дуэль за косой взгляд, а смотрят на него часто.'
    def back(self, a, p): s = p.sway; a.S('hair', 20, 20, 13, 19 + s * .6, 8.4, 24 + s, 7, 31 + s * 1.6, 11, 27.6 + s, 14.6, 25.4 + s * .6, 21, 25, vol=2)
    def legs(self, a, p): legs(a, p, 'brown', 'black', wide=5.4, w=5.8, cuff='tan')
    def body(self, a, p): torso(a, 'white', 10.6); a.S('white', 28, 32, 34, 32, 35, 38, 31, 41, 27, 38, vol=1); a.l('linen', 1, 1, 31, 34, 31, 39); a.S('brown', 20, 41, 41, 41, 41, 48, 31, 50, 20, 48, vol=2); [a.l('gold', 3, 1, 28, y, 34, y) for y in (43, 45.6)]; belt(a, 48, 10.4, 'leath', 'gold')
    def head(self, a, p): a.S('hair', 18, 30, 17, 14, 25, 6, 38, 6, 45, 14, 43, 25, 39, 17, 26, 18, vol=3); face(a, p, 'skin', 'hair'); a.S('hair', 20, 21, 19, 12, 29, 7, 41, 10, 44, 18, 36, 14, 27, 20, vol=2); a.L('blood', 2.4, 18, 22, 21, 25, vol=1); a.S('hair', 26, 29.4, 29.6, 28, 33.4, 28.4, 37, 27.8, 40.4, 29, 37, 30.4, 33.4, 29.8, 29.6, 30.6, vol=0, ink=False, lift=-1); [a.l('hair', 1, 1, x, y, x + 1, y + 1) for x, y in ((24, 30), (26.6, 32), (30, 33), (34.6, 33), (38, 31.4))]; a.l('blood', 3, 1.3, 39, 23, 40.4, 27)      # усики и щетина: он не моложе наёмника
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
        self.wind(k)
        if k.get('pose') == 'skill' and 3 < k['f'] < 7: k['dx'] = k.get('dx', 0) * 1.6 + 0; k['stride'] = 1.15
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5; w = self.lw
        if p.cast != 1 and 0 <= g <= 4: a.P(self.lunge, X - 58 + g * 14, 34, X - 4, 34 - (5 - g) * w, X + 26 + g * 2, 34, X - 4, 34 + (5 - g) * w, vol=0, ink=False, lift=1); g < 4 and a.l('white', 4, max(1, 3 - g) * w, X - 40 + g * 14, 34, X + 24, 34); burst(a, X + 4, 34, 12 * w + g * 5, 'white', 8, g * 11, max(1, 3 - g))


class MasterKlinka(Fekhtovalshchik):
    id, name, tier, skill = 'ub_master_klinka', 'Мастер клинка', 3, 'Смертельный выпад'; size = 0.95; kind = 'swing'; swidth = 8; sleeve = 'navy'; glove = 'skin'; cuff = 'silver'; wlen = 40; smear = 'moon'; wa = 30; off = (14, 41); aw = 8.4; lunge = 'blood'; lw = 1.5; offfree = True
    look = 'Широкие штаны, плетёная шляпа, меч длиннее руки. Молчит весь бой, а потом один раз двигается.'
    def back(self, a, p):
        with a.at(20, 46, -64): a.L('black', 4, 0, 10, 0, -16, vol=1); a.L('gold', 3, 0, -13, 0, -15, vol=0)
        s = p.sway; a.S('navy', 18, 34, 44, 34, 47 + s, 50, 40 + s, 53, 31 + s, 50, 22 + s, 53, 15 + s, 50, vol=2)
    def legs(self, a, p):
        s = p.stride * 6
        for k in (-1, 1): x = 30 + k * 6 + s * k; a.P('ash', 30 + k * .5, 46, 30 + k * 11, 46, x + 7.4, 58, x - 7.4, 58, vol=3); [a.l('ash', 1, 1, 30 + k * (3 + i * 3), 48, x + (i - .5) * 5, 57) for i in range(2)]; a.S('linen', x - 5, 58, x + 5.4, 58, x + 7, 61, x - 5, 61, vol=1)
    def body(self, a, p): torso(a, 'navy', 11.4); a.P('white', 26, 32, 36, 32, 31, 41, vol=0); a.S('navy', 20, 34, 27, 32, 35, 46, 21, 47, vol=3); a.S('navy', 42, 34, 36, 32, 31, 40, 35, 46, 41, 47, vol=3); a.L('blood', 4.4, 20, 46.6, 42, 46.6, vol=2); [a.E('white', x, 38, 2, 2, vol=0, ink=False) for x in (23, 39)]; [a.S('silver', 31 + k * 9, 36, 31 + k * 13, 30, 31 + k * 21, 32, 31 + k * 22, 40, 31 + k * 15, 40, vol=2) for k in (-1, 1)]; [a.l('navy', 1, 1.2, 31 + k * 13, y, 31 + k * 21, y + 1) for k in (-1, 1) for y in (34, 37)]
    def head(self, a, p): a.S('silver', 19, 35, 18, 17, 43, 17, 44, 34, 40, 26, 23, 27, vol=2); face(a, p, 'skin', 'silver', evil=True); a.S('silver', 33, 28.4, 27, 29, 25, 35, 28, 33, 33, 30.4, 38, 33, 41, 35, 39, 29, vol=1); a.S('silver', 31, 33, 36, 33, 34, 41, vol=1); a.S('wood', 4, 21, 18, 12, 31, 2, 44, 12, 58, 20, 44, 21, 31, 18.6, 18, 22.6, vol=3); [a.l('wood', 4, 1, 31, 4, x, 19) for x in (12, 21, 41, 50)]; [a.l('wood', 1, 1, 31 - w, y, 31, y - 1.6, 31 + w, y) for y, w in ((9, 7), (13, 13))]
    def weapon(self, a, p): W['ub_master_klinka'](a, p, self)
    def fx(self, a, p):
        Fekhtovalshchik.fx(self, a, p); X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and 1 <= g <= 4: cut(a, X, 34, 58, 30, 'blood', max(1, 6 - g * 1.2)); [a.S('pink', X + (i * 13) % 50 - 24, 10 + (i * 11) % 30 + g * 5, X + (i * 13) % 50 - 21, 8 + (i * 11) % 30 + g * 5, X + (i * 13) % 50 - 20, 12 + (i * 11) % 30 + g * 5, vol=0) for i in range(6)]


def slash(a, cx, cy, rx, ry, q0, q1, w, mat='gold', fade=0):
    """росчерк клинка: гладкий полумесяц от q0 к q1, хвост тонкий, ярче всего у лезвия. fade 0–2: гаснет"""
    n = 26; w *= (1, .55, .28)[fade]
    def band(k, t0=0):
        O, I = [], []
        for i in range(n + 1):
            t = t0 + (1 - t0) * i / n; u, v = d(q0 + (q1 - q0) * t); z = w * math.sin(math.pi * t ** 1.9) * k + .5; O += [cx + u * rx, cy + v * ry]; I.append((cx + u * (rx - z), cy + v * (ry - z * (1 if ry > rx * .7 else .62))))
        return O + [c for q in I[::-1] for c in q]
    a.flat(mat, (2, 1, 1)[fade], *band(1)); a.flat(mat, (3, 2, 2)[fade], *band(.72, .12)); fade < 2 and a.flat('white', 4 if not fade else 3, *band(.36, .3 if not fade else .5))


def jian(a, L=36, bare=False):
    """длинный тонкий прямой меч с алой кистью"""
    a.L('blood', 1.8, 0, 9, -2.6, 13, -1.6, 17, vol=0); a.E('gold', 0, 8.4, 2, 2, vol=1); a.L('black', 3, 0, 7, 0, -2, vol=1); a.P('steel', -2, -4, 2, -4, 1.5, -L + 6, 0, -L, -1.5, -L + 6, vol=0, lift=1); a.l('white', 4, 1.1, -.5, -5, -.4, -L + 4); a.l('steel', 1, 1, 1, -5, .9, -L + 7); a.S('gold', -5.6, -5.4, -3, -2.6, 0, -3.4, 3, -2.6, 5.6, -5.4, 3.6, -.6, 0, 0, -3.6, -.6, vol=1)


class Tantsuyushchiy(Ubiytsa):
    id, name, tier, skill = 'ub_tantsuyushchiy', 'Танцующий клинок', 4, 'Стальной танец'; tall = True; far = (1,); land = 4; size = .98; kind = 'swing'; swidth = 11; sleeve = 'blood'; glove = 'skin'; cuff = 'gold'; wlen = 36; smear = 'gold'; hand = (50, 44); wa = 14; off = (11, 36); aw = 7.8; hit = 6
    wind = aside
    look = 'Древний мастер меча: борода по пояс, седой хвост в золотом кольце, брови до щёк. Удар у него похож на танец: два круга, один укол, и только потом падает шёлк.'
    def back(self, a, p):
        s = p.sway; turned = getattr(p, 'turned', 0)
        if not turned: h = getattr(p, 'hair', 0); a.S('white', 27, 4, 16 - h * .4, -2 + s + h * .3, 6 - h, 4 + s + h * .3, 1 - h * 1.6, 17 + s * 1.6 - h * .4, 2 - h * 2, 31 + s * 2 - h * 1.6, 7 - h * 2, 38 + s * 2 - h * 2, 7 - h, 26 + s - h, 11 - h * .4, 14 + s, 20, 10, vol=4); a.l('white', 1, 1.2, 20, 5 + s * .5, 11 - h * .6, 9 + s, 5 - h * 1.4, 22 + s * 1.5 - h * .6, 5 - h * 2, 32 + s * 2 - h * 1.6)
        z = getattr(p, 'flare', 0)
        for k in (-1, 1): a.S('blood', 31 + k * 5, 46, 31 + k * 13, 46, 31 + k * (19 + z) + s, 58 - z * .5, 31 + k * (11 + z * .6) + s, 61 - z * .3, vol=3); a.l('gold', 3, 1.4, 31 + k * (18.4 + z) + s, 57.4 - z * .5, 31 + k * (11 + z * .6) + s, 60.4 - z * .3)
    def legs(self, a, p): legs(a, p, 'coal', 'leath', wide=5.6, w=7, cuff='gold')
    def body(self, a, p):
        torso(a, 'blood', 10.4)
        if getattr(p, 'turned', 0): skirt(a, p, 'blood', w=12, hem=56, trim='gold'); a.l('blood', 1, 1.4, 31, 36, 31, 46); a.L('gold', 4.4, 21, 46.6, 41, 46.6, vol=2)
        else:
            a.P('coal', 27, 32, 35, 32, 31, 38, vol=0); a.l('gold', 3, 1.7, 26, 32.4, 31, 39, 24, 46); a.l('gold', 3, 1.7, 36, 32.4, 31, 39); skirt(a, p, 'blood', w=12, hem=56, trim='gold'); a.P('coal', 28.6, 49, 33.4, 49, 34.6, 57, 27.4, 57, vol=1); a.L('gold', 4.4, 21, 46.6, 41, 46.6, vol=2); a.gem('aqua', 31, 46.6, 2.4)
        [a.S('gold', 31 + k * 8, 34, 31 + k * 13, 31.4, 31 + k * 16.4, 35, 31 + k * 13, 38, vol=2) for k in (-1, 1)]
    def head(self, a, p):
        s = p.sway
        if getattr(p, 'turned', 0):                             # в кружении виден затылок: хвост летит следом
            a.S('white', 18, 36, 17, 24, 18.6, 15, 24, 10, 31, 9, 39, 10, 44, 15, 45.4, 24, 44, 36, 40, 40, 36, 37, 31, 41, 26, 37, 22, 40, vol=4); [a.l('white', 1, 1.2, *q) for q in ((31, 13, 25, 18, 22.6, 27, 23, 36), (31, 13, 30, 22, 30, 38), (31, 13, 37, 18, 39.6, 27, 39.4, 36))]; a.S('skin', 23, 13.6, 26, 8.4, 31, 7, 36, 8.4, 39.4, 13.4, 31, 11.4, vol=2); a.S('white', 25, 9, 26, 3, 31, 1, 36, 3, 37.4, 9, 31, 10.4, vol=3)
            a.S('white', 27, 6, 34, 0, 44, 1, 53, 8, 60, 15, 68, 16, 62, 21.6, 52, 20, 43, 12.4, 34, 11, vol=3); a.l('white', 1, 1.2, 35, 5, 45, 7, 53, 14, 62, 18); a.L('gold', 3.4, 27, 8.4, 34, 3, vol=2); return
        a.S('white', 17.6, 33, 17, 18, 22, 13, 31, 14, 40, 13, 45, 18, 44.4, 32, 41, 24, 23, 25, vol=2); a.S('skin', 19, 22, 20, 12, 26, 7.4, 36, 7.4, 42.4, 12, 43.4, 22, vol=3); face(a, p, 'skin', 'silver')
        a.S('white', 23.6, 11, 25, 5, 31, 2.6, 37, 5, 38.6, 11, 31, 9, vol=2); a.S('white', 25, 5, 26, 0, 31, -2, 35, 2, 34, 6, vol=3); a.L('gold', 3, 25.4, 5.4, 35, 5.4, vol=2)      # лысый лоб, волосы стянуты в хвост
        [a.l('skin', 1, 1, *q) for q in ((26, 13.6, 31, 13, 37, 13.6), (27, 16, 32, 15.4, 37, 16), (24, 28, 25.6, 29.6), (40, 27.6, 39, 29))]
        b = getattr(p, 'hair', 0) * .8; a.S('white', 23, 28.4, 28, 29.4, 32.4, 27.8, 37, 29.4, 41.4, 27.8, 42.4, 34, 40 - b * .4, 43, 36.4 + s * .6 - b, 52 - abs(b) * .3, 32.6 + s - b * 1.6, 58 - abs(b), 29 + s * .6 - b, 51 - abs(b) * .3, 25 - b * .4, 43, 22, 34, vol=3); [a.l('white', 1, 1.2, *q) for q in ((28, 36, 29.4 - b * .4, 44, 31 + s - b, 52 - abs(b) * .4), (36.4, 36, 35.4 - b * .4, 44, 33.6 + s - b, 51 - abs(b) * .4))]      # борода по пояс
        a.S('white', 32.6, 28, 27, 28.6, 21.6, 34, 21, 40 + s * .4, 25, 35, 29, 32, 33, 31, 37, 32, 41, 35, 44.6, 40 + s * .4, 44, 33, 38.6, 28.6, vol=1); p.mouth and a.l('ruby', 0, 1.8, 31, 32.4, 35, 32.4)
        a.S('white', 31, 21.4, 26, 18.6, 21, 21, 18.6, 29 + s * .3, 21.4, 28 + s * .3, 24, 23.4, 30, 23.2, vol=1); a.S('white', 34, 21.4, 38, 18.4, 43, 20.4, 46.4, 28.4 + s * .3, 43.4, 27.6 + s * .3, 41, 23, 35, 23.2, vol=1)      # брови до щёк
    def weapon(self, a, p):
        W['ub_tantsuyushchiy'](a, p, self); p.tip = [v - o for q in (-39, -49) for v, o in zip(a.tr(0, q), (OX, OY))]
        if getattr(p, 'aimed', None): a.hit = p.aimed          # по этой точке сборка считает шаг к врагу
    def offhand(self, a, p):
        q = getattr(p, 'silk', None); s = p.sway * 2
        if q is None: q = (-1, 1, -4, 6, -9, 9 + s * .4, -6, 14 + s * .7, -10, 18 + s * .8, -6, 22 + s)
        P = [(0, 0)] + list(zip(q[::2], q[1::2])); C = []       # шёлк одной плавной волной
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for j in range(4): t = j / 4; C += [.5 * (2 * m + (n - l) * t + (2 * l - 5 * m + 4 * n - o) * t * t + (3 * m - l - 3 * n + o) * t ** 3) for l, m, n, o in zip(p0, p1, p2, p3)]
        C += P[-1]; a.L('blood', 3.8, *C, vol=2); a.l('blood', 3, 1.3, *C[:-4]); self.palm(a)
    def own(self, u, way):
        """удар-танец: взмах, полный оборот, замах и укол; главный росчерк приходит в цель на кадре 6"""
        th = bows.DIRS[way]; fx, fy = d(th); fx_ = 1 if fx > 0 else -1; r = rig.rest(u); r['pose'] = 'attack'; up = way in ('up', 'upl'); left = fx < 0
        def pose(h, wa, **kw): o = dict(r); o.update(hand=h, wa=wa, hang=180); o.update(kw); return o
        S = (38 + (0 if not up else -2 + 3 * fx_), 40 - 14 * up)      # откуда выходит укол: вверх рука идёт над головой
        end = (S[0] + fx * 14 - 4 * (way == 'downl'), S[1] + fy * (13 if up else 9)); back = (S[0] - fx * 7 + (6 if left else 0), S[1] - fy * 5 + (6 if up else -4))
        C = (31, 38); T = (end[0] + fx * 30, end[1] + fy * 30); big = 46; sg = {'side': 1, 'up': -1, 'down': 1, 'upl': -1, 'downl': 1}[way]
        off_ = (31 - fx * 21, 34 - (4 if not up else -6)); tail = lambda *q: q
        k = [pose((40, 47), 118, off=(17, 31), lean=-4, bob=2, silk=tail(-5, -4, -11, 0, -15, 7, -20, 6, -25, 12), flare=1, hair=-1),
             pose((47, 20), 28, off=(10, 42), lean=3, bob=-1, dy=-1, silk=tail(-6, 4, -9, 11, -17, 11, -21, 17, -29, 14), flare=3, hair=2, arcs=[('fx', C[0], C[1] - 2, 41, 40, 190, 34, 11, 'moon', 0)]),
             pose((13, 37), -82, off=(47, 35), lean=-2, bob=-1, dy=-3, turned=1, silk=tail(7, -4, 14, 2, 20, 8, 29, 6, 34, 11), flare=6, arcs=[('fxback', C[0], C[1] - 2, 41, 40, 80, 24, 9, 'moon', 1), ('fx', C[0], C[1] + 3, 46, 16, 72, 268, 9, 'moon', 0)]),
             pose((49, 38), 84, off=(12, 31), lean=2, bob=0, dy=-3, silk=tail(-7, 3, -12, -4, -19, -3, -25, 4, -32, 1), flare=6, hair=4, arcs=[('fx', C[0], C[1] + 3, 46, 16, 130, 262, 8, 'moon', 1), ('fxback', C[0], C[1] + 1, 47, 17, 272, 446, 9, 'gold', 0)]),
             pose(back, th, off=(31 + fx * 17, 33 + fy * 9), lean=-7 * fx, dx=-3 * fx, bob=3, silk=tail(-1 * fx_, 6, -5 * fx_, 11, -3 * fx_, 17, -8 * fx_, 22, -7 * fx_, 27), flare=2, hair=1, glint=1, arcs=[('fxback', C[0], C[1] + 1, 47, 17, 330, 446, 8, 'gold', 1)]),
             pose(rig.lerp(back, end, .55), th, off=(31 - fx * 4, 40), lean=4 * fx, dx=3 * fx, dy=2 * max(0, fy), bob=1, silk=tail(-8 * fx_, -3, -15 * fx_, 3, -23 * fx_, -2, -31 * fx_, 2), flare=4, hair=4 * fx_, arcs=[('fx', C[0], C[1] - 4, big, big, th - sg * 165, th - sg * 62, 9, 'gold', 0)]),
             pose(end, th, off=off_, lean=8 * fx, dx=5 * fx, dy=3 * max(0, fy), bob=1, mouth=1, silk=tail(-7 * fx_, 4, -13 * fx_, -3, -22 * fx_, 1, -29 * fx_, -5, -36 * fx_, -2), flare=6, hair=6 * fx_, thrust=1, arcs=[('fx', C[0] + 4 * fx, C[1] - 4 + 3 * fy, big + 6, big + 6, th - sg * 132, th + sg * 6, 14, 'gold', 0)]),
             pose((end[0] - fx, end[1] - fy), th, off=(off_[0], off_[1] + 3), lean=7 * fx, dx=5 * fx, dy=2 * max(0, fy), bob=1, silk=tail(-6 * fx_, 7, -13 * fx_, 5, -19 * fx_, 11, -28 * fx_, 8), flare=3, hair=3 * fx_, thrust=2, arcs=[('fx', C[0] + 4 * fx, C[1] - 4 + 3 * fy, big + 6, big + 6, th - sg * 90, th + sg * 6, 14, 'gold', 1), ('fx', T[0], T[1], 21, 21, th + sg * 150, th - sg * 40, 7, 'moon', 0)]),
             pose((50, 37), 196, off=(12, 38), lean=1, bob=.6, silk=tail(-5, 4, -11, 6, -12, 13, -18, 15, -18, 21), flare=1, hair=1, arcs=[('fx', 50, 36, 27, 27, 40, 188, 6, 'moon', 1)]), dict(r)]
        if way == 'upl':                                       # влево вверх рука и меч проходят над головой, лицо открыто
            k[4].update(hand=(50, 30), wa=62, off=(20, 30)); k[5].update(hand=(43, 11), wa=22, off=(24, 44)); k[6].update(hand=(21, 7)); k[7].update(hand=(22, 8))
        for i, o in enumerate(k):
            o.update(t=i / 9, f={6: 4, 4: 40}.get(i, i + 20), th=th, smear=None, pose='attack', stride=[0, .3, 0, 0, -.3, .5, .9, .9, .3, 0][i] * max(.45, abs(fx)), sway=0)
            if up and 5 <= i <= 7: o.update(away=True, headx=-1.5 * fx_)
        return self.aimed(k)
    def aimed(self, k):
        k[4]['aimed'] = engine.frame(self, k[6]).hit; return k
    def dance(self, u):
        """умение: вихрь из трёх кругов. Клинок идёт вокруг бойца, шёлк встаёт спиралью, на кадре 4 росчерки разлетаются во все стороны"""
        r = rig.rest(u); K_ = []
        def pose(h, wa, off, **kw): o = dict(r); o.update(hand=h, wa=wa, off=off, pose='skill'); o.update(kw); return o
        C = (31, 38); A = lambda l, h, rx, ry, q0, q1, w, m, f=0: (l, C[0], h, rx, ry, q0, q1, w, m, f)
        right = dict(h=(50, 38), wa=82, off=(11, 33), hair=4); left = dict(h=(12, 38), wa=-82, off=(49, 33), turned=1)
        K_.append(pose((40, 46), 120, (16, 32), bob=2, lean=-4, silk=(-5, -4, -11, 0, -15, 7, -20, 6)))
        K_.append(pose(**right, dy=-1, silk=(-7, 3, -12, -4, -19, -3, -25, 4), arcs=[A('fx', 50, 40, 13, 262, 98, 8, 'moon')]))
        K_.append(pose(**left, dy=-4, silk=(7, 4, 13, -3, 20, -1, 27, 5), arcs=[A('fx', 50, 40, 13, 250, 130, 8, 'moon', 1), A('fxback', 44, 44, 15, 92, -84, 9, 'moon'), A('fx', 42, 45, 15, 180, 268, 9, 'gold')]))
        K_.append(pose(**right, dy=-6, silk=(-7, 5, -13, -1, -20, 3, -27, -2), arcs=[A('fxback', 38, 47, 16, 272, 446, 10, 'gold'), A('fx', 41, 46, 16, 92, 268, 10, 'moon', 1), A('fxback', 24, 38, 12, 80, -80, 7, 'moon')]))
        K_.append(pose((52, 24), 48, (9, 26), dy=-7, hair=2, mouth=1, silk=(-6, -5, -13, -2, -18, -9, -26, -8), burst=1, arcs=[A('fx', 38, 50, 19, 100, 262, 12, 'gold'), A('fxback', 36, 50, 19, 276, 440, 12, 'gold')]))
        K_.append(pose(**left, dy=-5, silk=(7, -4, 14, -1, 21, -7, 29, -3), burst=2, arcs=[A('fx', 38, 54, 21, 100, 262, 12, 'gold', 1), A('fxback', 36, 54, 21, 276, 440, 12, 'gold', 1), A('fx', 42, 44, 15, 88, 266, 9, 'moon')]))
        K_.append(pose(**right, dy=-3, silk=(-7, 4, -13, -2, -20, 0, -27, 6), arcs=[A('fxback', 40, 45, 15, 272, 446, 9, 'moon'), A('fx', 46, 42, 14, 90, 266, 8, 'moon', 1)]))
        K_.append(pose((48, 28), 24, (12, 40), dy=-1, hair=2, lean=2, silk=(-5, 5, -12, 5, -16, 12, -24, 11), arcs=[A('fx', 38, 43, 41, 190, 30, 8, 'moon', 1)]))
        K_.append(pose((50, 38), 196, (12, 38), bob=1, silk=(-5, 4, -11, 6, -12, 13, -18, 15), arcs=[('fx', 50, 36, 27, 27, 40, 188, 6, 'moon', 1)])); K_.append(dict(r))
        for i, o in enumerate(K_): o.update(pose='skill', f=i, t=i / 9, k=1 if 1 <= i <= 7 else .3, flare=[0, 4, 7, 7, 7, 7, 6, 3, 1, 0][i], stride=0, sway=0)
        return K_
    act = dance
    def tweak(self, k): pass
    def aura(self, a, p):
        if p.cast == 2: return
        for l, *q in getattr(p, 'arcs', ()): a.use(l); slash(a, *q)
        if getattr(p, 'thrust', 0):                             # укол: луч света насквозь через цель
            a.use('fx'); x, y, x1, y1 = p.tip; u, v = (x1 - x) / 9.8, (y1 - y) / 9.8; g = p.thrust; L0, L1, w = ((-30, 20, 3.4), (-8, 24, 1.6))[g - 1]; a.flat('gold', 3, x + u * L0, y + v * L0, x - v * w, y + u * w, x + u * L1, y + v * L1, x + v * w, y - u * w); a.flat('white', 4, x + u * L0 * .8, y + v * L0 * .8, x - v * w * .5, y + u * w * .5, x + u * L1 * .8, y + v * L1 * .8, x + v * w * .5, y - u * w * .5)
        a.use('fxback')
    def fx(self, a, p):
        f = p.f; X = bows.tx(self); g = f - 4
        if p.cast != 2 and getattr(p, 'burst', 0):              # росчерки разлетаются в шесть клеток
            n = p.burst - 1
            for i in range(6): u, v = d(30 + i * 60); a.use('fxback' if v < 0 else 'fxfront'); r0 = 33 + n * 14; L = 13 - n * 4; w = 3.2 - n; cx, cy = 31 + u * r0, 40 + v * r0 * .82; a.flat('gold', 3, cx - u * L, cy - v * L, cx - v * w, cy + u * w, cx + u * L, cy + v * L, cx + v * w, cy - u * w); n or a.flat('white', 4, cx - u * L * .7, cy - v * L * .7, cx - v * w * .5, cy + u * w * .5, cx + u * L * .8, cy + v * L * .8, cx + v * w * .5, cy - u * w * .5)
            a.use('fx')
        if p.cast != 1 and 0 <= g <= 5:                         # у цели: два встречных полумесяца и точка укола
            slash(a, X - 3, 36, 27, 27, -150, 20, 11, 'gold', min(2, g // 2)); g and slash(a, X + 3, 32, 27, 27, 30, 205, 10, 'moon', min(2, (g - 1) // 2)); 1 <= g <= 3 and burst(a, X, 34, 9 + g * 5, 'glow', 8, g * 11, 3 - g * .7)
            [a.S('blood', X + x + z * g, y + g * 4, X + x + z * g + 3.6, y + g * 4 - 3, X + x + z * g + 5.6, y + g * 4 + 2, vol=0, lift=1) for x, y, z in ((-20, 26, -1), (11, 12, 1), (-7, 8, -.6), (18, 30, 1.4), (-1, 36, .4))]      # лоскуты шёлка


ALL = [Nayomnik, Ten, Nindzya, Nochnoy, UbPrizrak, Lovets, OkoNochi, Uskolzayushchiy, Neulovimyy, UbOtravitel, NaemnyyUbiytsa, Assasin, MasterGildii, Alkhimik, MasterYadov, Duelyant, Fekhtovalshchik, MasterKlinka, Tantsuyushchiy]
_s = lambda s: ' '.join('ub_' + i for i in s.split())
LINES = [['Начало', 'ub_nayomnik'], ['Дорога тени', _s('ten nindzya nochnoy prizrak lovets oko')], ['Дорога увёрток', _s('uskolzayushchiy neulovimyy')], ['Дорога яда', _s('otravitel naemnyy assasin master_gildii alkhimik master_yadov')], ['Дорога клинка', _s('duelyant fekhtovalshchik master_klinka tantsuyushchiy')]]
PARENT = {'ub_' + a: 'ub_' + b for a, b in dict(ten='nayomnik', nindzya='ten', nochnoy='nindzya', prizrak='nochnoy', lovets='nindzya', oko='lovets', uskolzayushchiy='ten', neulovimyy='uskolzayushchiy', otravitel='nayomnik', naemnyy='otravitel', assasin='naemnyy', master_gildii='assasin', alkhimik='otravitel', master_yadov='alkhimik',
          duelyant='nayomnik', fekhtovalshchik='duelyant', master_klinka='fekhtovalshchik', tantsuyushchiy='master_klinka').items()}
TITLE, START = 'Убийца', 'ub_nayomnik'
