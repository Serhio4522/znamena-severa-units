"""Жонглёр клинков (knives_master_3): attack throws the whole fan of three kunai, skill a wider spinning fan."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _juggle_helpers as JH
from anim import *
import math
import pxkit
import magician_branch as GB
import mocker_branch as MB

ARM_L = [(23, 36), (16, 33), (12, 28)]
ARM_R = [(41, 36), (48, 39), (53, 42)]


def build():
    return JH.fix_tags(GB.knives_master_3())


def km(arm_l=ARM_L, fan=0, arm_r=ARM_R, rknife=True):
    """knives_master_3 redrawn; fan = None (empty hand) or tilt of the kunai fan in degrees"""
    s = Sprite()
    pxkit.leg(s, 'navy', [(28, 46), (22, 51), (20, 58)], (3.8, 3.2)); pxkit.shoe(s, 'black', 20, 61, -1, curl=False)
    pxkit.leg(s, 'navy', [(36, 46), (42, 51), (44, 58)], (3.8, 3.2)); pxkit.shoe(s, 'black', 44, 61, 1, curl=False)
    s.add('red', poly(GB.TORSO))
    s.add('gold', poly([(30, 34), (34, 34), (34, 44), (30, 44)]))
    s.add('suit', poly([(21, 43), (43, 43), (43, 47), (21, 47)]) | limb([(40, 46), (44, 53)], 1.3))
    pxkit.arm(s, 'skin', arm_l)
    pxkit.arm(s, 'skin', arm_r)
    for pts in (arm_l, arm_r):              # white wrist wraps just before the hand
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        n = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / n, (by - ay) / n
        s.dots('white', [(round(bx - ux * k + .0), round(by - uy * k)) for k in (2.5, 3.5, 4.5)], 1)
    hx, hy = arm_l[-1]
    if fan is not None:
        for a in (-30, 0, 30):
            r = math.radians(a + fan - 90); GB.big_knife(s, hx, hy - 1, math.cos(r), math.sin(r), 12)
    if rknife:
        rx, ry = arm_r[-1]
        GB.big_knife(s, rx + 1, ry, 1, 0.3, 10)
    f = MB.face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('suit', ellipse(33, 16.5, 9, 4) | ellipse(33, 10.5, 3.4) | ellipse(25, 20, 2.3, 3.5) | ellipse(41, 20, 2.3, 3.5))
    s.add('red', poly([(30, 13), (36, 13), (36, 14.5), (30, 14.5)]))
    MB.face_finish(s, f)
    return s.build()


def blades(pts, L=10):
    return fx(lambda s: [spin_knife(s, x, y, a, L) for x, y, a in pts])


def attack(u):
    fr = [
        km([(23, 36), (17, 31), (14, 25)], -15),                 # 0: wind-up, fan tilts back
        km([(23, 36), (18, 29), (17, 21)], -45),                 # 1: cocked high behind
        km([(23, 36), (30, 35), (37, 33)], None),                # 2: release: arm whips across, hand empty
        km([(23, 36), (30, 36), (37, 36)], None),                # 3: hit
        km([(23, 36), (18, 36), (14, 33)], None),                # 4: arm comes back, still empty
        km(),                                                    # 5: new fan in hand
    ]
    fr[2] = over(fr[2], blades([(49, 18, -0.9), (52, 27, 0.4), (49, 36, 1.7)]),
                 JH.streak(30, 33, 14, 10, -1.9, -0.9, 'white', .12))
    fr[3] = over(fr[3], blades([(56, 15, 0.9), (57, 27, 2.2), (56, 39, 3.5)]),
                 impact(60, 27, True), JH.spark_bits([(61, 14), (61, 39)], 'white'))
    fr[4] = over(fr[4], JH.spark_bits([(61, 16), (60, 28), (61, 40)], 'glow'))
    return fr


def skill(u):
    """Веер ножей: both hands cock back, five spinning blades fly out in a wide fan (release on frame 4)"""
    fr = []
    for k in range(8):
        e = []
        if k == 0:
            im = km()
        elif k == 1:
            im = km([(23, 36), (17, 31), (14, 25)], -15, [(41, 36), (47, 37), (51, 38)])
        elif k in (2, 3):
            im = km([(23, 36), (18, 29), (17, 21)], -45, [(41, 36), (46, 34), (48, 30)])
        elif k in (4, 5, 6):
            im = km([(23, 36), (30, 35), (37, 33)], None, [(41, 36), (48, 37), (55, 36)], rknife=False)
        else:
            im = km()
        if k >= 4 and k <= 6:
            t = [12, 18, 23][k - 4]
            spin = [0.3, 1.6, 2.9][k - 4]
            ox, oy = 36, 32
            pts = []
            for i, a in enumerate((-.55, -.28, 0, .28, .55)):
                x, y = ox + t * math.cos(a), oy + t * 1.25 * math.sin(a)
                if x < 63:
                    pts.append((round(x), round(y), spin + i * .7))
            e.append(blades(pts, 10))
            if k == 6:
                e.append(impact(61, 32, True)); e.append(JH.spark_bits([(61, 16), (61, 48)], 'white'))
        if k == 4:
            e.append(JH.streak(30, 33, 14, 10, -1.9, -0.9, 'white', .12))
        if k in (2, 3, 4):
            e.append(glow_dots(k))
        fr.append(over(im, *e))
    return fr
