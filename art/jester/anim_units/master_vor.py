"""Мастер-вор (mthief_1): a scimitar on his back (build); attack = drops the loot, draws the sabre, big slash."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from anim import *
import pxkit, mocker_branch as MB, magician_branch as GB, pickpocket_branch as PB
from _thieves_helpers import frame_of, tagged, sabre, necklace, inner_ink

L_SACK = [(23, 36), (19, 32), (18, 27)]
R_NECK = [(41, 36), (47, 33), (51, 29)]
BACK = (46, 21, 1.8)           # sabre on the back: guard above the right shoulder, blade down behind him


def draw(sack=True, neck=True, back=True, larm=L_SACK, rarm=R_NECK, sab=None):
    """mthief_1 redrawn. sab = blade angle when the sabre is in the right hand."""
    s = Sprite()
    if back:
        sabre(s, BACK[0], BACK[1], BACK[2], L=13, grip=4.5)
    if sack:
        PB.sack(s, 16, 30, 'tan', 7)
        PB.coins(s, [(12, 21), (20, 21), (15, 19)], 1.6)
        s.add('gold', ellipse(12, 33, 2.2)); s.dots('red', [(12, 33)], 1)
    GB.legs_std(s, 'black', 'black', 'black', curl=False)
    s.add('black', poly(GB.TORSO))
    s.add('leather', limb([(39, 34), (25, 47)], 1.3) | poly([(22, 44), (42, 44), (42, 46.5), (22, 46.5)]))
    s.add('gold', ellipse(32, 45, 1.4))
    pxkit.arm(s, 'black', larm, 'leather', r=(2.8, 2.4))
    pxkit.arm(s, 'black', rarm, 'leather', r=(2.8, 2.4))
    hx, hy = rarm[-1]
    if sab is not None:
        s._tag = 'arm_r'
        sabre(s, hx + 2.4 * math.cos(sab), hy + 2.4 * math.sin(sab), sab, L=12, grip=5)
        s.add('leather', ellipse(hx, hy, 2.6))
        s._tag = 'body'
    if neck:
        s._tag = 'arm_r'
        necklace(s, 49, 29)
        s._tag = 'body'
        GB.sparkle(s, 58, 39); GB.sparkle(s, 46, 41, 'white'); GB.sparkle(s, 56, 24)
    f = MB.face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('black', ellipse(33, 18, 10, 6.5) | poly([(23, 18), (43, 18), (43, 22), (23, 22)]))
    s.add('black', poly([(24, 27), (42, 27), (41, 33), (25, 33)]))
    MB.face_finish(s, f)
    s.add('black', poly([(24, 27.5), (42, 27.5), (41, 33), (25, 33)]))
    return s


def build():
    return draw()


def ground_loot(fall=None):
    """the dropped sack (left) and necklace (right); fall=None: lying on the ground, else mid-air"""
    def d(s):
        if fall is None:
            PB.sack(s, 11, 55, 'tan', 6)
            s.add('gold', ellipse(7, 58, 2.0)); s.dots('red', [(7, 58)], 1)
            PB.coins(s, [(4, 60), (18, 60.5), (15, 59.5)], 1.5)
            necklace(s, 52, 59, lying=True)
        else:
            PB.sack(s, 14, 38 + fall, 'tan', 6.5)
            PB.coins(s, [(10, 28 + fall), (19, 27 + fall), (14, 25 + fall)], 1.6)
            necklace(s, 50, 33 + fall)
            for x in (9, 14, 19, 50, 55):
                s.thin('white', [(x, 20 + fall + (x > 40) * 4 + k) for k in range(0, 6, 2)])
    return fx(d)


L_FREE = [(23, 36), (19, 41), (18, 46)]


def attack(u):
    keys = [
        # sack, neck, back sabre, left arm, right arm, sabre angle, pose
        (dict(sack=False, neck=False, back=True, larm=[(23, 36), (17, 34), (12, 32)], rarm=[(41, 36), (48, 35), (53, 33)]),
         {'body': (0, 1)}),                                                                  # lets the loot fall
        (dict(sack=False, neck=False, back=True, larm=L_FREE, rarm=[(41, 36), (46, 29), (47, 18)]),
         {'body': (-1, 0)}),                                                                 # hand on the hilt
        (dict(sack=False, neck=False, back=False, larm=[(23, 36), (18, 38), (14, 36)], rarm=[(41, 36), (46, 27), (47, 17)],
              sab=-2.35), {'body': (-2, 0)}),                                                # drawn, raised
        (dict(sack=False, neck=False, back=False, larm=[(23, 36), (18, 40), (15, 42)], rarm=[(41, 36), (45, 36), (47, 35)],
              sab=0.4), {'body': (1, 0), 'leg_l': (1, 0), 'leg_r': (2, 0)}),                 # SLASH (hit)
        (dict(sack=False, neck=False, back=False, larm=L_FREE, rarm=[(41, 36), (45, 39), (47, 42)],
              sab=1.05), {'body': (1, 0), 'leg_r': (1, 0)}),                                 # follow-through
        (dict(sack=False, neck=False, back=False, larm=L_FREE, rarm=[(41, 36), (46, 36), (48, 34)],
              sab=-0.95), {}),                                                               # sabre ready
    ]
    fr = []
    for i, (kw, pose) in enumerate(keys):
        im = frame_of(u, draw(**kw), pose)
        im = over(ground_loot(11 if i == 0 else None), im)
        if i == 3:
            im = over(im, slash(42, 35, 18, -1.55, -0.05), slash(42, 35, 16, -1.35, -0.12, 'silver'), impact(59, 42, False))
        fr.append(im)
    return fr
