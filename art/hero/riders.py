"""Рыцари на конях: боевой конь под попоной и в налобнике, удар копьём с галопа, конь бьёт копытами. Ноги коня и дыбы — из folk/crits_pa.py"""
from gearkit import *
import math, rig
import crits_pa as pa
from crits_pa import ride, calm, mix, done
from arms import lunge


def warhorse(coat, mane, cloth, trim='gold', plate='steel', plume=None, sign=None, spike=False):
    """coat, mane — масть; cloth — попона с каймой trim; plate — налобник и нагрудник; plume — перо; sign — цвет узора на попоне; spike — рог на налобнике"""
    def draw(a, p, u):
        pa.horse(a, p, coat, mane, cloth); S = getattr(p, 'steed', None) or {}; y = 40 + (S.get('bob', 0) if S else p.bob) * .4; s = p.sway; low = S.get('legs') in ('out', 'tuck', 'kick', 'rear')
        h = 9 if low else 13.4; edge = [(7.6, h - 5), (12, h - 1), (18, h - 3.4), (24, h), (30, h - 3), (36, h), (42, h - 3), (47.6, h - .6), (51, h - 6)]
        pts = [v for x, z in edge for v in (x - s * .5, y + z)]
        a.S(cloth, 8, y - 4, 13, y - 8.6, 28, y - 7, 45, y - 9, 50, y - 4, *[v for x, z in reversed(edge) for v in (x - s * .5, y + z)], vol=3); a.l(trim, 3, 2, *[c for i in range(0, len(pts), 2) for c in (pts[i], pts[i + 1] - 1.4)]); a.l(trim, 1, 1, *[c for i in range(0, len(pts), 2) for c in (pts[i], pts[i + 1] - .2)])
        if sign:
            for x in (14, 44): a.P(sign, x, y - 4.6, x + 3, y - .4, x, y + 3.8, x - 3, y - .4, vol=0, ink=False, lift=1)
        a.S(cloth, 42, y - 5, 45, y - 16, 51.6, y - 22, 57, y - 14, 53.6, y - 4, 52, y + 5, 46, y + 5, vol=3); a.l(trim, 3, 1.8, 57, y - 14, 53.8, y - 4, 52, y + 4.4); a.S(mane, 42, y - 6, 45, y - 19, 53, y - 25, 50, y - 17, 46, y - 6, vol=2)
        a.S(plate, 53.6, y - 22, 58.4, y - 23, 63, y - 17.4, 66.6, y - 13, 64, y - 11.6, 59.4, y - 14, 54.6, y - 17.4, vol=2); a.l('white', 4, 1.1, 56.4, y - 21, 62, y - 15.8); a.E(K, 58.2, y - 16.6, 1.7, 1.5, vol=0, ink=False); a.l(trim, 3, 1.3, 54, y - 18.4, 59, y - 14.6, 64.4, y - 12)
        a.P(coat, 53, y - 21, 53.4, y - 28, 57.4, y - 22, vol=1)
        if spike: a.P(trim, 58, y - 21.4, 66, y - 31, 61.4, y - 18.6, vol=1); a.l('white', 4, 1, 60, y - 22, 64.6, y - 29)
        if plume: a.S(plume, 55, y - 23, 52, y - 31 - s * .4, 44 - s, y - 35, 40 - s, y - 31, 46, y - 29, 50, y - 23, vol=3); a.gem(trim, 55, y - 23, 1.8)
        a.S(plate, 49, y - 5, 54.6, y - 7, 54, y + 3, 50, y + 7, 46.6, y + 3, vol=2); a.gem(trim, 51, y - .6, 1.6)
        # нога всадника в стремени
        a.L(u.mat, 6, 32, y - 6, 36, y + 2, 34.4, y + 10, vol=2); a.E(u.trim, 36, y + 1.6, 3, 2.8, vol=1); a.S(u.mat, 31, y + 9, 37, y + 8.6, 42, y + 13, 41, y + 15, 31, y + 15, vol=2); a.L(u.trim, 1.8, 32, y + 16, 40, y + 16, vol=1)
    def f(a, p, u):
        with a.at(29, 60, 0, 1.2), a.at(-27, -60): draw(a, p, u)
    return f


RUN = {1: 'tuck', 2: 'tuck', 3: 'out', 4: 'out', 5: 'out', 6: 'tuck'}
def joust(u, way):
    """обычный удар: конь срывается с места, длинное копьё под мышкой"""
    ks = lunge(u, way); fx = abs(math.sin(math.radians(rig.DIRS[way][0])))
    for i, k in enumerate(ks):
        if i in RUN: k['steed'] = dict(legs=RUN[i])
        if 2 < i < 6: k['hand'] = (k['hand'][0] - 11 * fx, k['hand'][1]); k['dy'] -= 4 if i == 3 else 1
        k['dx'] *= .9
    return ks


CALM = dict(steed={}, away=False, mouth=0)
def hoof(u):
    """второй удар: конь встаёт на дыбы и бьёт передними копытами"""
    up = dict(hand=(44, 33), wa=24, off=(12, 42)); R = lambda T, g, dx, **k: ride(u, T, **{**up, **dict(dx=dx, lean=-4, steed=dict(legs=g))}, **k)
    ks = [R(8, 'rear', -2), R(20, 'rear', -5), R(29, 'rear', -7, mouth=1), R(24, 'kick', 2, mouth=1), R(13, 'kick', 14, mouth=1, quiet=1), R(7, 'kick', 14), calm(u, R(4, 'out', 8), .5), ride(u)]
    return done(u, ks, 4)
def _run(u, ks, h): return done(u, ks, h)
def gallop(u):
    """таранный удар: конь пятится, поднимается, срывается в галоп и сносит врага копьём"""
    c = dict(hand=(42, 41), off=(11, 44), mouth=1)
    ks = [ride(u, 6, hand=(46, 36), wa=20, lean=-3, dx=-3, steed=dict(legs='tuck')), ride(u, 17, hand=(46, 33), wa=16, lean=-5, dx=-9, steed=dict(legs='rear')), ride(u, 21, hand=(46, 32), wa=14, lean=-6, dx=-11, mouth=1, steed=dict(legs='rear')),
          ride(u, **{**c, 'wa': 78}, lean=11, dx=-7, dy=-5, smear='line', steed=dict(legs='out')), ride(u, **{**c, 'wa': 76}, lean=16, dx=6, dy=-2, smear='line', steed=dict(legs='out')), ride(u, **{**c, 'wa': 76}, lean=17, dx=9, steed=dict(legs='tuck')),
          ride(u, **{**c, 'wa': 78, 'mouth': 0}, lean=12, dx=7, dy=-2, steed=dict(legs='out')), ride(u, hand=(46, 40), wa=50, lean=5, dx=4, steed=dict(legs='tuck')), ride(u)]
    return _run(u, ks, 4)
def pierce(u):
    """стелется над землёй: два скока, копьё вровень с холкой, остриё проходит насквозь"""
    c = dict(off=(13, 46), mouth=1, bob=3)
    ks = [ride(u, hand=(46, 40), wa=40, lean=3, dx=-5, bob=2, steed=dict(legs='tuck')), ride(u, hand=(38, 42), wa=70, lean=9, dx=-13, **c, steed=dict(legs='tuck')), ride(u, hand=(36, 43), wa=74, lean=14, dx=-15, **c, steed=dict(legs='tuck')),
          ride(u, hand=(37, 43), wa=72, lean=20, dx=-9, dy=-6, **c, smear='line', steed=dict(legs='out')), ride(u, hand=(41, 42), wa=70, lean=23, dx=7, dy=-1, **c, smear='line', steed=dict(legs='out')), ride(u, hand=(42, 42), wa=70, lean=23, dx=10, **c, steed=dict(legs='tuck')),
          ride(u, hand=(42, 42), wa=72, lean=18, dx=11, dy=-4, **c, steed=dict(legs='out')), ride(u, hand=(45, 41), wa=50, lean=8, dx=5, steed=dict(legs='tuck')), ride(u)]
    return _run(u, ks, 4)
def bound(u):
    """конь взвивается над врагом, копьё бьёт сверху вниз вместе с метелью"""
    ks = [ride(u, hand=(46, 40), wa=30, lean=4, dx=-4, bob=3, steed=dict(legs='tuck')), ride(u, 18, hand=(47, 28), wa=30, lean=-4, dx=-8, away=True, steed=dict(legs='rear')), ride(u, 27, hand=(46, 20), wa=44, off=(9, 36), lean=-7, dx=-10, away=True, mouth=1, steed=dict(legs='rear')),
          ride(u, 12, hand=(42, 21), wa=74, off=(9, 34), lean=2, dx=-2, dy=-17, away=True, mouth=1, steed=dict(legs='out')), ride(u, -6, hand=(43, 37), wa=100, off=(9, 40), lean=17, dx=8, dy=-3, mouth=1, smear='line', steed=dict(legs='kick')), ride(u, -3, hand=(43, 39), wa=101, off=(9, 41), lean=18, dx=8, mouth=1, steed=dict(legs='out')),
          ride(u, hand=(44, 40), wa=92, lean=12, dx=6, bob=2, steed=dict(legs='tuck')), ride(u, hand=(47, 40), wa=50, lean=5, dx=3), ride(u)]
    return _run(u, ks, 4)
def tilt(u):
    """турнирный приём: укол с ходу, конь осаживает, и сразу второй укол"""
    ks = [ride(u, hand=(46, 38), wa=30, lean=-2, dx=-3), ride(u, 10, hand=(42, 38), wa=60, lean=-3, dx=-9, steed=dict(legs='rear')), ride(u, 12, hand=(39, 38), wa=66, lean=-3, dx=-11, mouth=1, steed=dict(legs='rear')),
          ride(u, hand=(40, 40), wa=80, lean=9, dx=-4, dy=-5, smear='line', steed=dict(legs='out')), ride(u, hand=(44, 39), wa=80, lean=13, dx=7, mouth=1, smear='line', steed=dict(legs='out')), ride(u, 7, hand=(34, 41), wa=76, lean=2, dx=0, steed=dict(legs='tuck')),
          ride(u, hand=(46, 36), wa=72, lean=14, dx=8, dy=-3, mouth=1, smear='line', steed=dict(legs='kick')), ride(u, hand=(46, 38), wa=56, lean=7, dx=5, steed=dict(legs='out')), ride(u)]
    return _run(u, ks, 4)
def salute(u):
    """поднял коня на дыбы и копьё к небу, а потом конь и копьё падают вместе"""
    ks = [ride(u, 8, hand=(47, 32), wa=10, lean=-2, dx=-3, steed=dict(legs='rear')), ride(u, 22, hand=(46, 20), wa=2, lean=-5, dx=-8, away=True, steed=dict(legs='rear')), ride(u, 31, hand=(46, 11), wa=-6, off=(8, 30), lean=-8, dx=-10, away=True, mouth=1, steed=dict(legs='kick')),
          ride(u, 18, hand=(44, 22), wa=52, lean=3, dx=-3, dy=-6, away=True, mouth=1, steed=dict(legs='kick')), ride(u, hand=(42, 39), wa=84, lean=16, dx=8, mouth=1, smear='line', steed=dict(legs='kick')), ride(u, hand=(42, 40), wa=84, lean=17, dx=9, mouth=1, steed=dict(legs='out')),
          ride(u, hand=(43, 40), wa=80, lean=12, dx=7, steed=dict(legs='tuck')), ride(u, hand=(46, 40), wa=46, lean=5, dx=3), ride(u)]
    return _run(u, ks, 4)
CAV = {'hero_paladin_' + i for i in 'natisk stroy burya poedinshchik nepobezhdyonny'.split()}      # конница по правилам: проходит мимо врагов, но боится пик
def mounted(steed): return dict(steed_=staticmethod(steed), own=staticmethod(joust), long=21, size=.8, fat=12, cav=True)
