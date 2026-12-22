"""Карманник (pick_1): attack = stab with the small knife he already holds in the left hand."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from anim import *
import pxkit, mocker_branch as MB, magician_branch as GB, pickpocket_branch as PB
from _thieves_helpers import frame_of, tagged, held_knife, inner_ink


def draw(larm, kang, front=False, coins=False):
    """pick_1 redrawn with the left arm along `larm`, knife at angle `kang`.
    front=True draws the left arm over the right arm (arm crossing the body)."""
    s = Sprite()
    PB.street_body(s, 'brown', 'grey', 'black')
    s.add('white', poly([(29, 34), (35, 34), (34, 42), (30, 42)]))
    s.add('red', poly([(27, 33), (38, 33), (37, 35.5), (28, 35.5)]))
    s.add('red', limb([(30, 35), (26, 41)], 1.2, .8))
    s.dots('tan', [(25, 47), (26, 47), (39, 44), (40, 44)], 1)

    def left():
        n0 = len(s.layers)
        pxkit.arm(s, 'brown', larm, r=(3.2, 2.9))
        hx, hy = larm[-1]
        tagged(s, 'arm_l', held_knife, hx, hy, kang, 7 if front else 6)
        if front:
            inner_ink(s, n0)
    if not front:
        left()
    pxkit.arm(s, 'brown', [(41, 36), (47, 35), (52, 31)], r=(3.2, 2.9))
    s._tag = 'arm_r'
    PB.purse(s, 55, 27, 'purple', 3.6)
    s.thin('tan', [(55, 31), (56, 33), (56, 34)])
    s._tag = 'body'
    if coins:
        PB.coins(s, [(58, 35), (60, 39), (57, 41)], 1.5)
    if front:
        left()
    f = MB.face_std(s, eye='sly', mth='smirk', x=33, y=24)
    PB.flatcap(s, 33, 16.5, 'grey', 1)
    s.add('hair', poly([(25, 19), (31, 19), (28, 22)]) | poly([(30, 19), (36, 19), (33, 21.5)]))
    MB.face_finish(s, f)
    s.dots('brown', [(29, 28), (37, 27)], 1)
    return s


def attack(u):
    # (left arm path, knife angle, crossing?, pose)
    keys = [
        ([(23, 36), (17, 34), (14, 30)], -1.9, False, {'body': (-1, 0), 'arm_r': (0, -1)}),             # knife comes up
        ([(23, 36), (18, 31), (17, 26)], -1.2, False, {'body': (-2, 0), 'arm_r': (-1, -1)}),            # cocked back
        ([(23, 37), (31, 41), (40, 41)], 0.0, True, {'body': (1, 0), 'arm_r': (-2, -2),
                                                         'leg_r': (1, 0)}),                               # thrust
        ([(23, 37), (35, 42), (46, 42)], 0.0, True, {'body': (3, 0), 'arm_r': (-3, -2),
                                                        'leg_l': (1, 0), 'leg_r': (3, 0)}),               # STAB (hit)
        ([(23, 37), (29, 42), (35, 45)], 0.5, True, {'body': (1, 0), 'arm_r': (-1, -1), 'leg_r': (1, 0)}),  # pull back
    ]
    # the cut purse keeps spilling: the three coins fall and land in front of him
    drop = [3, 9, 15, None, None]
    fr = []
    for i, (la, ka, front, pose) in enumerate(keys):
        im = frame_of(u, draw(la, ka, front), pose)
        d = drop[i]
        pts = [(58, 35 + d), (60, 39 + d), (57, 41 + d)] if d is not None else [(52, 60), (56, 59.5), (60, 60)]
        im = over(fx(lambda s, pts=pts: PB.coins(s, [(x, min(59.5, y)) for x, y in pts], 1.5)), im)
        b = pose['body']
        hx, hy = la[-1][0] + b[0], la[-1][1] + b[1]
        if i == 2:      # speed lines behind the thrusting hand
            im = over(fx(lambda s: [s.thin('white', [(x, hy + d) for x in range(hx - 12, hx - 5, 2)]) for d in (-3, 3)]), im)
        if i == 3:
            tip = hx + 9          # knife point
            im = over(im, slash(tip - 3, hy, 5, -1.15, 1.15), impact(tip + 3, hy, False))
        fr.append(im)
    fr.append(u.frame({}))
    return fr
