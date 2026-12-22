"""Король воров (kthief_3): a scimitar on his back (build); attack = puts the lantern and the gold sack down,
draws the sabre from his back, big slash on frame 3."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from anim import *
import pxkit, mocker_branch as MB, magician_branch as GB, pickpocket_branch as PB
from _thieves_helpers import frame_of, sabre

L_LANT = [(23, 36), (17, 41), (14, 44)]
R_SACK = [(41, 36), (46, 41), (49, 44)]
BACK = (44, 19, 1.75)           # sabre on the back: guard above the right shoulder (over the raven), blade down


def lantern(s, x, y):
    """lantern hanging from a handle; (x, y) = top of the handle"""
    MB.rod(s, 'black', x, y, x, y + 4, .6)
    s.add('gold', poly([(x - 4, y + 4), (x + 4, y + 4), (x + 3, y + 12), (x - 3, y + 12)]))
    s.add('glow', poly([(x - 2.5, y + 5.5), (x + 2.5, y + 5.5), (x + 1.8, y + 10.5), (x - 1.8, y + 10.5)]), flat=True)


def gold_sack(s, x, y):
    """the gold sack; (x, y) = centre"""
    s.add('tan', ellipse(x, y, 5.5)); s.dots('gold', [(x, y - 1)], 1)
    s.add('gold', poly([(x - 2, y - 7), (x + 2, y - 7), (x + 2, y - 5), (x - 2, y - 5)]))


def draw(items=True, back=True, larm=L_LANT, rarm=R_SACK, sab=None):
    """kthief_3 redrawn. items=False: lantern and sack are not in his hands. sab = blade angle in the right hand."""
    s = Sprite()
    if back:
        sabre(s, BACK[0], BACK[1], BACK[2], L=13, grip=4.5)
    GB.cape(s, 'grn', 'black', 20, 38, 32, 59)
    GB.legs_std(s, 'suit', 'suit', 'leather', curl=False)
    s.add('grn', poly(GB.TORSO))
    s.add('gold', ellipse(32, 41, 3.6)); s.add('black', poly([(31, 38), (33, 38), (33, 44), (31, 44)]))
    pxkit.arm(s, 'grn', larm, 'leather', r=(3, 2.6))
    if items:
        s._tag = 'arm_l'; lantern(s, 14, 45); s._tag = 'body'
    pxkit.arm(s, 'grn', rarm, 'leather', r=(3, 2.6))
    hx, hy = rarm[-1]
    if items:
        s._tag = 'arm_r'; gold_sack(s, 51, 51); s._tag = 'body'
    if sab is not None:
        s._tag = 'arm_r'
        sabre(s, hx + 2.4 * math.cos(sab), hy + 2.4 * math.sin(sab), sab, L=12, grip=5)
        s.add('leather', ellipse(hx, hy, 2.6))
        s._tag = 'body'
    s.add('black', ellipse(43, 28, 3.6, 3) | ellipse(46, 25, 2.2))
    s.add('black', poly([(40, 29), (36, 32), (41, 31)]))
    s.add('yel', {(48, 25), (49, 25)}); s.dots('shine', [(46, 24)])
    f = MB.face_std(s, eye='sly', mth='smirk', x=31, y=24)
    s.add('grn', ellipse(31, 19, 10.5, 8) | poly([(21, 19), (41, 19), (40, 28), (22, 28)]))
    s.add('skin', ellipse(31, 25, 7.2, 6.4))
    s.add('gold', poly([(25, 13), (37, 13), (37, 14.5), (25, 14.5)]))
    MB.face_finish(s, f)
    s.dots('dhair', [(27, 29), (28, 30), (33, 30), (34, 29), (30, 31), (31, 31)], 1)
    return s


def build():
    return draw()


def ground_items():
    """lantern and gold sack standing on the ground"""
    return fx(lambda s: (lantern(s, 8, 49), gold_sack(s, 56, 55.5)))


L_FREE = [(23, 36), (18, 41), (16, 45)]


def attack(u):
    keys = [
        # draw kwargs, pose
        (dict(back=True, larm=[(23, 36), (15, 41), (9, 46)], rarm=[(41, 36), (49, 42), (55, 46)]),
         {'body': (0, 1)}),                                                 # crouch, set things down
        (dict(back=True, larm=L_FREE, rarm=[(41, 36), (47, 27), (45, 16)]), {'body': (-1, 0)}),   # hand on the hilt
        (dict(back=False, larm=[(23, 36), (18, 38), (14, 36)], rarm=[(41, 36), (47, 27), (48, 17)], sab=-2.35),
         {'body': (-2, 0)}),                                                                 # drawn, raised
        (dict(back=False, larm=[(23, 36), (18, 40), (15, 42)], rarm=[(41, 36), (45, 36), (47, 35)], sab=0.4),
         {'body': (1, 0), 'leg_l': (1, 0), 'leg_r': (2, 0)}),                                # SLASH (hit)
        (dict(back=False, larm=L_FREE, rarm=[(41, 36), (45, 39), (47, 42)], sab=1.05),
         {'body': (1, 0), 'leg_r': (1, 0)}),                                                 # follow-through
        (dict(back=False, larm=L_FREE, rarm=[(41, 36), (46, 36), (48, 34)], sab=-0.95), {}),  # sabre ready
    ]
    fr = []
    for i, (kw, pose) in enumerate(keys):
        im = frame_of(u, draw(items=False, **kw), pose)
        im = over(ground_items(), im)
        if i == 3:
            im = over(im, slash(42, 35, 18, -1.55, -0.05), slash(42, 35, 16, -1.35, -0.12, 'silver'), impact(59, 42, False))
        fr.append(im)
    return fr
