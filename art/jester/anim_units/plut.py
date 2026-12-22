"""Плут (rogue_1): attack = stab with his own knife (left hand) while the teal rune in the right hand
is raised in front of him like a small shield."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from anim import *
import pxkit, mocker_branch as MB, magician_branch as GB, pickpocket_branch as PB
from _thieves_helpers import frame_of, tagged, held_knife, inner_ink


def rune_shield(s, x, y, k=1.0):
    """the stolen teal rune, held up as a small shield; k scales it (1 = as in the sprite)"""
    w, h = 2.5 * k, 3.5 * k
    s.add('teal', poly([(x - w, y - h), (x + w, y - h), (x + w, y + h * .15), (x, y + h), (x - w, y + h * .15)]), flat=True)
    s.add('teal', poly([(x - w + 1, y - h + 1), (x + w - 1, y - h + 1), (x + w - 1, y), (x, y + h - 1.5), (x - w + 1, y)]))
    xi, yi = int(x), int(y)
    s.dots('white', [(xi - 1, yi - 2), (xi, yi - 2), (xi - 1, yi - 1), (xi - 1, yi)] + ([(xi, yi), (xi + 1, yi - 2)] if k > 1.2 else []), 1)


def draw(larm, kang, rarm, rune, front=False):
    """rogue_1 redrawn: left arm along larm with the knife at angle kang; right arm along rarm,
    rune = (x, y, scale) held in front of the right hand"""
    s = Sprite()
    PB.street_body(s, 'purple', 'suit', 'black', long_coat=False)
    s.add('yel', poly([(29, 34), (35, 34), (34, 46), (30, 46)]))
    s.add('black', poly([(21, 44), (43, 44), (43, 46.5), (21, 46.5)]))
    pxkit.arm(s, 'purple', rarm, r=(2.8, 2.4))
    rx, ry, rk = rune
    hx, hy = rarm[-1]
    s.thin('teal', [(hx + 2, hy - 1), (round((hx + rx) / 2) + 1, round((hy + ry) / 2) + 1)])
    tagged(s, 'arm_r', rune_shield, rx, ry, rk)
    n0 = len(s.layers)
    pxkit.arm(s, 'purple', larm, r=(2.8, 2.4))
    lx, ly = larm[-1]
    tagged(s, 'arm_l', held_knife, lx, ly, kang, 7 if front else 6)
    if front:
        inner_ink(s, n0)
    PB.aura(s, 32, 40, 15, 'teal')
    f = MB.face_std(s, eye='open', mth='smirk', x=33, y=24)
    s.add('dhair', ellipse(33, 16.5, 9, 4.2) | ellipse(25, 19, 2.2, 3.5))
    s.add('purple', poly([(23, 16), (43, 16), (41, 12), (25, 12)]) | ellipse(33, 11, 6, 2.5))
    s.add('red', limb([(41, 13), (47, 7), (50, 8)], 1.6, .8))
    PB.domino(s, 33, 24); MB.face_finish(s, f); PB.eyes_white(s)
    return s


def glow(x, y, r, k):
    def d(s):
        s.thin('teal', [(round(x + r * math.cos(a / 6)), round(y + r * math.sin(a / 6))) for a in range(0, 38, 2)])
        if k:
            for dx, dy in ((-r - 1, -2), (r + 1, 2), (1, -r - 2)):
                GB.sparkle(s, x + dx, y + dy, 'white')
    return fx(d)


def attack(u):
    R_UP = [(41, 36), (46, 31), (49, 26)]          # rune raised in front of the face
    keys = [
        # left arm, knife angle, right arm, rune (x, y, scale), crossing, pose
        ([(23, 36), (17, 34), (14, 30)], -1.9, [(41, 36), (47, 32), (51, 28)], (55, 23, 1.15), False,
         {'body': (-1, 0)}),
        ([(23, 36), (18, 31), (17, 26)], -1.2, R_UP, (52, 25, 1.6), False, {'body': (-2, 0)}),
        ([(23, 37), (31, 41), (40, 41)], 0.0, R_UP, (52, 25, 1.75), True, {'body': (1, 0), 'leg_r': (1, 0)}),
        ([(23, 37), (35, 42), (46, 42)], 0.0, R_UP, (52, 25, 1.75), True,
         {'body': (3, 0), 'leg_l': (1, 0), 'leg_r': (3, 0)}),                                  # STAB (hit)
        ([(23, 37), (29, 42), (35, 45)], 0.5, [(41, 36), (47, 32), (51, 28)], (55, 23, 1.3), True,
         {'body': (1, 0), 'leg_r': (1, 0)}),
    ]
    fr = []
    for i, (la, ka, ra, rune, front, pose) in enumerate(keys):
        im = frame_of(u, draw(la, ka, ra, rune, front), pose)
        b = pose['body']
        hx, hy = la[-1][0] + b[0], la[-1][1] + b[1]
        rx, ry = rune[0] + b[0], rune[1] + b[1]
        if 1 <= i <= 3:
            im = over(glow(rx, ry, 7 if i < 3 else 8, i == 3), im) if i != 3 else over(im, glow(rx, ry, 8, True))
        if i == 2:
            im = over(fx(lambda s: [s.thin('white', [(x, hy + d) for x in range(hx - 12, hx - 5, 2)]) for d in (-3, 3)]), im)
        if i == 3:
            tip = hx + 9
            im = over(im, slash(tip - 3, hy, 5, -1.15, 1.15), impact(tip + 3, hy, False))
        fr.append(im)
    fr.append(u.frame({}))
    return fr
