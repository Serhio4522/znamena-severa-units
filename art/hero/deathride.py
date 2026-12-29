"""Всадники смерти: вороной под рваной попоной, вместо морды конский череп, шкура на боку лопнула до рёбер. Конь общий, ../horse.py"""
from gearkit import *
from crits_pa import ride
from riders import SEAT, rush, warhorse


def deadhorse(bone='bone', eye='soul', mane='night', cloth='night', trim=None, plate=None, hide='coal'): return warhorse(hide, mane, cloth, trim, plate, dead=bone, eye=eye)


def dead(steed, wa=0): return dict(SEAT, steed_=staticmethod(steed), rush=rush, wa=wa)
def reap(u):
    """конь встаёт на дыбы, клинок уходит за голову и рубит сверху вместе с падением копыт"""
    ks = [ride(u, 8, hand=(47, 36), wa=8, lean=-2, dx=-3, steed=dict(legs='rear')), ride(u, 22, hand=(45, 22), wa=-24, off=(9, 34), lean=-6, dx=-8, away=True, steed=dict(legs='rear')), ride(u, 29, hand=(43, 16), wa=-46, off=(8, 32), lean=-9, dx=-10, away=True, mouth=1, steed=dict(legs='kick')),
          ride(u, 16, hand=(50, 24), wa=40, off=(9, 36), lean=4, dx=0, dy=-5, mouth=1, smear=(-50, 40), steed=dict(legs='kick')), ride(u, hand=(50, 42), wa=112, lean=15, dx=9, mouth=1, smear=(10, 112), steed=dict(legs='out')), ride(u, hand=(49, 43), wa=118, lean=16, dx=9, mouth=1, steed=dict(legs='out')),
          ride(u, hand=(49, 43), wa=108, lean=11, dx=7, steed=dict(legs='tuck')), ride(u, hand=(52, 42), wa=40, lean=5, dx=3), ride(u)]
    from riders import _run
    return _run(u, ks, 4)
