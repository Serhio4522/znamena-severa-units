"""Фейерверкер (fw_master_2): attack = aims the firecracker bundle, lights its fuse with the linstock,
the rocket shoots at the enemy with a spark trail and explodes on frame 3."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _juggle_helpers as JH
from anim import *
import math
import pxkit
import magician_branch as GB
import mocker_branch as MB

ARM_L = [(23, 36), (17, 40), (14, 43)]
ARM_R = [(41, 36), (47, 31), (50, 25)]


def build():
    return JH.fix_tags(GB.fw_master_2())


def bundle_h(s, x, y, lit=False):
    """the three firecrackers lying horizontally, fuse end (gold caps) on the left at x, nose to the right"""
    for k in range(3):
        yy = y - 2.6 + k * 2.6
        s.add('red', poly([(x + 1, yy - 1.2), (x + 13, yy - 1.2), (x + 13, yy + 1.2), (x + 1, yy + 1.2)]))
        s.add('gold', poly([(x, yy - 1.2), (x + 2, yy - 1.2), (x + 2, yy + 1.2), (x, yy + 1.2)]))
    s.add('white', poly([(x + 6, y - 4.5), (x + 7.5, y - 4.5), (x + 7.5, y + 4), (x + 6, y + 4)]))
    s.thin('brown', [(x - 1, y), (x - 2, y + 1)])                         # fuse
    if lit:
        s.thin('glow', [(x - 3, y + 1), (x - 3, y), (x - 4, y + 2), (x - 2, y + 2)])


def fw(arm_l=ARM_L, lin=((15, 46), (9, 30)), arm_r=ARM_R, bundle='up', lit=False, front=False):
    """fw_master_2 redrawn; lin = (butt, tip) of the linstock; bundle = 'up' (base), ('h', x, y) or None;
    front = the left arm with the linstock crosses the chest: drawn as an overlay with its own outline"""
    s = Sprite()
    GB.burst(s, 52, 8, 7, ('red', 'glow', 'white')); GB.burst(s, 10, 7, 5, ('blue', 'white'))
    s.add('navy', poly([(20, 40), (27, 40), (24, 58), (17, 56)]) | poly([(37, 40), (44, 40), (47, 56), (40, 58)]))
    pxkit.leg(s, 'suit', [(28, 46), (26, 52), (25, 57)]); pxkit.boot(s, 'leather', 25, 61, -1, 6)
    pxkit.leg(s, 'suit', [(36, 46), (38, 52), (39, 57)]); pxkit.boot(s, 'leather', 39, 61, 1, 6)
    s.add('navy', poly(GB.TORSO))
    s.add('gold', {(32, 36), (32, 39), (32, 42)})
    s.add('leather', poly([(22, 44), (42, 44), (42, 47), (22, 47)]) | poly([(36, 45), (41, 45), (41, 50), (36, 50)]))
    s.add('leather', limb([(23, 34), (41, 46)], 2.2))
    for i, m in enumerate(['red', 'yel', 'blue', 'red']):
        x, y = 25 + i * 4.3, 34.5 + i * 3
        s.add(m, poly([(x - 1.2, y - 2.5), (x + 1.2, y - 2.5), (x + 1.2, y + 2.5), (x - 1.2, y + 2.5)]))
        s.dots('white', [(int(x), int(y - 3))], 1)
    f = MB.face_std(s, eye='open', mth='grin', x=33, y=24)
    s.add('suit', poly([(20, 17), (46, 17), (42, 13), (33, 9), (24, 13)]))
    s.add('gold', poly([(20, 17), (46, 17), (46, 18.5), (20, 18.5)]))
    s.add('red', limb([(27, 11), (21, 6), (17, 7)], 1.6, 0.8))
    MB.face_finish(s, f)
    s.dots('dhair', [(29, 28), (30, 28), (31, 28), (35, 28), (36, 28), (37, 28)], 1)
    def left(s):        # left hand: linstock with a glowing ember
        (bx, by), (tx, ty) = lin
        MB.rod(s, 'brown', bx, by, tx, ty, .9 if front else .75)
        s.add('orange', ellipse(tx, ty - 1, 1.6))
        s.thin('glow', [(tx - 1, ty - 3), (tx + 1, ty - 4), (tx - 2, ty - 1)])
        pxkit.arm(s, 'navy', arm_l, 'white')
        s.add('red', ellipse(arm_l[1][0] - .5, arm_l[1][1] + .5, 2.4, 2))
    if not front:
        left(s)
    # right hand: the bundle
    if bundle == 'up':
        for k in range(3):
            x = 47 + k * 2.6
            s.add('red', poly([(x - 1.2, 11), (x + 1.2, 11), (x + 1.2, 23), (x - 1.2, 23)]))
            s.add('gold', poly([(x - 1.2, 10), (x + 1.2, 10), (x + 1.2, 12), (x - 1.2, 12)]))
        s.add('white', poly([(45.5, 17), (54, 17), (54, 18.5), (45.5, 18.5)]))
        s.thin('brown', [(50, 9), (50, 8), (51, 7)]); s.thin('glow', [(52, 6), (51, 5), (53, 5), (52, 4)])
    pxkit.arm(s, 'navy', arm_r, 'white')
    s.add('red', ellipse(arm_r[1][0], arm_r[1][1] + 1.5, 2.4, 2))
    if bundle and bundle != 'up':
        bundle_h(s, bundle[1], bundle[2], lit)
    im = s.build()
    if front:
        im = over(im, fx(left))
    return im


AIM_R = [(41, 36), (46, 37), (50, 36)]      # right arm held out, bundle aimed at the enemy


def trail(x0, x1, y):
    """spark trail behind the rocket"""
    def d(s):
        for i, x in enumerate(range(x0, x1, 2)):
            s.thin(['glow', 'orange', 'white'][i % 3], [(x, y + (1 if i % 2 else -1) * (i % 3 == 0))])
        s.thin('glow', [(x1 - 1, y - 1), (x1 - 2, y + 1), (x1 - 3, y)])
    return fx(d)


def attack(u):
    fr = [
        # 0: lowers the bundle and aims it, brings the linstock forward
        fw([(23, 36), (21, 41), (24, 43)], ((22, 47), (31, 33)), AIM_R, ('h', 46, 35), front=True),
        # 1: ember touches the fuse, the fuse catches with small sparks
        fw([(23, 36), (25, 41), (30, 42)], ((27, 46), (41, 37)), AIM_R, ('h', 46, 35), lit=True, front=True),
        # 2: the rocket shoots off, linstock pulled back
        fw([(23, 36), (19, 41), (16, 43)], ((17, 46), (11, 31)), [(41, 36), (46, 36), (49, 34)], ('h', 50, 33), lit=False),
        # 3: hit: explosion at the enemy, hand empty
        fw(ARM_L, ((15, 46), (9, 30)), [(41, 36), (46, 36), (50, 35)], None),
        # 4: explosion fades, a fresh bundle comes up
        fw(ARM_L, ((15, 46), (9, 30)), [(41, 36), (47, 34), (50, 31)], None),
        # 5: base
        u.frame({}),
    ]
    fr[1] = over(fr[1], JH.spark_bits([(43, 33)], 'glow'), fx(lambda s: s.thin('orange', [(44, 37), (42, 38)])))
    fr[2] = over(fr[2], trail(38, 49, 33), JH.spark_bits([(44, 30), (46, 37)], 'glow'))
    fr[3] = over(fr[3], trail(44, 54, 33),
                 fx(lambda s: GB.burst(s, 58, 32, 6, ('red', 'glow', 'white'))), impact(58, 32, True))
    fr[4] = over(fr[4], fx(lambda s: GB.burst(s, 57, 32, 9, ('glow', 'red', 'white'))),
                 fx(lambda s: s.thin('orange', [(55, 44), (59, 47), (53, 49)])))
    return fr
