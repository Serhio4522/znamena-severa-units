"""Медвежатник (safe_3): the treasure chest is drawn apart from him (build() without it, composed back on the ground
in idle/walk/skill/hurt/death). attack = grabs the chest, hoists it to the shoulder, throws it: it tumbles to the
right spilling coins and hits on frame 3, then falls and lands on its side at the right edge."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from anim import *
import anim
import pxkit, mocker_branch as MB, magician_branch as GB, pickpocket_branch as PB
from pxkit import line
from _props_helpers import frame_of, rpoly, rpt

L_KEYS = [(23, 36), (17, 39), (13, 37)]
R_PICK = [(41, 36), (46, 40), (48, 44)]
HOME = (52.5, 54.5)                   # chest box centre where it stands in safe_3


def keyring(s, hx, hy):
    """ring of keys hanging from the left hand at (hx, hy)"""
    x, y = hx - 3, hy + 3
    s.add('gold', ellipse(x, y, 3.2)); s.add('leather', ellipse(x, y, 1.8))
    s.add('gold', limb([(x - 2, y + 2), (x - 4, y + 9)], .8) | limb([(x, y + 3), (x, y + 11)], .8) | limb([(x + 2, y + 2), (x + 4, y + 9)], .8))
    s.dots('gold', [(x - 5, y + 8), (x - 3, y + 8), (x - 1, y + 10), (x + 1, y + 10), (x + 4, y + 8), (x + 5, y + 8)], 1)


def draw(larm=L_KEYS, rarm=R_PICK, picks=True):
    """safe_3 without the chest"""
    s = Sprite()
    GB.legs_std(s, 'leather', 'leather', 'black', curl=False)
    s.add('leather', poly(GB.TORSO))
    s.add('tan', poly([(25, 38), (39, 38), (40, 49), (24, 49)]))
    for i in range(3):
        MB.rod(s, 'silver', 27 + i * 3, 41, 27 + i * 3, 46, .6)
    pxkit.arm(s, 'leather', larm, r=(2.8, 2.4))
    s._tag = 'arm_l'; keyring(s, *larm[-1]); s._tag = 'body'
    pxkit.arm(s, 'leather', rarm, r=(2.8, 2.4))
    if picks:
        s._tag = 'arm_r'; PB.lockpicks(s, rarm[-1][0], rarm[-1][1] + 1); s._tag = 'body'
    f = MB.face_std(s, eye='open', mth='smirk', x=33, y=24)
    s.add('grey', ellipse(33, 16.5, 9, 3.8) | ellipse(25, 20, 2, 3))
    MB.face_finish(s, f)
    s.thin('brown', [(26, 21), (30, 21), (33, 21)])
    s.add('gold', poly([(33, 22), (39, 21), (39, 28), (33, 27)]))
    s.add('smoke', ellipse(39.5, 24.5, 1.4, 3), flat=True)
    s.dots('shine', [(39, 23), (39, 24)])
    return s


def build():
    return draw()


# ---------------------------------------------------------------- the chest
def chest_rot(s, cx, cy, ang, gold=True):
    """safe_3's open chest, box centre (cx, cy), turned by ang (radians, + = clockwise)"""
    s.add('brown', rpoly(cx, cy, [(-8.5, -5.5), (8.5, -5.5), (8.5, 5.5), (-8.5, 5.5)], ang))
    s.add('gold', rpoly(cx, cy, [(-8.5, -2.5), (8.5, -2.5), (8.5, -1), (-8.5, -1)], ang))
    s.add('gold', rpoly(cx, cy, [(-1.5, -2.5), (1.5, -2.5), (1.5, 1.5), (-1.5, 1.5)], ang))
    s.add('brown', rpoly(cx, cy, [(-8.5, -5.5), (8.5, -5.5), (9.5, -11.5), (-7.5, -11.5)], ang))
    if gold:
        for p in [(-5.5, -6.5), (-2.5, -7.5), (.5, -6.5), (3.5, -7.5), (-1, -9.5)][:5 if gold is True else gold]:
            q = rpt(cx, cy, p, ang)
            s.add('gold', ellipse(q[0], q[1], 1.8))


def chest_img(cx=HOME[0], cy=HOME[1], ang=0.0, gold=True, coins=()):
    def d(s):
        if ang == 0.0 and (cx, cy) == HOME and gold is True:
            PB.chest(s, 44, 49, 17, 11, True)
        else:
            chest_rot(s, cx, cy, ang, gold)
        for x, y in coins:
            PB.coin(s, x, y, 1.6)
    return fx(d)


def with_chest(frames):
    ch = chest_img()
    return [over(ch, f) for f in frames]


def idle(u): return with_chest(anim_idle(u))
def walk(u): return with_chest(anim_walk(u))
def skill(u): return with_chest(skill_frames(u))
def hurt(u): return with_chest(anim_hurt(u))
def death(u): return with_chest(anim_death(u))


def attack(u):
    # (left arm, right arm, pose, chest (cx, cy, ang, gold), chest behind him?, loose coins)
    keys = [
        ([(23, 36), (18, 41), (15, 44)], [(41, 36), (45, 41), (45, 46)], {'body': (1, 2)},
         (52.5, 53.5, 0.0, True), True, []),                                                       # grabs the chest
        ([(23, 36), (17, 35), (13, 31)], [(41, 36), (45, 33), (46, 28)], {'body': (-1, -1), 'leg_r': (1, 0)},
         (48.5, 20.5, -0.25, True), True, [(47, 7)]),                                              # hoists it to the shoulder
        ([(23, 36), (18, 40), (15, 43)], [(41, 36), (47, 33), (52, 30)], {'body': (2, 0), 'leg_r': (1, 0)},
         (51, 14, -0.8, 4), False, [(38, 4), (34, 8), (42, 1)]),                                   # throws: chest tumbles away
        ([(23, 36), (18, 40), (15, 43)], [(41, 36), (46, 40), (49, 43)], {'body': (1, 0), 'leg_r': (1, 0)},
         (57, 33, -1.57, 2), False, [(46, 21), (50, 17), (55, 19), (48, 27), (61, 47)]),             # HIT
        (L_KEYS, [(41, 36), (46, 40), (48, 44)], {},
         (56, 50, -2.1, False), False, [(50, 38), (60, 44), (46, 50), (62, 57)]),                   # falls
    ]
    fr = []
    for i, (la, ra, pose, (cx, cy, ang, gold), back, coins) in enumerate(keys):
        man = frame_of(u, draw(la, ra, picks=False), pose)
        ch = chest_img(cx, cy, ang, gold, coins)
        im = over(ch, man) if back else over(man, ch)
        if i == 3:
            im = over(im, impact(58, 21, True), impact(61, 43, False))
        fr.append(im)
    landed = chest_img(56, 52.5, -math.pi / 2, False, [(46, 60), (49, 59.5), (62, 60), (42, 60.5)])
    fr.append(over(landed, u.frame({})))                                                         # back in place, chest on its side
    return fr
