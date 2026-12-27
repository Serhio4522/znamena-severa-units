"""Ветка Колдуна: 17 бойцов. Бьют магией с 3 клеток: посох заряжается и на кадре HIT посылает чары во врага (kind = 'magic' в engine.py)."""
import math, sys
from functools import lru_cache
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton'), str(_A / 'spirit')]
import engine, bows, fire
from engine import Fighter
from kit import d, ramp, M, INK, N, OX, OY
from units import face, beard, belt, burst, ring, feather, crown, furcollar, pads, chain, legs, tophat
from skeletons import skull, horn, smallskull, tatter, flames, cloud, ribs, Skelet, bonepads
from spirits import robe, flake, icicle, snow, Ogonyok
from archers import hoodback, vial, leaves, eye
K = INK
M.update(night=ramp('16142c', '2a2650', '463e7c', '6e64a8', 'a89cd8'), hex=ramp('2a1046', '5a2290', '9242cc', 'c47cf0', 'f0ccff'), soul=ramp('0c3a34', '14705a', '2cb884', '7cecb0', 'dcffe4'), ember=ramp('3a1420', '7a2028', 'c0402c', 'ec7a3c', 'ffc878'), pale=ramp('5a5470', '948ca4', 'c4bcc8', 'e6e0e2', 'fffaf4'))
WAY = (2,)


# ------------------------------------------------------------------ посохи и чары
def rod(a, up, lo=17, mat='wood', w=3.2, wraps=(), wrap='leath'):
    a.L(mat, w, 0, lo, 0, -up, vol=1); [a.L(wrap, 2, -w * .6, y, w * .6, y + 1, vol=0) for y in wraps]


def crystal(a, y, mat, s=1, claw='gold'):
    """камень в развилке посоха, центр в y"""
    a.S(claw, -1.6, y + 9 * s, -6 * s, y + 3 * s, -6 * s, y - 4 * s, -3.6 * s, y, -1.6, y + 4 * s, vol=1); a.S(claw, 1.6, y + 9 * s, 6 * s, y + 3 * s, 6 * s, y - 4 * s, 3.6 * s, y, 1.6, y + 4 * s, vol=1)
    a.P(mat, 0, y - 7 * s, 3.8 * s, y - 1 * s, 0, y + 5 * s, -3.8 * s, y - 1 * s, vol=2); a.l('white', 4, 1, -1 * s, y - 4 * s, -1.6 * s, y - 1 * s)


def dart(a, mat, y0, L=16, w=4.4, core='white'):
    """сгусток чар, остриё в y0, хвост тянется назад"""
    a.S(mat, 0, y0, w, y0 + w * 1.3, w * .7, y0 + L * .6, w * .2, y0 + L, -w * .2, y0 + L, -w * .7, y0 + L * .6, -w, y0 + w * 1.3, vol=1, ink=False); a.E(core, 0, y0 + w * 1.2, w * .42, w * .6, vol=0, ink=False, lift=2); a.l(mat, 4, 1, 0, y0 + w * 2, 0, y0 + L * .7)
    for k in (-1, 1): a.tone(mat, 3, k * (w + 1), y0 + L * .7, k * w * .8, y0 + L + 1)


def shard(a, y0, L=16, w=3.6): a.P('ice', 0, y0, w, y0 + 6, w * .5, y0 + L, -w * .5, y0 + L, -w, y0 + 6, vol=2); a.l('white', 4, 1.3, -1, y0 + 4, -.6, y0 + L - 2)


def send(a, p, u, draw, L0=0):
    """снаряд умения летит два кадра (5 и 6), на кадре LAND он уже в цели. draw(a, y0) рисует его остриём в y0"""
    i = p.f - 5
    if not 0 <= i < 2 or p.cast == 1: return
    h, q = getattr(p, 'aim', (p.hand, p.wa)); n = L0 or u.alen
    with a.at(*h, q): draw(a, -n - 1 - (bows.tx(u) - h[0] - n) * .62 * i)


def blaze(a, x, y, s, f, n=5, mat='flame'):
    """костёр у ног"""
    fire.fire(a, x, y + 1, (n * 5.4 + 3) * s, 20 * s, f / 8, mat, n)


def boomfire(a, x, y, s, g):
    """огненный взрыв, g — кадр от попадания"""
    if g < 3: burst(a, x, y, (18, 27, 33)[g] * s, 'flame', 12, g * 11, (4, 2.8, 1.4)[g]); a.E('flame', x, y, (13, 12, 7)[g] * s, (12, 11, 6)[g] * s, vol=0, ink=False, lift=1); a.E('white', x, y, (7, 5, 1)[g] * s, (6, 4, 1)[g] * s, vol=0, ink=False, lift=2)


@lru_cache(None)
def shape(U, f=1):
    u = U(); im = engine.frame(u, engine.poses(u, 'idle')[f]).compose(); b = im.getbbox(); import numpy as np
    return np.array(im.crop(b)), b[0] - OX - 30, b[3] - b[1], b[3] - OY - 60


def bring(a, U, x, y, h=1, f=1):
    """призванный боец поднимается из земли: h — насколько вышел. Рисунок берётся у него самого, поэтому похож точь-в-точь"""
    m, dx, H, dy = shape(U, f); px, py = a.tr(x, y); x0 = round(px + dx); y0 = round(py + dy - H + (1 - h) * H); g = round(py + dy)
    for r in range(m.shape[0]):
        v = y0 + r
        if not 0 <= v < min(N, g + 1): continue
        c0 = max(0, -x0); c1 = min(m.shape[1], N - x0)
        if c1 > c0: row = m[r, c0:c1]; t = row[:, 3] > 0; a.img[v, x0 + c0:x0 + c1][t] = row[t]


def firebeard(a, p, L, mat, deep):
    """огненная борода: одна густая борода, а не ряд сосулек. Края лижут язычки, внутри светлые пряди, кончик колышется"""
    w = [math.sin(p.t * 6.28 + i * 1.9) * 1.1 for i in range(6)]
    a.S(deep, 20, 25, 25, 29, 31, 28, 37, 29, 42.4, 25, 44, 31, 47 + w[0], 34, 43, 38.6, 43.6 + w[1], 42.6, 38.4, 41.6, 36.6 + w[2], L - 1, 33.4, L - 2, 30.6 + w[3], L + 3.4, 28.6, L - 3, 24.6 + w[2], L - 1.6, 24, 41.4, 18.8 + w[4], 42, 20, 38, 15.6 + w[5], 33.4, 19.4, 31, vol=3)
    a.S(mat, 23, 29, 31, 30.4, 40, 29, 41, 33, 43 + w[0], 34.6, 39.6, 37.4, 39 + w[1], 40, 36, 38.6, 34.6 + w[2], L - 4.6, 32.4, 40, 30.8 + w[3], L - 1.6, 28.6, 39.6, 26 + w[2], L - 5, 25, 38.4, 21.6 + w[4], 39.4, 22, 35.6, 19.6 + w[5], 33.6, vol=2, ink=False)
    for x, y, q in ((26.6, 38, -.8), (31.2, 41, 0), (36, 38, .8)): a.l(mat, 3, 1.5, x - q, 33, x + w[1] * .5, y - 2, x + q + w[3] * .7, y + 1)
    for x, y, q in ((24, 37, -1), (28.8, 41, -.4), (33.6, 41, .4), (38.6, 37, 1)): a.l(deep, 2, 1.1, x - q, 34, x + q + w[2] * .5, y)
    for k in (-1, 1): a.S(mat, 31 + k * .6, 28.4, 31 + k * 5, 26.8, 31 + k * 9.6, 28.6, 31 + k * 13 + w[k] * .5, 26, 31 + k * 11.6, 31.6, 31 + k * 6, 32, 31 + k * 1.4, 31, vol=1)


def bookopen(a, s=1, mat='wine', q=0, glow=None):
    with a.at(0, 0, q, s):
        a.P(mat, -9, -4, 0, -2, 9, -4, 9, 5, 0, 7, -9, 5, vol=1); a.P('paper', -8, -5, 0, -3, 0, 5, -8, 3.6, vol=1); a.P('paper', 8, -5, 0, -3, 0, 5, 8, 3.6, vol=1)
        [a.l('dusk', 1, 1, k * 6.4, y, k * 2, y + .8) for k in (-1, 1) for y in (-2.4, 0, 2)]; glow and a.l(glow, 3, 1.4, -8, -5, 0, -3, 8, -5)


def witchhat(a, mat, band=None, L=22, tip=(12, 4), brim=17, y=15, gem=None):
    """остроконечная шляпа, tip — куда загнут кончик"""
    x, h = tip; a.S(mat, 21, y - 1, 24, y - L * .5, 29 + x * .3, y - L, 31 + x, y - L + h, 35 + x * .3, y - L * .72, 41, y - 1, vol=4)
    a.S(mat, 31 - brim, y + 1.6, 22, y - 3, 41, y - 3, 31 + brim, y + 1, 41, y + 3.6, 31, y + 4.4, 21, y + 4, vol=2)
    if band: a.S(band, 22, y - 3.4, 31, y - 1.6, 40.6, y - 3.4, 40, y - 6.6, 31, y - 5, 22.8, y - 6.6, vol=1)
    if gem: a.gem(gem, 31, y - 4, 2.4)


class Warlock(Fighter):
    kind = 'magic'; dies = 'fall'; fat = 11; sk = 'shot'; far = (2,); size = .95; hand = (50, 42); wa = 4; off = (13, 44); wlen = 29; alen = 15; muzzle = 0; aw = 8; sleeve = 'navy'; glove = 'skin'; cuff = None; smear = 'blue'; swidth = 8; offfree = False
    cast = dict(hand=(50, 30), wa=0, off=(9, 28), lean=-1, bob=-1)
    def legs(self, a, p): legs(a, p, 'brown', 'leath', wide=5.4, w=5)
    def arrow(self, a, y0, y1=None): dart(a, self.smear, y0, self.alen)
    def weapon(self, a, p): rod(a, 22); crystal(a, -26, self.smear, .8)


class Around(Warlock):
    """чары вокруг самого себя"""
    sk = 'cast'; far = ()


# ================================================================== тир 0
class Uchenik(Warlock):
    id, name, tier, skill = 'uchenik_kolduna', 'Ученик колдуна', 0, ''; sk = 'cast'; far = ()
    size = .88; smear = 'aqua'; sleeve = 'blue'; aw = 7.4; wlen = 23; offfree = True
    look = 'Шляпа досталась от учителя и сползает на глаза. Мантия в заплатках, вместо посоха ветка с огоньком, под мышкой краденая книга.'

    def body(self, a, p):
        robe(a, p, 'blue', 10, 13, 58, top=33, n=3); a.S('blue', 21, 34, 26, 31.6, 31, 34, 36, 31.6, 41, 34, 39, 40, 31, 42.6, 23, 40, vol=2, lift=1); a.l('dgold', 3, 1.3, 22, 38.6, 31, 42.4, 40, 38.6); [a.star(x, y, 'glow', 1) for x, y in ((24, 52), (36, 54), (31, 49))]; a.P('tan', 25, 54, 29.4, 53.4, 29.8, 57.4, 25.4, 57.8, vol=0); a.tone('linen', 4, 25, 55, 27, 53, 29, 56); belt(a, 45, 10, 'leath', 'dgold'); vial(a, 38, 48, 'aqua', .62)
    def head(self, a, p):
        a.S('ginger', 20, 27, 20, 18, 30, 14, 41, 17, 42, 26, 39, 22, 24, 22, vol=2); face(a, p, 'skin', 'ginger'); [a.tone('skin', 1, x, y) for x, y in ((25, 28), (27, 29), (37, 28), (39, 27))]
        a.S('ginger', 19, 21, 18, 27, 20.6, 31, 23, 27, 24, 21, vol=1); a.S('ginger', 41, 21, 44, 26, 42.6, 30, 40, 26, vol=1); witchhat(a, 'blue', 'dgold', 22, (15, 13), 17, 17); a.star(28, 7, 'glow', 2); a.star(37, 11, 'glow', 1); a.E('glow', 47, 9.4, 1.8, 1.8, vol=1)
    def offhand(self, a, p):
        with a.at(1, 0, -12): a.P('paper', -4.6, -6, 6, -6, 6, 7, -4.6, 7, vol=0); a.P('emer', -6, -7, 4.6, -7, 4.6, 6, -6, 6, vol=2); a.l('leath', 0, 1.2, -4.4, -6.6, -4.4, 5.6); [a.tone('gold', 3, x, y) for x, y in ((3, -7), (4, -6), (3, 5), (4, 4))]; a.star(.4, -1, 'gold', 2)
        self.palm(a)
    def weapon(self, a, p):
        rod(a, 15, 16, 'wood', 3, (-6, 4), 'linen'); [a.L('wood', 2.4, 0, -14, k * 4.6, -18, k * 5, -24, k * 2.4, -28, vol=1) for k in (-1, 1)]; a.L('wood', 1.8, 0, -9, -4.4, -12, vol=1); a.E('aqua', 0, -22.6, 3.4 + .3 * p.sway, 3.4 + .3 * p.sway, vol=1, lift=1); a.tone('white', 4, -1, -24, 0, -24)


# ================================================================== огонь и лёд
class Charodey(Warlock):
    id, name, tier, skill = 'charodey', 'Чародей', 1, 'Огненная стрела'
    smear = 'flame'; sleeve = 'navy'; cuff = 'gold'; size = .93
    look = 'Синяя мантия со звёздами, острая шляпа, посох с огненным камнем. Первые чары, от которых враг горит.'

    def body(self, a, p):
        robe(a, p, 'navy', 11, 15, 59, 'gold', 32, 4, soft=True); [a.star(x, y, 'glow', 1) for x, y in ((23, 50), (38, 53), (27, 39), (37, 41))]; belt(a, 45, 11, 'leath', 'gold'); vial(a, 24, 49, 'flame', .7)
    def head(self, a, p): a.S('brown', 20, 28, 20, 18, 31, 15, 41, 18, 42, 28, vol=2); face(a, p, 'skin', 'brown'); beard(a, 'brown', 3); p.mouth and a.flat('ruby', 0, 31, 29, 36, 29, 36, 32, 31, 32); witchhat(a, 'navy', 'gold', 21, (7, 0), 17, 16, 'ruby')
    def weapon(self, a, p): rod(a, 21, 17, 'wood', 3.2, (-12, 6)); crystal(a, -26, 'flame', .9)
    def fx(self, a, p):
        X = bows.tx(self); send(a, p, self, lambda a, y: (dart(a, 'flame', y, 26, 6), [a.star(k * 6, y + 14 + p.f, 'glow', 1) for k in (-1, 1)]), 26); f = p.f - 7
        if p.cast != 1 and f >= 0: boomfire(a, X, 36, .8, f); blaze(a, X, 60, .8, p.f, 5)


class Ognedyshka(Warlock):
    id, name, tier, skill = 'ogneduv', 'Огнедув', 2, 'Огненный шар'
    smear = 'flame'; sleeve = 'skin'; cuff = 'iron_'; glove = 'leath'; size = .95; aw = 8.6
    look = 'Кузнец, который бросил мехи и стал дуть сам. Опалённая борода, фартук в подпалинах, на посохе жаровня с углями.'

    def legs(self, a, p): legs(a, p, 'coal', 'leath', wide=6.4, w=6.4)
    def body(self, a, p):
        a.S('skin', 18, 35, 24, 31, 38, 31, 44, 35, 42, 48, 20, 48, vol=3); s = p.sway - p.stride * 2; a.S('leath', 23, 33, 39, 33, 41, 45, 43 + s, 57, 31 + s, 58.6, 19 + s, 57, 21, 45, vol=3); a.l('leath', 1, 3, 23, 34, 19, 31); a.l('leath', 1, 3, 39, 34, 43, 31)
        [a.S('black', x, y, x + 3, y - 1, x + 4, y + 2, x + 1, y + 3, vol=0, ink=False) for x, y in ((25, 52), (35, 49), (31, 55))]; belt(a, 46, 11.6, 'red', 'dgold', 4); vial(a, 39, 50, 'flame', .8); vial(a, 23.6, 50, 'ember', .7)
    def head(self, a, p):
        a.S('red', 19, 34, 31, 31, 43, 33, 40, 38, 31, 40, 21, 38, vol=2); face(a, p, 'skin', 'black', evil=True); a.S('red', 20, 19, 21, 11, 29, 6, 38, 8, 42, 14, 42, 19, 31, 16, vol=3); a.S('red', 20, 17, 13, 16, 11 + p.sway, 22, 15, 21, 16 + p.sway, 26, 21, 20, vol=1)
        beard(a, 'ember', 4); [a.l('coal', 1, 1.4, x, 37 - abs(x - 31.5) * .3, x + .6, 41 - abs(x - 31.5) * .5) for x in (28, 31.6, 35)]; [a.tone('flame', 3, x + round(math.sin(p.t * 6.28 + x)), y) for x, y in ((27, 40), (32, 43), (37, 39))]
        a.S('leath', 22, 14, 31, 12, 41, 14, 41, 18, 31, 16.4, 22, 18, vol=1); [a.E('dgold', x, 14.6, 3.6, 3.4, vol=1) for x in (27, 36.6)]; [a.E('glow', x + .4, 14.6, 1.9, 1.8, vol=0, ink=False) for x in (27, 36.6)]
        if p.mouth: a.E(K, 33.6, 30.6, 2.6, 2.2, vol=0, ink=False)
    def weapon(self, a, p):
        rod(a, 17, 17, 'coal', 3.4, (4, 8)); flames(a, 0, -23, 1.05, 'flame', p.t, 4); a.S('coal', -7, -23, 7, -23, 5, -16.6, 0, -15, -5, -16.6, vol=2); a.L('ember', 2, -7, -23, 7, -23, vol=1); [a.E('flame', x, -19.4, 1.1, 1.1, vol=0, ink=False, lift=1) for x in (-3, 0, 3)]
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        def ball(a, y): r = 11; a.S('flame', -r, y + r, -r * .6, y + r * 2.4, 0, y + r * 4, r * .6, y + r * 2.4, r, y + r, 0, y, vol=0, ink=False); a.E('flame', 0, y + r, r, r, vol=2, ink=False); a.E('flame', 0, y + r, r * .62, r * .62, vol=0, ink=False, lift=1); a.E('white', 0, y + r, r * .32, r * .32, vol=0, ink=False, lift=2)
        send(a, p, self, ball, 40); f = p.f - 7
        if p.cast != 1 and f >= 0:
            boomfire(a, X, 40, 1.25, f); ring(a, X, 59, 24 + f * 13, 9 + f * 5, 'flame', 3, 3 - f * .6)
            for i, (x, y) in enumerate(((-42, 60), (42, 60), (-22, 38), (22, 38), (0, 63))): blaze(a, X + x * (.7 + .15 * f), y, .62, p.f + i, 3)


class Piromant(Around):
    id, name, tier, skill = 'piromant', 'Пиромант', 3, 'Огненное кольцо'
    smear = 'flame'; sleeve = 'black'; cuff = 'ember'; glove = 'ember'; size = .94; aw = 8.6
    look = 'Чёрный балахон, подол тлеет и никогда не догорает. Лица нет, только два уголька и железная маска. Посох крутит огненное кольцо.'

    def body(self, a, p):
        robe(a, p, 'black', 12, 17, 60, None, 32, 5); s = p.sway
        fire.fire(a, 31 + s, 60.6, 38, 12.5, p.t, 'flame', 4, .15)
        a.P('ember', 27, 33, 35, 33, 34, 52, 31, 56, 28, 52, vol=2); a.l('flame', 3, 1.4, 31, 36, 29, 41, 33, 45, 31, 51); belt(a, 45, 11.6, 'ember', 'gold')
    def head(self, a, p):
        a.S('ember', 12, 35, 12, 19, 18, 8, 26, 2, 24, -5, 34, 1, 43, 8, 48, 19, 48, 32, 40, 38, 22, 38, vol=3); a.S(K, 18, 30, 19, 18, 28, 12, 38, 13, 43.6, 20, 43, 31, 37, 36, 24, 36, vol=0, ink=False)
        a.S('coal', 21, 27, 31, 25, 42, 27, 41, 32, 36, 37, 27, 37, 22, 33, vol=2); [a.l(K, 0, 1.4, x, 29, x, 34) for x in (27, 31.4, 36)]
        for x in (26.6, 37.6): p.blink or p.hurt or (a.E('flame', x, 21.6, 3, 2.3, vol=0, ink=False, lift=1), a.E('white', x, 21.4, 1.1, 1, vol=0, ink=False, lift=2))
        a.l('flame', 3, 1.6, 15, 32, 15, 20, 21, 10, 28, 5, 37, 7, 44, 14, 45.6, 26)
    def weapon(self, a, p):
        rod(a, 15, 17, 'black', 3.4, (4, 8), 'ember'); t = p.t * 360
        for i in range(10): u, v = d(i * 36 + t * .1 * 3.6); r = 7.4; a.E('flame', u * r, -24 + v * r, 2.6 if i % 2 else 2, 2.6 if i % 2 else 2, vol=0, ink=False, lift=i % 3 - 1)
        a.gem('ruby', 0, -24, 2.8); a.L('ember', 2.4, -4, -16, 4, -16, vol=1)
    def fx(self, a, p):
        f = p.f - 3
        if f < 0: ring(a, 31, 58, 10 + p.f * 4, 4 + p.f * 1.4, 'flame', 3, 2); return
        q = min(1, (f + 1) / 3); rx, ry = 68 * q, 42 * q; n = 16; s = (.7 + .2 * q) * (1 if f < 5 else .6)
        for i in sorted(range(n), key=lambda i: math.sin(i / n * 6.283)):
            z = i / n * 6.283; x, y = 31 + rx * math.cos(z), 52 + ry * math.sin(z); a.use('fxback' if math.sin(z) < 0 else 'fx'); blaze(a, x, y, s, p.f + i, 3)
        a.use('fx')


class Povelitel(Warlock):
    id, name, tier, skill = 'povelitel_plameni', 'Повелитель пламени', 4, 'Огненный дождь'; sk = 'cast'; far = (3,); land = 4; dummy = True
    smear = 'flame'; sleeve = 'red'; cuff = 'gold'; glove = 'gold'; size = .93; aw = 9.4; hand = (51, 42); off = (11, 44)
    look = 'Волосы, борода и корона из живого огня. Золотые наплечники раскалены, на посохе маленькое солнце. По его слову горит небо.'

    def back(self, a, p): tatter(a, p, 'ember', 21, 60, trim='flame', n=7, tw=14)
    def headfire(self, a, p, k):
        fire.fire(a, 31, 35, 31, 45 * k, p.t, 'flame', 1, .62)                    # волосы одним куском: корень за лицом, поэтому между огнём и короной нет просвета
        fire.fire(a, 31, 18, 22, 29 * k, p.t + .3, 'flame', 4, .5)
    def body(self, a, p):
        robe(a, p, 'red', 13, 17, 60, None, 32, 5); fire.fire(a, 31 + p.sway, 60.6, 37, 10, p.t + .4, 'flame', 6, .15); a.P('gold', 26, 33, 36, 33, 34.6, 56, 31, 59, 27.4, 56, vol=2); a.P('ember', 28, 36, 34, 36, 33, 53, 31, 56, 29, 53, vol=1); [a.gem('ruby', 31, y, 1.8) for y in (40, 50)]; belt(a, 45, 12, 'gold', 'ruby', 4)
        for k in (-1, 1): a.S('gold', 31 + k * 7, 35, 31 + k * 9, 29, 31 + k * 17, 27, 31 + k * 23, 33, 31 + k * 21, 40, 31 + k * 12, 38, vol=3); fire.fire(a, 31 + k * 17, 29.5, 11, 14, p.t + k * .2, 'flame', 2 + k)
    def head(self, a, p):
        face(a, p, 'tan', 'flame', evil=True, glow='flame')
        firebeard(a, p, 46, 'flame', 'ember')
        if p.mouth: a.E(K, 33.6, 30, 2.8, 2, vol=0, ink=False)
        a.P('gold', 19, 19, 18, 8, 23, 13, 26, 5, 31, 11, 36.6, 5, 39.6, 13, 44, 8, 43, 19, 31, 16.6, vol=3); a.gem('ruby', 31, 14, 2.4)
    def weapon(self, a, p):
        rod(a, 17, 17, 'gold', 3.2, (-10, 4, 10), 'red'); t = p.t * 45
        for i in range(8): u, v = d(i * 45 + t); a.P('flame', u * 6 - v * 2.4, -25 + v * 6 + u * 2.4, u * 6 + v * 2.4, -25 + v * 6 - u * 2.4, u * 11, -25 + v * 11, vol=1)
        a.E('flame', 0, -25, 6.4, 6.4, vol=1); a.E('white', 0, -25, 3, 3, vol=0, ink=False, lift=2)
    def fx(self, a, p):
        X = bows.tx(self)
        if p.cast != 2 and 2 <= p.f <= 7: h = p.hand; burst(a, h[0], h[1] - 25, 17 + p.f % 2 * 4, 'flame', 10, p.f * 9, 2)
        if p.cast == 1: return
        if p.f >= 2: ring(a, X, 58, 49, 13, 'flame', 2 + p.f % 2, 1.6)
        for i, (x, y, t0) in enumerate(((-40, 56, 3), (4, 62, 4), (31, 54, 4), (-18, 50, 5), (24, 66, 6), (-44, 64, 6), (31, 64, 7))):
            t = p.f - t0; s = .8 + (i == 1) * .5
            if t in (-2, -1):
                with a.at(X + x + t * -6, y + t * 24, 192): dart(a, 'flame', -6 * s, 30 * s, 7 * s)
            elif t == 0: burst(a, X + x, y - 12, 17 * s, 'flame', 10, i * 20, 3); a.E('white', X + x, y - 12, 5 * s, 5 * s, vol=0, ink=False, lift=2)
            elif t > 0: blaze(a, X + x, y, .8 * s, p.f + i, 4)


class Stuzhnik(Warlock):
    id, name, tier, skill = 'stuzhnik', 'Стужник', 2, 'Мороз'
    smear = 'ice'; sleeve = 'teal'; cuff = 'fur'; glove = 'fur'; size = .94
    look = 'Тулуп с меховым капюшоном, в бороде сосульки, нос красный. Посох вырублен из проруби и не тает даже летом.'

    def legs(self, a, p): legs(a, p, 'teal', 'fur', wide=6, w=6.4)
    def body(self, a, p):
        s = p.sway - p.stride * 1.6; a.S('teal', 18, 35, 24, 31, 38, 31, 44, 35, 45, 46, 46 + s, 56, 31 + s, 58, 16 + s, 56, 17, 46, vol=4); a.L('fur', 4.6, 16 + s, 55, 31 + s, 57, 46 + s, 55, vol=1); a.L('fur', 3.6, 31, 33, 31 + s * .5, 55, vol=1); belt(a, 45, 12.4, 'navy', 'silver'); a.P('ice', 21, 47, 25, 47, 23, 54, vol=1)
    def head(self, a, p):
        a.S('teal', 13, 34, 13, 18, 20, 8, 31, 4, 42, 8, 49, 18, 48, 33, 40, 39, 21, 39, vol=3)
        for i in range(13): u, v = d(-150 + i * 25); a.E('fur', 31.4 + u * 14.6, 22.6 + v * 13.6, 4.4, 4.2, vol=1, ink=i % 2 == 0)
        face(a, p, 'pale', 'silver'); a.E('red', 34.6, 26.4, 1.8, 1.5, vol=0, ink=False, lift=1); beard(a, 'silver', 3); p.mouth and a.flat('navy', 0, 31, 29, 36, 29, 36, 32, 31, 32); [a.P('ice', x - 1.6, 35, x + 1.6, 35, x, 42 - abs(x - 31.6), vol=1) for x in (27, 31.6, 36)]
    def weapon(self, a, p): a.P('ice', -1.8, 17, 1.8, 17, 2.2, -16, -2.2, -16, vol=2); a.l('white', 4, 1.2, -.8, 10, -.8, -14); [a.P('ice', x - 2.6, -14, x + 2.6, -14, x * 1.9, -26 + abs(x) * 1.4, vol=2) for x in (-4, 4)]; a.P('ice', -3.6, -14, 3.6, -14, 3, -24, 0, -33, -3, -24, vol=2); a.l('white', 4, 1.2, -1, -17, -.6, -28); a.L('leath', 2.4, -2, -2, 2, 0, vol=1)
    def arrow(self, a, y0, y1=None): shard(a, y0, self.alen)
    def fx(self, a, p):
        X = bows.tx(self); send(a, p, self, lambda a, y: (shard(a, y, 24, 5), flake(a, 0, y + 28, 6, p.f * 30)), 24); f = p.f - 7
        if p.cast != 1 and f >= 0:
            flake(a, X, 34, (16, 21, 24)[f], f * 14, w=(3, 2.4, 1.6)[f]); burst(a, X, 34, (14, 22, 28)[f], 'ice', 10, f * 12, (2.6, 1.8, 1)[f]); g = (f + 1) / 3
            for i in range(6): icicle(a, X + (i - 2.5) * 6.4, 62, -(12 + i * 5 % 8) * g, (i - 2.5) * 5, 'ice', 3.4)
            [a.E('white', X + (i - 2) * 9, 62, 5, 2, vol=0, ink=False) for i in range(5)]


class Vladyka(Warlock):
    id, name, tier, skill = 'vladyka_stuzhi', 'Владыка стужи', 3, 'Ледяная стена'; sk = 'cast'; far = (2,); land = 4
    smear = 'ice'; sleeve = 'white'; cuff = 'ice'; glove = 'ice'; size = .94; aw = 9.2; hand = (51, 42); wlen = 35
    look = 'Ледяная корона, борода до пояса, белая мантия с синим подбоем. Плечи обросли льдом. Где он прошёл, там зима.'

    def back(self, a, p): tatter(a, p, 'navy', 20, 60, trim='ice', n=6, tw=13)
    def body(self, a, p):
        robe(a, p, 'white', 12.6, 16, 60, 'ice', 32, 4); a.P('blue', 26, 34, 36, 34, 35, 55, 31, 58, 27, 55, vol=2); [flake(a, 31, y, 3, y * 9, 'white', 1.1) for y in (49, 55)]; belt(a, 45, 12, 'silver', 'ice')
        for k in (-1, 1): a.S('fur', 31 + k * 6, 35, 31 + k * 9, 30, 31 + k * 17, 29, 31 + k * 22, 35, 31 + k * 18, 40, 31 + k * 11, 39, vol=3); [a.P('ice', 31 + k * (x - 2.4), 32, 31 + k * (x + 2.4), 32, 31 + k * (x * 1.24), 32 - h, vol=2) for x, h in ((12, 9), (16.4, 13), (20, 9))]
    def head(self, a, p):
        a.S('white', 19, 34, 19, 18, 31, 14, 43, 18, 43, 34, vol=2); face(a, p, 'pale', 'white', evil=True, glow='ice'); a.S('white', 21, 26, 26, 28.6, 31, 27.6, 36, 28.6, 42, 26, 42, 35, 37 + p.sway * .4, 45, 32 + p.sway * .8, 52, 27 + p.sway * .4, 45, 21, 35, vol=3); [a.l('white', 1, 1.2, x, 34, x + p.sway * .5, 44) for x in (27, 32, 36.6)]
        if p.mouth: a.flat('navy', 0, 31, 29, 36, 29, 36, 32, 31, 32)
        [a.P('ice', x - 3.6, 18, x + 3.6, 18, x + (x - 31) * .28, -4 + abs(x - 31) * .62, vol=2) for x in (20.6, 41.4, 25.8, 36.2, 31)]; a.L('silver', 3, 19, 18, 31, 16, 43, 18, vol=1); a.gem('blue', 31, 16, 2.2)
    def weapon(self, a, p): rod(a, 19, 17, 'silver', 3.2, (-12, -4, 4), 'blue'); a.P('ice', -2.4, 16, 2.4, 16, 0, 22, vol=1); [a.P('ice', k * 1.6, -15, k * 5.4, -17, k * 9.4, -25, k * 3.4, -20.6, vol=1) for k in (-1, 1)]; flake(a, 0, -32, 12.6, p.t * 20, 'ice', 3.2); a.gem('blue', 0, -32, 3.6); a.P('ice', -2.8, -17, 2.8, -17, 0, -24, vol=1)
    def aura(self, a, p): snow(a, p, 27, 4, 2)
    def arrow(self, a, y0, y1=None): shard(a, y0, self.alen, 4)
    def fx(self, a, p):                                                       # одна льдина на всю клетку, игра ставит три таких в ряд (wall в skills.py)
        X = bows.tx(self); f = p.f - 2
        if p.cast != 2 and 2 <= p.f <= 6: burst(a, p.hand[0], p.hand[1] - 24, 15 + p.f, 'ice', 8, p.f * 11, 1.8)
        if p.cast == 1: return
        q = min(1, (p.f + 1) / 3); a.S('white', X - 27 * q, 60, X - 10, 60 - 8 * q, X + 12, 60 - 8 * q, X + 27 * q, 60, X + 10, 60 + 7 * q, X - 12, 60 + 7 * q, vol=1, ink=False)
        if f < 0: return
        for i, (x, y, h, w) in enumerate(((-13, 57, 36, 11), (12, 56, 42, 12), (-1, 63, 52, 13))):
            g = min(1, max(0, (f + 1 - i * .5) / 2.4)); b = X + x; h *= g * (1 + .08 * (p.f == 5))
            if g <= 0: continue
            a.P('ice', b - w, y, b - w * 1.1, y - h * .5, b - w * .5, y - h * .9, b, y - h * .8, b + w * .35, y - h * 1.04, b + w * .9, y - h * .66, b + w * 1.05, y, vol=5); a.P('white', b - w * .75, y - 3, b - w * .75, y - h * .48, b - w * .45, y - h * .74, b - w * .3, y - 5, vol=0, ink=False); a.l('ice', 1, 1.4, b + w * .2, y - h * .95, b, y - h * .5, b + w * .5, y - 3); a.l('white', 4, 1.4, b + w * .5, y - h * .8, b + w * .7, y - h * .3)
        for i in range(6): t = max(0, 1 - abs(p.f - 4 - i % 2) / 3); t and a.star(X - 24 + i * 9.6, 60 - 50 * t + i * 7 % 13, 'white', 1 + i % 2)


# ================================================================== проклятия
def hexeye(a, x, y, s, f, mat='hex'):
    """дурной глаз над целью"""
    a.S(mat, x - 15 * s, y, x - 7 * s, y - 8 * s, x + 7 * s, y - 8 * s, x + 15 * s, y, x + 7 * s, y + 8 * s, x - 7 * s, y + 8 * s, vol=2); a.E('paper', x, y, 9 * s, 6 * s, vol=0, ink=False, lift=1); a.E(mat, x, y, 4.6 * s, 5.4 * s, vol=1); a.P(K, x, y - 5 * s, x + 1.4 * s, y, x, y + 5 * s, x - 1.4 * s, y, vol=0, ink=False)
    for k in (-1, 0, 1): a.P(mat, x + k * 8 * s - 1.8 * s, y - 7 * s, x + k * 8 * s + 1.8 * s, y - 7 * s, x + k * 11 * s, y - 14 * s, vol=1)


def smoke(a, x, f, mat='hex', n=7, w=17):
    for i in range(n): t = (f / 6 + i / n) % 1; r = (1 - t) * 5 + 1; a.E(mat, x - w + 2 * w * i / (n - 1) + 4 * math.sin(f + i * 2), 60 - 46 * t, r, r, vol=1, ink=False)


class Vedun(Warlock):
    id, name, tier, skill = 'vedun', 'Ведун', 1, 'Порча'; sk = 'cast'; land = 4
    smear = 'hex'; sleeve = 'olive'; cuff = 'brown'; size = .94
    look = 'Лесной знахарь в шляпе из мухомора: пучки трав на поясе, посох с глазом, который моргает не вовремя.'

    def body(self, a, p):
        robe(a, p, 'olive', 11, 15, 59, None, 32, 4); a.S('brown', 17, 34, 24, 31, 38, 31, 45, 34, 41, 41, 31, 44, 21, 41, vol=3); belt(a, 46, 11, 'tan', 'obone')
        leaves(a, ((22, 50, 150), (25, 52, 185), (28, 50, 210))); vial(a, 38, 50, 'hex', .75); [a.E('obone', x, y, 1.6, 1.6, vol=1) for x, y in ((24, 37), (28, 39.6), (33, 39.8), (38, 37))]
    def head(self, a, p):
        a.S('grey', 19, 32, 19, 18, 31, 15, 43, 18, 43, 32, 40, 24, 22, 24, vol=2); face(a, p, 'skin', 'grey', evil=True); a.S('grey', 21, 27, 26, 29, 32, 28, 40, 27, 41, 33, 36, 38, 34 + p.sway, 46, 30 + p.sway * .6, 38, 23, 35, vol=2); p.mouth and a.flat('ruby', 0, 31, 29, 36, 29, 36, 32, 31, 32)
        a.S('linen', 18, 17.6, 31, 15, 45, 17, 42, 20.4, 31, 19, 21, 21, vol=1); a.S('wine', 10, 17, 14, 7, 23, 0, 33, -2, 43, 2, 50, 10, 52, 17, 42, 15.6, 31, 14, 20, 15.8, vol=4); [a.E('linen', x, y, r, r * .8, vol=1, ink=False) for x, y, r in ((20, 8, 2.6), (30, 4, 3), (40, 7, 2.4), (45, 13, 2), (15, 13.4, 1.7), (30, 11, 2))]
    def weapon(self, a, p):
        rod(a, 19, 17, 'wood', 3.4); a.S('wood', -1.8, -16, -7, -21, -7, -29, -2, -33, -4.4, -28, -4.6, -22, 0, -19, 4.6, -22, 4.4, -28, 2, -33, 7, -29, 7, -21, 1.8, -16, vol=1); a.E('paper', 0, -25, 4, 3.6, vol=1)
        if p.blink: a.l('hex', 1, 1.6, -3.6, -25, 3.6, -25)
        else: a.E('hex', .4, -25, 2, 2.4, vol=0, ink=False); a.tone(K, 0, 0, -25)
        leaves(a, ((-3, -12, 220), (3, -11, 140)))
    def fx(self, a, p):
        X = bows.tx(self)
        if p.cast != 2 and p.f <= 6: burst(a, p.hand[0], p.hand[1] - 25, 8 + p.f * 2, 'hex', 8, p.f * 13, 1.6)
        if p.cast != 1 and p.f >= 3: s = min(1, (p.f - 2) / 2); hexeye(a, X, 0 - 3 * math.sin(p.f), s, p.f); smoke(a, X, p.f); ring(a, X, 60, 18 * s, 6 * s, 'hex', 3, 2)


class Chernoknizhnik(Warlock):
    id, name, tier, skill = 'chernoknizhnik', 'Чернокнижник', 2, 'Высасывание'
    smear = 'ruby'; sleeve = 'wine'; cuff = 'black'; glove = 'pale'; size = .95; off = (12, 42); wlen = 27
    look = 'Высокий ворот, прилизанные волосы, бледное лицо сытого упыря. Чёрная книга сама листает страницы и пьёт чужую кровь.'

    def back(self, a, p): tatter(a, p, 'black', 18, 59, n=5, tw=12); [a.S('black', 31 + k * 6, 36, 31 + k * 17, 34, 31 + k * 20, 20, 31 + k * 17, 11, 31 + k * 12, 20, vol=2) for k in (-1, 1)]; [a.S('red', 31 + k * 6, 35, 31 + k * 14, 33, 31 + k * 17, 21, 31 + k * 15.6, 16, 31 + k * 11, 22, vol=1, ink=False) for k in (-1, 1)]
    def body(self, a, p): robe(a, p, 'wine', 11, 14, 59, None, 32, 4); a.P('black', 27, 33, 35, 33, 34, 55, 31, 58, 28, 55, vol=2); [a.E('ruby', 31, y, 1.4, 1.4, vol=0, ink=False, lift=1) for y in (37, 41, 50, 54)]; belt(a, 45.6, 11, 'black', 'ruby'); chain(a, 21, 47, 27, 50, 'silver')
    def head(self, a, p):
        a.S('grey', 20, 30, 19, 17, 25, 11, 36, 10, 42, 16, 43, 28, 40, 21, 23, 21, vol=2); face(a, p, 'pale', 'grey', evil=True, glow='ruby'); a.S('grey', 20, 22, 19.4, 13, 26, 7.6, 36, 7.4, 43, 13, 42.6, 21, 38, 16, 33, 20.6, 29, 15.6, 23, 17, vol=3); a.l('grey', 4, 1.4, 25, 10.6, 35, 9.6)
        [a.l('grey', 1, 1.6, 33 + k * .6, 28.6, 33 + k * 4.4, 28.8, 33 + k * 7.4, 27) for k in (-1, 1)]; a.l('ruby', 0, 1.2, 30.4, 30.8, 36, 30.8); [a.P('white', x - 1, 30.8, x + 1, 30.8, x, 33, vol=0, ink=False) for x in (31.4, 35)]; a.S('grey', 30, 33.4, 33.2, 32.6, 36.4, 33.4, 35.4, 37, 33.4 + p.sway * .4, 41.6, 31, 37, vol=1)      # узкая острая бородка, тонкие усы, клыки
    def offhand(self, a, p): b = 1.6 * math.sin(p.t * 6.28); a.star(-9, -13 + b, 'ruby', 1); a.star(7, -15 - b, 'ruby', 1); bookopen_at(a, b); self.palm(a)
    def weapon(self, a, p):
        rod(a, 17, 17, 'black', 3, (-9, 6), 'ruby')
        for k in (-1, 1): a.S('silver', k * 1, -15, k * 7, -18, k * 8, -25, k * 4.6, -31, k * 5.4, -25, k * 3.6, -20, vol=1)
        a.E('ruby', 0, -24, 4.2, 4.6, vol=2); a.E('white', -1.2, -25.6, 1.1, 1.3, vol=0, ink=False, lift=1); a.S('ruby', -1.4, -19.6, 1.4, -19.6, .2 + p.sway * .4, -13, vol=0, ink=False)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7; h = p.hand
        send(a, p, self, lambda a, y: (dart(a, 'ruby', y, 24, 5, 'pale'), [a.E('ruby', k * 5, y + 18 + 4 * k, 1.8, 1.8, vol=0, ink=False) for k in (-1, 1)]), 24)
        if p.cast != 1 and f >= 0:
            burst(a, X, 36, (14, 20, 24)[f], 'ruby', 9, f * 16, (3, 2.2, 1.2)[f])
            for i in range(9): q = i / 9 * 6.28 + f * .8; r = (22, 14, 6)[f]; a.E('ruby', X + r * math.cos(q), 36 + r * math.sin(q), 3 - f * .4, 3.4 - f * .4, vol=0, ink=False, lift=i % 2)
            a.E('ruby', X, 36, 5 + f * 2, 5 + f * 2, vol=2); a.E('white', X - 2, 34, 2, 2, vol=0, ink=False)
        if p.cast != 2 and p.f >= 7: ring(a, 31, 34, 28, 30, 'ruby', 3, 2); [a.star(12 + i * 12, 46 - (p.f - 6) * 9 + i % 2 * 6, 'ruby', 2) for i in range(4)]


def bookopen_at(a, b):
    with a.at(-1, -5 + b): bookopen(a, .92, 'black', -6, 'ruby')


class Proklinatel(Warlock):
    id, name, tier, skill = 'proklinatel', 'Проклинатель', 3, 'Проклятие'; sk = 'cast'; land = 4
    smear = 'hex'; sleeve = 'dusk'; cuff = 'linen'; glove = 'linen'; size = .93; aw = 8.6
    look = 'Лицо закрыто холстом с нарисованным глазом, руки забинтованы. На посохе висят куклы его должников, в каждой иголки.'

    def back(self, a, p): tatter(a, p, 'purp', 19, 60, n=7, tw=13)
    def body(self, a, p):
        robe(a, p, 'dusk', 12, 15, 60, 'hex', 32, 5); [a.L('linen', 2.6, 20 + i, 35 + i * 5, 41 - i, 38 + i * 5, vol=1) for i in range(2)]; belt(a, 46, 11.6, 'linen', 'hex'); [a.l('hex', 3, 1.4, *q) for q in ((26, 50, 28, 54, 26, 57), (36, 49, 34, 53, 36, 57))]
        for x in (21, 41): a.L('linen', 2, x, 47, x, 50, vol=0); a.E('linen', x, 52, 2.2, 2.4, vol=1); a.tone('red', 2, x, 52)
    def head(self, a, p):
        a.S('purp', 13, 35, 12, 20, 17, 9, 25, 3, 31, -6 + p.sway * .5, 38, 3, 45, 9, 50, 20, 49, 35, 40, 39, 22, 39, vol=4); a.S('linen', 20, 14, 31, 11, 43, 14, 43.6, 28, 41, 38 + p.sway * .6, 36, 35, 32, 42 + p.sway * .6, 27, 36, 22, 39 + p.sway * .6, 19.4, 28, vol=3)
        o = 0 if p.blink or p.hurt else 1; a.S('hex', 22, 23, 27, 18 + (1 - o) * 4, 36, 18 + (1 - o) * 4, 41.6, 23, 36, 28 - (1 - o) * 4, 27, 28 - (1 - o) * 4, vol=1)
        if o: a.E('paper', 31.8, 23, 5.6, 3.6, vol=0, ink=False, lift=1); a.E('ruby', 31.8 + (1.4 if p.pose == 'attack' else 0), 23, 2.6, 3, vol=0, ink=False); a.tone(K, 0, 31, 22, 31, 23)
        [a.l('hex', 1, 1.4, x, 29, x + (x - 32) * .1, 33) for x in (25, 32, 38.6)]; [a.L('steel', 1.4, x, y, x + q, y - 6, vol=0) for x, y, q in ((22, 13, -3), (41, 13, 3))]; a.l('gold', 3, 1.6, 21, 14, 31, 11.6, 42.6, 14)
    def weapon(self, a, p):
        rod(a, 27, 17, 'dusk', 3.2, (-2, 6), 'linen'); a.L('dusk', 2.8, -8, -26, 8, -28, vol=1); s = p.sway * 5
        for x, m in ((-7, 'linen'), (7, 'tan')):
            with a.at(x, -26, s): a.l('linen', 3, 1, 0, 0, 0, 4); a.E(m, 0, 6, 2.4, 2.4, vol=1); a.S(m, -2, 8, 2, 8, 3, 14, -3, 14, vol=1); a.L(m, 1.6, -4, 10, 4, 10, vol=0); a.l('steel', 4, 1, 2, 7, 5, 4); a.tone('red', 2, 0, 11)
        a.E('hex', 0, -30, 2.8, 2.8, vol=1); a.tone('white', 4, -1, -31)
    def fx(self, a, p):
        X = bows.tx(self)
        if p.cast != 2 and p.f <= 6: ring(a, 31, 30, 10 + p.f * 5, 12 + p.f * 5, 'hex', 3, 1.8)
        if p.cast == 1 or p.f < 2: return
        f = p.f; s = min(1, (f - 1) / 2); a.S('hex', X - 14 * s, 2, X - 13 * s, -10 * s, X, -16 * s, X + 13 * s, -10 * s, X + 14 * s, 2, X + 8 * s, 7, X + 7 * s, 12 * s, X - 7 * s, 12 * s, X - 8 * s, 7, vol=3); [a.S(K, X + k * 2, 1, X + k * 4, -5, X + k * 10, -4, X + k * 9, 3, X + k * 5, 4, vol=0, ink=False) for k in (-1, 1)]; [a.E('ruby', X + k * 6, -.6, 1.7, 1.7, vol=0, ink=False, lift=1) for k in (-1, 1)]; [a.l(K, 0, 1.4, X + q, 6, X + q, 11 * s) for q in (-4, 0, 4)]
        smoke(a, X, f, 'hex', 8, 20)
        for i, (x, y, q) in enumerate(((-16, 26, 62), (17, 34, -68), (-15, 46, 84))):                              # три гвоздя, как в куклу
            t = f - 3 - i * .7; r = max(0, 1 - t) * 22 if t > 0 else 40
            if t > 0: u, v = d(q + 90); w = 1 if x > 0 else -1; a.L('steel', 2.4, X + x + w * r, y, X + x * .3 + w * r, y + (-q / 40) * 2, vol=1); a.L('steel', 5, X + x + w * r, y - 2, X + x + w * r, y + 2, vol=1); t > 1 and t < 2 and burst(a, X + x * .3, y, 7, 'ruby', 7, i * 20, 1.6)
        ring(a, X, 60, 20, 6, 'hex', 3, 2.2); [chain(a, X - 20, 58 - k * 9, X + 20, 52 - k * 9, 'dusk') for k in range(2) if f >= 5]


class ChernyKoldun(Around):
    id, name, tier, skill = 'cherny_koldun', 'Чёрный колдун', 4, 'Жатва душ'
    smear = 'viol'; sleeve = 'black'; cuff = 'viol'; glove = 'pale'; size = .9; aw = 9.4; hand = (51, 42); off = (10, 44); cast = dict(hand=(53, 26), wa=6, off=(6, 26), lean=0, bob=-2)
    look = 'Под рогатым капюшоном темнота и два фиолетовых огня. Вокруг кружат чужие души. Чем больше смертей рядом, тем он сильнее.'

    def back(self, a, p): tatter(a, p, 'night', 23, 61, trim='viol', n=8, tw=16)
    def body(self, a, p):
        robe(a, p, 'black', 13, 17, 61, None, 31, 5); a.P('night', 25, 33, 37, 33, 35, 56, 31, 60, 27, 56, vol=2); [a.l('viol', 3, 1.5, *q) for q in ((31, 38, 28, 42, 31, 47, 34, 42, 31, 38), (31, 47, 31, 55), (28.6, 51, 33.4, 51))]; belt(a, 46, 12, 'viol', 'silver', 3)
        for k in (-1, 1): a.S('night', 31 + k * 6, 36, 31 + k * 8, 29, 31 + k * 17, 27, 31 + k * 24, 32, 31 + k * 22, 40, 31 + k * 12, 39, vol=3); smallskull(a, 31 + k * 17, 33, .9, 0, 'bone', 'viol')
    def head(self, a, p):
        for k in (-1, 1):
            with a.at(31 + k * 12, 10, 0, k, 1): a.S('dbone', -4, 3, 3, 4, 10, 0, 13, -8, 9, -16, 9.6, -8, 5, -3, -1, -4, vol=3); [a.l('dbone', 1, 1.2, x, y, x + 2.6, y + 2) for x, y in ((3, -2), (7, -3), (9.6, -7))]
        a.S('black', 11, 36, 11, 20, 16, 9, 25, 3, 38, 3, 47, 10, 51, 21, 50, 36, 40, 40, 22, 40, vol=4); a.S(K, 17, 31, 18, 18, 27, 11, 38, 12, 44.6, 20, 44, 32, 37, 38, 24, 38, vol=0, ink=False); a.l('viol', 3, 1.6, 15, 34, 14.6, 20, 21, 10, 29, 6.6, 38, 7.6, 46, 15, 47, 30)
        for k, x in ((-1, 26), (1, 38)):
            if not (p.blink or p.hurt): a.P('viol', x - 4, 21 + k * 1.6, x + 4, 21 - k * 1.6, x + 1, 26, vol=0, ink=False, lift=1); a.tone('white', 4, x, 22.6)
        if p.mouth: a.S('viol', 27, 31, 32, 29.6, 37, 31, 32, 35, vol=0, ink=False, lift=-1)
    def weapon(self, a, p):
        rod(a, 23, 18, 'black', 3.4, (-10, 2, 8), 'viol'); a.S('silver', -1, -22, 6, -27, 12, -26, 15, -18, 9, -22, 1, -17, vol=2); a.l('white', 4, 1.2, 5, -25.6, 11, -24.6); smallskull(a, 0, -25, 1.05, 0, 'bone', 'viol'); flames(a, 0, -30, .6, 'viol', p.t, 3)
    def aura(self, a, p):
        for i in range(3):
            q = i / 3 * 6.283 + p.t * 6.283 / 3; x, y = 31 + 27 * math.cos(q), 40 + 9 * math.sin(q); a.use('fxfront' if math.sin(q) > 0 else 'fxback'); soul(a, x, y, .62, -1 if math.sin(q) > 0 else 1)
        a.use('fxback')
    def fx(self, a, p):
        for i in range(6):
            q = i / 6 * 6.283 + .4; t = min(1, max(0, (p.f - i % 3 * .7) / 5)); r = 74 * (1 - t); x, y = 31 + r * math.cos(q), 36 + r * .62 * math.sin(q)
            if 0 < t < 1: soul(a, x, y, 1.05, -1 if math.cos(q) > 0 else 1); a.l('viol', 3, 1.4, x + 6 * math.cos(q), y + 4 * math.sin(q), x + 13 * math.cos(q), y + 9 * math.sin(q))
        if p.f >= 4: g = p.f - 4; burst(a, 31, 34, 24 + g * 7, 'viol', 14, g * 9, 2.4 - g * .4 if g < 4 else .9); ring(a, 31, 60, 22 + g * 5, 7 + g * 1.4, 'viol', 3, 2)


def wisp(a, x, y, ph, mat='soul'):
    """летающий огонёк: целая капля с круглым низом, язычок качается"""
    k = 1.8 * math.sin(ph * 12.566); a.S(mat, x - 4.6, y + .6, x - 3.6, y - 3.4, x - .6 + k * .4, y - 6.4, x + k, y - 11, x + 2.2 + k * .4, y - 5.6, x + 4.4, y - 1.6, x + 4, y + 2.6, x, y + 4.8, x - 3.8, y + 3, vol=2); a.E('white', x + .2, y + .8, 1.7, 2.1, vol=0, ink=False)


def soul(a, x, y, s, k=1):
    """душа: круглая голова и хвостик"""
    with a.at(x, y, 0, s * k, s): a.S('soul', -14, 2, -8, -1, -5, -6, 1, -8, 6, -5, 7, 1, 3, 5, -3, 5, -8, 3, vol=2); a.E(K, 0, -2, 1.4, 2, vol=0, ink=False); a.E(K, 4.4, -2, 1.3, 1.9, vol=0, ink=False); a.E(K, 2.4, 2.4, 1.2, 1.5, vol=0, ink=False)


# ================================================================== духи
class Shaman(Around):
    id, name, tier, skill = 'shaman', 'Шаман', 2, 'Зов духа'
    smear = 'aqua'; sleeve = 'tan'; cuff = 'fur'; size = .9; aw = 8.4; offfree = False; off = (12, 43)
    look = 'Оленьи рога на меховой шапке, лицо в белой краске, бубен в руке. Стучит, пока из темноты не прилетит Огонёк.'

    def legs(self, a, p): legs(a, p, 'tan', 'fur', wide=6, w=6)
    def body(self, a, p):
        s = p.sway - p.stride * 1.6; a.S('tan', 18, 35, 24, 31, 38, 31, 44, 35, 44, 46, 44 + s, 53, 18 + s, 53, 18, 46, vol=4); [a.L('tan', 1.8, x + s, 52, x + (x - 31) * .06 + s * 1.5, 58, vol=0) for x in range(19, 45, 4)]; a.l('red', 2, 2, 18, 50, 24, 48, 31, 50, 38, 48, 44, 50); a.l('aqua', 3, 1.4, 19, 47.6, 25, 45.6, 31, 47.6, 37, 45.6, 43, 47.6)
        furcollar(a, 'dfur', 14, 35, 4.6); [a.P('white', x - 1.2, 38, x + 1.2, 38, x, 43, vol=0) for x in (25, 29, 33, 37)]
    def head(self, a, p):
        for k in (-1, 1):
            pts = lambda *q: [v if i % 2 else 31 + k * v for i, v in enumerate(q)]
            a.L('wood', 3, *pts(9, 10, 16, 4, 22, 0, 23, -6), vol=1); a.L('wood', 2.4, *pts(15, 4, 13, -4), vol=1); a.L('wood', 2.4, *pts(21, 0, 27, -1), vol=1)
        a.S('grey', 19, 34, 19, 18, 31, 14, 43, 18, 43, 34, 40, 24, 22, 24, vol=2); face(a, p, 'tan', 'grey'); beard(a, 'grey', 4); a.l(K, 0, 1.2 + 1.6 * p.mouth, 31, 31.4, 35.6, 31.4); a.l('white', 4, 1.8, 24, 27, 28, 28); a.l('white', 4, 1.8, 36, 28, 40, 27); a.l('white', 4, 1.6, 31, 19, 31, 22); a.l('aqua', 3, 1.4, 25, 30, 28, 31)
        a.S('dfur', 17.6, 19.6, 18.6, 11, 25, 7, 37, 7, 43.4, 11, 44.4, 19.6, 38.4, 16.8, 31, 18, 23.6, 16.8, vol=4); [a.l('dfur', 3, 1.2, x, 10, x - .6, 14) for x in (23, 27.4, 32, 36.4, 40)]
    def offhand(self, a, p):
        b = (p.f % 2) if p.pose == 'skill' and p.f < 7 else 0
        with a.at(0, 0, 0, 1 + .07 * b): a.E('wood', 0, 0, 9.6, 9.6, vol=1); a.E('paper', 0, 0, 7.6, 7.6, vol=1); a.l('red', 2, 1.6, -5, 0, 5, 0); a.l('red', 2, 1.6, 0, -5, 0, 5); a.E('aqua', 0, 0, 2.6, 2.6, vol=0, ink=False)
        [a.E('dgold', *(v * 9.4 for v in d(q)), 1.4, 1.4, vol=1) for q in (100, 180, 260)]
    def weapon(self, a, p):
        rod(a, 20, 17, 'wood', 3, (-12, 5), 'red'); smallskull(a, 0, -24, .95, 0, 'bone', 'aqua'); [feather(a, x, -19, q, m, .62, p.sway) for x, q, m in ((-2, 200, 'red'), (2, 160, 'aqua'))]; [a.P('bone', k * 3, -28, k * 6, -30, k * 7, -35, k * 4, -31, vol=1) for k in (-1, 1)]
    def calls(self): return [(62, 60, 0)]
    def fx(self, a, p): call(a, p, self, self.calls())


def call(a, p, u, where):
    """на соседней клетке вихрь огоньков сгущается, на кадре 4 там встаёт сам Огонёк. Его рисует игра (summon в skills.py), здесь только чары"""
    if p.f <= 5: [ring(a, *(12, 36), 8 + ((p.f + i * 2) % 5) * 5, 8 + ((p.f + i * 2) % 5) * 5, 'aqua', 3, 1.8) for i in range(2)]
    for x, y, t0 in where:
        X = 31 + x / u.size; f = p.f - t0
        if f < 1: continue
        if f < 4:
            for i in range(9): q = i / 9 * 6.283 + f * 1.1; r = (12, 9, 5)[f - 1]; a.E('aqua', X + r * math.cos(q), y - 24 + r * 1.6 * math.sin(q), 2.4, 2.4, vol=0, ink=False, lift=i % 2)
            burst(a, X, y - 24, f * 4, 'aqua', 8, f * 15, 1.6)
        elif f < 7: [a.star(X - 9 + i * 4.4, y - 8 - (i * 13 + f * 9) % 44, 'aqua', 1 + i % 2) for i in range(5)]
        ring(a, X, y, 10 + f % 3, 4, 'aqua', 3, 1.8)


class Zaklinatel(Shaman):
    id, name, tier, skill = 'zaklinatel_dukhov', 'Заклинатель духов', 3, 'Круг духов'
    smear = 'soul'; sleeve = 'teal'; cuff = 'gold'; glove = 'tan'; size = .9; aw = 9; hand = (51, 42); off = (11, 43)
    look = 'Лицо под деревянной личиной с перьями, плащ из совиных крыльев. Духи слушаются маски, а не того, кто под ней.'

    def legs(self, a, p): legs(a, p, 'teal', 'fur', wide=6.4, w=6)
    def back(self, a, p):
        s = p.sway
        for k in (-1, 1): [a.S('dfur' if i % 2 else 'fur', 31 + k * (8 + i * 2.4), 33 + i, 31 + k * (13 + i * 2.6), 34 + i, 31 + k * (16 + i * 2.2) + s, 61 - i * 4.6, 31 + k * (10 + i * 2.4) + s, 58 - i * 4.6, vol=2) for i in (0, 1, 2, 3, 4)]
    def body(self, a, p):
        robe(a, p, 'teal', 11.6, 13, 59, 'gold', 32, 4); a.l('soul', 3, 1.8, 31, 36, 27, 40, 31, 44, 35, 40, 31, 36); [a.P('white', x - 1.4, 34.6, x + 1.4, 34.6, x, 40 - abs(x - 31) * .2, vol=0) for x in (21, 24.6, 37.4, 41)]; belt(a, 47, 11.4, 'red', 'gold'); [a.L('red', 2.6, x, 48, x + p.sway, 56, vol=1) for x in (27.4, 34.6)]
    def head(self, a, p):
        for i in range(9): q = -80 + i * 20; feather(a, 31.4 + d(q)[0] * 14, 18 + d(q)[1] * 10, q, ('red', 'gold', 'soul')[i % 3], .7, p.sway * .4)
        a.S('wood', 17, 24, 18, 12, 25, 6, 38, 6, 45, 12, 46, 24, 43, 35, 36, 41, 27, 41, 20, 35, vol=5); a.P('red', 30, 7, 34, 7, 33, 21, 31, 21, vol=0, ink=False); [a.l('white', 4, 1.8, 31.8 + k * 10, 29, 31.8 + k * 6, 31) for k in (-1, 1)]; [a.l('white', 4, 1.8, 31.8 + k * 10.6, 32, 31.8 + k * 6.6, 34) for k in (-1, 1)]
        for x in (25.6, 38.4):
            a.E(K, x, 20.6, 4.2, 3.8, vol=0, ink=False)
            if not (p.blink or p.hurt): a.E('soul', x, 20.6, 2.4, 2.2, vol=0, ink=False, lift=1); a.tone('white', 4, x, 20)
        a.P('wood', 30, 21, 34, 21, 35.4, 29, 28.6, 29, vol=2); m = 2.4 if p.mouth else 0; a.S(K, 26, 32.6, 32, 31.4, 38, 32.6, 37, 36 + m, 32, 37.6 + m, 27, 36 + m, vol=0, ink=False); [a.P('white', x - 1.4, 32.4, x + 1.4, 32.4, x, 35, vol=0, ink=False) for x in (28.6, 32, 35.4)]
    def weapon(self, a, p):
        rod(a, 14, 17, 'wood', 3.6, (4, 9), 'red'); a.S('wood', -5, -14, -6, -22, -4, -30, 4, -30, 6, -22, 5, -14, vol=3); [a.E(K, x, -24, 1.6, 1.9, vol=0, ink=False) for x in (-2.4, 2.4)]; [a.tone('soul', 3, x, -24) for x in (-2, 3)]; a.S(K, -2.6, -19.6, 2.6, -19.6, 1.6, -16.8, -1.6, -16.8, vol=0, ink=False); a.L('red', 2, -5.6, -28, 5.6, -28, vol=0); flames(a, 0, -31, .7, 'soul', p.t, 3)
    def offhand(self, a, p): flames(a, 0, -5, .8, 'soul', p.t, 3); self.palm(a)
    def arrow(self, a, y0, y1=None):
        """дух с разинутой пастью: летит головой вперёд, хвост огня позади"""
        a.S('soul', 0, y0, 5, y0 + 3, 5.4, y0 + 9, 3, y0 + 14, 3.6, y0 + 21, .6, y0 + 17, -1, y0 + 24, -2.6, y0 + 16, -5.4, y0 + 18, -5.4, y0 + 8, -4.6, y0 + 3, vol=2, ink=False); [a.E(K, k * 2.2, y0 + 7, 1.3, 1.6, vol=0, ink=False) for k in (-1, 1)]; a.E(K, 0, y0 + 3, 1.5, 1.6, vol=0, ink=False)
    def spook(self, a, p):
        """порча по-своему: зелёные духи вьются вокруг врага, над ним встаёт деревянная личина"""
        X = bows.tx(self); f = p.f
        if p.cast != 2 and f <= 6: burst(a, p.hand[0], p.hand[1] - 25, 8 + f * 2, 'soul', 8, f * 13, 1.6); [wisp(a, p.hand[0] + 12 * math.cos(f + i * 2.1), p.hand[1] - 25 + 7 * math.sin(f + i * 2.1), f / 9 + i / 3) for i in range(3)]
        if p.cast != 1 and f >= 3:
            s = min(1, (f - 2) / 2); w = 1.5 * math.sin(f)
            for i in range(4):
                q = i * 1.571 + f * .75; a.use('fxback' if math.sin(q) < 0 else 'fx'); wisp(a, X + 21 * s * math.cos(q), 40 + 11 * math.sin(q) - i * 3, f / 9 + i / 4)
            a.use('fx'); ring(a, X, 60, 19 * s, 6 * s, 'soul', 3, 2)
            with a.at(X, -8 + w, 0, .74 * s), a.at(-32, -22):
                for i in range(7): feather(a, 31.6 + d(-66 + i * 22)[0] * 14, 16 + d(-66 + i * 22)[1] * 10, -66 + i * 22, ('red', 'gold', 'soul')[i % 3], .7, 0)
                a.S('wood', 17, 24, 18, 12, 25, 6, 38, 6, 45, 12, 46, 24, 43, 35, 36, 41, 27, 41, 20, 35, vol=5); [a.E(K, x, 20.6, 4.6, 4.2, vol=0, ink=False) for x in (25.6, 38.4)]; [a.E('soul', x, 20.6, 2.8, 2.6, vol=0, ink=False, lift=1) for x in (25.6, 38.4)]; a.S(K, 25, 31, 32, 29.6, 39, 31, 37, 38, 32, 39.6, 27, 38, vol=0, ink=False); [a.P('white', x - 1.6, 31, x + 1.6, 31, x, 34.4, vol=0, ink=False) for x in (28, 32, 36)]
    stead = dict(vedun='spook')      # чужие умения в своём виде: порча Ведуна зелёная, а не фиолетовая
    def aura(self, a, p):
        for i in range(3): q = i / 3 * 6.283 + p.t * 6.283 / 3; a.use('fxfront' if math.sin(q) > 0 else 'fxback'); x, y = 31 + 26 * math.cos(q), 50 + 7 * math.sin(q); wisp(a, x, y - 1, p.t + i / 3)
        a.use('fxback')
    def calls(self): return [(62, 60, 0), (-57, 60, 0)]


# ================================================================== некромантия
def grave(a, X, y, f, h, mat='soul'):
    """земля трескается, из неё светит, вокруг комья"""
    g = min(1, f / 2); a.S(K, X - 17 * g, y, X, y - 4.4 * g, X + 17 * g, y, X, y + 4.4 * g, vol=0, ink=False); a.S(mat, X - 12 * g, y, X, y - 2.8 * g, X + 12 * g, y, X, y + 2.8 * g, vol=0, ink=False, lift=1)
    for k in (-1, 1): a.l(mat, 3, 1.8, X + k * 14 * g, y, X + k * 11 * g, y - 50 * g * h)
    for i in range(6): t = (f / 5 + i / 6) % 1; a.star(X - 11 + i * 4.4, y - 46 * t, mat, 1 + i % 2)
    for i in range(6): k = -1 if i % 2 else 1; a.S('dfur', X + k * (13 + i * 1.6) - 3, y + 2, X + k * (13 + i * 1.6), y - 2 - (6 * math.sin(f) if f < 4 else 0), X + k * (13 + i * 1.6) + 3, y + 2, vol=1)


class Grobokopatel(Warlock):
    id, name, tier, skill = 'grobokopatel', 'Гробокопатель', 1, 'Кости'; sk = 'cast'; land = 4; dummy = False; where = ((0, 60, 2),)
    smear = 'soul'; sleeve = 'dusk'; cuff = 'leath'; glove = 'leath'; size = .93; wlen = 29; wa = 3; kind = 'swing'; swidth = 9
    look = 'Помятый цилиндр, фонарь и лопата вместо посоха. Бьёт ею сплеча, а кого закопал сам, те вылезают на свист.'

    def legs(self, a, p): legs(a, p, 'dusk', 'leath', wide=6, w=6)
    def body(self, a, p):
        s = p.sway - p.stride * 1.6; a.S('dusk', 18, 35, 24, 31, 38, 31, 44, 35, 43, 46, 45 + s, 56, 36 + s, 55, 31, 46, 26 + s, 55, 17 + s, 56, 19, 46, vol=4); a.P('linen', 28, 32, 35, 32, 31.6, 41, vol=1); a.P('wine', 30, 33, 33, 33, 32.6, 40, 31.4, 42, 30.4, 40, vol=0); [a.E('dgold', 33, y, 1.1, 1.1, vol=0, ink=False) for y in (44, 48)]
        belt(a, 46.6, 11.4, 'leath', 'silver'); [a.S('dfur', x, y, x + 3, y - 1, x + 3.6, y + 2, vol=0, ink=False) for x, y in ((21, 52), (39, 50), (23, 40))]
    def head(self, a, p):
        a.S('grey', 19, 32, 19, 18, 31, 15, 42, 18, 43, 31, 40, 23, 23, 23, vol=2); face(a, p, 'pale', 'grey', evil=True); a.S('grey', 21, 26, 24, 31, 28, 33.6, 34, 34, 39, 31, 42, 25.6, 41, 33, 36, 37, 28, 37, 22, 33, vol=1); a.S('red', 20, 36, 31, 34, 42, 36, 38, 40, 31, 41, 24, 40, vol=1)
        with a.at(31, 17, -5): a.S('dusk', -10, 0, -9, -9, -11, -18, 0, -20, 11, -18, 9, -9, 10, 0, vol=4); a.S('dusk', -17, 1, -10, -2, 10, -2, 17, 1, 10, 3.4, 0, 4, -10, 3.4, vol=2); a.L('soul', 3, -9.6, -4, 0, -3, 9.6, -4, vol=1); a.l('dusk', 0, 1.4, 4, -18, 2, -13, 5, -10)
    def offhand(self, a, p):
        with a.at(0, 1, p.sway * 5): a.l('iron_', 3, 1.4, 0, 0, 0, 3); a.P('coal', -4, 3, 4, 3, 5, 5, -5, 5, vol=1); a.R('soul', -3.6, 5, 7.4, 8, vol=1); a.E('white', 0, 9.4, 1.6, 2.4, vol=0, ink=False); a.l('coal', 0, 1.2, -3.6, 5, -3.6, 13); a.l('coal', 0, 1.2, 3.6, 5, 3.6, 13); a.R('coal', -5, 13, 10, 2, vol=1)
        self.palm(a)
    def weapon(self, a, p): rod(a, 14, 13, 'wood', 3.2); a.L('wood', 3, -4, 13, 4, 13, vol=1); a.S('steel', -5.4, -13, -6, -22, -3.6, -27, 0, -31, 3.6, -27, 6, -22, 5.4, -13, 0, -11.6, vol=3); a.l('steel', 1, 1.4, 0, -14, 0, -25); a.l('soul', 3, 1.8, -5.4, -23, -3.4, -27, 0, -30.6, 3.4, -27, 5.4, -23)
    def fx(self, a, p):
        X = bows.tx(self)
        if p.cast != 2 and 1 <= p.f <= 6: burst(a, p.hand[0], p.hand[1] - 24, 9 + p.f * 1.6, 'soul', 8, p.f * 13, 1.6)
        if p.cast == 1: return
        for x, y, t0 in self.where:
            f = p.f - t0
            if f >= 0: grave(a, X + x, y, f + 1, 1 if p.f < 8 else .5); h = min(1, f / 4); h > 0 and bring(a, Skelet, X + x, y, h)


class Nekromant(Grobokopatel):
    id, name, tier, skill = 'nekromant', 'Некромант', 2, 'Подъём мёртвых'
    kind = 'magic'; swidth = 8; smear = 'soul'; sleeve = 'emer'; cuff = 'bone'; glove = 'pale'; size = .94; wlen = 29; wa = 4
    look = 'Впалые щёки, глубокий зелёный капюшон, на поясе связка костей. Череп на посохе шепчет ему имена умерших.'

    def legs(self, a, p): Warlock.legs(self, a, p)
    def back(self, a, p): tatter(a, p, 'black', 17, 59, n=5, tw=12)
    def body(self, a, p):
        robe(a, p, 'emer', 11.4, 15, 59, None, 32, 4); a.P('black', 27.4, 33, 34.6, 33, 34, 55, 31, 58, 28, 55, vol=2); a.l('soul', 3, 1.5, 31, 48, 31, 55); a.l('soul', 3, 1.5, 29, 50, 33, 50); belt(a, 45.6, 11, 'leath', 'bone')
        for x, q in ((21, 8), (24.4, -6), (39, 4)):
            with a.at(x, 52, q): a.L('bone', 2, 0, -4, 0, 4, vol=1); a.E('bone', -.8, 4.4, 1.3, 1.3, vol=0); a.E('bone', 1, 4.4, 1.3, 1.3, vol=0)
        smallskull(a, 31, 37, .9, 0, 'bone', 'soul')
    def head(self, a, p):
        a.S('emer', 12, 36, 12, 20, 17, 9, 26, 3, 38, 3, 46, 10, 50, 21, 49, 35, 40, 39.6, 22, 39.6, vol=4); a.S(K, 19, 30, 19.6, 18, 28, 12, 38, 13, 43, 20, 43, 31, 37, 36, 25, 36, vol=0, ink=False); face(a, p, 'pale', 'dusk', evil=True, glow='soul'); a.l('pale', 1, 1.8, 25, 27.6, 27, 31); a.l('pale', 1, 1.8, 39, 27, 37, 31); a.S('emer', 18, 20, 22, 12, 31, 9, 40, 12, 44.6, 20, 38, 17.6, 31, 18.6, 24, 17.6, vol=2, ink=False); a.l('soul', 3, 1.4, 16, 33, 15.6, 20, 21, 11, 30, 7, 39, 8, 46, 16, 47, 30)
    def offhand(self, a, p): flames(a, 0, -5, .85, 'soul', p.t, 4); self.palm(a)
    def weapon(self, a, p): rod(a, 20, 17, 'black', 3.2, (-12, 5), 'bone'); [a.S('bone', k * 1, -16, k * 6, -19, k * 7.6, -25, k * 5.6, -28, k * 5, -22, k * 1, -19, vol=1) for k in (-1, 1)]; smallskull(a, 0, -26, 1.15, 0, 'bone', 'soul'); flames(a, 0, -31, .6, 'soul', p.t, 3)


class PovelitelMertvykh(Nekromant):
    id, name, tier, skill = 'povelitel_mertvykh', 'Повелитель мёртвых', 3, 'Армия костей'; where = ((-27, 58, 1), (27, 64, 2))
    smear = 'soul'; sleeve = 'dusk'; cuff = 'bone'; glove = 'dbone'; size = .93; aw = 9.2; hand = (51, 42); off = (11, 43)
    look = 'Доспех из рёбер, корона из пальцев, на плечах черепа полководцев. По его знаку встаёт целый отряд.'

    def back(self, a, p): tatter(a, p, 'purp', 21, 58, n=7, tw=14)
    def body(self, a, p):
        robe(a, p, 'black', 12, 15, 60, 'bone', 32, 5); ribs(a, p, 'bone', 11.6, 'soul'); s = p.sway; a.P('purp', 26, 49, 36, 49, 36 + s, 59, 31 + s, 61, 26 + s, 59, vol=2); smallskull(a, 31 + s * .6, 54, .9, 0, 'bone', 'soul'); belt(a, 47.6, 11.6, 'dbone', 'soul')
        for k in (-1, 1): a.S('dusk', 31 + k * 8, 36, 31 + k * 11, 29, 31 + k * 21, 30, 31 + k * 23, 38, 31 + k * 14, 40, vol=2); smallskull(a, 31 + k * 17, 31.6, 1.35, 0, 'bone', 'soul')
    def head(self, a, p):
        a.S('silver', 18, 38, 18, 19, 31, 14, 44, 19, 45, 38, 41, 27, 22, 27, vol=2); face(a, p, 'pale', 'silver', evil=True, glow='soul'); a.l('pale', 1, 1.8, 25, 27.6, 27, 31); a.l('pale', 1, 1.8, 39, 27, 37, 31); a.S('silver', 28, 32, 35, 32, 34, 38, 31.6 + p.sway * .5, 45, 30, 38, vol=2)
        for i, x in enumerate((19.4, 25, 31, 37, 42.6)): h = 15 + 5 * math.sin(i / 4 * 3.14); a.L('bone', 3, x, 16, x + (x - 31) * .12, 16 - h * .5, vol=1); a.L('bone', 2.6, x + (x - 31) * .12, 15 - h * .5, x + (x - 31) * .2 + 1, 16 - h, vol=1)
        a.S('dbone', 18, 19, 19, 14, 31, 12, 43, 14, 44, 19, 31, 17, vol=2); a.gem('soul', 31, 15, 2.6)
    def weapon(self, a, p): rod(a, 18, 17, 'dbone', 3.6, (-10, -4, 4, 10), 'soul'); [horn(a, k, 0, -20, .8, 'bone') for k in (-1, 1)]; smallskull(a, 0, -25, 1.35, 0, 'bone', 'soul'); flames(a, 0, -31, .85, 'soul', p.t, 4)
    def aura(self, a, p): [fire.fire(a, x, y, 8, h, (p.t + i * .3) % 1, 'soul', i + 3, cup=2) for i, (x, y, h) in enumerate(((5, 56, 13), (15, 59, 9), (47, 59, 9), (57, 56, 13)))]      # огоньки парят у земли: низ у них круглый, а не срезан


class Lich(Around):
    id, name, tier, skill = 'lich', 'Лич', 4, 'Бессмертие'; dies = 'crumble'; bonemat = 'bone'
    smear = 'soul'; sleeve = 'purp'; cuff = 'gold'; glove = 'bone'; size = .92; aw = 8.8; hand = (51, 42); off = (10, 44)
    look = 'Король, который отказался умирать. Золотая корона приросла к черепу, под истлевшей мантией в рёбрах горит зелёное сердце.'

    def legs(self, a, p): legs(a, p, 'bone', 'gold', wide=5, w=3)
    def back(self, a, p):
        tatter(a, p, 'purp', 23, 61, trim='gold', n=8, tw=15); [a.S('purp', 31 + k * 6, 36, 31 + k * 19, 34, 31 + k * 23, 18, 31 + k * 19, 8, 31 + k * 13, 18, vol=2) for k in (-1, 1)]; [a.l('gold', 3, 1.7, 31 + k * 20, 33, 31 + k * 22.4, 18, 31 + k * 19, 9.6) for k in (-1, 1)]
    def body(self, a, p):
        ribs(a, p, 'bone', 11, 'soul'); q = 1 + .12 * math.sin(p.t * 6.28); a.E('soul', 31, 39, 5 * q, 5.4 * q, vol=0, ink=False); a.E('white', 31, 38.6, 2.4 * q, 2.6 * q, vol=0, ink=False, lift=1); s = p.sway
        a.P('purp', 17, 33, 27, 31.4, 25, 42, 23 + s, 60, 13 + s, 59, 17, 44, vol=3); a.P('purp', 45, 33, 35, 31.4, 37, 42, 39 + s, 60, 49 + s, 59, 45, 44, vol=3); a.l('gold', 3, 1.9, 27, 32, 25, 42, 23 + s, 59); a.l('gold', 3, 1.9, 35, 32, 37, 42, 39 + s, 59); belt(a, 48, 10.6, 'gold', 'soul', 3.4); a.P('wine', 28, 50, 34, 50, 35 + s, 59, 31 + s, 57, 27 + s, 59, vol=2)
        for k in (-1, 1): a.S('gold', 31 + k * 9, 35, 31 + k * 12, 29, 31 + k * 20, 30, 31 + k * 23, 37, 31 + k * 14, 39, vol=3); a.gem('soul', 31 + k * 16.4, 33.6, 2.2)
    def headfire(self, a, p, k): k > .6 and flames(a, 31, 3, 1.5, 'soul', p.t, 5)
    def head(self, a, p): skull(a, p, 'soul', 'bone', crack=True); a.P('gold', 17, 16, 14.6, 1, 21, 8, 24.4, -2, 31, 6.6, 37.6, -2, 41, 8, 47.4, 1, 45, 16, 31, 12.4, vol=3); a.gem('soul', 31, 9.6, 2.8); [a.gem('ruby', x, 11.4, 1.6) for x in (22.6, 39.6)]
    def weapon(self, a, p):
        rod(a, 17, 17, 'gold', 3, (-10, -2, 6), 'purp'); [a.S('gold', k * 1, -14, k * 8, -17, k * 9.6, -25, k * 6, -33, k * 6.4, -25, k * 4, -20, vol=1) for k in (-1, 1)]; a.E('soul', 0, -25, 4.8, 5, vol=2); a.E('white', -1.4, -26.6, 1.4, 1.6, vol=0, ink=False, lift=1)
    def aura(self, a, p): [a.star(8 + i * 11.6, 58 - 44 * ((p.t + i * .37) % 1), 'soul', 1 + i % 2) for i in range(5)]
    def tweak(self, k):                                                       # рассыпался и снова собрался
        f = k['f']; k['crumb'] = (.12, .5, .9, 1, 1, .8, .45, .15, 0, 0)[f]; k['hurt'] = f < 4; k['mouth'] = int(f >= 6)
        if f < 6: k['hand'], k['off'], k['wa'] = self.hand, self.off, self.wa
    def fx(self, a, p):
        if p.f >= 3:
            g = p.f - 3; h = (.4, 1, 1, .9, .6, .3)[min(5, g)]; w = 26 * h
            [a.l('soul', 3, 2.4, 31 + k * w, 60, 31 + k * w * .8, 60 - 74 * h) for k in (-1, 1)]; ring(a, 31, 60, 32 * h, 8 * h, 'soul', 3, 2.6)
            for i in range(9): t = (g / 4 + i / 9) % 1; a.star(10 + i * 5.2, 58 - 60 * t, 'soul', 1 + i % 2)
        if p.f in (6, 7): burst(a, 31, 34, 30 + (p.f - 6) * 10, 'soul', 14, p.f * 9, 2.6 - (p.f - 6))


Ognedyshka.cuff = 'coal'
M['iron_'] = M['coal']
ALL = [Uchenik, Charodey, Ognedyshka, Piromant, Povelitel, Stuzhnik, Vladyka, Vedun, Chernoknizhnik, Proklinatel, ChernyKoldun, Shaman, Zaklinatel, Grobokopatel, Nekromant, PovelitelMertvykh, Lich]
PARENT = dict(charodey='uchenik_kolduna', ogneduv='charodey', piromant='ogneduv', povelitel_plameni='piromant', stuzhnik='charodey', vladyka_stuzhi='stuzhnik', vedun='uchenik_kolduna', chernoknizhnik='vedun', proklinatel='chernoknizhnik', cherny_koldun='proklinatel',
              shaman='vedun', zaklinatel_dukhov='shaman', grobokopatel='uchenik_kolduna', nekromant='grobokopatel', povelitel_mertvykh='nekromant', lich='povelitel_mertvykh')
TITLE = 'Ветка Колдуна'
LINES = [('Огонь', 'uchenik_kolduna charodey ogneduv piromant povelitel_plameni'), ('Лёд', 'uchenik_kolduna charodey stuzhnik vladyka_stuzhi'), ('Проклятия', 'uchenik_kolduna vedun chernoknizhnik proklinatel cherny_koldun'),
         ('Духи', 'uchenik_kolduna vedun shaman zaklinatel_dukhov'), ('Некромантия', 'uchenik_kolduna grobokopatel nekromant povelitel_mertvykh lich')]
START = 'cherny_koldun'
