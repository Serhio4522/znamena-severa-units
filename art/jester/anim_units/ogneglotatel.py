"""Огнеглотатель (fire_1): the mouth flame is drawn per frame (it flickers); attack = inhale with puffed
cheeks, then a huge burst of flame on frame 3; skill = a long fire jet that flares on frame 4."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _juggle_helpers as JH
from anim import *
import math
import pxkit
import magician_branch as GB
import mocker_branch as MB

MOUTH = (35, 30)       # where the fire cone starts in the base drawing


def fire(mth='oh', puff=0):
    """fire_1 without the fire cone; puff = 1/2 puffed cheeks with the mouth shut"""
    s = Sprite()
    pxkit.leg(s, 'orange', [(27, 46), (24, 52), (24, 57)], (4.3, 3.6)); pxkit.leg(s, 'orange', [(37, 46), (40, 52), (40, 57)], (4.3, 3.6))
    pxkit.shoe(s, 'red', 24, 61, -1); pxkit.shoe(s, 'red', 40, 61, 1)
    s.add('skin', poly([(23, 33), (40, 33), (40, 44), (23, 44)]))
    s.add('red', poly([(22, 43), (41, 43), (41, 47), (22, 47)]) | limb([(23, 46), (19, 52)], 1.3))
    pxkit.arm(s, 'skin', [(24, 35), (17, 38), (12, 34)])
    MB.rod(s, 'brown', 12, 36, 10, 24)
    GB.flame(s, 10, 24, 8, 3)
    pxkit.arm(s, 'skin', [(39, 35), (44, 40), (40, 43)])
    f = MB.face_std(s, eye='open', mth=mth if not puff else 'none', x=32, y=24)
    if puff:
        r = 2.6 + puff * .7
        s.add('skin', ellipse(25.5 - puff * .5, 27.5, r, r * .9) | ellipse(38.5 + puff * .5, 27.5, r, r * .9))
    s.add('dhair', ellipse(31, 17.5, 8, 3.5))
    s.add('red', ellipse(31, 16.5, 8.5, 3) | limb([(23, 17), (19, 22)], 1.3))     # headband
    MB.face_finish(s, f)
    if puff:
        s.dots('mouth', [(30, 30), (31, 30), (32, 30), (33, 30)])
        s.dots('red', [(25, 28), (26, 28), (38, 28), (39, 28)], 2)
    s.dots('skin', [(27, 37), (28, 37), (34, 37), (35, 37), (31, 39), (31, 40)], 0)
    return JH.fix_tags(s)


def build():
    return fire()


def flame_fx(L, spread, dx=0, dy=0):
    if L <= 0:
        return None
    return fx(lambda s: GB.fire_cone(s, MOUTH[0] + dx, MOUTH[1] + dy, L, spread))


def wisp(*pts):
    """thin curling smoke threads starting at each (x, y)"""
    return fx(lambda s: [s.thin('smoke', [(x, y), (x + 1, y - 1), (x + 1, y - 2), (x, y - 3), (x, y - 4), (x + 1, y - 5)]) for x, y in pts])


def embers(*pts):
    return fx(lambda s: [s.thin(m, [(x, y)]) for (x, y), m in zip(pts, ['glow', 'orange', 'yel', 'glow', 'orange', 'yel'])])


FLICK = [(23, 8), (21, 7), (24, 8), (22, 7), (23, 9), (20, 7)]


def idle(u):
    return [over(u.frame({'body': (0, dy)}), flame_fx(*FLICK[i], 0, dy)) for i, dy in enumerate((0, 0, 1, 1))]


def walk(u):
    fr = []
    for k in range(6):
        ph = math.sin(k / 6 * 2 * math.pi)
        L = round(2 * ph); dy = -1 if k in (1, 4) else 0
        im = u.frame({'body': (0, dy), 'leg_l': (L, -max(0, L)), 'leg_r': (-L, -max(0, -L)),
                      'arm_l': (-round(ph), 0), 'arm_r': (round(ph), 0)})
        fr.append(over(im, flame_fx(*FLICK[k], 0, dy)))
    return fr


def hurt(u):
    """flame chokes when hit"""
    g = lambda im: over(u.ground, im)
    b = lambda L, sp: over(u.bare({}), flame_fx(L, sp))
    return [g(tint(move(b(10, 5), -1, 0), (255, 255, 255), .75)), g(tint(move(u.bare({}), -2, 0), (230, 40, 50), .4)),
            g(over(move(b(14, 6), -1, 0), wisp((47, 27))))]


def death(u):
    fr = anim_death(u)
    fr[0] = over(fr[0], fx(lambda s: GB.fire_cone(s, MOUTH[0], MOUTH[1], 9, 4)))
    fr[1] = over(fr[1], wisp((37, 28)))
    fr[2] = over(fr[2], wisp((36, 31), (39, 27)))
    return fr


_PUFF = {}
def puffed(n):
    if n not in _PUFF:
        _PUFF[n] = Unit('ogneglotatel_puff', '', '', lambda: fire(puff=n), ('throw', None), ('cone', None))
    return _PUFF[n]


def attack(u):
    fr = [
        over(u.frame({'body': (0, 0)}), flame_fx(11, 4)),                       # 0: flame dies down, he starts to inhale
        over(puffed(1).frame({'body': (-1, -1)}),                                # 1: flame gone, cheeks puff, leans back
             fx(lambda s: s.thin('smoke', [(37, 27), (38, 26), (38, 25), (39, 24)]))),
        puffed(2).frame({'body': (-2, -1), 'arm_l': (-1, -1)}),                 # 2: full cheeks, wind-up
        over(u.frame({'body': (1, 0)}), flame_fx(30, 14, 1, 0),                 # 3: huge burst at the enemy
             embers((58, 14), (61, 18), (56, 46), (60, 44), (62, 30)), impact(60, 30, True)),
        over(u.frame({'body': (1, 0)}), flame_fx(22, 8, 1, 0),                  # 4: burst fades
             wisp((57, 24), (60, 30), (58, 38)), embers((60, 20), (59, 41))),
        over(u.frame({}), flame_fx(23, 8)),                                      # 5: back to the normal flame
    ]
    return fr


def skill(u):
    """Огненный плевок: inhale, then a long wide jet that flares on frame 4"""
    fr = []
    L = [(23, 8), (14, 5), (0, 0), (18, 7), (32, 15), (28, 12), (24, 9), (23, 8)]
    for k in range(8):
        lift = [0, -1, -2, -2, -3, -1, 0, 0][k]
        if k == 2:
            im = puffed(2).frame({'arm_l': (0, lift), 'arm_r': (0, lift), 'body': (0, 1)})
        else:
            im = u.frame({'arm_l': (0, lift), 'arm_r': (0, lift), 'body': (0, 1 if k in (2, 3) else 0)})
        e = [flame_fx(L[k][0], L[k][1], 0, 1 if k == 3 else 0)]
        if k == 4:
            e.append(embers((57, 12), (61, 15), (55, 49), (60, 47), (52, 52)))
            e.append(impact(58, 30, True))
        if k == 5:
            e.append(wisp((58, 20), (61, 44)))
        if k in (2, 3, 4):
            e.append(glow_dots(k))
        fr.append(over(im, *e))
    return fr
