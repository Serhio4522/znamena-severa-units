"""Рыцари на конях: боевой конь под попоной и в налобнике, удар копьём с галопа, конь бьёт копытами."""
from gearkit import *
import math, rig, horse
from crits_pa import ride, calm, mix, done
from arms import lunge


RISE = 10


def level(a, p, u):
    """древко в покое стоит прямо, в таранном ударе лежит вровень с землёй, высокий замах не выходит за кадр"""
    if p.pose in ('idle', 'walk', 'turn'): p.wa = u.wa - .8 * p.lean - p.tilt
    elif p.pose in ('attack', 'skill'):
        if p.th == 96 and 60 < p.wa < 100 and not p.tilt and p.smear: p.wa = p.th = 90 - .8 * p.lean
        with a.at(30 + p.dx * .4, 47 + p.bob - u.long, p.lean * .8, u.rs, u.rs), a.at(-30, -47):
            tx, ty = d(p.wa); x, y = p.hand; tip = a.tr(x + tx * (u.wlen + 4), y + ty * (u.wlen + 4))[1]
            if tip < 4: p.hand = (x, y + (4 - tip) / max(.45, a.mat[3]))


def warhorse(coat, mane, cloth, trim='gold', plate='steel', plume=None, sign=None, spike=False, dead=False, **k):
    """боевой конь: попона, налобник, нагрудник. Сам конь в ../horse.py"""
    go = horse.steed(coat, mane, cloth, trim, plate, True, plume=plume, sign=sign, spike=spike, dead=dead, **k)
    def draw(a, p, u): level(a, p, u); go(a, p, u)
    return draw


RUN = {1: 'tuck', 2: 'tuck', 3: 'out', 4: 'out', 5: 'out', 6: 'tuck'}
def joust(u, way):
    """обычный удар: конь срывается с места, длинное копьё под мышкой"""
    ks = lunge(u, way); fx = abs(math.sin(math.radians(rig.DIRS[way][0])))
    for i, k in enumerate(ks):
        if i in RUN: k['steed'] = dict(legs=RUN[i])
        if 2 < i < 6: k['hand'] = (k['hand'][0] - 11 * fx, k['hand'][1]); k['dy'] -= 4 if i == 3 else 1
        if way == 'side' and 1 <= i <= 5: k['wa'] = 90 - k['lean'] * .8
        k['dx'] *= .9
    return ks


CALM = dict(steed={}, away=False, mouth=0)
def stab(u):
    """второй удар: копьё над плечом, укол сверху вниз"""
    c = dict(mouth=1); ks = [ride(u, hand=(20, 34), wa=40, lean=-2, dx=-2), ride(u, hand=(17, 24), wa=84, lean=-6, dx=-6, bob=1, away=True), ride(u, hand=(15, 23), wa=90, lean=-9, dx=-8, bob=1, away=True, **c), ride(u, hand=(30, 24), wa=100, lean=4, dx=2, dy=-2, smear='line', **c, steed=dict(legs='tuck')),
                             ride(u, hand=(52, 33), wa=106, lean=13, dx=9, smear='line', **c, steed=dict(legs='out')), ride(u, hand=(50, 34), wa=106, lean=12, dx=8, **c), calm(u, ride(u, hand=(34, 34), wa=60, lean=4, dx=3), .4), ride(u)]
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
    for i, k in enumerate(ks[3:7]):
        k['steed'] = dict(stride=i)
        k['wa'] = 90 - k['lean'] * .8
    return _run(u, ks, 4)
def rush(u):
    """сквозь строй: 0–2 конь осаживает и встаёт на дыбы, 3–6 галоп по кругу, пока бежит, 7–8 тормозит всеми четырьмя. Едет по полю игра, здесь он скачет на месте"""
    c = dict(off=(13, 46), mouth=1, bob=3, hand=(41, 42))
    ks = [ride(u, hand=(46, 40), wa=30, lean=-2, dx=-3, bob=2, steed=dict(legs='tuck')), ride(u, 14, hand=(46, 36), wa=26, lean=-4, dx=-6, steed=dict(legs='rear')), ride(u, 22, hand=(44, 36), wa=40, lean=-4, dx=-8, mouth=1, steed=dict(legs='rear'))]
    ks += [ride(u, **c, wa=90 - q * .8, lean=q, dy=y, smear='line' if i == 1 else None, steed=dict(stride=i)) for i, (q, y) in enumerate(((14, -1), (18, -5), (16, -6), (13, -2)))]
    ks += [ride(u, 11, hand=(46, 40), wa=48, lean=-8, dx=-2, bob=3, steed=dict(legs='out')), ride(u, 4, hand=(48, 41), wa=22, lean=-3, bob=1)]
    return ks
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
CAV = {'hero_paladin_' + i for i in 'natisk stroy burya poedinshchik nepobezhdyonny'.split()} | {'hero_skelet_' + i for i in 'nosyashchiy kurgan krepost yozh oskolki'.split()}      # конница по правилам: проходит мимо врагов, но боится пик
SEAT = dict(own=staticmethod(joust), long=21 + RISE, size=.9, rs=.9, fat=12, cav=True, sh=(20, 37), so=(41, 37), hand=(10, 43), off=horse.REIN, off_=None)
def mounted(steed): return dict(SEAT, steed_=staticmethod(steed), rush=rush, wa=0)
