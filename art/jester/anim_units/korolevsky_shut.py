import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from anim_units._magic_helpers import *
import mocker_branch as MB
from pxkit import cap, fringe, bells_on, halves


def marotte(s, gx, gy, ang, L):
    """the golden staff from grip-end (gx,gy) along ang (0 = right, -pi/2 = up), length L to the jester head"""
    ux, uy = math.cos(ang), math.sin(ang)
    hx, hy = gx + ux * L, gy + uy * L                 # centre of the little head
    MB.rod(s, 'gold', gx, gy, hx - ux * 2, hy - uy * 2)
    s.add('skin', ellipse(hx, hy, 3))
    px_, py_ = -uy, ux                                # 'right' of the head when the staff points up
    W = lambda lx, ly: (hx + lx * px_ - ly * ux, hy + lx * py_ - ly * uy)
    s.add('red', poly([W(-4, 2), W(4, 2), W(2, 8), W(0, 4), W(-2, 8)]))
    b1, b2 = W(-2, 8.5), W(2, 8.5)
    s.add('gold', ellipse(b1[0], b1[1], 1.3) | ellipse(b2[0], b2[1], 1.3))
    ex, ey = W(1, 0)
    s.dots('eye', [(round(ex), round(ey))])
    return hx, hy


def king(staff, larm, rarm, grip=True):
    """king_1 redrawn holding the staff like a spear. staff = (gx, gy, ang, L); larm/rarm = arm points (shoulder..hand).
    grip: staff goes over the collar and both hands are drawn on top of it; otherwise right hand rests on the chest"""
    s = Sprite()
    pxkit.leg(s, 'blue', [(28, 46), (27, 52), (27, 58)]); pxkit.shoe(s, 'red', 27, 61, -1, bell=True)
    pxkit.leg(s, 'red', [(36, 46), (38, 52), (39, 58)]); pxkit.shoe(s, 'red', 39, 61, 1, bell=True)
    s.add(halves(MB.CX, 'blue', 'red'), poly([(22, 34), (42, 34), (44, 49), (20, 49)]))
    s.add('gold', poly([(20, 46), (44, 46), (44, 48.5), (20, 48.5)]))
    pxkit.arm(s, 'blue', larm, None if grip else 'skin')
    if not grip:
        s._tag = 'staff'; marotte(s, *staff); s._tag = 'body'
    pxkit.arm(s, 'red', rarm, None if grip else 'skin')
    pts = [(18, 33), (46, 33), (44, 38), (40, 35), (36, 39), (32, 35), (28, 39), (24, 35), (20, 38)]
    s.add('red', poly(pts))
    bells_on(s, [(20, 39), (28, 40), (36, 40), (44, 39)])
    if grip:
        s._tag = 'staff'; marotte(s, *staff)
        s._tag = 'arm_l'; s.add('skin', ellipse(larm[-1][0], larm[-1][1], 2.6))
        s._tag = 'arm_r'; s.add('skin', ellipse(rarm[-1][0], rarm[-1][1], 2.6)); s._tag = 'body'
    cap(s, 32, 19, [(-16, -8, 'red', -11, -13), (16, -8, 'red', 11, -13), (-7, -17, 'blue', -4, -13), (7, -17, 'blue', 4, -13)],
        dome=('red', 'red'), band='gold')
    f = MB.face_std(s, eye='sly', mth='smirk', x=33, y=24)
    fringe(s, 32, 19, 'dhair')
    MB.face_finish(s, f)
    return s


L = 32


def _grip(gx, gy, ang, tl, tr):
    """hand points on the staff at distances tl / tr from the grip end"""
    c, s_ = math.cos(ang), math.sin(ang)
    return (gx + c * tl, gy + s_ * tl), (gx + c * tr, gy + s_ * tr)


def _arm(sh, hand, sag=3):
    mx, my = (sh[0] + hand[0]) / 2, max(sh[1], hand[1]) + sag
    return [sh, (mx, my), hand]


def attack(u):
    # 0 tips the staff back (wind-up), 1 levels it at the hip and pulls back, 2 drives it forward,
    # 3 full thrust: the jester head hits the enemy (hit), 4 draws it back, 5 staff upright again (idle)
    frames = [
        ((16, 58, -1.82), 16, 24, {}),
        ((4, 44, 0.0), 7, 19, {'body': (-2, 0), 'leg_r': (-1, 0)}),
        ((13, 44, 0.0), 8, 21, {'body': (1, 0), 'leg_r': (1, 0)}),
        ((19, 44, 0.0), 9, 23, {'body': (3, 0), 'leg_l': (1, 0), 'leg_r': (3, 0)}),
        ((9, 45, -0.1), 8, 21, {'body': (1, 0)}),
    ]
    fr = []
    for k, ((gx, gy, ang), tl, tr, pose) in enumerate(frames):
        hl, hr = _grip(gx, gy, ang, tl, tr)
        if k == 0:     # left hand tips the staff back, right hand still on the chest
            s = king((gx, gy, ang, L + 8), [(23, 37), (17, 41), (12, 41)], [(41, 37), (44, 41), (37, 42)], grip=False)
        else:
            s = king((gx, gy, ang, L), _arm((23, 37), hl, 2), _arm((41, 37), hr, 2))
        im = over(u.ground, A.render(s, pose))
        e = []
        b = pose.get('body', (0, 0))[0]
        if k == 2:
            e.append(fx(lambda s: s.thin('white', [(x, y) for x in range(2, 10, 2) for y in (41, 47)])))
        if k == 3:
            hx = gx + b + L
            e.append(fx(lambda s: s.thin('white', [(x, y) for x in range(8, 18, 2) for y in (41, 47)])))
            e.append(impact(min(60, round(hx + 6)), gy - 1, True))
        fr.append(over(im, *e))
    fr.append(u.frame({}))
    return fr
