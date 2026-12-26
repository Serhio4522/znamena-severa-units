"""Ветка Шута: Оборванец и 29 шутов. Каждый со своим ремеслом: дразнит, показывает фокусы, жонглирует или ворует."""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton'), str(_A / 'spirit'), str(_A / 'sorcerer')]
import engine, bows, rig
from engine import Fighter, limb
from kit import d, ramp, M, INK, N, OX, OY
from units import face, beard, lip, torso, skirt, belt, cape, pads, furcollar, pouch, fistshape, chain, dice, card, tophat, crown, feather, burst, ring, legs
from archers import scarf, mask, hoodback, vial, eye
from sorcerers import blaze, boomfire, send, smoke, firebeard
K = INK
M.update(jred=ramp('4a1024', '8c1c30', 'd8323c', 'fa6a50', 'ffb090'), jyel=ramp('6a3a1c', 'b4701e', 'f0b432', 'ffde6a', 'fffbd0'), jgre=ramp('0c3830', '146448', '2ca25a', '6cd070', 'c4f8a0'), jblu=ramp('16245c', '2442a0', '3c7ae4', '74b4fc', 'c4ecff'), pink=ramp('5a1c4c', '9c3074', 'e05ca0', 'ff9cc4', 'ffe0ec'),
         cream=ramp('6a5450', 'a88c78', 'e0c8a0', 'f8e8c4', 'ffffff'), paint=ramp('7080a0', 'a8b8d0', 'e4ecf6', 'ffffff', 'ffffff'), antler=ramp('5a3c30', '946a48', 'cca470', 'ecd09c', 'fff2cc'), rag=ramp('231f30', '3e3848', '645a66', '8e8288', 'bcb0ac'), mirror=ramp('2c5478', '4c94b8', '8cd4e4', 'd0f8fc', 'ffffff'))


# ------------------------------------------------------------------ наряд шута
def jlegs(a, p, m1, m2, b1, b2, bell='gold', wide=5.6, w=6):
    """штанины разного цвета, туфли с загнутым носом и бубенчиком"""
    for k, m, b in ((-1, m1, b1), (1, m2, b2)):
        s = p.stride * k; x = 30 + k * wide + s * 9; y = 58 - max(0, p.lift * k) * 5 * (p.pose == 'walk'); a.L(m, w, 30 + k * (wide - 1), 46 + p.bob, 30 + k * wide + s * 3, 52, x, y - 2)
        with a.at(x, y, -s * 14): a.S(b, -4, -5, 2.6, -5, 5, -1.6, 8.4, -3, 9.4, -6.4, 11, -4, 10, 1, 6, 2.2, -4, 2, vol=1); bell and a.E(bell, 10, -6.4, 1.6, 1.6, vol=0, lift=1)


def cap(a, p, m1, m2, L=1, mid=None, bell='gold', band=None, y=0):
    """колпак с рогами и бубенцами"""
    s = p.sway; bx = 1.6 * s
    if mid: a.S(mid, 24, 16 + y, 25, 6 + y, 30 + s * .5, -3 * L + y, 37 + bx, -4 * L + y, 38 + bx, 0 + y, 34, 4 + y, 38, 16 + y, vol=2); a.E(bell, 38.6 + bx, -1.6 * L + y, 2.2, 2.2, vol=1)
    a.S(m1, 32, 17 + y, 30, 8 + y, 22, 3 + y, 12, 3 + y, 5 + bx * .6, 9 + y, 3 + bx, 17 * L + y, 8, 14 + y, 13, 13 + y, 18, 21 + y, vol=3); a.S(m2, 29, 17 + y, 31, 8 + y, 39, 3 + y, 48, 3 + y, 55 + bx * .6, 9 + y, 57 + bx, 17 * L + y, 52, 14 + y, 47, 13 + y, 44, 21 + y, vol=3)
    a.E(bell, 3 + bx, 18.4 * L + y, 2.4, 2.4, vol=1); a.E(bell, 57 + bx, 18.4 * L + y, 2.4, 2.4, vol=1)
    if band: a.S(band, 18, 20 + y, 30, 15.6 + y, 44, 19 + y, 44, 22 + y, 31, 18.8 + y, 18, 23.4 + y, vol=1)


def motley(a, p, m1, m2, w=11, hem=55, trim=None, n=6, wide=14, top=45):
    """камзол из двух половин, подол зубцами"""
    s = p.sway - p.stride * 1.4; q = 2 * wide / n
    for i in range(n): x = 30 - wide + i * q; a.P(m1 if i % 2 else m2, x + q * .2, top, x + q * .9, top, x + q + s, hem - 5, x + q / 2 + s, hem + (i % 2) * 2, x + s, hem - 5, vol=2)
    torso(a, m1, w); a.S(m2, 30.4, 32, 36, 31.6, 30 + w - 1, 35, 30 + w, 41, 28 + w, 47.6, 30.4, 49, vol=3, ink=False); a.l(K, 0, 1, 30.4, 33, 30.4, 48)
    if trim: [a.E(trim, 30.6, y, 1.4, 1.4, vol=0, ink=False, lift=1) for y in (37, 41)]


def ruff(a, m1, m2, bell='gold', y=34, n=7, L=6, w=13):
    """воротник из острых лепестков"""
    for i in range(n): u = (i - (n - 1) / 2) / ((n - 1) / 2); x = 31 + u * w; h = L * (1 - .35 * abs(u)); a.P(m1 if i % 2 else m2, x - 3, y - 2, x + 3, y - 2, x + u * 2, y + h, vol=1); bell and i % 2 == 0 and a.E(bell, x + u * 2, y + h + .6, 1.3, 1.3, vol=0, lift=1)


def paint(a, p, nose='ruby', cheek='pink', eyes=None):
    """грим: нос, щёки, ромбы под глазами"""
    if eyes: [a.P(eyes, x - 1.5, 27, x, 25.4, x + 1.5, 27, x, 31, vol=0, ink=False) for x in (28, 37.4)]
    if cheek: a.E(cheek, 25, 29, 1.8, 1.4, vol=0, ink=False); a.E(cheek, 39, 28.6, 1.6, 1.4, vol=0, ink=False)
    if nose: a.E(nose, 34.4, 26.4, 2.2, 2.1, vol=1)


def minihead(a, x, y, s, m1, m2, skin='paint', grin=1):
    """голова на палке"""
    with a.at(x, y, 0, s):
        a.S(m1, 0, -5, -5, -9, -10, -6, -10, -1, -6, -2, -4, 1, vol=1); a.S(m2, 0, -5, 5, -9, 10, -6, 10, -1, 6, -2, 4, 1, vol=1); a.E('gold', -10, 0, 1.6, 1.6, vol=0); a.E('gold', 10, 0, 1.6, 1.6, vol=0)
        a.E(skin, 0, 0, 4.6, 5, vol=1); a.tone(K, 0, -2, -1, 1, -1); a.l('ruby', 1, 1.3, -2, 2, 0, 3, 2.4, 2)


def bubble(a, x, y, w, h, side=1, mat='white'):
    """облачко речи, хвостик смотрит вниз к говорящему"""
    a.P(mat, x - side * 4, y + h - 2, x - side * 1, y + h - 1, x - side * 9, y + h + 7, vol=0); a.S(mat, x - w, y, x - w * .7, y - h, x + w * .7, y - h, x + w, y, x + w * .7, y + h, x - w * .7, y + h, vol=1)


def ha(a, x, y, s=1, mat='ruby'):
    """смех: «ха»"""
    with a.at(x, y, 0, s): [a.l(mat, 1, 2, *q) for q in ((-5, -4, -1, 4), (-1, -4, -5, 4), (2, 4, 4, -4, 6, 4), (3, 1.6, 5, 1.6))]


def puffs(a, x, y, g, mat='lilac', n=8, r=20):
    """клуб дыма"""
    k = min(1, (g + 1) / 3)
    for i in range(n): u, v = d(i * 360 / n + g * 9); q = r * k; s = max(1, 8 * (1 - g / 7)); a.E(mat, x + u * q, y + v * q * .8, s, s, vol=1, ink=False, lift=i % 2)


def knife(a, y0, L=15, mat='steel', grip='jred', w=2.4): a.L(grip, 2.6, 0, y0 + L * .62, 0, y0 + L, vol=0); a.L('gold', 1.8, -2.6, y0 + L * .6, 2.6, y0 + L * .6, vol=0); a.P(mat, -w, y0 + L * .56, -w, y0 + 5, 0, y0, w, y0 + 5, w, y0 + L * .56, vol=1)


def blade2(a, L, mat='steel', w=2.4, grip='leath', guard='dgold'): a.L(grip, 3, 0, 5, 0, -2, vol=0); a.P(mat, -w, -3, w, -3, w, -L + 5, 0, -L, -w, -L + 5, vol=1); a.l(mat, 4, 1, -.6, -5, -.6, -L + 5); a.L(guard, 2.4, -4, -2.6, 4, -2.6, vol=1)


def orbiting(a, p, k, draw, n, r=22, ry=17, x=31, y=14, sp=1):
    """предметы ходят по кругу над руками жонглёра"""
    for i in range(n): u, v = d(i * 360 / n + p.t * 360 * sp); draw(x + u * r, y + v * ry, i, i * 360 / n + p.t * 360 * sp)


class Shut(Fighter):
    dies = 'fall'; fat = 10; size = .94; wlen = 18; swidth = 8; sleeve = 'jred'; glove = 'paint'; cuff = None; smear = 'linen'; sk = 'cast'; aw = 7; land = 4
    c1, c2 = 'jred', 'jyel'; skin = 'skin'; skill = ''
    cast = dict(hand=(48, 27), wa=6, off=(10, 30), lean=-3, bob=-1)
    def legs(self, a, p): jlegs(a, p, self.c1, self.c2, self.c2, self.c1)
    def head(self, a, p): face(a, p, self.skin, 'ginger')


# ================================================================== начало
class Oborvanets(Shut):
    id, name, tier = 'oborvanets', 'Оборванец', -1; size = .85; sleeve = 'linen'; glove = 'skin'; wlen = 16; offfree = True
    look = 'Штаны на верёвке, рубаха в дырах, за душой одна палка. Из него может выйти крестьянин, пастух или шут.'
    def legs(self, a, p): legs(a, p, 'rag', 'skin', wide=5.4, w=5)
    def body(self, a, p):
        torso(a, 'linen', 10); s = p.sway; a.P('linen', 20, 45, 40, 45, 42 + s, 52, 37 + s, 50, 33 + s, 54, 28 + s, 50, 23 + s, 53, 18 + s, 51, vol=3); a.R('rag', 22, 38, 6, 5, vol=0); a.l('linen', 1, 1, 21, 38, 28, 44); a.S('skin', 34, 41, 38, 40, 38, 44, 35, 45, vol=0, ink=False); a.L('wood', 2, 20, 46, 41, 46, vol=0); a.l('wood', 2, 1.4, 24, 46, 22 + s, 53)
    def head(self, a, p): a.S('hair', 18, 28, 18, 15, 25, 9, 38, 9, 44, 16, 43, 27, 40, 20, 24, 21, 23, 30, vol=2); face(a, p, 'skin', 'hair'); a.P('hair', 21, 21, 20, 12, 26, 6, 27, 10, 33, 5, 34, 10, 41, 8, 43, 20, 39, 17, 36, 21, 32, 17, 28, 21, 25, 18, vol=2); [a.tone('tan', 1, x, y) for x, y in ((25, 29), (39, 28), (31, 21))]
    def weapon(self, a, p): a.L('wood', 3.2, 0, 11, .8, -4, 0, -16, vol=1); a.L('wood', 2, .4, -7, 4, -11, vol=0)


class Ulichnyy(Shut):
    id, name, tier = 'shut_ulichnyy', 'Уличный шут', 0; size = .9; c1, c2 = 'jgre', 'cream'; sleeve = 'cream'; glove = 'skin'; wlen = 16
    look = 'Колпак сшит из старых носков, на камзоле заплаты. Играет на дудке, ходит на руках и убегает от стражи быстрее всех.'
    def legs(self, a, p): jlegs(a, p, 'cream', 'jgre', 'leath', 'leath', None)
    def body(self, a, p): motley(a, p, 'jgre', 'cream', 10.4, 54, None, 5, 12); a.R('ginger', 21, 38, 5, 5, vol=0); a.l('linen', 4, 1, 21, 40, 26, 40); a.R('jblu', 35, 42, 4.6, 4.6, vol=0); belt(a, 46, 10.6, 'tan', 'dgold'); scarf(a, 'ginger', 33)
    def head(self, a, p):
        a.S('ginger', 19, 29, 19, 17, 42, 17, 42, 26, 39, 21, 24, 22, vol=2); face(a, p, 'skin', 'ginger'); [a.tone('skin', 1, x, y) for x, y in ((25, 28), (27, 29.6), (38, 28))]
        s = p.sway; a.S('jgre', 19, 20, 20, 10, 27, 5, 21, 1, 12, 3, 7 + s, 10, 11, 9, 16, 9, 15, 20, vol=2); a.S('jgre', 18, 19, 21, 8, 31, 5, 41, 9, 44, 18, 31, 15.6, vol=3); a.S('cream', 17, 21, 30, 15.6, 45, 18, 45, 21.4, 31, 19, 18, 24, vol=1); a.E('dgold', 7 + s, 11.6, 2.2, 2.2, vol=1); a.R('ginger', 30, 8, 5, 4, vol=0)
    def weapon(self, a, p): a.L('wood', 3.6, 0, 8, 0, -15, vol=1); a.P('wood', -2, -15, 2, -15, 3.4, -19, -3.4, -19, vol=1); [a.tone(K, 0, 0, y) for y in (-3, -7, -11)]; a.L('jred', 1.8, -2, 4, 2, 4, vol=0)


# ================================================================== насмешка
def jeer(a, p, u, mat, n=3, r=20):
    """у цели закипает злость: над головой смех, вокруг красные чёрточки"""
    X = bows.tx(u); f = p.f - 3
    if p.cast == 1 or f < 0: return
    for i in range(n): t = min(1, (f + .5 - i * .5) / 3); t > 0 and ha(a, X + (i - (n - 1) / 2) * 19, 14 - 12 * t + i % 2 * 5, .9, mat)
    burst(a, X, 32, r + f % 2 * 4, mat, 10, f * 12, 2, 3, .78); ring(a, X, 60, 19, 6, mat, 3, 1.8)


class Nasmeshnik(Shut):
    id, name, tier, skill = 'shut_nasmeshnik', 'Насмешник', 1, 'Насмешка'; far = (2,); size = .92; wlen = 21; cast = dict(hand=(53, 33), wa=70, off=(18, 45), lean=-6, bob=0)
    look = 'Двурогий колпак, красно-жёлтый камзол и голова-погремушка на палке. Знает обидное прозвище для каждого.'
    def body(self, a, p): motley(a, p, 'jred', 'jyel', 11, 55, 'gold'); belt(a, 46, 11, 'leath', 'gold'); ruff(a, 'jyel', 'jred')
    def head(self, a, p): a.S('ginger', 20, 29, 20, 18, 42, 18, 42, 25, vol=1); face(a, p, 'skin', 'ginger'); paint(a, p, None); cap(a, p, 'jred', 'jyel', .94, None, 'gold', 'jblu'); p.pose == 'skill' and p.f % 2 and a.l('ruby', 3, 1.4, 31, 32, 36, 32)
    def weapon(self, a, p): a.L('wood', 2.8, 0, 9, 0, -14, vol=1); a.L('gold', 2, -2.4, -13, 2.4, -13, vol=0); minihead(a, 0, -19, .9, 'jred', 'jyel')
    def fx(self, a, p):
        if p.cast != 2 and 3 <= p.f <= 7: h = p.hand; ha(a, 41 + p.f, 7 - p.f, .8, 'jyel'); ha(a, 12 - p.f % 2, 4, .7, 'jyel')
        jeer(a, p, self, 'jred')


def balalaika(a, s=1, body='ginger', y=-17):
    with a.at(0, 0, 0, s): a.L('wood', 3, 0, 10, 0, -10, vol=1); a.P('jred', -3, 9, 3, 9, 2.4, 14, -2.4, 14, vol=1); a.P(body, 0, -9, 10, -25, -10, -25, vol=3); a.E(K, 0, -18.6, 2, 2, vol=0, ink=False); [a.l('white', 3, 1, x, 10, x * 1.6, -24) for x in (-1, 1)]; a.l('gold', 3, 1.4, -8, -24, 8, -24)


class Skomorokh(Shut):
    id, name, tier, skill = 'shut_skomorokh', 'Скоморох', 2, 'Кривляние'; size = .95; c1, c2 = 'jblu', 'jred'; sleeve = 'white'; cuff = 'jred'; glove = 'skin'; wlen = 23; swidth = 11; cast = dict(hand=(47, 25), wa=-10, off=(13, 25), lean=5, bob=1)
    look = 'Расписная рубаха, козьи рога на шапке, в руках балалайка. Корчит такие рожи, что враг промахивается со смеху.'
    def legs(self, a, p): legs(a, p, 'jblu', 'jred', wide=6, w=7.4, trim='gold')
    def body(self, a, p):
        torso(a, 'white', 11.6); skirt(a, p, 'white', w=14.6, hem=56, trim='jred'); a.P('jred', 28, 32, 34, 32, 34, 49, 28, 49, vol=1); [a.l('gold', 3, 1, 28, y, 34, y + 1.4) for y in (35, 38, 41)]; belt(a, 46, 12, 'jblu', 'gold'); a.L('jblu', 3, 21, 47, 18 + p.sway, 56, vol=1); [a.P('jred', x, 53, x + 2, 50.6, x + 4, 53, x + 2, 55.4, vol=0, ink=False) for x in (24, 34)]
    def head(self, a, p):
        a.S('hair', 19, 30, 19, 17, 43, 17, 43, 28, vol=1); face(a, p, 'skin', 'hair', wink=p.pose == 'skill'); beard(a, 'ginger', 3); lip(a, p, 'skin'); paint(a, p, 'ruby', 'pink')
        if p.pose == 'skill' and p.k > .5: a.S('ruby', 32, 31, 36, 31, 37, 38, 34.6, 40, 32, 37, vol=1)           # высунул язык
        for k in (-1, 1): a.S('antler', 31 + k * 9, 9, 31 + k * 12, 3, 31 + k * 19, 0, 31 + k * 24, 4 + p.sway * k * .4, 31 + k * 22, 8, 31 + k * 18, 5, 31 + k * 14, 8, 31 + k * 13, 13, vol=2)
        a.S('jred', 19, 17, 21, 7, 31, 2, 41, 7, 44, 17, 31, 14, vol=3); a.S('fur', 17, 20, 19, 14, 31, 12, 43, 14, 45, 20, 31, 18, vol=2); [a.E('gold', x, 9.6 - abs(x - 31) * -.1, 1.4, 1.4, vol=0, ink=False, lift=1) for x in (26, 31, 36)]
    def weapon(self, a, p): balalaika(a, .95)
    def fx(self, a, p):
        q = p.k
        for i in range(5): t = (p.f / 6 + i / 5) % 1; x = 31 + (i - 2) * 13; y = 20 - 26 * t; a.E('jyel' if i % 2 else 'jred', x, y, 2.6, 2, vol=0); a.l('jyel' if i % 2 else 'jred', 1, 1.4, x + 2, y, x + 2, y - 8, x + 6, y - 6)
        q > .5 and [a.l('white', 4, 1.6, 31 + k * (24 + p.f % 2 * 2), 24 + j * 9, 31 + k * (31 + p.f % 2 * 2), 21 + j * 10) for k in (-1, 1) for j in range(3)]


class Provokator(Shut):
    id, name, tier, skill = 'shut_provokator', 'Провокатор', 3, 'Провокация'; far = (2,); size = 0.95; c1, c2 = 'black', 'jred'; sleeve = 'black'; cuff = 'gold'; glove = 'jred'; wlen = 25; swidth = 6; kind = 'thrust'; smear = 'jred'; hand = (48, 42); wa = 26; off = (12, 41); cast = dict(hand=(51, 24), wa=10, off=(5, 34), lean=-3, bob=-1)
    look = 'Вышел дразнить целый отряд, как тореадор быка: чёрный камзол с золотом, красный плащ в руке, шпага для тех, кто добежал.'
    def legs(self, a, p): jlegs(a, p, 'black', 'jred', 'jred', 'black', 'gold')
    def body(self, a, p):
        motley(a, p, 'black', 'jred', 11.4, 55, 'gold', 7, 14); [a.l('gold', 3, 1.2, 23, y, 29, y + 1) for y in (36, 39, 42)]; [a.l('gold', 3, 1.2, 32, y + 1, 38, y) for y in (36, 39, 42)]; belt(a, 46.4, 11.6, 'gold', 'ruby'); pads(a, 'black', 'gold', 1.05); ruff(a, 'white', 'cream', None, 33.6, 9, 4)
    def head(self, a, p):
        a.S('hair', 19, 30, 19, 17, 43, 17, 43, 27, vol=1); face(a, p, 'skin', 'hair', evil=True); beard(a, 'ginger', 2); lip(a, p, 'skin'); a.S('ginger', 33.4, 28, 29, 27.8, 24.6, 30, 22, 27.6, 23.6, 32, 29, 31, 33.4, 29.8, 38, 30.8, 42.6, 31.4, 44, 27, 41.4, 29.4, 38, 27.6, vol=1)
        cap(a, p, 'black', 'jred', .98, 'gold', 'gold', 'gold')
    def offhand(self, a, p):
        s = p.sway * 1.6 + (5 * math.sin(p.f * 1.5) if p.pose == 'skill' else 0); a.S('jred', 3, -3, -7, -2, -12 + s, 6, -9 + s * 1.4, 18, -3 + s, 16, 2 + s, 20, 6 + s * .5, 15, 5, 6, vol=3); a.l('jred', 1, 1.3, -2, 0, -6 + s, 14); a.l('gold', 3, 1.6, -9 + s * 1.4, 17, -3 + s, 15, 2 + s, 19, 6 + s * .5, 14); self.palm(a)
    def weapon(self, a, p): a.L('leath', 3, 0, 5, 0, -2, vol=0); a.S('gold', -5, -1, 0, -5, 5, -1, 4, 3, 0, 1, -4, 3, vol=1); a.L('steel', 2.4, 0, -4, 0, -26, vol=1); a.P('steel', -1.4, -26, 1.4, -26, 0, -31, vol=0)
    def fx(self, a, p):
        if p.cast != 2: q = p.f; ring(a, 31, 60, 18 + q * 6, 6 + q * 2.2, 'jred', 3, 2.6); 2 <= q <= 7 and burst(a, 31, 30, 34 + q % 2 * 5, 'jred', 12, q * 10, 2, 3, .8)
        jeer(a, p, self, 'jred', 2, 22)


class Korolevskiy(Shut):
    id, name, tier, skill = 'shut_korolevsky_shut', 'Королевский шут', 4, 'Правда в лицо'; far = (2,); size = .97; c1, c2 = 'purp', 'gold'; sleeve = 'purp'; cuff = 'gold'; glove = 'white'; wlen = 25; smear = 'gold'; aw = 8; cast = dict(hand=(50, 28), wa=20, off=(20, 32), lean=-1, bob=-1)
    look = 'Пурпур, золото и горностай: король боится одного его языка. На жезле голова в короне, в руке зеркало, в котором видно правду.'
    def back(self, a, p): cape(a, p, 'wine', 18, 58, trim='gold')
    def body(self, a, p):
        motley(a, p, 'purp', 'gold', 11.8, 56, None, 7, 15); a.P('gold', 24, 38, 27, 34, 30, 38, 27, 42, vol=0); a.P('purp', 34, 38, 37, 34, 40, 38, 37, 42, vol=0); belt(a, 47, 12, 'gold', 'ruby', 4); furcollar(a, 'white', 15, 34, 4.4); [a.tone(K, 0, x, y) for x, y in ((21, 34), (26, 36), (36, 36), (41, 34))]; a.gem('ruby', 31, 38, 2.6)
    def head(self, a, p):
        face(a, p, 'paint', 'purp', evil=True); paint(a, p, None, None, 'purp'); a.S('ruby', 29, 29.4, 32, 30.6, 34, 30, 36, 30.4, 39, 28.4, 36, 33, 32, 33.4, vol=0, ink=False); p.mouth and a.l('white', 4, 1, 32, 31.4, 36, 31)
        cap(a, p, 'purp', 'gold', 1.02, 'jred', 'gold'); crown(a, 31.4, 19, .98, 'ruby')
    def offhand(self, a, p):
        with a.at(-1, -2, -8): a.L('gold', 2.4, 0, 2, 0, 9, vol=1); a.E('gold', 0, -6, 8, 9, vol=1); a.E('mirror', 0, -6, 5.6, 6.6, vol=2); a.l('white', 4, 1.6, -3, -4, 1, -10)
        self.palm(a)
    def weapon(self, a, p): a.L('gold', 3.2, 0, 10, 0, -16, vol=1); a.gem('ruby', 0, 11, 2); minihead(a, 0, -21, 1, 'purp', 'jred'); a.P('gold', -5, -25, -5, -31, -2, -28, 0, -32, 2, -28, 5, -31, 5, -25, vol=1)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2 and 2 <= p.f <= 7: q = p.off; a.P('mirror', q[0] + 3, q[1] - 12, q[0] + 3, q[1], q[0] + 34, q[1] + 9, q[0] + 34, q[1] - 19, vol=0, ink=False, lift=1) if p.f % 2 else burst(a, q[0], q[1] - 7, 15, 'mirror', 8, p.f * 11, 2)
        if p.cast != 1 and f >= 0:                              # усиления осыпаются: щит, корона, лист падают и трескаются
            burst(a, X, 26, 20 + f * 2, 'gold', 10, f * 8, 1.8, 3, .8)
            for i, x in enumerate((-15, 0, 15)):
                t = max(0, min(1, (f - i * .4) / 4)); y = 8 + 46 * t * t
                with a.at(X + x * (1 + .5 * t), y, 60 * t * (i - 1) + 20 * t): (a.P('blue', -5, -6, 5, -6, 4, 2, 0, 6, -4, 2, vol=1) if i == 0 else a.P('gold', -6, 4, -6, -5, -2, -1, 0, -6, 2, -1, 6, -5, 6, 4, vol=1) if i == 1 else a.S('lime', 0, 6, -4, 0, 0, -7, 4, 0, vol=1)); a.l(K, 0, 1, -2, -4, 1, 0, -1, 4)


def glove(a, r, mat, trim, ang=0):
    """огромная перчатка-кулак"""
    a.E(mat, 0, 0, r, r * .92, vol=3); a.S(mat, -r * .9, r * .1, -r * .4, -r * .5, 0, 0, -r * .3, r * .5, vol=1); a.l(mat, 1, 1.4, r * .1, -r * .5, r * .7, -r * .3)
    a.L(trim, 3, -r * .7, r * .85, r * .7, r * .85, vol=1)


def spring(a, x0, y0, x1, y1, w=3.4, mat='steel'):
    n = max(3, int(math.hypot(x1 - x0, y1 - y0) / 3)); L = math.hypot(x1 - x0, y1 - y0) or 1; u, v = -(y1 - y0) / L, (x1 - x0) / L; P = []
    for i in range(n + 1): t = i / n; s = (1 if i % 2 else -1) * w * (0 < i < n); P += [x0 + (x1 - x0) * t + u * s, y0 + (y1 - y0) * t + v * s]
    a.L(mat, 1.8, *P, vol=0)


class Zadira(Shut):
    id, name, tier, skill = 'shut_zadira', 'Задира', 3, 'Ответ на удар'; size = .97; c1, c2 = 'jred', 'white'; sleeve = 'white'; cuff = 'jred'; glove = 'jred'; kind = 'punch'; hand = (47, 38); off = (15, 38); wa = 0; reach = 13; smear = 'jred'; aw = 8; cast = dict(hand=(43, 26), wa=0, off=(17, 27), lean=-5, bob=1)
    look = 'Перчатки размером с тыкву, под глазом синяк, и он этим гордится. Ударьте его, он только этого и ждёт.'
    def body(self, a, p): torso(a, 'white', 12); [a.l('jred', 2, 2.4, 19 + abs(y - 40) * .2, y, 42 - abs(y - 40) * .2, y) for y in (35.6, 40, 44.4)]; skirt(a, p, 'jred', w=14, hem=54, trim='gold'); belt(a, 46.4, 12.4, 'gold', 'ruby', 5); ruff(a, 'jred', 'jyel', 'gold', 33.6, 7, 4.4)
    def head(self, a, p):
        a.S('ginger', 19, 30, 19, 17, 43, 17, 43, 27, vol=1); face(a, p, 'skin', 'ginger', evil=True); beard(a, 'ginger', 0); p.mouth and lip(a, p, 'skin'); a.E('purp', 37.4, 25.6, 3.4, 2.4, vol=0, ink=False, lift=1); p.blink or p.hurt or a.tone(K, 0, 37, 25, 38, 25); a.R('white', 31, 30.4, 5, 2, vol=0) if not p.mouth else None; a.tone(K, 0, 33, 31)
        cap(a, p, 'jred', 'white', .9, None, 'gold', 'gold')
    def offhand(self, a, p): glove(a, 8, 'jred', 'white')
    def fist(self, a, p): glove(a, 8.6, 'jred', 'white')
    def fx(self, a, p):
        f = p.f
        if 3 <= f <= 7:                                       # отбил и ответил перчаткой на пружине
            L = (14, 30, 34, 26, 14)[f - 3]; spring(a, 46, 34, 46 + L - 8, 34, 4)
            with a.at(48 + L, 34, 90): glove(a, 9, 'jred', 'gold')
            f in (4, 5) and burst(a, 52 + L, 34, 19, 'glow', 9, f * 13, 2)
        f <= 3 and [a.l('white', 4, 1.8, 58 - f * 3, y, 66 - f * 3, y + 2) for y in (24, 32, 40)]


def grin(a, p, x, y, w, h, n=5, open_=0):
    """зубастая улыбка до ушей"""
    a.S(K, x - w, y - h * .7, x, y, x + w, y - h * .7, x + w * .7, y + h * .6 + open_, x, y + h + open_, x - w * .7, y + h * .6 + open_, vol=0, ink=False)
    for i in range(n): u = (i - (n - 1) / 2) / ((n - 1) / 2) * w * .74; e = h * .34 * abs(u / w); a.P('white', x + u - w / n * .8, y - e, x + u + w / n * .8, y - e, x + u, y + h * .66 - e, vol=0, ink=False); a.P('white', x + u - w / n * .8, y + h * .9 + open_ - e * 1.6, x + u + w / n * .8, y + h * .9 + open_ - e * 1.6, x + u, y + h * .4 + open_ - e, vol=0, ink=False)


class Zuboskal(Shut):
    id, name, tier, skill = 'shut_zuboskal', 'Зубоскал', 4, 'Злая шутка'; size = 0.96; c1, c2 = 'dusk', 'slime'; sleeve = 'dusk'; cuff = 'slime'; glove = 'jred'; kind = 'punch'; hand = (47, 38); off = (15, 38); wa = 0; reach = 14; smear = 'slime'; aw = 8.4; cast = dict(hand=(49, 30), wa=0, off=(11, 30), lean=7, bob=2)
    look = 'Улыбка от уха до уха, и зубов в ней больше, чем нужно. На кулаках зубастые капканы-челюсти. После его шутки враг стоит и не знает, смеяться или бежать.'
    def back(self, a, p): s = p.sway; a.P('dusk', 17, 34, 44, 34, 49 + s, 52, 44 + s, 50, 41 + s, 59, 35 + s, 52, 30 + s, 60, 24 + s, 52, 19 + s, 59, 16 + s, 50, 11 + s, 53, vol=3)
    def body(self, a, p): motley(a, p, 'dusk', 'slime', 12, 56, None, 8, 15); belt(a, 46.6, 12.4, 'jred', 'gold', 4); ruff(a, 'slime', 'dusk', 'gold', 33.4, 9, 7, 15); [a.P('white', x - 1.4, 41, x + 1.4, 41, x, 45, vol=0) for x in (24, 27.6, 34, 37.6)]
    def head(self, a, p):
        face(a, p, 'paint', 'dusk', evil=True, glow='slime'); a.P('dusk', 27, 19, 30, 19, 28.4, 12, vol=0, ink=False); o = 2.4 if p.mouth or p.pose == 'skill' and p.k > .4 else 0; grin(a, p, 32.4, 28.4, 10, 4.6, 6, o); cap(a, p, 'dusk', 'slime', 1.04, 'jred', 'gold')
    def jawfist(self, a, k):
        for z in (-1, 1): a.S('jred', -8, z * 1, -5, z * 7, 4, z * 8, 8, z * 3, 5, z * 1.4, vol=2); [a.P('white', x - 1.5, z * 2.4, x + 1.5, z * 2.4, x, -z * 1.4, vol=0) for x in (-5, -1.6, 1.8, 5)]
        a.E('white', -2, -8, 2.4, 2.4, vol=0); a.tone(K, 0, -2, -8)
    def offhand(self, a, p): self.jawfist(a, -1)
    def fist(self, a, p): self.jawfist(a, 1)
    def fx(self, a, p):
        f = p.f
        if f >= 1: q = min(1, f / 3) * (1 if f < 8 else .6); grin(a, p, 31, -10 - 2 * math.sin(f), 21 * q, 8 * q, 7, 4 * (f % 2) * q); [a.S('slime', 31 + k * 14 * q - 4 * q, -20 * q - 4, 31 + k * 14 * q + 4 * q, -23 * q - 4 + (k < 0) * -2, 31 + k * 13 * q, -16 * q - 3, vol=0) for k in (-1, 1)]
        3 <= f <= 7 and [ha(a, 31 + k * (28 + f), 24 - f * 2 + (k > 0) * 7, 1, 'slime') for k in (-1, 1)]


# ================================================================== голоса и куклы
class Peresmeshnik(Shut):
    id, name, tier, skill = 'shut_peresmeshnik', 'Пересмешник', 2, 'Передразнить'; far = (2,); size = .95; c1, c2 = 'emer', 'jblu'; sleeve = 'emer'; cuff = 'jyel'; glove = 'jyel'; wlen = 20; smear = 'emer'; cast = dict(hand=(50, 28), wa=30, off=(9, 26), lean=-2, bob=-1)
    look = 'Плащ из перьев, маска с клювом, на плече попугай, который перенял у хозяина все дурные привычки. Повторит всё, что увидит, только обиднее.'
    def back(self, a, p):
        s = p.sway * 1.2
        for i, m in enumerate(('jblu', 'emer', 'jgre', 'emer', 'jblu')): x = 14 + i * 8; a.S(m, x - 1, 36, x + 7, 36, x + 7 + (i - 2) * 1.4 + s, 54, x + 3 + (i - 2) * 2 + s, 60, x - 1 + (i - 2) * 1.4 + s, 54, vol=2)
    def body(self, a, p): torso(a, 'emer', 11); [a.S(m, x - 3, y, x + 3, y, x + 2, y + 5, x, y + 7, x - 2, y + 5, vol=1) for y, xs, m in ((43, (23, 30, 37), 'jblu'), (39, (26, 34), 'jgre'), (35, (22, 30, 38), 'emer')) for x in xs]; skirt(a, p, 'jblu', w=13, hem=54); belt(a, 47, 11, 'jyel', 'ruby')
    def head(self, a, p):
        a.S('emer', 16, 34, 16, 18, 22, 9, 32, 6, 42, 10, 46, 20, 44, 33, 38, 37, 22, 37, vol=3); a.S('skin', 24, 28, 38, 28, 38, 33, 32, 35, 26, 33, vol=1); p.mouth and a.flat('ruby', 0, 29, 31, 34, 31, 33, 34, 30, 34)
        for ex in (26.6, 36.6): a.E('white', ex, 21.4, 3.6, 3.6, vol=1); p.blink or p.hurt or a.E(K, ex + .8, 21.6, 1.5, 1.7, vol=0, ink=False); (p.blink or p.hurt) and a.l(K, 0, 1.3, ex - 2, 21.6, ex + 2, 21.6)
        a.S('jyel', 29, 22, 35, 21, 40, 25, 41, 31, 36, 28, 30, 28, vol=2); [a.S(m, 28 + i * 2, 9, 24 + i * 5 + p.sway, -1 - (i == 1) * 3, 28 + i * 5 + p.sway, -2 - (i == 1) * 3, 32 + i * 2, 9, vol=1) for i, m in enumerate(('jred', 'jyel', 'jblu'))]
        x, y = 9, 25 + .6 * p.sway; a.S('jred', x - 4, y - 5, x, y - 9, x + 4, y - 7, x + 4, y + 1, x + 1, y + 7, x - 5, y + 9, x - 4, y + 2, vol=2); a.S('jblu', x - 4, y - 2, x, y - 1, x - 2, y + 5, x - 5, y + 6, vol=1); a.P('jyel', x + 3, y - 6, x + 7, y - 4, x + 3, y - 2, vol=0); a.tone('white', 4, x + 1, y - 6); a.tone(K, 0, x + 2, y - 6)
    def weapon(self, a, p): a.L('wood', 2.8, 0, 8, 0, -11, vol=1); a.E('jyel', 0, -16, 6, 5, vol=2); a.l('jred', 2, 1.8, -5, -16, 5, -16); [a.S('jred', -1.6 + k * 3, -20, k * 6 - 1, -27, k * 6 + 2, -26, 1.6 + k * 3, -20, vol=1) for k in (-1, 0, 1)]
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2: bubble(a, 40, -9, 15, 9, 1); [a.l('emer', 1, 2, 40 + i * 7 - 9, -9 - h, 40 + i * 7 - 9, -9 + h) for i, h in enumerate(((3, 6, 4), (5, 3, 6))[p.f % 2])]
        if p.cast != 1 and f >= 0: [ring(a, X, 32, 7 + (f * 5 + i * 9) % 27, 7 + (f * 5 + i * 9) % 27, ('emer', 'jblu', 'jyel')[i], 3, 2.4) for i in range(3)]; burst(a, X, 32, 13, 'jyel', 6, f * 20, 2)


def doll(a, p, s, m1, m2, jaw=0, hat='jred', strings=0):
    """кукла: деревянная голова, челюсть ходит, руки на шарнирах"""
    with a.at(0, 0, 0, s):
        w = p.sway; a.L('wood', 2.4, -3, 5, -5 + w, 13, vol=0); a.L('wood', 2.4, 3, 5, 5 + w, 13, vol=0); a.R(K, -7.4 + w, 12, 4, 2.6, vol=0); a.R(K, 3.4 + w, 12, 4, 2.6, vol=0); a.L('wood', 2.2, -5, -5, -10 - w, 1, vol=0); a.L('wood', 2.2, 5, -5, 10 - w, 1, vol=0)
        a.S(m1, -5, -7, 5, -7, 6, 6, -6, 6, vol=2); a.S(m2, 0, -7, 5, -7, 6, 6, 0, 6, vol=1, ink=False); a.P('ruby', -3, -7, 0, -5.6, 3, -7, 3, -3.6, 0, -5, -3, -3.6, vol=0)
        a.S('cream', -6, -13, -5, -19, 0, -21, 5, -19, 6, -13, 4, -8.6, -4, -8.6, vol=2); a.l('wood', 1, 1, -3, -12, -3, -8 + jaw * 2); a.l('wood', 1, 1, 3, -12, 3, -8 + jaw * 2); jaw and a.R('ruby', -2.6, -11.6, 5.4, 1 + 2 * jaw, vol=0, ink=False); [a.tone(K, 0, x, -16, x, -15) for x in (-3, 2)]; a.E('ruby', 0, -13.4, 1.2, 1.2, vol=0, ink=False)
        a.S(hat, -6, -18, -4, -23, 4, -23, 6, -18, 0, -19.6, vol=1)


class Chrevoveshchatel(Shut):
    id, name, tier, skill = 'shut_chrevoveshchatel', 'Чревовещатель', 3, 'Ложный приказ'; far = (2,); size = .97; sleeve = 'navy'; cuff = 'white'; glove = 'white'; wlen = 20; swidth = 12; hand = (48, 40); wa = 0; smear = 'jblu'; aw = 8; cast = dict(hand=(50, 34), wa=0, off=(19, 38), lean=-2, bob=0)
    look = 'Безупречный фрак, губы неподвижны. Говорит деревянная кукла на руке, и говорит голосом вашего командира.'
    def legs(self, a, p): legs(a, p, 'navy', 'black', wide=5.6, w=6.4)
    def back(self, a, p): s = p.sway; [a.S('navy', 30 + k * 2, 42, 30 + k * 12, 42, 30 + k * 13 + s, 55, 30 + k * 8 + s, 60, 30 + k * 4 + s, 54, vol=2) for k in (-1, 1)]
    def body(self, a, p): torso(a, 'navy', 11.4); a.P('white', 26, 32, 36, 32, 34, 46, 31, 48, 28, 46, vol=1); a.P('jred', 25, 32.4, 30.6, 35, 25, 38, vol=1); a.P('jred', 37, 32.4, 31.4, 35, 37, 38, vol=1); [a.tone(K, 0, 31, y) for y in (39, 42, 45)]; a.L('silver', 1.4, 34, 44, 39, 45, vol=0); a.S('navy', 22, 33, 26, 32, 28, 44, 24, 46, vol=1); a.S('navy', 36, 32, 40, 33, 38, 46, 34, 44, vol=1)
    def head(self, a, p):
        a.S('coal', 19, 30, 19, 15, 25, 9, 37, 9, 43, 15, 43, 27, 40, 18, 24, 20, vol=2); q = p.mouth; p.mouth = 0; face(a, p, 'skin', 'coal', evil=True, smile=0); p.mouth = q; a.S('coal', 20, 21, 21, 11, 30, 7, 41, 11, 42.6, 19, 34, 14, 26, 17, vol=2); a.l('coal', 4, 1.4, 26, 11, 36, 10.6); a.l('coal', 1, 1.6, 30, 28.6, 33, 28, 36, 28.6); ring(a, 37.4, 23.8, 3.2, 3.2, 'gold', 2, 1.3)
        tophat(a, 31, 12, 'navy', 'jred', 11, 8, 13, 0)
    def weapon(self, a, p): doll(a, p, .92, 'jred', 'jyel', 1 if p.mouth or p.pose == 'skill' and p.f % 2 else 0, 'jgre')
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2 and 1 <= p.f <= 8: bubble(a, 48, -8, 17, 10, 1); a.P('ruby', 39, -11, 48, -11, 48, -15, 57, -8, 48, -1, 48, -5, 39, -5, vol=0, ink=False)
        if p.cast != 1 and f >= 0:                              # цель слышит приказ и делает шаг
            burst(a, X, 8, 11, 'jyel', 7, f * 9, 2); [a.S('jblu', X - 14 + i * 15, 60 + (i % 2) * 5, X - 9 + i * 15, 57 + (i % 2) * 5, X - 4 + i * 15, 59 + (i % 2) * 5, X - 6 + i * 15, 63 + (i % 2) * 5, vol=1, lift=1) for i in range(3) if f > i]; a.P('jyel', X + 24, 54, X + 33, 61, X + 24, 68, X + 27, 61, vol=1)


class Kukolnik(Shut):
    id, name, tier, skill = 'shut_kukolnik', 'Кукольник', 4, 'Марионетка'; far = (2,); size = .96; sleeve = 'wine'; cuff = 'gold'; glove = 'white'; wlen = 22; swidth = 12; hand = (51, 27); wa = 180; off = (10, 34); smear = 'jred'; aw = 8; cast = dict(hand=(52, 18), wa=180, off=(12, 18), lean=-2, bob=-2)
    look = 'Бархатный плащ, белая фарфоровая маска с трещиной. С пальцев тянутся нити: на одних пляшет кукла, на других скоро запляшете вы.'
    def back(self, a, p): cape(a, p, 'wine', 20, 59, trim='gold'); [a.S('wine', 31 + k * 6, 36, 31 + k * 16, 33, 31 + k * 19, 20, 31 + k * 14, 13, 31 + k * 11, 22, vol=2) for k in (-1, 1)]
    def legs(self, a, p): legs(a, p, 'black', 'black', wide=5.4, w=6)
    def body(self, a, p): torso(a, 'black', 11.6); skirt(a, p, 'black', w=14, hem=58, trim='gold'); a.P('wine', 27, 33, 35, 33, 34, 55, 31, 58, 28, 55, vol=2); [a.gem('gold', 31, y, 1.4) for y in (38, 42, 51)]; belt(a, 46.6, 12, 'gold', 'ruby'); pads(a, 'wine', 'gold', 1.1); a.P('white', 28, 33, 34, 33, 36, 39, 31, 37, 26, 39, vol=1)
    def head(self, a, p):
        a.S('black', 18, 34, 17, 16, 24, 7, 38, 7, 45, 16, 44, 34, 39, 37, 23, 37, vol=3); a.S('paint', 21, 18, 31, 14.6, 41, 18, 42, 26, 38, 33, 32, 36, 26, 33, 21, 26, vol=2); a.l(K, 0, 1, 36, 15, 34, 19, 37, 21, 36, 23.4)
        for ex in (26.4, 36.4): a.S(K, ex - 2.6, 23.6, ex, 21, ex + 2.8, 23.4, ex, 25.6, vol=0, ink=False); p.blink or p.hurt or a.E('jred', ex + .3, 23.4, 1.2, 1.2, vol=0, ink=False, lift=1)
        a.P('jred', 26, 26.6, 27.4, 26.6, 26.6, 31, vol=0, ink=False); a.l('jred', 1, 1.8, 29, 30, 32, 31.4, 36, 29.4); p.mouth and a.E(K, 32.6, 31, 2.2, 1.8, vol=0, ink=False); tophat(a, 31, 12, 'black', 'jred', 14, 8, 11, -3, 'ruby')
    def offhand(self, a, p): a.L('gold', 2.4, -5, -3, 5, -3, vol=1); a.L('gold', 2, 0, -6, 0, 0, vol=1); [a.l('white', 3, 1, x, -2, x * 1.1 + p.sway * .5, 14) for x in (-5, 0, 5)]; self.palm(a)
    def weapon(self, a, p):
        a.L('gold', 2.6, -7, 1, 7, 1, vol=1); a.L('gold', 2.2, 0, 4, 0, -3, vol=1); [a.l('white', 4, 1, x, 0, x * .8, -10) for x in (-7, 0, 7)]
        with a.at(0, -10, 180), a.at(0, 13): doll(a, p, .72, 'jblu', 'jyel', p.mouth, 'jgre')
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3; s = 3 * math.sin(p.f * 2)
        if p.cast != 2 and 2 <= p.f <= 7: burst(a, *p.hand, 13, 'gold', 8, p.f * 10, 1.6); burst(a, *p.off, 13, 'gold', 8, p.f * 10, 1.6)
        if p.cast != 1 and f >= 0:
            q = min(1, (f + 1) / 2); a.L('gold', 3.4, X - 16, -14 + s, X + 16, -14 - s, vol=1); a.L('gold', 3, X, -20, X, -8, vol=1); [a.l('white', 4, 1.4, X + x, -13 - s * x / 16, X + x * 1.05 + s * .4, -13 + (y + 13) * q) for x, y in ((-15, 34), (-8, 56), (0, 12), (8, 56), (15, 34))]; q == 1 and [ring(a, X + x * 1.05 + s * .4, y, 2.8, 2.4, 'gold', 3, 1.6) for x, y in ((-15, 34), (-8, 56), (8, 56), (15, 34))]


# ================================================================== фокусы
class Fokusnik(Shut):
    id, name, tier, skill = 'shut_fokusnik', 'Фокусник', 1, 'Подмена'; far = (2,); size = 0.9; sleeve = 'jblu'; cuff = 'white'; glove = 'white'; wlen = 17; swidth = 5; smear = 'jyel'; offfree = True; cast = dict(hand=(47, 24), wa=-10, off=(12, 26), lean=-2, bob=-1)
    look = 'Цилиндр не по размеру, из него торчат кроличьи уши. Фокус пока один, зато какой: раз, и он уже стоит на вашем месте.'
    def legs(self, a, p): legs(a, p, 'black', 'black', wide=5.4, w=5.6)
    def back(self, a, p): cape(a, p, 'jblu', 14, 54)
    def body(self, a, p): torso(a, 'jblu', 10.6); a.P('white', 27, 32, 35, 32, 34, 46, 28, 46, vol=1); a.P('jred', 26, 33, 31, 35, 26, 37.4, vol=0); a.P('jred', 36, 33, 31, 35, 36, 37.4, vol=0); belt(a, 46, 10.6, 'jred', 'gold'); [a.star(x, 41, 'jyel', 1) for x in (23, 38)]
    def head(self, a, p): a.S('blond', 20, 30, 20, 18, 42, 18, 42, 27, vol=1); face(a, p, 'skin', 'blond'); [a.S('white', 30 + k * 4 - 2, 3, 30 + k * 5 - 2 + p.sway * .6, -8, 30 + k * 5 + 2 + p.sway * .6, -8, 30 + k * 4 + 2, 3, vol=1) for k in (-1, 1)]; [a.l('pink', 3, 1.4, 30 + k * 4, 1, 30 + k * 5 + p.sway * .6, -5) for k in (-1, 1)]; tophat(a, 31, 17, 'black', 'jred', 14, 9, 14, 3)
    def weapon(self, a, p): a.L('black', 3, 0, 6, 0, -15, vol=1); a.L('white', 3, 0, -13, 0, -17, vol=0); a.star(0, -20, 'glow', 2 if p.pose == 'idle' and p.f % 2 or p.pose == 'skill' else 1)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 2
        for x, c in ((31, 2), (X, 1)):
            if p.cast == c or f < 0: continue
            puffs(a, x, 34, f, 'lilac', 9, 22); [a.star(x + 20 * math.sin(i * 2.1 + f), 34 + 19 * math.cos(i * 2.1 + f), 'glow', 1 + i % 2) for i in range(5)]; m = 1 if x == 31 else -1; a.S('jyel', x - 14, -4 - m * 3, x + 6, -7 - m * 3, x + 6, -12 - m * 3, x + 16, -3 - m * 3, x + 6, 5 - m * 3, x + 6, 0 - m * 3, x - 14, 1 - m * 3, vol=1) if m > 0 else a.S('jyel', x + 14, -1, x - 6, -4, x - 6, -9, x - 16, 0, x - 6, 8, x - 6, 3, x + 14, 4, vol=1)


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


class Illyuzionist(Shut):
    id, name, tier, skill = 'shut_illyuzionist', 'Иллюзионист', 2, 'Двойник'; size = .95; sleeve = 'dusk'; cuff = 'mirror'; glove = 'white'; wlen = 22; smear = 'lilac'; aw = 8; cast = dict(hand=(50, 25), wa=0, off=(8, 25), lean=0, bob=-1); tw = 'lilac'; two = (34,)
    look = 'Чалма с камнем, мантия цвета сумерек, посох с зеркалом. Посмотрели на него раз, их один. Посмотрели снова, их двое.'
    def legs(self, a, p): legs(a, p, 'dusk', 'purp', wide=5.4, w=6)
    def body(self, a, p): torso(a, 'dusk', 11); skirt(a, p, 'dusk', w=14.6, hem=58, trim='lilac'); a.P('purp', 27, 32, 36, 32, 34, 54, 31, 57, 28, 54, vol=2); [a.star(x, y, 'mirror', 1) for x, y in ((22, 51), (39, 53), (24, 40), (38, 41))]; belt(a, 46, 11.4, 'jyel', 'aqua')
    def head(self, a, p):
        a.S('coal', 20, 30, 20, 18, 42, 18, 42, 27, vol=1); face(a, p, 'tan', 'coal', evil=True, glow='lilac'); a.S('coal', 26, 28.4, 31, 30, 34, 29.4, 39, 28, 41, 25, 39.6, 31, 34, 31.6, 28, 32, 24.6, 29.4, vol=0, ink=False); a.P('coal', 30, 33, 36, 33, 33, 39, vol=1)
        a.S('purp', 16, 20, 18, 9, 27, 3, 38, 4, 46, 11, 45, 20, 38, 16, 25, 17, vol=4); a.l('lilac', 3, 1.8, 19, 15, 29, 8, 40, 6); a.l('dusk', 2, 1.8, 24, 17, 34, 11, 44, 11); a.gem('aqua', 32, 13, 2.8); feather(a, 33, 10, 62, 'white', .62, p.sway)
    def weapon(self, a, p): a.L('dgold', 2.8, 0, 14, 0, -14, vol=1); a.E('dgold', 0, -21, 7.4, 8, vol=1); a.E('mirror', 0, -21, 5, 5.6, vol=2); a.l('white', 4, 1.4, -2.6, -19, 1, -25)
    def fx(self, a, p):
        q = p.k; f = p.f; a.use('fxback')
        if f >= 2: [twin(a, self, 30 + x * q, 60, self.tw, p) for x in self.two]
        a.use('fx'); [ring(a, 31 + x * q, 60, 15, 4.6, self.tw, 3, 1.8) for x in self.two]; f <= 4 and puffs(a, 31, 40, f, self.tw, 7, 24)


class Fantom(Illyuzionist):
    id, name, tier, skill = 'shut_fantom', 'Фантом', 3, 'Два двойника'; size = .97; sleeve = 'black'; cuff = 'white'; glove = 'white'; kind = 'thrust'; wlen = 24; swidth = 5; hand = (48, 42); wa = 24; smear = 'mist'; tw = 'mist'; two = (-36, 36); cast = dict(hand=(47, 28), wa=-14, off=(10, 28), lean=0, bob=-1)
    look = 'Чёрная шляпа, белая полумаска, плащ с кровавым подбоем и трость с клинком внутри. Бьёте его, а рассыпается туман.'
    def back(self, a, p): cape(a, p, 'jred', 19, 58); s = p.sway * 1.6; a.S('black', 17, 33, 23, 32, 19 + s, 48, 14 + s * 1.4, 59, 9 + s * 1.4, 57, 12 + s, 46, vol=2); a.S('black', 38, 32, 44, 33, 48 + s, 46, 51 + s * 1.4, 57, 45 + s * 1.4, 59, 41 + s, 48, vol=2)
    def legs(self, a, p): legs(a, p, 'black', 'black', wide=5.4, w=6)
    def body(self, a, p): torso(a, 'black', 11.2); a.P('white', 26, 32, 36, 32, 34, 45, 31, 47, 28, 45, vol=1); a.S('white', 28, 33, 34, 33, 36, 39, 33, 41, 31, 38, 29, 41, 26, 39, vol=1); a.gem('ruby', 31, 35, 1.8); belt(a, 46.4, 11, 'jred', 'silver'); a.S('black', 17, 35, 24, 31, 29, 34, 22, 40, vol=1); a.S('black', 45, 35, 38, 31, 33, 34, 40, 40, vol=1)
    def head(self, a, p):
        a.S('coal', 19, 30, 19, 17, 43, 17, 43, 28, vol=1); face(a, p, 'skin', 'coal', evil=True); a.S('white', 31, 18, 42, 18, 43, 25, 40, 29, 35, 27.4, 32, 28, vol=1); p.blink or p.hurt or (a.S(K, 34.4, 23.6, 37, 21.4, 40, 23, 37.4, 25, vol=0, ink=False), a.tone('aqua', 3, 37, 23)); a.S('coal', 26, 28.8, 30, 28.6, 33.4, 29.4, 37, 28.8, 40.4, 28.4, 38.6, 31.2, 33.4, 30.8, 28.6, 31.8, 25, 30.4, vol=0, ink=False); a.P('coal', 29.6, 33, 36.4, 33, 33, 39.4, vol=1); a.S('coal', 18, 19, 21, 14, 30, 14, 26, 19, 22, 22, vol=1)
        tophat(a, 31, 15, 'black', 'jred', 13, 9, 17, -5)
    def weapon(self, a, p): a.E('silver', 0, 7, 2.8, 2.8, vol=1); a.L('black', 3.2, 0, 5, 0, -6, vol=1); a.L('silver', 2.2, -2.4, -6, 2.4, -6, vol=0); a.P('steel', -1.6, -7, 1.6, -7, 1, -26, 0, -31, -1, -26, vol=1)


class MasterMirazhey(Illyuzionist):
    id, name, tier, skill = 'shut_master_mirazhey', 'Мастер миражей', 4, 'Мираж'; size = .98; sleeve = 'white'; cuff = 'gold'; glove = 'gold'; wlen = 25; smear = 'mirror'; tw = 'mirror'; two = (-40, -20, 20, 40); hand = (51, 42); off = (11, 42); cast = dict(hand=(51, 22), wa=0, off=(9, 22), lean=0, bob=-3)
    look = 'Белая мантия с осколками зеркал, вокруг головы кружат призмы. Где он прошёл, там у каждого бойца появляется двойник, и сам он не всегда помнит, кто настоящий.'
    def back(self, a, p): cape(a, p, 'mirror', 20, 60, trim='gold')
    def body(self, a, p):
        torso(a, 'white', 12); skirt(a, p, 'white', w=16, hem=60, trim='gold'); s = p.sway
        for x, y, q in ((23, 40, 10), (38, 41, -12), (21, 53, -8), (30, 55, 6), (40, 53, 14), (31, 48, 0)):
            with a.at(x + s * (y > 47), y, q): a.P('mirror', 0, -4, 3, 0, 0, 4, -3, 0, vol=1); a.tone('white', 4, -1, -1)
        belt(a, 46, 12, 'gold', 'aqua', 4); pads(a, 'gold', 'white', 1.2); a.P('gold', 25, 32, 37, 32, 31, 40, vol=1); a.gem('aqua', 31, 34.6, 2.4)
    def head(self, a, p):
        a.S('silver', 17, 36, 16, 18, 24, 9, 38, 9, 46, 18, 45, 36, 40, 26, 23, 27, vol=2); face(a, p, 'paint', 'silver', evil=True, glow='aqua'); a.P('gold', 19, 19, 19, 13, 25, 15, 31, 5, 37, 15, 43, 13, 43, 19, 31, 17, vol=2); a.P('mirror', 31, 1, 35, 9, 31, 15, 27, 9, vol=2); a.tone('white', 4, 30, 6)
        for i in range(3): t = p.t * 360 + i * 120; u, v = d(t); a.P('mirror', 31 + u * 24, 6 + v * 5 - 3.4, 33 + u * 24, 6 + v * 5, 31 + u * 24, 6 + v * 5 + 3.4, 29 + u * 24, 6 + v * 5, vol=1)
    def weapon(self, a, p):
        a.L('gold', 3, 0, 16, 0, -12, vol=1); a.S('gold', -2, -12, -8, -18, -6, -27, -4, -20, 0, -15, 4, -20, 6, -27, 8, -18, 2, -12, vol=1); a.P('mirror', 0, -33, 4.6, -24, 0, -17, -4.6, -24, vol=2); [a.l(m, 3, 1.3, 2, -25, 9, -29 + i * 3) for i, m in enumerate(('jred', 'jyel', 'jgre', 'jblu'))]


def cup(a, x, y, s=1, mat='jred', trim='gold', q=0):
    with a.at(x, y, q, s): a.P(mat, -4.6, -10, 4.6, -10, 7, 3, -7, 3, vol=2); a.L(trim, 2.2, -7, 3, 7, 3, vol=1); a.E(mat, 0, -10, 4.6, 1.6, vol=0, lift=1); a.l(trim, 3, 1.2, -5.6, -5, 5.6, -5)


class Naperstochnik(Shut):
    id, name, tier, skill = 'shut_naperstochnik', 'Напёрсточник', 3, 'Кручу-верчу'; size = .97; sleeve = 'cream'; cuff = 'jgre'; glove = 'skin'; wlen = 20; swidth = 12; smear = 'jred'; aw = 8; cast = dict(hand=(46, 32), wa=30, off=(14, 32), lean=4, bob=1)
    look = 'Кепка набекрень, жилетка в клетку, на груди лоток с тремя напёрстками. Угадайте, под каким из них сейчас ваш рыцарь?'
    def legs(self, a, p): legs(a, p, 'brown', 'black', wide=5.8, w=7)
    def body(self, a, p):
        torso(a, 'cream', 11.6); a.S('jgre', 20, 34, 27, 32, 29, 47, 20, 47, vol=2); a.S('jgre', 41, 34, 35, 32, 33, 47, 41, 47, vol=2); [a.l('jyel', 2, 1, x, 35, x, 46) for x in (23, 38)]; [a.l('jyel', 2, 1, 20, y, 28, y) for y in (38, 42)]; [a.l('jyel', 2, 1, 34, y, 41, y) for y in (38, 42)]; scarf(a, 'jred', 32.6)
        a.l('leath', 1, 2, 22, 34, 18, 48); a.l('leath', 1, 2, 40, 34, 44, 48); a.P('wood', 14, 49, 47, 49, 45, 54, 16, 54, vol=1); t = p.t * 6.28 if p.pose == 'idle' else 0
        for i, x in enumerate((21, 30.6, 40)): cup(a, x, 47 - (max(0, math.sin(t + i * 2.1)) * 3 if p.pose == 'idle' else 0), .62, 'jred')
    def head(self, a, p): a.S('coal', 19, 30, 19, 17, 43, 17, 43, 28, vol=1); face(a, p, 'skin', 'coal', wink=p.t > .55 and p.pose == 'idle'); a.S('coal', 25.4, 29.4, 29.6, 28, 33.4, 28.6, 37, 27.8, 41, 28.8, 37, 30.6, 33.4, 30, 29.6, 31, vol=0, ink=False); a.P('coal', 29.6, 33, 36.4, 33, 33.2, 39.4, vol=1); [a.l('coal', 1, 1, x, 31, x + 1, 32) for x in (25, 39)]; a.L('wood', 1.6, 36, 31, 43, 29, vol=0); a.S('jgre', 16, 18, 19, 9, 30, 5, 42, 8, 45, 16, 31, 14, vol=3); a.S('jgre', 28, 15, 42, 14, 51, 18, 46, 20.6, 32, 18.4, vol=1); a.l('jyel', 2, 1.2, 24, 8, 27, 15); a.l('jyel', 2, 1.2, 36, 7, 36, 14); a.E('jyel', 31, 5, 1.8, 1.4, vol=0)
    def weapon(self, a, p): a.L('wood', 3, 0, 8, 0, -8, vol=1); cup(a, 0, -14, 1.05, 'jred')
    def fx(self, a, p):
        f = p.f
        for i in range(3):                                   # три больших напёрстка меняются местами
            w = f * 1.05 + i * 2.094; x = 31 + 27 * math.sin(w); y = 62 + 5 * math.cos(w); a.use('fxback' if math.cos(w) < 0 else 'fx'); cup(a, x, y, 1.15 * min(1, (f + 1) / 2), ('jred', 'jblu', 'jgre')[i]); a.l('white', 4, 1.6, x - 10 * math.cos(w), y + 6, x - 18 * math.cos(w), y + 7)
        a.use('fx'); f >= 7 and burst(a, 31, 30, 32, 'glow', 10, f * 10, 1.8)


# ================================================================== жонглёры и огонь
class Zhonglyor(Shut):
    id, name, tier, skill = 'shut_zhonglyor', 'Жонглёр', 2, 'Бросок ножа'; kind = 'throw'; sk = 'shot'; land = 7; far = (2,); size = .94; alen = 16; muzzle = 2; c1, c2 = 'jblu', 'jyel'; sleeve = 'jblu'; cuff = 'jyel'; glove = 'skin'; smear = 'white'; hand = (47, 34); wa = 10; off = (14, 34); offfree = True
    look = 'Полосатое трико, над головой летают мячи и ножи. Мячи ловит всегда, а ножи куда надо.'
    grip = 'jred'; steel = 'steel'
    def body(self, a, p): motley(a, p, 'jblu', 'jyel', 10.8, 54, None, 6, 12); belt(a, 46, 11, 'jred', 'gold'); a.l('leath', 1, 3, 21, 36, 40, 47); [a.P('steel', x, y, x + 2, y - 5, x + 3.4, y + 1, vol=0) for x, y in ((25, 39), (30, 42), (35, 44.6))]; ruff(a, 'jyel', 'white', None, 33.4, 7, 4)
    def head(self, a, p): a.S('hair', 19, 30, 19, 17, 43, 17, 43, 27, vol=1); face(a, p, 'skin', 'hair'); paint(a, p, None, 'pink'); a.S('jred', 18, 19, 21, 9, 31, 5, 41, 9, 44, 18, 31, 15, vol=3); a.S('jyel', 17, 21, 30, 15.6, 45, 18, 45, 21, 31, 19, 18, 23.6, vol=1); a.E('white', 31, 4.6, 3, 3, vol=1)
    def aura(self, a, p):
        if p.pose in ('idle', 'walk'): a.use('fxfront'); orbiting(a, p, 0, lambda x, y, i, q: a.E(('jred', 'jyel', 'jgre')[i], x, y, 2.8, 2.8, vol=1), 3, 24, 13, 31, 12); a.use('fxback')
    def weapon(self, a, p): knife(a, -15, 19, self.steel, self.grip)
    def arrow(self, a, y0, y1=None): knife(a, y0, self.alen, self.steel, self.grip)
    def fx(self, a, p):
        send(a, p, self, lambda a, y: knife(a, y, 20, self.steel, self.grip, 3), 20); X = bows.tx(self); f = p.f - 7
        if p.cast != 1 and f >= 0: burst(a, X, 34, (14, 21, 26)[f], 'white', 8, f * 11, (3, 2, 1)[f])


class ZhonglyorKlinkov(Zhonglyor):
    id, name, tier, skill = 'shut_zhonglyor_klinkov', 'Жонглёр клинков', 3, 'Веер ножей'; size = .97; c1, c2 = 'wine', 'silver'; sleeve = 'wine'; cuff = 'steel'; glove = 'leath'; grip = 'purp'; aw = 8; alen = 18
    look = 'Перевязи с ножами крест-накрест, повязка на глазах: так честнее. Три клинка в воздухе, и у каждого уже есть адресат.'
    def body(self, a, p):
        motley(a, p, 'wine', 'black', 11.4, 55, None, 7, 13.6); [a.l('leath', 1, 3.6, x, 35, z, 47) for x, z in ((21, 39), (40, 22))]; [a.P('steel', x - 1, y + 2, x, y - 4, x + 2, y + 2, vol=0) for x, y in ((24, 38), (29, 42), (34, 45), (37, 38), (32, 38))]; belt(a, 47, 12, 'black', 'silver', 4); pads(a, 'silver', 'gold', 1); [a.P('steel', x, 51, x + 2, 58, x + 4, 51, vol=1) for x in (20, 37)]
    def head(self, a, p): a.S('coal', 18, 31, 18, 15, 25, 8, 38, 8, 44, 15, 43, 28, 40, 19, 24, 20, vol=2); face(a, p, 'skin', 'coal'); a.S('purp', 20, 20.6, 31, 18.6, 43, 20, 42.6, 26, 32, 27, 21, 27, vol=2); a.S('purp', 21, 23, 13, 24 + p.sway, 7, 30 + p.sway * 1.4, 13, 29 + p.sway, 20, 27, vol=1); a.l('white', 4, 1.4, 34, 21, 38, 25); a.l('white', 4, 1.4, 38, 21, 34, 25); a.S('coal', 20, 19, 22, 9, 31, 5, 41, 9, 43, 18, 36, 13, 29, 17, vol=2)
    def aura(self, a, p):
        if p.pose in ('idle', 'walk'):
            a.use('fxfront')
            def k(x, y, i, q):
                with a.at(x, y, q * 2, .74): knife(a, -8, 16, 'steel', ('jred', 'jyel', 'jblu')[i])
            orbiting(a, p, 0, k, 3, 25, 14, 31, 10); a.use('fxback')
    def fx(self, a, p):
        def three(a, y):
            for k in (-1, 0, 1):
                with a.at(k * 7, abs(k) * 4, k * 6): knife(a, y, 20, 'steel', ('jred', 'jyel', 'jblu')[k + 1], 3)
        send(a, p, self, three, 24); X = bows.tx(self); f = p.f - 7
        if p.cast != 1 and f >= 0: [a.l('white', 4, (3, 2, 1)[f], X + x - 9, 34 + x * .6 - 12, X + x + 9, 34 + x * .6 + 12) for x in (-9, 0, 9)]; burst(a, X, 34, (16, 24, 29)[f], 'steel', 9, f * 11, (3, 2, 1)[f])


def fang(a, y0, L=24, trail=0, w=3.2):
    """метательный клинок Шторма: гранёное лезвие, золотая гарда с синим камнем, острый хвостовик"""
    e = y0 + L
    if trail: a.P('aqua', -1.6, e - 2, 1.6, e - 2, .6, e + trail, -.6, e + trail, vol=0, ink=False, lift=0); a.l('white', 4, 1.2, 0, e, 0, e + trail * .55); [a.l('aqua', 3, 1.1, k * 3.4, e - 7, k * 2.6, e + trail * .6) for k in (-1, 1)]
    a.L('navy', 2.6, 0, e - 7, 0, e - 1.6, vol=0, lift=1); a.P('gold', -1.8, e - 2, 1.8, e - 2, 0, e + 1.4, vol=0, lift=1); a.P('steel', -w, y0 + L * .34, 0, y0, w, y0 + L * .34, w * .5, e - 8, -w * .5, e - 8, vol=0, lift=0); a.P('steel', -w + .6, y0 + L * .34, 0, y0 + 1, 0, e - 8, -w * .4, e - 8, vol=0, ink=False, lift=2); a.l('steel', 1, 1, .6, y0 + 3, .6, e - 9)
    a.S('gold', -5, e - 9.6, -2, e - 8.4, 2, e - 8.4, 5, e - 9.6, 3, e - 5.6, -3, e - 5.6, vol=1); a.E('aqua', 0, e - 7.2, 1.2, 1.2, vol=0, ink=False, lift=1)


class Shtorm(Zhonglyor):
    id, name, tier, skill = 'shut_shtorm_klinkov', 'Шторм клинков', 4, 'Шторм клинков'; sk = 'cast'; far = (2,); land = 4; shotframe = 3; size = .98; c1, c2 = 'navy', 'steel'; sleeve = 'navy'; cuff = 'gold'; glove = 'steel'; grip = 'gold'; aw = 8.6; alen = 24; smear = 'aqua'
    look = 'Плащ из клинков звенит на каждом шагу, вокруг него сами собой кружат ножи. Раскрутился, и сталь летит во все стороны света.'
    def wind(self, k):
        x, y = k['hand']
        if k['pose'] == 'attack' and k['f'] < 3 and 22 < x < 47 and y < 38: k['hand'] = (x + (48 - x) * (.6 if k['f'] == 0 else 1), y)
    def back(self, a, p):
        s = p.sway; z = getattr(p, 'flare', 0)
        for i in range(7): x = 11 + i * 6.4; k = i - 3; a.P('steel', x - 3, 38, x + 3, 38, x + 2.6 + s + k * (.8 + z * .5), 54 - z * .6, x + s + k * (1 + z), 61 - z * abs(k) * .4, x - 2.6 + s + k * (.8 + z * .5), 54 - z * .6, vol=2); a.L('gold', 2, x - 3, 40, x + 3, 40, vol=0)
    def body(self, a, p):
        torso(a, 'navy', 12); skirt(a, p, 'navy', w=14, hem=55, trim='gold')
        if getattr(p, 'turned', 0): [a.P('steel', 31 + k * 5 - 3, 35, 31 + k * 5 + 3, 35, 31 + k * 6, 53 - abs(k) * 2, vol=1) for k in (-2, 2, -1, 1, 0)]; a.L('gold', 2, 20, 37, 42, 37, vol=0); belt(a, 47, 12.4, 'gold', 'gold', 4)
        else: a.S('steel', 23, 34, 31, 32, 39, 34, 38, 44, 31, 47, 24, 44, vol=3); a.l('gold', 3, 1.6, 24, 36, 31, 43, 38, 36); a.gem('aqua', 31, 38, 2.2); belt(a, 47, 12.4, 'gold', 'aqua', 4)
        pads(a, 'steel', 'gold', 1.3); [a.P('steel', 31 + k * 16, 31, 31 + k * 20, 33, 31 + k * 25, 22, vol=1) for k in (-1, 1)]
    def head(self, a, p):
        if getattr(p, 'turned', 0): a.S('silver', 17, 35, 17, 15, 25, 7, 38, 7, 45, 15, 45, 35, 40, 38, 36, 35, 31, 39, 26, 35, 22, 38, vol=3); [a.l('silver', 1, 1.2, x, 20, x - (31 - x) * .2, 35) for x in (24, 31, 38)]      # в кружении виден затылок
        else: a.S('silver', 17, 33, 17, 15, 25, 7, 38, 7, 45, 15, 44, 32, 40, 20, 24, 21, vol=2); face(a, p, 'skin', 'silver', evil=True, glow='aqua'); a.S('navy', 21, 28, 31, 27.6, 42, 27.6, 40, 34, 33, 36.6, 25, 34, vol=2); a.l('gold', 3, 1.2, 22, 29, 41, 28.8)
        for x, h in ((21, 9), (26, 13), (31.4, 17), (37, 13), (42, 9)): a.P('steel', x - 2.6, 17 - (4 - abs(x - 31.4) * .3), x + 2.6, 17 - (4 - abs(x - 31.4) * .3), x + (x - 31.4) * .4, 16 - h, vol=1)
        a.S('gold', 18, 20, 31, 12.6, 44, 19, 44, 22, 31, 16.6, 18, 23, vol=1); a.gem('aqua', 31.4, 14.6, 1.8)
    def weapon(self, a, p):
        if p.pose != 'skill' or p.f > 8: fang(a, -17, 22)
    def arrow(self, a, y0, y1=None): fang(a, y0, 24, 13)
    def ring_(self, a, turn, r, y, h, s=1, out=0, n=6, trail=0):
        """кольцо ножей: дальние за спиной, ближние перед бойцом. out — насколько острия уже смотрят наружу"""
        for i in sorted(range(n), key=lambda i: d(i * 360 / n + turn)[1]):
            w = i * 360 / n + turn; u, v = d(w); x, z = 31 + u * r, y + v * h; f = 'fxback' if v < -.05 else 'fxfront'; a.use(f)
            if trail: a.l('aqua', 3 if v > 0 else 2, 1.6, *[c for q in range(4, int(trail), 6) for c in (31 + d(w - q)[0] * r, y + d(w - q)[1] * h)])
            tx, ty = d(w + 90)[0] * r, d(w + 90)[1] * h; e = math.degrees(math.atan2(tx, -ty)); b = math.degrees(math.atan2(u * r, -v * h)); e += ((b - e + 180) % 360 - 180) * out      # летит по кругу, перед броском разворачивается остриём наружу
            with a.at(x, z, e, s): fang(a, -12, 24)
        a.use('fxback')
    def aura(self, a, p):
        if p.cast == 2: return
        if p.pose in ('idle', 'walk', 'attack'): self.ring_(a, 30 + p.t * 60, 31, 7, 7, .66)
        elif getattr(p, 'ring', None): self.ring_(a, *p.ring)
    def act(self, u):
        """раскручивается, ножи поднимаются в кольцо и на кадре 4 разом срываются во все шесть сторон. Полёт рисует игра"""
        r = rig.rest(u); up = lambda **k: dict(r, **k); L = dict(hand=(12, 33), off=(50, 33), turned=1); R = dict(hand=(51, 33), off=(10, 33))
        K_ = [up(hand=(38, 43), off=(24, 43), bob=3, lean=2, flare=0, ring=(50, 31, 14, 8, .74, 0, 6, 26)),
              up(**R, bob=1, dy=-1, flare=4, ring=(105, 33, 24, 10, .86, 0, 6, 48)),
              up(**L, bob=0, dy=-4, flare=7, ring=(205, 36, 32, 13, 1, 0, 6, 58)),
              up(**R, bob=0, dy=-7, flare=9, ring=(330, 38, 35, 16, 1.12, .62, 6, 58)),
              up(hand=(57, 28), off=(4, 28), dy=-8, flare=10, mouth=1, go=1), up(hand=(56, 30), off=(5, 30), dy=-6, flare=7, mouth=1, go=2),
              up(hand=(53, 35), off=(9, 35), dy=-2, bob=1, flare=4), up(hand=(51, 38), off=(12, 38), bob=2, flare=2, ring=(-10, 22, 12, 5, .4, 0, 6, 0)), up(bob=1, ring=(12, 28, 13, 6, .56, 0, 6, 0)), dict(r, ring=(30, 31, 7, 7, .66, 0, 6, 0))]
        for i, o in enumerate(K_): o.update(pose='skill', f=i, t=i / 9, k=1 if 1 <= i <= 6 else .3, sway=0, stride=0, wa=90 if i < 7 else u.wa)
        return K_
    def fx(self, a, p):
        f = p.f; X = bows.tx(self); g = f - 4; q = getattr(p, 'go', 0)
        if p.cast != 2 and q:                                   # бросок: волна расходится от бойца, по шести лучам остаются светлые следы
            for i in range(6):
                u, v = d(30 + i * 60); v *= .87; a.use('fxback' if v < 0 else 'fxfront'); r0, r1, w = ((20, 46, 3), (34, 58, 1.5))[q - 1]; a.flat('aqua', 3, 31 + u * r0, 38 + v * r0, 31 + u * r1 * .8 - v * w, 38 + v * r1 * .8 + u * w, 31 + u * r1, 38 + v * r1, 31 + u * r1 * .8 + v * w, 38 + v * r1 * .8 - u * w); q == 1 and a.l('white', 4, 1.4, 31 + u * 26, 38 + v * 26, 31 + u * 42, 38 + v * 42)
                if not p.cast:                                  # в общем листе ножи улетают сами
                    with a.at(31 + u * (34 + q * 13), 38 + v * (34 + q * 13), 30 + i * 60): fang(a, -12, 24, 10)
            a.use('fxback'); ring(a, 31, 52, 26 + q * 9, 9 + q * 3, 'white' if q == 1 else 'aqua', 4 if q == 1 else 3, 2.6 if q == 1 else 1.6); a.use('fx')
        if p.cast == 2 and f == 3:                              # отсюда сборка берёт картинку летящего клинка
            with a.at(X, 34, 90): fang(a, -14, 26, 14, 3.4)
        if p.cast != 1 and 0 <= g <= 4:                         # клинок вонзился и прошёл насквозь: косой росчерк, искры, осколки света
            w = (5, 3.6, 2.2, 1.2, .7)[g]; L = 24 + g * 2; a.flat('aqua', 3, X - L, 34 + 9, X - w * .4, 34 - w, X + L, 34 - 9, X + w * .4, 34 + w); g < 3 and a.flat('white', 4, X - L * .7, 34 + 6.4, X - w * .3, 34 - w * .5, X + L * .7, 34 - 6.4, X + w * .3, 34 + w * .5); burst(a, X, 34, 13 + g * 5, 'steel', 8, g * 12 + 10, max(1, 3 - g * .8)); g < 3 and burst(a, X, 34, 8 + g * 4, 'glow', 6, g * 20, 2)


class Ogneglotatel(Shut):
    id, name, tier, skill = 'shut_ogneglotatel', 'Огнеглотатель', 3, 'Огненный плевок'; sk = 'shot'; land = 7; far = (2,); size = .98; sleeve = 'tan'; cuff = 'gold'; glove = 'tan'; wlen = 21; smear = 'flame'; aw = 9; hand = (50, 42); alen = 24
    look = 'Голый торс в саже, усы подпалены, на поясе фляга с маслом. Обедает факелами и делится с каждым, кто подошёл.'
    def legs(self, a, p): legs(a, p, 'jred', 'black', wide=7, w=10, cuff='gold')
    def body(self, a, p): torso(a, 'tan', 12.6); [a.l('tan', 1, 1.3, *q) for q in ((23, 40, 30, 41, 38, 40), (31, 34, 31, 46), (27, 44, 35, 44))]; [a.S('coal', x, y, x + 3, y - 1, x + 4, y + 1, x + 1, y + 2, vol=0, ink=False) for x, y in ((22, 44), (37, 36))]; a.l('jred', 1, 5.4, 22, 34, 39, 47); a.l('jyel', 2, 1.2, 24, 34, 41, 47); belt(a, 47.6, 12.4, 'gold', 'ruby', 5); a.S('dgold', 17, 48, 22, 47, 24, 54, 20, 57, 16, 54, vol=2); a.L('gold', 3, 17, 34.6, 25, 32, 37, 32, 45, 34.6, vol=1)
    def head(self, a, p):
        face(a, p, 'tan', 'coal', evil=True); a.S('jred', 18, 20, 20, 12, 30, 8, 42, 12, 44, 19, 31, 16, vol=3); a.S('jred', 19, 17, 11, 19 + p.sway, 7, 27 + p.sway * 1.4, 13, 25 + p.sway, 20, 22, vol=1); a.l('jyel', 2, 1.4, 21, 14, 31, 11, 41, 14)
        o = p.pose == 'skill' and p.f >= 5; o and (a.E(K, 34, 30.4, 3.8, 3.4, vol=0, ink=False), a.E('flame', 34, 30.4, 2.4, 2, vol=0, ink=False, lift=1)); p.pose == 'skill' and p.f < 5 and [a.E('tan', x, 29.6, 2.6 + p.charge, 2.4 + p.charge, vol=1) for x in (28, 38)]
        a.S('coal', 33, 28, 28, 28, 22, 26, 19, 21, 23, 24, 28, 25.4, 33, 26, vol=1); a.S('coal', 34, 28, 39, 28, 44, 25.6, 46.4, 20.4, 43, 23.6, 39, 25.4, 34, 26, vol=1); a.P('coal', 31, 34, 37, 34, 34, 39, vol=1)
    def weapon(self, a, p): a.L('wood', 3.4, 0, 9, 0, -12, vol=1); a.S('coal', -4, -12, 4, -12, 4.6, -18, -4.6, -18, vol=1); a.S('flame', -5, -17, -5.6, -23, -2 + p.sway, -31, 1, -25, 3 + p.sway, -29, 5.4, -22, 5, -17, vol=2); a.S('white', -1.8, -18, 0, -24, 2, -18, vol=0, ink=False)
    def offhand(self, a, p): a.S('dgold', -3, -5, 3, -5, 4, 3, 0, 5, -4, 3, vol=1); a.R('wood', -1.4, -8, 2.8, 3, vol=0); self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7; mx, my = 41 + p.lean * .4, 31 + p.bob
        if p.cast != 2 and 5 <= p.f <= 7:
            with a.at(mx, my, getattr(p, 'aim', (0, 90))[1]): [a.S('flame', -w, -r - w * .4, -w * .4, -r - w * 2, 0, -r - w * 1.2, w * .4, -r - w * 2.2, w, -r - w * .4, 0, -r + w, vol=0, ink=False, lift=(i + p.f) % 3 - 1) for i, (r, w) in enumerate(((3, 2.4), (9, 4.6), (17, 7), (27, 10)))]
        p.aim = ((mx, my), getattr(p, 'aim', (0, 90))[1])
        def fan(a, y): a.S('flame', -13, y + 6, -7, y - 1, 0, y + 3, 7, y - 1, 13, y + 6, 6, y + 24, 0, y + 34, -6, y + 24, vol=1, ink=False); a.S('flame', -7, y + 8, 0, y + 5, 7, y + 8, 0, y + 24, vol=0, ink=False, lift=2)
        send(a, p, self, fan, 34)
        if p.cast != 1 and f >= 0: boomfire(a, X, 38, .85, f); [blaze(a, X + x, y, .7, p.f + i, 4) for i, (x, y) in enumerate(((-14, 59), (13, 60)))]


def rocket(a, y0, L=20, mat='jred', trim='jyel', fire=1): a.L('wood', 1.6, 2, y0 + L * .5, 2, y0 + L + 5, vol=0); a.R(mat, -3, y0 + 6, 6, L * .55, vol=1); a.P(trim, -3.6, y0 + 6, 0, y0, 3.6, y0 + 6, vol=1); a.l(trim, 3, 1.6, -2.6, y0 + 11, 2.6, y0 + 9); fire and a.S('flame', -2.4, y0 + 7 + L * .55, 2.4, y0 + 7 + L * .55, .6, y0 + L + 3, -.6, y0 + L + 3, vol=0, ink=False)


def firework(a, x, y, g, s=1, cols=('jred', 'jyel', 'jgre', 'jblu')):
    """салют: разлетается цветными искрами"""
    for i in range(14): u, v = d(i * 360 / 14 + g * 5); r = (8, 17, 25, 30, 33)[min(4, g)] * s; m = cols[i % len(cols)]; a.l(m, 3 if g < 3 else 2, max(1, 3 - g * .5), x + u * r * .55, y + v * r * .55 + g * g * .4, x + u * r, y + v * r + g * g * .6); g < 4 and a.star(x + u * (r + 4), y + v * (r + 4) + g * g * .6, m if m != 'jblu' else 'aqua', 1)
    g < 2 and a.E('white', x, y, (8, 5)[g] * s, (8, 5)[g] * s, vol=0, ink=False, lift=2)


class Feyerverker(Shut):
    id, name, tier, skill = 'shut_feyerverker', 'Фейерверкер', 4, 'Салют'; kind = 'throw'; sk = 'shot'; land = 7; far = (2,); size = 0.93; sleeve = 'purp'; cuff = 'jyel'; glove = 'leath'; smear = 'flame'; aw = 9; alen = 24; muzzle = 2; hand = (49, 36); wa = 14; off = (13, 42)
    look = 'За спиной связка ракет, на шляпе горят свечи, брови давно сгорели. Каждый его праздник заканчивается громко.'
    def back(self, a, p):
        for x, q, m in ((13, -20, 'jred'), (20, -9, 'jblu'), (40, 9, 'jgre'), (47, 20, 'jyel')):
            with a.at(x, 26 + p.sway * .4, q): rocket(a, -20, 26, m, 'white', 0)
        a.S('leath', 12, 30, 49, 30, 47, 52, 14, 52, vol=3)
    def legs(self, a, p): jlegs(a, p, 'purp', 'jyel', 'black', 'black', 'gold', 6, 7)
    def body(self, a, p): torso(a, 'purp', 12); skirt(a, p, 'purp', w=15, hem=56, trim='jyel'); a.S('leath', 24, 34, 38, 34, 39, 54, 31, 56, 23, 54, vol=2); [a.star(x, y, m, 1) for x, y, m in ((21, 42, 'jyel'), (41, 40, 'jyel'), (20, 52, 'glow'), (42, 52, 'glow'))]; [a.R(m, x, 38, 3, 7, vol=1) for x, m in ((25.6, 'jred'), (29.6, 'jyel'), (33.6, 'jblu'))]; a.l('linen', 3, 1.2, 25, 41, 37.6, 41); belt(a, 47.6, 12.4, 'black', 'gold', 4)
    def head(self, a, p):
        a.S('ginger', 18, 32, 17, 18, 43, 17, 44, 31, 40, 22, 24, 23, vol=2); face(a, p, 'skin', 'coal'); [a.S('coal', x, y, x + 3, y, x + 2, y + 2, vol=0, ink=False) for x, y in ((24, 28), (38, 21))]; beard(a, 'ginger', 0); lip(a, p, 'skin'); [a.E('dgold', x, 23.6, 4, 3.8, vol=1) for x in (27.6, 37)]; [a.E('flame', x + .3, 23.6, 2.4, 2.2, vol=0, ink=False, lift=1) for x in (27.6, 37)]
        a.S('purp', 14, 19, 31, 14, 48, 18, 44, 21, 31, 18.6, 18, 22.6, vol=2); a.S('purp', 20, 16, 23, 6, 31, 3, 39, 6, 42, 16, 31, 14, vol=3); a.l('jyel', 2, 2, 21, 14, 31, 11.6, 41, 14)
        for i, x in enumerate((23, 31, 39)): y = 4 - (x == 31) * 2; a.R('white', x - 1.4, y - 4, 3, 6, vol=1); a.S('flame', x - 1.6, y - 4, x + math.sin(p.t * 6.28 + i * 2), y - 11, x + 1.8, y - 4, vol=0, ink=False, lift=1)
    def weapon(self, a, p): rocket(a, -18, 24, 'jred', 'jyel', p.pose == 'attack')
    def arrow(self, a, y0, y1=None): rocket(a, y0, self.alen)
    def fx(self, a, p):
        def three(a, y):
            for k, m in ((-1, 'jblu'), (1, 'jgre'), (0, 'jred')):
                with a.at(k * 8, abs(k) * 5, k * 5): rocket(a, y, 26, m)
        send(a, p, self, three, 30); X = bows.tx(self); f = p.f - 7
        if p.cast != 1 and f >= 0: firework(a, X, 24, f, 1.2); firework(a, X - 26, 42, max(0, f - 1), .7) if f else None; firework(a, X + 26, 40, max(0, f - 1), .7) if f else None; f and a.E('white', X, 24, 6 - f * 2, 6 - f * 2, vol=0, ink=False, lift=2)


# ================================================================== воры
def coinfly(a, p, u, n=5, what=None):
    """добыча летит от врага к вору"""
    X = bows.tx(u) if u.far else 62; g = p.f - 5; h = p.off
    if g < 0: return
    for i in range(n):
        t = (g + 1 - i * .35) / 3.4
        if 0 < t < 1: x = X - 6 + (h[0] - X + 6) * t; y = 34 - 24 * math.sin(math.pi * t) * (.6 + .15 * i) + (h[1] - 34) * t; (what or (lambda a, x, y, i: a.coin(x, y, 3)))(a, x, y, i)


class Karmannik(Shut):
    id, name, tier, skill = 'shut_karmannik', 'Карманник', 1, 'Ловкие руки'; sk = 'blow'; far = (1,); land = 5; size = .91; sleeve = 'brown'; glove = 'skin'; kind = 'thrust'; wlen = 15; swidth = 5; hand = (48, 41); wa = 40; off = (14, 40); offfree = True
    look = 'Куртка с чужого плеча и вся из карманов. Пальцы длинные, взгляд честный-честный. Проверьте кошелёк.'
    def legs(self, a, p): legs(a, p, 'rag', 'leath', wide=5.4, w=5.6)
    def body(self, a, p): torso(a, 'linen', 10.4); s = p.sway; a.P('brown', 19, 34, 26, 32, 28, 48, 27 + s, 56, 15 + s, 54, vol=3); a.P('brown', 42, 34, 36, 32, 34, 48, 35 + s, 56, 46 + s, 54, vol=3); [a.R('tan', x, y, 5, 4.4, vol=1) for x, y in ((19, 40), (18, 48), (38, 40), (39, 48))]; belt(a, 46, 7, 'leath', 'dgold'); pouch(a, 24, 52, .66, 'jred'); scarf(a, 'jgre', 33)
    def head(self, a, p): a.S('hair', 18, 30, 18, 16, 43, 16, 43, 27, 40, 21, 24, 22, vol=2); face(a, p, 'skin', 'hair'); a.S('tan', 15, 19, 18, 10, 29, 6, 41, 9, 45, 17, 31, 15, vol=3); a.S('tan', 30, 16, 43, 15, 51, 19, 45, 21, 33, 18.6, vol=1); [a.P('hair', x, 17, x + 4, 17, x + 1, 23, vol=0) for x in (22, 27)]
    def weapon(self, a, p): blade2(a, 17, 'steel', 1.9, 'leath', 'rust')
    def fx(self, a, p): p.cast != 1 and p.f >= 5 and burst(a, bows.tx(self), 34, 8 + (p.f - 5) * 5, 'glow', 8, p.f * 9, 1.6) if p.f < 8 else None; p.cast != 2 and coinfly(a, p, self)


class Plut(Shut):
    id, name, tier, skill = 'shut_plut', 'Плут', 2, 'Украсть усиление'; far = (1,); size = .94; sleeve = 'white'; cuff = 'wine'; glove = 'leath'; kind = 'thrust'; wlen = 19; swidth = 5; hand = (48, 41); wa = 36; off = (14, 41); smear = 'glow'; cast = dict(hand=(44, 44), wa=60, off=(34, 26), lean=7, bob=1)
    look = 'Повязка на глазу для вида, тельняшка, шляпа с вороньим пером. Снимет с вас и щит, и удачу, да ещё поблагодарит.'
    def legs(self, a, p): legs(a, p, 'navy', 'leath', wide=5.8, w=6.6, cuff='tan')
    def body(self, a, p): torso(a, 'white', 11); [a.l('navy', 2, 2, 20 + abs(y - 40) * .2, y, 41 - abs(y - 40) * .2, y) for y in (35.6, 39.6, 43.6)]; a.S('wine', 19, 34, 25, 32, 26, 47, 20, 52, 17 + p.sway, 51, vol=3); a.S('wine', 42, 34, 37, 32, 36, 47, 42, 52, 45 + p.sway, 51, vol=3); belt(a, 47, 11.4, 'gold', 'ruby', 4); a.L('gold', 3, 21, 48, 18 + p.sway, 56, vol=1)
    def head(self, a, p):
        a.S('coal', 17, 34, 17, 17, 43, 17, 43, 28, 40, 21, 24, 22, 23, 34, vol=2); face(a, p, 'tan', 'coal', evil=True); a.l(K, 0, 1.4, 21, 19, 42, 26); a.S(K, 34, 21, 40, 20.6, 40.6, 25, 37, 27, 34, 25, vol=0, ink=False); a.E('gold', 21.6, 30, 1.6, 1.8, vol=0); a.P('coal', 31.6, 33, 36, 33, 33.6, 37.6, vol=1)
        a.S('wine', 10, 19, 20, 12, 31, 13, 43, 12, 53, 17, 44, 20, 31, 18, 19, 22, vol=2); a.S('wine', 20, 14, 22, 5, 31, 4, 40, 5, 42, 14, 31, 12, vol=3); a.l('gold', 3, 1.6, 21, 13, 31, 10.6, 41, 13); feather(a, 24, 9, 30, 'black', .72, p.sway)
    def weapon(self, a, p): blade2(a, 21, 'steel', 2.2, 'wine', 'gold')
    icons = ('gold', 'jblu', 'jgre')
    def loot(self, a, x, y, i):
        with a.at(x, y, 0, .9): (a.P('gold', -6, 4, -6, -5, -2, -1, 0, -6, 2, -1, 6, -5, 6, 4, vol=1) if i % 3 == 0 else a.P('jblu', -5, -6, 5, -6, 4, 2, 0, 6, -4, 2, vol=1) if i % 3 == 1 else a.S('lime', 0, 6, -4, 0, 0, -7, 4, 0, vol=1))
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 1 and f >= 0: ring(a, X, 32, 25 - f * 2.4, 27 - f * 2.6, 'glow', 3, 2.2); burst(a, X, 32, 28 - f * 2, 'glow', 9, -f * 14, 1.6, 3, .8)
        if p.cast != 2 and f >= 0: t = min(1, (f + 1) / 4); q = p.off; x, y = 74 + (q[0] - 74) * t, 28 + (q[1] - 12 - 28) * t - 12 * math.sin(t * 3.1); burst(a, x, y, 11, 'glow', 8, f * 12, 1.4); self.loot(a, x, y, 0)


def cards(a, n=5, s=1, spread=17, back=None):
    """веер карт"""
    for i in range(n):
        with a.at(0, 4, (i - (n - 1) / 2) * spread, s): a.R(back or 'white', -4, -19, 8, 12, vol=0); m = 'ruby' if i % 2 else 'black'; back or (a.P(m, 0, -16.6, 2.2, -13, 0, -9.6, -2.2, -13, vol=0, ink=False) if i % 2 else a.S(m, 0, -16.6, 2.6, -12, 0, -11, -2.6, -12, vol=0, ink=False))


class Shuler(Shut):
    id, name, tier, skill = 'shut_shuler', 'Шулер', 3, 'Краплёная карта'; far = (2,); size = .96; sleeve = 'white'; cuff = 'jgre'; glove = 'skin'; wlen = 16; swidth = 10; smear = 'white'; hand = (48, 40); wa = 10; aw = 8; cast = dict(hand=(51, 26), wa=30, off=(12, 36), lean=-2, bob=-1)
    look = 'Зелёный козырёк, жилет с карточными мастями, туз в каждом рукаве. Играет честно, пока вы смотрите.'
    def legs(self, a, p): legs(a, p, 'black', 'black', wide=5.6, w=6.4)
    def body(self, a, p): torso(a, 'white', 11.4); a.S('jgre', 20, 34, 27, 32, 31, 41, 35, 32, 41, 34, 41, 48, 31, 51, 20, 48, vol=3); [a.gem('ruby' if i % 2 else 'black', x, 44, 1.6) for i, x in enumerate((24, 28, 34, 38))]; a.P('black', 27, 33, 31, 35, 27, 37, vol=0); a.P('black', 35, 33, 31, 35, 35, 37, vol=0); a.l('gold', 3, 1.2, 25, 46, 30, 48.4, 36, 46); [a.L('black', 2.6, 31 + k * 13, 38, 31 + k * 16, 38, vol=0) for k in (-1, 1)]
    def head(self, a, p): a.S('coal', 19, 31, 18, 14, 26, 7, 38, 7, 44, 14, 43, 28, 40, 18, 24, 19, vol=2); face(a, p, 'skin', 'coal', evil=True); a.l('coal', 1, 1.6, 29, 28.8, 33, 28, 37, 28.6); a.S('jgre', 19, 19, 31, 13.6, 44, 17, 52, 20, 44, 22.4, 32, 19, 19, 22, vol=1); a.L('black', 2, 19, 18, 31, 13, 43, 16.6, vol=0); a.L('wood', 1.8, 27, 31, 20, 32, vol=0); a.E('flame', 19.6, 32, 1, 1, vol=0, ink=False); card(a, 25, 15, -14, True, .8)      # карта за лентой
    def weapon(self, a, p): cards(a, 5, .96)
    def offhand(self, a, p): cards(a, 3, .7, 16, 'jred'); self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2 and 1 <= p.f <= 8: h = p.hand; [card(a, h[0] + 9 * math.sin(p.f + i * 2.1), h[1] - 17 - 7 * math.cos(p.f + i * 2.1), p.f * 40 + i * 120, i % 2 == 0, .9) for i in range(3)]
        if p.cast != 1 and f >= 0:                              # карта с часами: очередь врага уходит назад
            q = min(1, (f + 1) / 2)
            with a.at(X, 4, 8 * math.sin(f), q): a.R('white', -10, -15, 20, 29, vol=0); a.l('jred', 2, 1.6, -8, -13, 8, -13, 8, 12, -8, 12, -8, -13); a.E('jgre', 0, 0, 6.4, 6.4, vol=1); u, v = d(-f * 60); a.l('white', 4, 1.6, 0, 0, u * 5, v * 5); a.l('white', 4, 1.4, 0, 0, 0, -3)
            [a.P('jgre', X + 15 - i * 10 - f, 60, X + 21 - i * 10 - f, 55, X + 21 - i * 10 - f, 65, vol=1) for i in range(4)]


class KorolShulerov(Shuler):
    id, name, tier, skill = 'shut_korol_shulerov', 'Король шулеров', 4, 'Козырь в рукаве'; size = .98; sleeve = 'jred'; cuff = 'gold'; glove = 'white'; smear = 'gold'; aw = 9; hand = (49, 40); wlen = 18; cast = dict(hand=(52, 20), wa=10, off=(10, 34), lean=-3, bob=-2)
    look = 'Сошёл прямо с карты: червонный король в горностае, корона набекрень. Последний туз всегда у него, даже если тузов уже вышло пять.'
    def back(self, a, p): cape(a, p, 'jred', 20, 60, trim='gold'); s = p.sway; [a.S('white', 31 + k * 15 + s, 48, 31 + k * 21 + s * 1.4, 58, 31 + k * 14 + s * 1.2, 60, vol=1) for k in (-1, 1)]
    def body(self, a, p): torso(a, 'black', 12); skirt(a, p, 'jred', w=15, hem=57, open_=3, trim='gold'); a.P('white', 25, 33, 37, 33, 36, 49, 26, 49, vol=1); a.S('ruby', 31, 47, 26, 41, 27, 37, 30, 37.4, 31, 39.4, 32, 37.4, 35, 37, 36, 41, vol=1); belt(a, 49, 12, 'gold', 'ruby', 4); furcollar(a, 'white', 15.4, 34, 4.6); [a.tone(K, 0, x, y) for x, y in ((20, 34), (25, 36), (37, 36), (42, 34))]; pads(a, 'gold', 'ruby', 1.05)
    def head(self, a, p):
        a.S('blond', 16, 36, 17, 17, 43, 17, 46, 35, 41, 37, 40, 25, 23, 26, 22, 38, vol=2); face(a, p, 'skin', 'blond', evil=True); beard(a, 'blond', 1); lip(a, p, 'skin'); a.S('blond', 32, 28.4, 26, 28, 22, 31, 21, 28, 26, 26.4, vol=0, ink=False); a.S('blond', 34, 28.4, 39, 28, 43, 31, 44, 28, 39, 26.4, vol=0, ink=False)
        with a.at(31, 17, -7): crown(a, 0, 0, 1.08, 'ruby')
        [card(a, x, 7, q, i % 2 == 0, .9) for i, (x, q) in enumerate(((24, -30), (30, -8), (37, 16)))]
    def weapon(self, a, p): cards(a, 7, 1.06, 15); a.gem('ruby', 0, 3, 2.4)
    def offhand(self, a, p): a.R('gold', -4.6, -13, 9.4, 14, vol=1); a.R('white', -3.4, -12, 7, 12, vol=0, ink=False); a.P('black', 0, -10, 2.4, -5.6, 0, -4, -2.4, -5.6, vol=0, ink=False); self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 2 and p.f >= 1: q = min(1, p.f / 3) * (1 if p.f < 8 else .7); burst(a, 31, -14, 26 * q, 'gold', 12, p.f * 7, 2.2, 3, .7); a.R('white', 31 - 9 * q, -14 - 13 * q, 18 * q, 26 * q, vol=1); a.l('gold', 3, 1.6, 31 - 7 * q, -14 - 11 * q, 31 + 7 * q, -14 - 11 * q, 31 + 7 * q, -14 + 11 * q, 31 - 7 * q, -14 + 11 * q, 31 - 7 * q, -14 - 11 * q); a.S('ruby', 31, -14 + 7 * q, 31 - 6 * q, -14 - 1 * q, 31 - 4 * q, -14 - 6 * q, 31, -14 - 3 * q, 31 + 4 * q, -14 - 6 * q, 31 + 6 * q, -14 - 1 * q, vol=1)
        if p.cast != 1 and f >= 0:                              # ход врага забрали: песочные часы пустеют, карты накрывают его
            for i in range(5): t = min(1, max(0, (f + .6 - i * .3) / 2)); x = X + (i - 2) * 11; t > 0 and card(a, x, 26 + 34 * t * t, (i - 2) * 14 + 90 * (1 - t), i % 2 == 0, 1.2)
            ring(a, X, 60, 26, 8, 'gold', 3, 2.2); f < 3 and burst(a, X, 30, 18 + f * 6, 'gold', 9, f * 10, 2)


def flip(u, n=10, x=0, h=26, over=0):
    """сальто: приседает, переворачивается в воздухе и приземляется"""
    r = rig.rest(u); out = []
    for i in range(n):
        t = max(0, min(1, (i - 1.4) / 5.4)); k = math.sin(math.pi * t); p = dict(r); p.update(pose='skill', f=i, t=i / 9, k=1 if 1 <= i <= 7 else .3, dy=-h * k, spin=360 * rig.ease(t) if 0 < t < 1 else 0, bob=(3.4 if i in (1, 7) else 0) - 2 * k, hand=(u.hand[0] - 5 * k, u.hand[1] - 3 * k), off=(u.off[0] + 6 * k, u.off[1] - 3 * k), stride=.5 * k, charge=0, dx=over * math.sin(math.pi * t)); out.append(p)
    return out


class Flipper(Shut):
    """умение — настоящее сальто"""
    fliph = 30; ground = True
    def tweak(self, k):
        if k['pose'] != 'skill' or 'flip' in k: return
        k.update(flip(self, h=self.fliph)[k['f']]); k['flip'] = 1


class Akrobat(Flipper):
    id, name, tier, skill = 'shut_akrobat', 'Акробат', 2, 'Прыжок'; size = .93; c1, c2 = 'jyel', 'jyel'; sleeve = 'skin'; glove = 'white'; cuff = 'jred'; kind = 'punch'; hand = (45, 40); off = (15, 40); wa = 0; reach = 13; smear = 'jyel'
    look = 'Жёлтое трико со звездой, лента на лбу, руки в тальке. Перемахнёт через любого, кто стоит на дороге.'
    def legs(self, a, p): legs(a, p, 'jyel', 'jred', wide=5.6, w=6.4)
    def body(self, a, p): torso(a, 'skin', 10.6); a.S('jyel', 22, 36, 25, 33, 28, 38, 34, 38, 37, 33, 40, 36, 40, 48, 30, 51, 21, 48, vol=3); a.star(31, 43, 'jred', 3); belt(a, 47.4, 10.6, 'jred', 'gold')
    def head(self, a, p): a.S('coal', 19, 28, 18, 15, 25, 8, 38, 8, 44, 15, 43, 25, 39, 18, 25, 19, vol=3); face(a, p, 'skin', 'coal'); a.S('jred', 19, 19.6, 31, 15.6, 43, 17.6, 43, 21, 31, 19, 20, 23, vol=1); a.S('jred', 21, 20, 13, 21 + p.sway, 6, 27 + p.sway * 1.6, 13, 26 + p.sway, 20, 23, vol=1); a.S('coal', 28, 9, 30, 3, 36, 2, 38, 6, 35, 10, vol=2)
    def fx(self, a, p):
        f = p.f
        if 2 <= f <= 6: [a.l('white', 4 - i, 2, *[v for q in range(-60, 61, 20) for v in (31 + (22 + i * 5) * math.sin(math.radians(q + f * 40 + i * 120)), 34 + p.dy + (22 + i * 5) * math.cos(math.radians(q + f * 40 + i * 120)))]) for i in range(2)]
        a.E('dusk', 31, 60, 13 - 5 * abs(p.dy) / 30, 3, vol=0, ink=False) if p.dy < -3 else None; f in (7, 8) and [a.E('dfur', 31 + k * (12 + (f - 7) * 6), 59, 4 - (f - 7), 3 - (f - 7), vol=1, ink=False, lift=1) for k in (-1, 1)]


class Kanatokhodets(Flipper):
    id, name, tier, skill = 'shut_kanatokhodets', 'Канатоходец', 3, 'Сальто'; far = (1,); land = 4; size = 0.935; c1, c2 = 'aqua', 'white'; sleeve = 'white'; cuff = 'aqua'; glove = 'white'; kind = 'thrust'; wlen = 27; swidth = 6; hand = (45, 43); wa = 82; off = (18, 44); smear = 'aqua'; fliph = 34; aw = 8
    look = 'Блестящее трико, шест с лентами на концах, под ногами воображаемый канат. Перелетает через врага и на лету бьёт его шестом.'
    def legs(self, a, p): legs(a, p, 'white', 'aqua', wide=5.4, w=6)
    def body(self, a, p): torso(a, 'white', 11); a.S('teal', 21, 36, 26, 32.6, 31, 36, 36, 32.6, 40, 36, 40, 48, 31, 52, 21, 48, vol=3); [a.star(x, y, 'white', 1) for x, y in ((25, 40), (36, 39), (31, 44), (26, 46), (36, 46))]; a.l('gold', 3, 1.6, 22, 36, 31, 38, 40, 36); [a.P('aqua', x, 47, x + 5, 47, x + 2.4 + p.sway, 54, vol=1) for x in (20, 25, 30, 35)]; belt(a, 47, 11, 'gold', 'aqua', 3)
    def head(self, a, p): a.S('blond', 18, 30, 17, 15, 25, 7, 38, 7, 45, 15, 43, 28, 39, 18, 25, 19, vol=3); face(a, p, 'skin', 'blond'); a.S('teal', 21, 21, 31, 19.4, 43, 20.4, 42, 26, 35, 25.6, 31.6, 24.6, 28, 26.4, 22, 26, vol=1); [p.blink or p.hurt or (a.E('white', x, 23.2, 1.8, 1.5, vol=0, ink=False), a.tone(K, 0, x, 23)) for x in (27.6, 37)]; a.P('gold', 21, 16, 31, 11, 42, 15, 42, 18, 31, 14.4, 21, 19.4, vol=1); [a.S(m, 29 + i * 2, 11, 25 + i * 5 + p.sway, 1, 28 + i * 5 + p.sway, 0, 32 + i * 2, 11, vol=1) for i, m in enumerate(('aqua', 'white', 'aqua'))]
    def weapon(self, a, p): a.L('gold', 3, 0, 27, 0, -27, vol=1); [a.L('white', 3, 0, y, 0, y + 4, vol=0) for y in (-20, 16, -4)]; [a.S('aqua', -1, z * 27, -6 + p.sway, z * 30, -8, z * 25 + 4, -2, z * 25, vol=1) for z in (-1, 1)]; [a.E('aqua', 0, z * 28, 2.4, 2.4, vol=1) for z in (-1, 1)]
    def fx(self, a, p):
        f = p.f; X = bows.tx(self); g = f - 4
        if p.cast != 2: 2 <= f <= 6 and [a.l('aqua', 3, 2.4, *[v for q in range(-70, 71, 20) for v in (31 + 29 * math.sin(math.radians(q + f * 40 + i * 180)), 34 + p.dy + 29 * math.cos(math.radians(q + f * 40 + i * 180)))]) for i in range(2)]; a.l('gold', 3, 1.6, -30, 63, 95, 63)
        if p.cast != 1 and 0 <= g <= 4: burst(a, X, 24, 14 + g * 5, 'aqua', 9, g * 12, max(1, 3 - g)); [a.star(X + 18 * math.sin(i * 2 + g), 20 + 14 * math.cos(i * 2 + g), 'glow', 1) for i in range(4)]; a.l('white', 4, max(1, 4 - g), X - 20, 8 + g * 3, X + 2, 20 + g * 3, X + 20, 34 + g * 3)


class Medvezhatnik(Shut):
    id, name, tier, skill = 'shut_medvezhatnik', 'Медвежатник', 2, 'Вскрыть замок'; far = (1,); size = .96; sleeve = 'linen'; cuff = 'leath'; glove = 'leath'; wlen = 20; swidth = 7; smear = 'steel'; aw = 9; cast = dict(hand=(52, 38), wa=78, off=(38, 34), lean=8, bob=1)
    look = 'Широкие плечи, на поясе связка отмычек, на шее трубка, чтобы слушать замки. Лом тоже своего рода ключ.'
    def legs(self, a, p): legs(a, p, 'coal', 'leath', wide=6.6, w=8)
    def body(self, a, p): torso(a, 'linen', 12.6); a.S('leath', 23, 36, 39, 36, 40, 54, 31, 56, 22, 54, vol=3); a.l('leath', 1, 3, 23, 37, 20, 33); a.l('leath', 1, 3, 39, 37, 42, 33); a.R('leath', 26, 47, 10, 5, vol=1); [a.L('steel', 1.4, x, 49, x + .6, 43, vol=0) for x in (28, 31, 34)]; belt(a, 45.4, 12, 'black', 'steel'); ring(a, 20, 51, 3.4, 3.6, 'dgold', 3, 1.6); [a.L('steel', 1.6, 20 + i, 53, 18 + i * 2 + p.sway * .6, 58, vol=0) for i in (-1, 0, 1)]; a.l('black', 3, 1.6, 25, 33, 31, 41, 37, 33); a.E('silver', 31, 42, 2.4, 2.4, vol=1)
    def head(self, a, p): a.S('coal', 19, 30, 19, 17, 43, 17, 43, 28, vol=1); face(a, p, 'tan', 'coal', evil=True); [a.l('coal', 1, 1, x, y, x + 1.4, y + .6) for x, y in ((25, 30), (28, 32), (37, 31), (34, 33), (39, 28.6))]; a.S('black', 18, 21, 19, 11, 30, 6, 42, 10, 44, 19, 31, 16, vol=3); a.S('black', 17, 22, 31, 16, 45, 19, 45, 22.6, 31, 20, 18, 25, vol=1); a.L('leath', 1.8, 20, 14, 43, 13, vol=0); a.E('steel', 36, 13, 3.4, 3.4, vol=1); a.E('jyel', 36, 13, 1.8, 1.8, vol=0, ink=False, lift=1)
    def weapon(self, a, p): a.L('steel', 3.4, 0, 9, 0, -17, 4, -21, vol=1); a.L('steel', 2.4, 3, -20, 6.4, -18, vol=0); a.L('jred', 3.6, 0, 6, 0, -1, vol=0)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 1 and f >= 0:                              # щит цели заперт на замок: щёлк, и он распадается
            t = max(0, f - 2) * 4; [a.P('jblu', X + k * (1 + t), 14 + t * .4, X + k * (17 + t), 17 + t * .4, X + k * (15 + t), 38 + t, X + k * (2 + t), 52 + t, vol=2) for k in (-1, 1)] if f < 6 else None
            o = 5 if f >= 2 else 0; a.L('steel', 3, X - 5, 32 + t, X - 5, 25 - o + t, X, 21 - o + t, X + 5, 25 - o + t, X + 5, 32 - (o and 7) + t, vol=1); a.S('gold', X - 9, 31 + t, X + 9, 31 + t, X + 8, 44 + t, X - 8, 44 + t, vol=2); a.E(K, X, 36 + t, 2, 2, vol=0, ink=False); a.P(K, X - 1, 37 + t, X + 1, 37 + t, X + 1.6, 41 + t, X - 1.6, 41 + t, vol=0, ink=False); f == 2 and burst(a, X, 32, 25, 'glow', 12, 8, 2.6)


def sack(a, x, y, s=1, mat='tan', q=0):
    with a.at(x, y, q, s): a.S(mat, -4, -10, 4, -10, 11, 0, 10, 9, 0, 12, -10, 9, -11, 0, vol=4); a.S(mat, -5, -15, 0, -13, 5, -15, 4, -10, -4, -10, vol=1); a.L('leath', 2, -4, -10, 4, -10, vol=0)


class MasterVor(Shut):
    id, name, tier, skill = 'shut_master_vor', 'Мастер-вор', 3, 'Обчистить'; far = (1,); size = .97; sleeve = 'coal'; cuff = 'dgold'; glove = 'black'; kind = 'thrust'; wlen = 19; swidth = 5; hand = (48, 41); wa = 36; off = (15, 34); smear = 'glow'; aw = 8; cast = dict(hand=(40, 46), wa=70, off=(37, 24), lean=9, bob=2)
    look = 'Чёрная маска, мягкие сапоги, за спиной мешок, полный чужого добра. Уходит, а у вас из рук исчезло зелье, которое вы только что держали.'
    def back(self, a, p): sack(a, 12, 38 + p.sway * .4, 1.12, 'tan', -14); a.L('gold', 2, 7, 26, 11, 20, vol=1); a.E('gold', 16, 24, 3, 3, vol=1); a.P('mirror', 19, 27, 21, 20, 24, 27, vol=1)
    def legs(self, a, p): legs(a, p, 'coal', 'black', wide=5.8, w=6.4)
    def body(self, a, p): torso(a, 'coal', 11.4); skirt(a, p, 'coal', w=13, hem=54, open_=2); a.l('leath', 3, 3, 22, 33, 39, 47); [a.R('leath', x, y, 4, 4, vol=1) for x, y in ((24, 36), (30, 41))]; belt(a, 47, 11.8, 'leath', 'gold', 4); [vial(a, x, 51, m, .8) for x, m in ((23, 'ruby'), (38, 'aqua'))]; scarf(a, 'jred', 33); a.S('jred', 20, 35, 12, 38 + p.sway, 9 + p.sway, 44, 16, 41, 22, 37, vol=1)
    def head(self, a, p): face(a, p, 'skin', 'coal', evil=True); a.S('coal', 18, 30, 17, 14, 25, 6, 38, 6, 45, 14, 44, 29, 42, 19, 31, 15.6, 22, 20, vol=4); a.S(K, 20, 21, 31, 19, 43, 20, 43, 26, 36, 27, 32, 25, 27, 27.4, 21, 27, vol=1); [p.blink or p.hurt or (a.E('white', x, 23.2, 2.2, 1.6, vol=0, ink=False), a.tone(K, 0, x + .6, 23)) for x in (27.4, 37)]
    def weapon(self, a, p): blade2(a, 21, 'steel', 2.2, 'jred', 'gold')
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 3
        if p.cast != 1 and f >= 0: [a.l('white', 4, 1.6, X + k * 14, 18 + i * 13, X + k * (20 + f), 16 + i * 13) for k in (-1, 1) for i in range(3)]; ring(a, X, 32, 24 - f * 2, 26 - f * 2, 'glow', 3, 2)
        if p.cast != 2 and f >= 0:
            for i in range(3):
                t = min(1, max(0, (f + 1 - i * .7) / 3)); x, y = 76 + (14 - 76) * t, 30 + (24 - 30) * t - 24 * math.sin(3.1 * t)
                if 0 < t < 1: (vial(a, x, y, 'ruby', 1.7, 60 * t) if i == 0 else a.P('jblu', x - 6, y - 7, x + 6, y - 7, x + 5, y + 3, x, y + 7, x - 5, y + 3, vol=1) if i == 1 else a.coin(x, y, 4))


class KorolVorov(Shut):
    id, name, tier, skill = 'shut_korol_vorov', 'Король воров', 4, 'Воровская гильдия'; size = .98; sleeve = 'dusk'; cuff = 'gold'; glove = 'black'; kind = 'thrust'; wlen = 23; swidth = 6; hand = (48, 41); wa = 34; off = (12, 40); smear = 'gold'; aw = 8.6; cast = dict(hand=(50, 24), wa=6, off=(10, 24), lean=-1, bob=-2)
    look = 'Корона из ключей от чужих замков, капюшон, плащ, под которым мешки и кинжалы. В любом городе ему кланяются из подворотен.'
    def back(self, a, p): cape(a, p, 'dusk', 21, 60, trim='gold')
    def legs(self, a, p): legs(a, p, 'black', 'black', wide=5.8, w=7, trim='gold')
    def body(self, a, p):
        torso(a, 'black', 12); skirt(a, p, 'dusk', w=15, hem=57, open_=3, trim='gold'); a.S('gold', 24, 34, 38, 34, 36, 42, 31, 45, 26, 42, vol=2); a.gem('ruby', 31, 38, 2.8); belt(a, 47, 12.4, 'leath', 'gold', 4.4); pouch(a, 22, 52, .78, 'jred'); pouch(a, 40, 52, .78, 'jgre'); a.S('dusk', 15, 40, 17, 32, 26, 30, 31, 36, 36, 30, 45, 32, 47, 40, 40, 38, 31, 42, 22, 38, vol=3); a.gem('gold', 31, 38.6, 2)
    def head(self, a, p):
        a.S('dusk', 12, 37, 12, 19, 18, 8, 31, 3, 43, 8, 50, 19, 49, 36, 40, 39, 22, 39, vol=4); a.S(K, 19, 30, 21, 19, 31, 14, 41, 18, 44, 30, 38, 36, 25, 36, vol=0, ink=False); face(a, p, 'skin', 'coal', evil=True, glow='gold'); a.S('black', 21, 27.6, 31, 26.8, 42, 27, 40, 34, 33, 37, 25, 34, vol=2)
        for i, x in enumerate((19, 25, 31, 37, 43)):              # корона из ключей
            y = 12 - (2 - abs(i - 2)) * 2.4
            with a.at(x, y, (i - 2) * 11): a.L('gold', 2, 0, 3, 0, -4, vol=0); ring(a, 0, -7, 2.8, 2.8, 'gold', 3, 1.8); a.L('gold', 1.8, 0, 1, 2.6, 1, vol=0)
        a.S('gold', 16, 18, 31, 7.6, 46, 17, 46, 20.6, 31, 11.6, 16, 21.6, vol=2)
    def weapon(self, a, p): a.L('black', 3.2, 0, 7, 0, -2, vol=1); a.gem('ruby', 0, 8, 1.8); a.S('gold', -7, -4, 0, -2, 7, -4, 5, -.4, 0, 1, -5, -.4, vol=1); a.P('steel', -2.8, -3, 2.8, -3, 3.4, -12, 0, -26, -3.4, -12, vol=2); a.l('gold', 3, 1, 0, -5, 0, -20)
    def offhand(self, a, p): ring(a, 0, 3, 4, 4.4, 'gold', 3, 1.8); [a.L(m, 1.8, i * 3, 6, i * 4 + p.sway, 13, vol=0) for i, m in ((-1, 'silver'), (0, 'gold'), (1, 'silver'))]; self.palm(a)
    def fx(self, a, p):
        q = min(1, p.f / 3) * (1 if p.f < 8 else .7); y = -12 - math.sin(p.f); burst(a, 31, y, 27 * q, 'gold', 12, p.f * 7, 1.8, 3, .76)
        with a.at(31, y, -30, q): a.L('gold', 4, 0, 2, 0, 16, vol=1); ring(a, 0, -4, 6.6, 6.6, 'gold', 3, 4); a.L('gold', 3.4, 0, 11, 5, 11, vol=1); a.L('gold', 3.4, 0, 15.6, 6, 15.6, vol=1)
        for i in range(8): t = (p.f / 6 + i / 8) % 1; a.coin(31 + (i - 3.5) * 9, 58 - 44 * t, 2.8, math.sin(t * 9 + i))


ALL = [Oborvanets, Ulichnyy, Nasmeshnik, Skomorokh, Provokator, Korolevskiy, Zadira, Zuboskal, Peresmeshnik, Chrevoveshchatel, Kukolnik, Fokusnik, Illyuzionist, Fantom, MasterMirazhey, Naperstochnik, Zhonglyor, ZhonglyorKlinkov, Shtorm, Ogneglotatel, Feyerverker, Karmannik, Plut, Shuler, KorolShulerov, Akrobat, Kanatokhodets, Medvezhatnik, MasterVor, KorolVorov]
_s = lambda s: ' '.join('shut_' + i for i in s.split())
LINES = [['Начало', 'oborvanets shut_ulichnyy'], ['Насмешки', _s('nasmeshnik skomorokh provokator korolevsky_shut zadira zuboskal')], ['Голоса и куклы', _s('peresmeshnik chrevoveshchatel kukolnik')], ['Фокусы', _s('fokusnik illyuzionist fantom master_mirazhey naperstochnik')],
         ['Ножи и огонь', _s('zhonglyor zhonglyor_klinkov shtorm_klinkov ogneglotatel feyerverker')], ['Воры', _s('karmannik plut shuler korol_shulerov akrobat kanatokhodets medvezhatnik master_vor korol_vorov')]]
PARENT = {'shut_' + a: ('oborvanets' if b == 'oborvanets' else 'shut_' + b) for a, b in dict(ulichnyy='oborvanets', nasmeshnik='ulichnyy', skomorokh='nasmeshnik', provokator='skomorokh', korolevsky_shut='provokator', zadira='skomorokh', zuboskal='zadira', peresmeshnik='nasmeshnik', chrevoveshchatel='peresmeshnik', kukolnik='chrevoveshchatel',
          fokusnik='ulichnyy', illyuzionist='fokusnik', fantom='illyuzionist', master_mirazhey='fantom', naperstochnik='illyuzionist', zhonglyor='fokusnik', zhonglyor_klinkov='zhonglyor', shtorm_klinkov='zhonglyor_klinkov', ogneglotatel='zhonglyor', feyerverker='ogneglotatel', karmannik='ulichnyy', plut='karmannik', shuler='plut', korol_shulerov='shuler',
          akrobat='karmannik', kanatokhodets='akrobat', medvezhatnik='karmannik', master_vor='medvezhatnik', korol_vorov='master_vor').items()}
TITLE, START = 'Шут', 'shut_ulichnyy'
