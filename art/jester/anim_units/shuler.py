"""Шулер (sharp_1): croupier with green visor, fan of cards in the right hand, ace up the left sleeve.
attack: turns round (mirrored sprite) and whips the sleeve ace backhand with the LEFT hand; the ace spins in flight.
skill: three cards jump out of the fan and spin round over his head, the clock ticks (extra turn)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from PIL import Image
from anim import *
import magician_branch as GB
import _cards_helpers as CH

import pickpocket_branch as PB, mocker_branch as MB
from pxkit import Sprite


def sharp1(larm=((23, 36), (18, 40), (16, 45)), ace=None, sleeve_ace=False):
    """sharp_1 redrawn with the left arm along `larm`; ace = (x, y, ang) draws the ace held in that hand"""
    s = Sprite()
    PB.sharp_body(s, 'red', 'white')
    PB.arm(s, 'white', [(41, 36), (47, 34), (51, 31)], r=(2.8, 2.4))
    PB.sleeve_garter(s, [(45, 34), (46, 34), (46, 35)], 'black')
    for k, (x, y) in enumerate([(49, 25), (52, 24), (55, 25), (57, 27)]):
        PB.card(s, x, y, 'red' if k % 2 else 'black')
    PB.arm(s, 'white', [tuple(p) for p in larm], r=(2.8, 2.4))
    a, b = larm[0], larm[1]                                          # garter a third down the upper arm
    gx, gy = round(a[0] + (b[0] - a[0]) * .7), round(a[1] + (b[1] - a[1]) * .7)
    PB.sleeve_garter(s, [(gx, gy), (gx + 1, gy), (gx, gy + 1)], 'black')
    if sleeve_ace:
        PB.card(s, 14, 40, 'black', 3, 5)
    if ace:
        CH.draw_card(s, ace[0], ace[1], ace[2], 'black', 3, 5)
    f = MB.face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('dhair', ellipse(33, 17, 9, 4) | ellipse(25, 20, 2.3, 3.5) | ellipse(41, 20, 2.3, 3.5))
    PB.visor(s, 32, 16.5, 'grn')
    MB.face_finish(s, f)
    s.dots('dhair', [(30, 28), (31, 28), (34, 28), (35, 28)], 1)
    MB.bowtie(s, 32, 32, 'black')
    return CH.prep(s)


def mirror(im):
    """turn round: exact left-right mirror about the feet centre (x 31.5 stays put)"""
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def attack(u):
    """f0 flashes the ace out of the sleeve, f1 turned round (mirrored) with the arm coiled across the chest,
    f2 backhand whip with the left arm towards the enemy, the ace leaves spinning, f3 the ace hits,
    f4 turned back with an empty sleeve, f5 rest pose"""
    R = lambda s, pose=None: render(s, pose or {})
    f0 = R(sharp1([(23, 36), (17, 39), (15, 34)], ace=(14, 30, 0)), {'body': (-1, 0)})
    f1 = mirror(R(sharp1([(24, 37), (29, 41), (35, 39)], ace=(37, 36, -CH.STEP)), {'body': (1, 0)}))
    f2 = mirror(R(sharp1([(23, 36), (16, 35), (9, 34)]), {'body': (-1, 0)}))      # lean to the enemy, hand at x 55
    f3 = mirror(R(sharp1([(23, 36), (16, 38), (11, 41)]), {'body': (-1, 0)}))
    f4 = R(sharp1(), {'body': (1, 0)})
    fr = [f0, f1, f2, f3, f4, u.frame({})]
    fr[2] = over(fr[2], CH.card_fx(59, 32, 1 * CH.STEP, 'black', 3, 5, trail=3))
    fr[3] = over(fr[3], impact(60, 30), CH.card_fx(60, 30, 2 * CH.STEP, 'black', 3, 5))   # spun on a quarter
    return fr


def skill(u):
    """'time' skill redone with spinning cards: they hop out of the fan (k1-3), orbit over the head (k3-6),
    big flash on k4, and drop back into the fan (k7)."""
    hx, hy = u.hand                                            # (51, 31), the fan is just above it
    fan = (52, 24)
    cx, cy, rx, ry = 31, 8, 13, 3.2                            # orbit over the visor
    out = []
    for k in range(8):
        im = sk_pose(u, k)
        e = []
        if k >= 1:
            e.append(clock_icon(56, 8, k))
        cards = []
        for i in range(3):
            suit = 'red' if i % 2 else 'black'
            ang = (k + i) * CH.STEP * 1.5
            a = k * 0.9 + i * 2 * math.pi / 3
            ox, oy = cx + rx * math.cos(a), cy + ry * math.sin(a)
            t = {1: .3, 2: .65, 3: 1, 4: 1, 5: 1, 6: .6, 7: None}.get(k)
            if t is None:
                continue
            x = fan[0] + (ox - fan[0]) * t; y = fan[1] + (oy - fan[1]) * t
            cards.append((round(x), round(y), ang, suit, 4, 6))
        if cards:
            e.append(CH.cards_fx(cards))
        if k == 4:
            e.append(fx(lambda s, c=cards: [GB.sparkle(s, c_[0] + 4, max(3, c_[1] - 4), 'white') for c_ in c]))
        if k in (2, 3, 4):
            e.append(glow_dots(k))
        out.append(over(im, *e))
    return out
