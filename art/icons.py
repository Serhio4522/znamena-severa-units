"""Значки способностей и эффектов: способность рисуется НАД целью в шестиугольнике, эффект ПОД целью в кружке.
python -B icons.py  ->  icons/icons.png (по 64 в ряд, клетка 32x32) и icons/icons.json (имя -> номер)"""
import json, math
import branch                                                  # настраивает пути
from kit import Art, OX, OY, INK
from units import clover, dice, pouch
from archers import eye
from skeletons import smallskull
from spirits import flake
import trappers, beasts, giants, sorcerers                                     # их цвета: камень, души
from branch import ART
K = INK; C = 32                                                # рисуется в мерке 16x16, но вдвое подробнее: игра и страница ставят значок в половину


def flask(mat, mark=None):
    def f(a):
        a.S('white', -2, -6, 2, -6, 2, -2, 5.4, 3, 3.6, 6, -3.6, 6, -5.4, 3, -2, -2, vol=1); a.S(mat, -3.6, .6, 3.6, .6, 5, 3.4, 3.2, 5.6, -3.2, 5.6, -5, 3.4, vol=2, ink=False); a.L('leath', 2.6, -2, -6.4, 2, -6.4, vol=0)
        if mark == 'dot': [a.R(K, x, 2, 1.6, 1.8, ink=False, vol=0) for x in (-2.8, 1)]
        if mark == 'chain': a.l('white', 4, 1.4, -5, -1, 5, 5.4); a.l('white', 4, 1.4, 5, -1, -5, 5.4)
    return f


def sword(a, broken=False):
    with a.at(0, 0, 40):
        if broken: a.S('steel', -1.8, 2, 1.8, 2, 1.8, -1.6, .2, .2, -1.8, -2, vol=1); a.S('steel', -.4, -4, 2.8, -5, 2, -8, .6, -8, vol=1)
        else: a.S('steel', -1.8, 2, 1.8, 2, 1.8, -5.4, 0, -8, -1.8, -5.4, vol=1)
        a.L('gold', 2.2, -3.6, 3, 3.6, 3, vol=0); a.L('leath', 2, 0, 4, 0, 7, vol=0)


def shield(a): a.S('blue', -5.6, -5.4, 0, -6.8, 5.6, -5.4, 5, 2, 0, 7, -5, 2, vol=2); a.l('gold', 4, 1.6, 0, -4.6, 0, 4.4); a.l('gold', 4, 1.6, -3.4, -1.4, 3.4, -1.4)


def arrows(n, mat='steel'):
    def f(a):
        for i in range(n):
            with a.at((i - (n - 1) / 2) * 4.4, abs(i - (n - 1) / 2) * 1.4, (i - (n - 1) / 2) * 14 + 0): a.L('wood', 1.5, 0, 6, 0, -3, vol=0); a.P(mat, -2.6, -2.6, 0, -7.4, 2.6, -2.6, vol=1); a.L('red', 2.6, 0, 5, 0, 6.4, vol=0)
    return f


def puppet(a):
    a.L('gold', 2, -5.4, -6, 5.4, -6, vol=0); [a.l('viol', 4, 1, x, -5, x * .9, y) for x, y in ((-4.6, 2), (4.6, 2), (0, -2))]
    a.L('purp', 2.4, -4.4, 2.4, 4.4, 2.4, vol=0); a.E('viol', 0, -.6, 2.8, 2.7, vol=1); a.L('purp', 3.4, 0, 3, 0, 4, vol=0); [a.L('purp', 1.8, x * .5, 4.4, x, 7, vol=0) for x in (-2.4, 2.4)]


def ghost(a): a.S('ice', -4.8, 6, -5, -2, 0, -7, 5, -2, 4.8, 6, 2.4, 4, 0, 6.4, -2.4, 4, vol=2); [a.E(K, x, -1.4, 1.2, 1.8, vol=0, ink=False) for x in (-2, 2)]


def target(a): a.E('ruby', 0, 0, 6.6, 6.6, vol=1); a.E('white', 0, 0, 4.4, 4.4, vol=0, ink=False); a.E('ruby', 0, 0, 2.2, 2.2, vol=0, ink=False)


def boot(a): a.S('leath', -3, -6.4, 2, -6.4, 2, 1, 6, 2.6, 6, 5.6, -3.4, 5.6, vol=2); a.l('white', 4, 1.2, -6.6, -1, -4.4, -1); a.l('white', 4, 1.2, -7, 2.4, -4.6, 2.4)


def heavyboot(a): a.S('leath', -5, -6, .6, -6, 1, .4, 5.8, 1.8, 6.4, 5, -5, 5, vol=3); a.L('dfur', 1.8, -5, 5.8, 6.2, 5.8, vol=0); a.L('linen', 2.4, -5.2, -5, .8, -5, vol=1); a.l('gold', 3, 1.2, -4.4, .8, .4, .8); a.P('red', 3, -7, 6, -7, 6, -3.6, 7.6, -3.6, 4.5, .2, 1.6, -3.6, 3, -3.6, vol=1)
def bubble(a): a.S('white', -6.4, -5.6, 6.4, -5.6, 6.6, 1.6, 1, 2.6, -3.4, 6.4, -2.6, 2.4, -6.4, 1.6, vol=0); a.L('red', 2, 0, -4, 0, -1.6, vol=0, ink=False); a.R('red', -1, .2, 2, 1.6, vol=0, ink=False)


def pawprint(a): a.S('red', 0, -.6, 4.4, 2.6, 3.6, 5.6, 0, 5, -3.6, 5.6, -4.4, 2.6, vol=2); [a.E('red', x, y, 1.9, 2.4, vol=1) for x, y in ((-5.2, -1.4), (-2, -4.8), (2, -4.8), (5.2, -1.4))]


def flame(a): a.S('flame', 0, 7, -5.4, 4.4, -5, -.6, -2.6, 1, -1.4, -7, 3, -2.6, 4, -4.4, 5.6, 1.6, 4, 5.6, vol=2); a.S('glow', 0, 6, -2.4, 3.6, 0, -.4, 2.6, 3.4, vol=0, ink=False)


def jaws(a): a.L('steel', 2.4, -6, 3.6, 0, 5.4, vol=1); a.L('steel', 2.4, 6, 3.6, 0, 5.4, vol=1); [a.P('white', x - 1.6, 3.6, x + k, -4.4, x + 1.6, 3.6, vol=1) for x, k in ((-5, 1.6), (-1.7, .6), (1.7, -.6), (5, -1.6))]


def scythe(a): a.L('wood', 1.8, -3, 7, 2, -5.4, vol=0); a.S('steel', 3, -6.6, -2, -7.4, -6.6, -2.4, -2, -4.6, 2, -4, vol=1)


def fist(a): a.S('gold', -5.4, -3, -3.6, -5.4, 4, -5.4, 6, -2.6, 5, 4, -4, 4.6, vol=2); [a.l('dgold', 1, 1, x, -4.6, x, -.6) for x in (-2, .8, 3.4)]


def quake(a): a.S('dfur', -6.6, 6, -4, 1, -1, 3.4, 0, -4, 3, 1.6, 5, 0, 6.8, 6, vol=2); a.l('gold', 4, 1.4, -5, -3, -3, -6); a.l('gold', 4, 1.4, 5, -3, 3.6, -6)


def wind(a): a.l('white', 4, 1.8, -6, -3, 3, -3, 5, -5, 3, -6.6); a.l('ice', 3, 1.8, -6.6, .6, 6, .6); a.l('white', 4, 1.8, -4, 4, 2, 4, 4, 6, 2, 7)


def shout(a): a.P('dusk', -6, -2.4, -1, -5, -1, 5, -6, 2.4, vol=1); [a.l('viol', 4, 1.5, 1 + r, -2 - r, 2.4 + r * 1.2, 0, 1 + r, 2 + r) for r in (0, 2.6)]


def crown(a): a.S('gold', -6, 4.6, -6.4, -3.6, -3, 0, 0, -6, 3, 0, 6.4, -3.6, 6, 4.6, vol=2); a.E('ruby', 0, 1.6, 1.5, 1.5, vol=0)


def stunned(a): a.S('glow', 0, 5.6, -5, 3, -4.4, -.6, 0, 1.4, 4.4, -.6, 5, 3, vol=1); [a.star(x, y, 'gold', 2) for x, y in ((-4.4, -3), (0, -5), (4.4, -3))]


def cracked(a): shield(a); a.l(K, 0, 2, 1, -7, -1.6, -2.6, 1.6, .4, -.8, 7); a.P('red', 3, -7, 7, -7, 7, -3, vol=0)


def stone(a): a.P('rock', -6, 2, -5, -4, 0, -6.4, 5, -4, 6.4, 1.4, 4, 6, -3.6, 6, vol=3); a.l('rock', 1, 1.2, -4, -3, 0, -1, 1, 5); a.l('rock', 4, 1.2, -3.6, -4, 1, -5.4)


def club(a):
    with a.at(0, 0, 40): a.S('wood', -1.2, 7, 1.2, 7, 3.4, -4, 2.4, -7.4, -2.4, -7.4, -3.4, -4, vol=2); [a.tone('steel', 3, x, y) for x, y in ((-1, -5), (1, -3), (-1, -1))]


def slam(a): a.E('tan', 0, -1.6, 6.4, 4.6, vol=3); a.tone(K, 0, 0, -1); [a.L('gold', 1.8, x, 4.6, x * 1.25, 7, vol=0) for x in (-5, 0, 5)]


def spikes(a): a.S('leath', -6, 6, -5, 1, 0, -1, 5, 1, 6, 6, vol=2); [a.P('steel', x - 1.7, y, x + 1.7, y, x * 1.4, y - 7, vol=1) for x, y in ((-4, 2.4), (0, .6), (4, 2.4))]


def icewall(a): [a.P('ice', x - 2.8, 6.4, x - 2.6, 6 - h, x, 4 - h, x + 2.6, 6.4 - h, x + 2.8, 6.4, vol=2) for x, h in ((-4.4, 7), (4.4, 6), (0, 10))]


def drop(a): a.S('red', 0, -7, 4.6, 1, 4, 5, 0, 6.8, -4, 5, -4.6, 1, vol=2); a.l('white', 4, 1.3, -2, 1, -1.6, 4)


def souls(a): a.S('soul', -5, 6.4, -4, 3, -5.4, -2, -1, -6.6, 5, -4, 5.4, 1, 1, 5, -2, 4, vol=2); [a.E(K, x, -1.6, 1.2, 1.7, vol=0, ink=False) for x in (-1.6, 2.6)]


def down(a): a.L('red', 3, 0, -6, 0, 1, vol=1); a.P('red', -5, 0, 5, 0, 0, 6.4, vol=1)


def heart(a): a.S('red', 0, 6.4, -6, 0, -5, -5, -2, -5.4, 0, -3, 2, -5.4, 5, -5, 6, 0, vol=2)


# у бойца бывает несколько способностей сразу, поэтому похожие получают разные значки
def blizzard(a): a.l('ice', 3, 1.8, -6.6, -2.6, 2, -2.6, 4.6, -4.4, 2.6, -6.4); a.l('white', 4, 1.8, -5, 1, 6.4, 1); a.l('ice', 3, 1.8, -6.4, 4.4, 1, 4.4, 3, 6.4); [a.R('white', x, y, 2, 2, ink=False, vol=0) for x, y in ((-5, -6), (5, -2), (5, 5), (-3, 7))]


def debris(a): a.L('wood', 2.6, -6, 4, 1, -5, vol=1); a.L('leath', 2.4, -1, 6, 6, 1, vol=1); a.P('rock', 2, -6.6, 6, -5, 5, -1.6, 1.6, -2.4, vol=1); a.P('steel', -6.4, -5.6, -3, -6.4, -4, -2.6, vol=1)


def tornado(a): [a.L(m, 2.6, -w, y, w, y, vol=0) for m, w, y in (('ice', 6, -5.6), ('white', 4.8, -2.4), ('ice', 3.4, .8), ('white', 2, 4), ('ice', .4, 6.6))]


def rolling(a):
    with a.at(2, .6, 0, .72): stone(a)
    [a.l('white', 4, 1.3, -7, y, -4.4 + k, y) for y, k in ((-3, 1), (.6, 0), (4.2, 1))]


def knock(a):
    with a.at(-1.6, 2.4, 0, .66): stone(a)
    a.star(4, -4, 'gold', 3); a.l('red', 3, 1.4, 4, 1.4, 7, 2.6); a.l('red', 3, 1.4, -.6, -4.6, -1.6, -7)


def rocks(a):
    for x, y in ((-3.4, 3.6), (3.4, 3.6), (0, -2.8)):
        with a.at(x, y, 0, .52): stone(a)


def rockfall(a):
    for x, y in ((-3.6, 4), (3.8, .4), (-1.4, -4)):
        with a.at(x, y, 0, .46): stone(a)
    [a.l('gold', 4, 1.2, x, y, x, y - 2.6) for x, y in ((3.8, -4), (-5.6, 0))]


def peak(a): a.P('rock', -7, 6.4, -.6, -7, 7, 6.4, vol=3); a.P('white', -3.2, -1.6, -.6, -7, 2.4, -2, .6, -.6, -.8, -2.4, -1.8, -.4, ink=False, vol=0)


def firering(a): [a.P('flame', x - 2.2, y + 1.8, x + 2.2, y + 1.8, x + .4, y - 3.6, vol=1) for x, y in ((0, -3.4), (-4.4, .2), (4.4, .2), (-2.6, 4.4), (2.6, 4.4))]; [a.R('glow', x - .6, y, 1.6, 1.6, vol=0, ink=False) for x, y in ((0, -3.4), (-4.4, .2), (4.4, .2), (-2.6, 4.4), (2.6, 4.4))]


def firerain(a):
    for x, y in ((-3.6, 0), (3.6, -1.6), (.4, 5)): a.L('flame', 2, x + 1.6, y - 5, x, y, vol=0); a.E('glow', x, y, 1.9, 1.9, vol=0)


def army(a): [smallskull(a, x, y, .56) for x, y in ((-3.6, -2.8), (3.6, -2.8), (0, 3.2))]


def bonewall(a):
    for x, h in ((-4.6, 3.4), (4.6, 3.4), (0, 5.4)): a.L('bone', 2.2, x, 5, x, -h, vol=1); [a.E('bone', x + d, y, 1.4, 1.4, vol=0) for d in (-1.1, 1.1) for y in (5.2, -h - .4)]


def mimic(a): a.S('white', -7, -6.4, 1, -6.4, 1, -1, -3, -1, -5.6, 1.6, -5.2, -1, -7, -1, vol=0); a.S('gold', 7, 0, -1, 0, -1, 5, 3, 5, 5.6, 7, 5.2, 5, 7, 5, vol=0)


def grimace(a): a.E('gold', 0, -.6, 6.2, 5.8, vol=2); [a.R(K, x, -3, 2, 2, vol=0, ink=False) for x in (-3.6, 1.6)]; a.R(K, -3.6, .6, 7.2, 1.6, vol=0, ink=False); a.L('red', 2.6, .6, 2.4, .6, 5.4, vol=0)


def grin(a): a.S('red', -6.6, -3.6, 0, -1.6, 6.6, -3.6, 4.6, 3.6, 0, 6, -4.6, 3.6, vol=1); a.P('white', -4.6, -1.6, 4.6, -1.6, 3.6, 1.6, -3.6, 1.6, ink=False, vol=0); [a.l(K, 0, .9, x, -1.6, x, 1.6) for x in (-2, .4, 2.8)]


def swap(a): a.L('viol', 2.2, -5.4, -3.4, 2, -3.4, vol=0); a.P('viol', 1.6, -6.8, 6.6, -3.4, 1.6, 0, vol=0); a.L('gold', 2.2, 5.4, 3.6, -2, 3.6, vol=0); a.P('gold', -1.6, .2, -6.6, 3.6, -1.6, 7, vol=0)


def cup(a): a.P('red', -3.4, -5.4, 3.4, -5.4, 5.6, 4, -5.6, 4, vol=2); a.L('gold', 1.8, -5.6, 4, 5.6, 4, vol=0); a.E('white', 3.6, 5.6, 1.6, 1.6, vol=0)


def ace(a):
    with a.at(0, 0, 12): a.P('white', -4.6, -6.4, 4.6, -6.4, 4.6, 6.4, -4.6, 6.4, vol=0); a.P('red', 0, -3.6, 2.8, 0, 0, 3.6, -2.8, 0, ink=False, vol=0)


def key(a): a.E('gold', -3.4, -3.4, 3.4, 3.4, vol=1); a.E(K, -3.4, -3.4, 1.2, 1.2, vol=0, ink=False); a.L('gold', 2, -1, -1, 5.6, 5.6, vol=0); a.L('gold', 1.8, 3, 3, 5.4, 1, vol=0); a.L('gold', 1.8, 5, 5.4, 6.6, 3.6, vol=0)


def scaled(f, s, x=0, y=0):
    def g(a):
        with a.at(x, y, 0, s): f(a)
    return g


def bite(a): [a.S(m, *p, vol=1) for m, p in (('red', (-6.6, -5.4, 6.6, -5.4, 5.6, -2.4, -5.6, -2.4)), ('red', (-5.6, 3, 5.6, 3, 4.6, 6, -4.6, 6)))]; [a.P('white', x - 1.7, -3, x + 1.7, -3, x, 2.4, vol=1) for x in (-3.8, 3.8)]; [a.P('white', x - 1.4, 3.6, x + 1.4, 3.6, x, -.4, vol=1) for x in (-1.4, 1.4)]


def aimed(a): a.E('gold', 0, 0, 5.6, 5.6, vol=1); a.E(K, 0, 0, 3.6, 3.6, vol=0, ink=False); [a.L('gold', 1.8, x * 3, y * 3, x * 7, y * 7, vol=1) for x, y in ((0, -1), (0, 1), (1, 0), (-1, 0))]; a.E('ruby', 0, 0, 1.7, 1.7, vol=0, ink=False)
def howl(a): a.E('gold', 0, 0, 6.8, 6.8, vol=1); a.S(K, -5, 6.6, -4.2, .6, -5.4, -3, -1.6, -1.8, 2.6, -6.4, 4.4, -5, 2, -1, 2.4, 2, 3.6, 6.6, vol=0, ink=False)


def tusks(a): a.E('tan', 0, -.6, 5.6, 4.6, vol=2); [a.tone(K, 0, x, -.8) for x in (-1.6, 1.6)]; [a.S('white', k * 3, 2, k * 6.8, 2.6, k * 6.4, -6.4, k * 4.8, -.6, vol=1) for k in (-1, 1)]


def horns(a): a.S('tan', -2.4, 1, 2.4, 1, 1.6, 7, -1.6, 7, vol=2); [(a.L('bone', 2.2, k * 1.6, 1, k * 5.6, -1.4, k * 5.8, -6.4, vol=1), a.L('bone', 1.8, k * 3.6, -.4, k * 2.6, -5, vol=1)) for k in (-1, 1)]


def rage(a): a.S('red', -5.6, 5.6, -6.4, -2, -3, -.4, -1.6, -7, 1.6, -3, 4, -6, 6.4, 0, 5, 6, vol=2); [a.P('white', k * .9, 1, k * 4.2, -1, k * 4, 2.6, ink=False, vol=0) for k in (-1, 1)]


def wing(a): a.S('red', -6.6, 5.6, -5, -3, -1, -6.6, 6.8, -5.6, 3.6, -2.6, 5, -.4, 1.6, .6, 2.4, 3, -1.4, 2.6, -3, 6, vol=2); [a.l('red', 1, 1.1, -4.6, 1.6, x, y) for x, y in ((5, -5), (3.4, -.8), (1, 2))]


def heads(a): [(a.L('green', 2.6, x * .3, 6.6, x, y + 1, vol=1), a.E('green', x, y, 2.6, 2.2, vol=1), a.tone('glow', 4, x + .4, y - .4)) for x, y in ((-4.6, -1.4), (4.6, -1.4), (0, -4.8))]


def hide(a): a.S('dusk', -6, 6.6, -5.6, -2, 0, -7, 5.6, -2, 6, 6.6, vol=2); a.E(K, 0, 0, 3.6, 3.6, vol=0, ink=False); [a.R('glow', x, -.8, 1.7, 1.4, vol=0, ink=False) for x in (-2.4, .8)]


def dagger(a):
    with a.at(0, 0, 40): a.S('steel', -1.9, 1.6, 1.9, 1.6, 1.2, -5, 0, -8, -1.2, -5, vol=1); a.L('gold', 2, -3, 2.4, 3, 2.4, vol=0); a.L('red', 2.2, 0, 3.4, 0, 7, vol=0)


def knives(a):
    for g, x in ((-34, -3.6), (0, 0), (34, 3.6)):
        with a.at(x, 1, g, .82): a.S('steel', -1.5, 1.6, 1.5, 1.6, 0, -8, vol=1); a.L('wood', 1.9, 0, 2.4, 0, 6, vol=0)


def gas(a): a.S('lime', -6.8, 4.6, -6, -.6, -3, -1.6, -1.6, -5.8, 2.6, -5.6, 4, -1.6, 6.8, .4, 6, 5, vol=2); [a.E(K, x, .4, 1.1, 1.4, vol=0, ink=False) for x in (-1.8, 1.8)]; a.l(K, 0, 1, -1.6, 3, 1.6, 3)


def cure(a): flask('aqua')(a); a.R('white', -.8, .6, 1.8, 4.8, ink=False, vol=0); a.R('white', -2.4, 2.1, 5, 1.8, ink=False, vol=0)


def parry(a):
    for g in (-42, 42):
        with a.at(0, 0, g): a.S('steel', -1.3, 3, 1.3, 3, 1, -5.6, 0, -7.6, -1, -5.6, vol=1); a.L('gold', 1.8, -2.4, 3.4, 2.4, 3.4, vol=0); a.L('leath', 1.8, 0, 4.4, 0, 7, vol=0)


def lunge(a): a.S('steel', -2, -1.6, 4, -1.6, 7.4, 0, 4, 1.6, -2, 1.6, vol=1); a.L('gold', 2, -2.6, -3, -2.6, 3, vol=0); a.L('leath', 2, -3.4, 0, -6.6, 0, vol=0); [a.l('white', 4, 1.2, -6, y, 0, y) for y in (-4.8, 4.8)]


def snare(a): a.L('rope', 2, 4.4, -7, 3, -2.4, 5, 2, 2, 5.4, -3, 5, -5.4, 1.6, -3, -1.6, 3, -2.4, vol=1)


def net(a): a.S('dusk', -6.4, -5.6, 6.4, -5.6, 5.6, 5.6, -5.6, 5.6, vol=0); [(a.l('rope', 3, 1.3, x, -5.4, x * .9, 5.4), a.l('rope', 3, 1.3, -5.8, x, 5.8, x)) for x in (-3.8, 0, 3.8)]


def traps(a):
    for x, y in ((-2.6, -3), (2.6, 3)):
        with a.at(x, y, 0, .66): jaws(a)


def jawbig(a): a.L('titan', 2.6, -6.6, 1, -4, 5.4, 4, 5.4, 6.6, 1, vol=1); [a.P('bone', x - 1.8, 4.4, x + 1.8, 4.4, x * .8, -6.6 + abs(x) * .7, vol=1) for x in (-4, 0, 4)]


def crowd(a):
    for x, y in ((-3.4, -3), (3.6, -1.4), (-1, 3.8)):
        with a.at(x, y, 0, .58): bubble(a)


def order(a): a.L('viol', 2.4, -6, 0, 1.6, 0, vol=0); a.P('viol', 1, -4.6, 7, 0, 1, 4.6, vol=0); [a.R('gold', x, 5, 1.8, 1.6, vol=0, ink=False) for x in (-5, -2, 1)]; [a.R('gold', x, -6.4, 1.8, 1.6, vol=0, ink=False) for x in (-5, -2, 1)]


def rocket(a):
    [a.l(m, 4, 1.4, *p) for m, p in (('gold', (0, -2.4, 0, -7)), ('red', (0, -2.4, 5, -5.6)), ('ice', (0, -2.4, -5, -5.6)), ('red', (0, -2.4, -6, -1)), ('ice', (0, -2.4, 6, -1)))]; a.star(0, -2.4, 'glow', 3); a.L('wood', 1.6, 0, 2, 0, 7, vol=0)


ICONS = dict(
    coin=scaled(lambda a: a.coin(0, 0, 6.2), 1), purse=scaled(lambda a: pouch(a, 0, 0, 1, 'tan'), .82, 0, 1), dice=lambda a: dice(a, 0, 0, 10.4, 5), clover=lambda a: clover(a, 0, -1, 1.25), shield=shield, sword=sword, weak=lambda a: sword(a, True),
    arrow=arrows(1), arrow2=arrows(2), arrow3=scaled(arrows(3), .92), pierce=arrows(1, 'gold'), eye=lambda a: eye(a, 0, 0, .56, 'aqua'), leaf=lambda a: a.S('green', -5.6, 5.6, -5, -2, 1, -6.4, 6.4, -6.6, 5.4, 0, 0, 5, vol=2).l('lime', 4, 1.2, -6, 6, 4, -4),
    poison=flask('lime'), plague=flask('green', 'dot'), curse=flask('viol', 'chain'), paw=pawprint, trap=jaws, slow=heavyboot, frost=lambda a: flake(a, 0, 0, 6.6, 0, 'ice', 2), skull=lambda a: smallskull(a, 0, 0, 1.05),
    fear=lambda a: smallskull(a, 0, 0, 1.05, 0, 'viol'), puppet=scaled(puppet, .92), ghost=ghost, mark=target, taunt=scaled(bubble, .92), fire=flame, scythe=scaled(scythe, .9), fist=fist, quake=quake, wind=wind, shout=shout, crown=crown, heart=heart,
    stun=stunned, crack=cracked, stone=stone, club=scaled(club, .95), belly=slam, spikes=spikes, icewall=icewall, drain=drop, soul=souls, down=down,
    blizzard=blizzard, debris=debris, tornado=scaled(tornado, .9), rolling=rolling, knock=knock, rocks=rocks, rockfall=rockfall, peak=peak, firering=firering, firerain=scaled(firerain, .9), army=army, mimic=scaled(mimic, .92), grimace=grimace, grin=grin, swap=swap, cup=cup, ace=scaled(ace, .92), key=scaled(key, .9), bonewall=bonewall)


ICONS.update(bite=scaled(bite, .84), howl=howl, aim=aimed, tusks=tusks, horns=scaled(horns, .9), rage=rage, wing=scaled(wing, .92), heads=scaled(heads, .88), hide=scaled(hide, .92), dagger=dagger, knives=scaled(knives, .9), gas=scaled(gas, .92), cure=cure, parry=scaled(parry, .92), lunge=scaled(lunge, .9),
             snare=snare, net=scaled(net, .84), traps=traps, jawbig=scaled(jawbig, .92), crowd=scaled(crowd, .86), order=scaled(order, .92), rocket=scaled(rocket, .88))


def build():
    from PIL import Image
    import sys; sys.path[:0] = [str(ART / 'hero')]; import heroicons, icons2; ICONS.update(heroicons.ICONS); ICONS.update(icons2.ICONS)      # свои значки способностей героев
    def star(a, x, y, m='glow', s=2): a.P(m, *[c for i in range(10) for c in (x + math.sin(math.pi / 5 * i) * s * (1.25 if i % 2 == 0 else .52), y - math.cos(math.pi / 5 * i) * s * (1.25 if i % 2 == 0 else .52))], vol=1); return a
    old = Art.star; Art.star = star                                                          # звезда по точкам на двойной мерке рассыпается
    W = 64; sh = Image.new('RGBA', (C * W, C * -(-len(ICONS) // W)))                     # по 64 в ряд: длинную полосу телефон не примет
    def pic(f, k=1.):
        a = Art(); a.layers.clear(); a.order.clear(); a.nofolk = 0; a.use('fx')
        with a.at(0, 0, 0, k * 2): f(a)
        im = a.compose(); return im.crop(im.getbbox())
    for i, (n, f) in enumerate(ICONS.items()):
        q = pic(f); k = 1.
        while max(q.size) > C and k > .6: k -= .03; q = pic(f, k)      # значок героя ужимается в клетку целиком
        w, h = q.size
        if w > C or h > C: print('великоват', list(ICONS)[i], w, h); q = q.crop((max(0, (w - C) // 2), max(0, (h - C) // 2), min(w, (w + C) // 2), min(h, (h + C) // 2)))
        sh.paste(q, (i % W * C + (C - q.width) // 2, i // W * C + (C - q.height) // 2))
    d = ART / 'icons'; d.mkdir(exist_ok=True); sh.save(d / 'icons.png', optimize=True); Art.star = old; (d / 'icons.json').write_text(json.dumps({n: i for i, n in enumerate(ICONS)}), encoding='utf8'); print('значков', len(ICONS)); return sh


if __name__ == '__main__': build()
