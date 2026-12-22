"""Жонглёр (juggler_1): attack throws a big spinning club, skill throws a spinning knife."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _juggle_helpers as JH
from anim import *
import pxkit
import magician_branch as GB
import mocker_branch as MB

CLUBS = ((10, 14), (32, 4), (54, 14))
ARM_R = [(41, 36), (47, 32), (49, 26)]


def build():
    return JH.fix_tags(GB.juggler_1())


def jug(arm_r=ARM_R, clubs=CLUBS, held=None, knife=None, dy=0):
    """juggler_1 redrawn with a free right arm; held = (ang, L) club in the right hand,
    knife = ang of a kunai in the right hand"""
    s = Sprite()
    GB.legs_std(s, 'red', 'yel', bell=True)
    s.add(halves(GB.CX, diamonds('red', 'yel', 4), diamonds('yel', 'red', 4)), poly(GB.TORSO))
    GB.arm(s, 'red', [(23, 36), (17, 32), (15, 26)])
    hx, hy = arm_r[-1]
    if held and held[2] == 'back':          # club behind the head
        JH.club_at(s, hx, hy, held[0], held[1])
    GB.arm(s, 'yel', arm_r)
    for x, y in clubs:
        GB.club(s, x, y)
    pxkit.hood(s, 32, 20, ('red', 'yel'), tip=0)
    f = MB.face_std(s, eye='open', mth='grin', x=33, y=24); pxkit.fringe(s, 32, 20)
    MB.face_finish(s, f)
    if held and held[2] == 'front':
        JH.club_at(s, hx, hy, held[0], held[1])
    if knife is not None:
        JH.knife_in_hand(s, hx, hy, knife, 9)
    im = s.build()
    return move(im, 0, dy) if dy else im


def attack(u):
    L = 11
    two = CLUBS[:2]
    fr = [
        # 0: right hand snatches the club out of the juggling pattern
        jug([(41, 36), (47, 30), (52, 20)], two, (-2.2, L, 'front')),
        # 1: club cocked behind the head
        jug([(41, 36), (46, 27), (46, 17)], two, (-1.75, L, 'front')),
        # 2: release, arm whips forward, club leaves spinning
        jug([(41, 36), (48, 32), (55, 29)], two),
        # 3: hit
        jug([(41, 36), (47, 35), (53, 36)], two),
        # 4: club bounces back up into the pattern
        jug([(41, 36), (47, 32), (50, 27)], two),
        # 5: back to juggling
        jug(),
    ]
    path = [None, None, (56, 17, -0.6), (59, 22, 1.75), (56, 9, 3.9), None]
    for i, p in enumerate(path):
        if p:
            fr[i] = over(fr[i], fx(lambda s, p=p: spin_club(s, p[0], p[1], p[2], L)))
    fr[2] = over(fr[2], JH.streak(48, 26, 9, 9, -1.6, -0.5, 'white', .15))
    fr[3] = over(fr[3], impact(59, 23, True))
    fr[4] = over(fr[4], fx(lambda s: [GB.sparkle(s, 61, 30, 'white'), GB.sparkle(s, 59, 34, 'glow')]))
    return fr


def skill(u):
    fr = []
    K = 9
    poses = [
        (ARM_R, None, 0),
        ([(41, 36), (47, 33), (50, 29)], -0.9, 0),        # 1: draws a knife
        ([(41, 36), (46, 27), (47, 18)], -2.0, 1),         # 2: cocked behind the head
        ([(41, 36), (48, 32), (55, 29)], None, 0),         # 3: throw
        ([(41, 36), (47, 35), (53, 36)], None, 0),         # 4: hit
        ([(41, 36), (47, 32), (51, 28)], None, 0),
        (ARM_R, None, 0), (ARM_R, None, 0)]
    for k, (arm, kn, dy) in enumerate(poses):
        im = jug(arm, CLUBS, None, kn, dy)
        e = []
        if k == 1:
            e.append(JH.spark_bits([(53, 24)], 'white'))
        if k == 3:
            e.append(JH.spinning_knife(56, 21, -0.4, K))
            e.append(JH.streak(47, 27, 9, 9, -1.7, -0.6, 'white', .15))
        if k == 4:
            e.append(JH.spinning_knife(59, 24, 2.0, K))
            e.append(impact(60, 25, True))
        if k == 5:
            e.append(JH.spinning_knife(57, 45, 4.1, K))
            e.append(JH.spark_bits([(61, 29), (58, 35)], 'glow'))
        if k in (2, 3, 4):
            e.append(glow_dots(k))
        fr.append(over(im, *e))
    return fr
