"""Шторм клинков (storm_east): attack = whirlwind rush with the kunai ring, skill = six spinning blades fly out."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _juggle_helpers as JH
from anim import *
import math
from PIL import Image
import pxkit
import magician_branch as GB
import mocker_branch as MB

CX, CY = 32, 33


def build():
    return JH.fix_tags(GB.storm_east())


def body_only():
    """storm_east without the kunai orbit"""
    s = Sprite()
    pxkit.leg(s, 'navy', [(28, 46), (22, 51), (20, 58)], (3.8, 3.2)); pxkit.shoe(s, 'black', 20, 61, -1, curl=False)
    pxkit.leg(s, 'navy', [(36, 46), (42, 51), (44, 58)], (3.8, 3.2)); pxkit.shoe(s, 'black', 44, 61, 1, curl=False)
    s.dots('white', [(19, 52), (20, 53), (45, 52), (44, 53)], 1)
    s.add('red', poly(GB.TORSO))
    s.add('gold', poly([(29, 34), (35, 34), (35, 44), (29, 44)]) | poly([(21, 41), (43, 41), (43, 43), (21, 43)]))
    s.add('suit', poly([(21, 43), (43, 43), (43, 47), (21, 47)]) | limb([(40, 46), (45, 54)], 1.3))
    s.add('gold', ellipse(32, 45, 1.8))
    pxkit.arm(s, 'skin', [(23, 36), (16, 32), (13, 26)])
    pxkit.arm(s, 'skin', [(41, 36), (47, 36), (51, 33)])
    s.dots('white', [(15, 31), (14, 30), (16, 32), (47, 36), (48, 36), (49, 35)], 1)
    f = MB.face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('suit', ellipse(33, 16.5, 9, 4) | ellipse(33, 10.5, 3.4) | ellipse(25, 20, 2.3, 3.5) | ellipse(41, 20, 2.3, 3.5))
    s.add('red', poly([(24, 15), (42, 15), (42, 17), (24, 17)]) | limb([(24, 16), (17, 19), (13, 17)], 1.1, 0.7))
    s.add('gold', poly([(30, 13), (36, 13), (36, 14.5), (30, 14.5)]))
    MB.face_finish(s, f)
    return s.build()


_BODY = []
def body(flip=False):
    if not _BODY:
        _BODY.append(body_only())
    im = _BODY[0]
    if flip:   # mirror around the feet anchor x=32
        im = move(im.transpose(Image.FLIP_LEFT_RIGHT), 1, 0)
    return im


def orbit(cx, cy, rx, ry, phase, part, n=10, L=9, trails=True):
    """kunai ring; part='back' (upper half, behind the body) or 'front' (lower half)"""
    def d(s):
        for k in range(n):
            a = math.radians(k * 360 / n + 10) + phase
            if (math.sin(a) > 0) != (part == 'front'):
                continue
            x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
            GB.big_knife(s, x, y, -math.sin(a), math.cos(a), L)
    im = fx(d)
    if trails:
        tr = blank()
        for k in range(n):
            a = math.radians(k * 360 / n + 10) + phase
            if (math.sin(a) > 0) != (part == 'front'):
                continue
            tr = over(tr, JH.streak(cx, cy, rx - 1, ry - 1, a - .55, a - .2, 'white', .09))
        im = over(tr, im)
    return im


def whirl(dx, rx, ry, phase, flip, extra=(), cy=CY):
    cx = CX + dx
    return over(orbit(cx, cy, rx, ry, phase, 'back'), move(body(flip), dx, 0), orbit(cx, cy, rx, ry, phase, 'front'), *extra)


def speed_lines(dx, ys):
    return fx(lambda s: [s.thin('white', [(x, y) for x in range(max(0, dx + 4 - (i % 2) * 3), dx + 11 - (i % 2) * 3)]) for i, y in enumerate(ys)])


def attack(u):
    fr = [
        whirl(0, 25, 21, .25, False),                                   # 0: starts to spin, ring speeds up
        whirl(2, 22, 15, .50, True, cy=36),                             # 1: turning, ring drops to a whirling band
        whirl(6, 20, 10, .78, False, (speed_lines(-2, (24, 34, 44)),), cy=39),   # 2: the whirlwind rushes forward
        whirl(8, 19, 9, 1.05, True,                                     # 3: hits the enemy
              (speed_lines(0, (22, 32, 42)), slash(46, 33, 14, -1.1, 1.1), impact(58, 34, True)), cy=39),
        whirl(4, 23, 17, 1.30, False, cy=35),                           # 4: comes back, ring opens up again
        u.frame({}),                                                    # 5: base pose
    ]
    return fr


def skill(u):
    fr = []
    for k in range(8):
        e = []
        if k == 0 or k == 7:
            im = u.frame({})
        elif k <= 3:
            r = [25, 23, 21][k - 1]
            im = whirl(0, r, r - 4, k * .3, k == 2)
        else:
            im = body(False)
            t = [15, 22, 28][k - 4] if k <= 6 else 0
            def d(s, t=t, k=k):
                for i in range(6):
                    a = i * math.pi / 3 + math.pi / 6
                    spin_knife(s, CX + t * math.cos(a) * 1.05, CY + t * math.sin(a), a + k * 1.4, 9)
            e.append(fx(d))
            if k == 4:
                e.append(ring(CX, CY, 13, 'white', 2))
        if k in (2, 3, 4):
            e.append(glow_dots(k))
        fr.append(over(im, *e))
    return fr
