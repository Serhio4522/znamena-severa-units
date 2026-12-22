"""Акробат (acro_1, teal/yellow acrobat in a split leap).
walk = a hop: landed crouch, push-off, rise into the split, hang in the air for two frames, come down;
the shadow stays on the ground and shrinks while he is high, grows when he lands."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_m = sys.modules.get('__main__')          # anim.py run as a script: reuse it, do not import (and patch) it twice
if _m is not None and os.path.basename(getattr(_m, '__file__', '') or '') == 'anim.py':
    sys.modules.setdefault('anim', _m)
from anim import *
import pxkit, magician_branch as GB
from pxkit import Sprite, ellipse, poly, limb, diamonds
from mocker_branch import face_std, face_finish

# leg poses in body coordinates (before the vertical offset): (left leg pts, left shoe, right leg pts, right shoe)
LEGS = {
    'split':  ([(29, 40), (21, 41), (11, 44)], (9, 46, -1), [(35, 40), (44, 39), (54, 36)], (55, 38, 1)),
    'open':   ([(29, 40), (23, 44), (16, 47)], (14, 50, -1), [(35, 40), (42, 42), (49, 42)], (50, 44, 1)),
    'down':   ([(29, 40), (27, 46), (26, 51)], (26, 54, -1), [(35, 40), (38, 46), (39, 51)], (39, 54, 1)),
    'crouch': ([(29, 40), (22, 43), (24, 49)], (24, 52, -1), [(35, 40), (42, 43), (40, 49)], (40, 52, 1)),
    'chamber': ([(29, 40), (25, 46), (21, 50)], (19, 53, -1), [(35, 40), (43, 35), (45, 42)], (45, 45, 1)),   # kicking knee up
    'kick':   ([(29, 40), (24, 45), (19, 47)], (17, 50, -1), [(35, 39), (46, 38), (55, 37)], (56, 39.5, 1)),  # leg shot forward
}
ARMS = {
    'up':   ([(25, 26), (19, 20), (16, 13)], [(39, 26), (45, 20), (48, 13)]),
    'wide': ([(25, 26), (18, 22), (13, 17)], [(39, 26), (46, 22), (51, 17)]),
    'side': ([(25, 27), (18, 28), (13, 25)], [(39, 27), (46, 28), (51, 25)]),
    'back': ([(25, 27), (18, 25), (12, 21)], [(39, 27), (45, 27), (48, 23)]),     # left arm back, right fist up
}


def draw(dy, legs='split', arms='up', mth='big', dx=0):
    s = Sprite()
    o = lambda pts: [(x + dx, y + dy) for x, y in pts]
    lp, ls, rp, rs = LEGS[legs]
    s.add('teal', limb(o(lp), 3.2, 2.8))
    s.add('teal', limb(o(rp), 3.2, 2.8))
    pxkit.shoe(s, 'yel', ls[0] + dx, ls[1] + dy, ls[2], False); pxkit.shoe(s, 'yel', rs[0] + dx, rs[1] + dy, rs[2], False)
    s.add(diamonds('teal', 'yel', 4, 32 + dx, 30 + dy), poly(o([(24, 24), (40, 24), (41, 34), (38, 41), (26, 41), (23, 34)])))
    al, ar = ARMS[arms]
    pxkit.arm(s, 'teal', o(al), r=(2.6, 2.2))
    pxkit.arm(s, 'teal', o(ar), r=(2.6, 2.2))
    f = face_std(s, eye='open', mth=mth, x=33 + dx, y=15 + dy)
    s.add('dhair', ellipse(33 + dx, 8.5 + dy, 8, 3.4))
    s.add('red', poly(o([(25, 10), (41, 10), (41, 12), (25, 12)])) | limb(o([(25, 11), (20, 13), (18, 17)]), 1.1, .7))
    face_finish(s, f)
    return s


def shadow(rx):
    return fx(lambda s: s.add('black', ellipse(32, 61, rx, 1.6 if rx > 6 else 1.3), flat=True))


def walk(u):
    # (body offset, legs, arms, mouth, shadow half-width)
    seq = [(9, 'crouch', 'side', 'grin', 10.5),     # landed, knees bent
           (3, 'down', 'up', 'big', 9),             # push off, legs straight down, feet leave the ground
           (-2, 'open', 'up', 'big', 7.5),          # rising, legs opening
           (-3, 'split', 'wide', 'big', 6.5),       # top: full split, hangs
           (-3, 'split', 'up', 'big', 6.5),         # still hanging
           (3, 'down', 'side', 'oh', 8.5)]          # falling, legs closing under him
    fr = [over(shadow(r), draw(dy, lg, ar, m).build()) for dy, lg, ar, m, r in seq]
    fr[0] = over(fr[0], fx(lambda s: [GB.smoke(s, x, 59, 1.6) for x in (14, 50)]))    # landing dust
    return fr


def idle(u):
    # floating in the leap: the whole figure bobs, the shadow stays on the ground
    return [over(u.ground, move(u.bare({}), 0, d)) for d in (0, 0, 1, 1)]


def attack(u):
    """jump and flying kick: crouch, leap, knee up, leg shot into the enemy (frame 3), drop, land"""
    seq = [(9, 0, 'crouch', 'side', 'grin', 10.5),     # crouch to jump
           (1, 0, 'down', 'up', 'big', 8.5),           # leap up
           (-2, 1, 'chamber', 'back', 'big', 7),       # knee pulled up
           (-1, 3, 'kick', 'back', 'big', 7),          # kick: leg straight into the enemy
           (3, 2, 'open', 'side', 'grin', 8.5),        # dropping
           (7, 1, 'down', 'side', 'grin', 10.5)]       # landed on both feet
    fr = [over(shadow(r), draw(dy, lg, ar, m, dx).build()) for dy, dx, lg, ar, m, r in seq]
    fr[3] = over(fr[3], fx(lambda s: [s.thin('white', [(x, y) for x in range(x0, x0 + 6)]) for x0, y in ((36, 44), (40, 47))]),
                 impact(61, 37, True))
    fr[5] = over(fr[5], fx(lambda s: [GB.smoke(s, x, 59, 1.6) for x in (20, 48)]))
    return fr
