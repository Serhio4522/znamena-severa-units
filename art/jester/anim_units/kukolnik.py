"""Кукольник (puppeteer_s3): attack = he steps back and turns, lowers the archer puppet, it runs and hits (frame 3),
then lowers the knight, it runs across and hits with the sword (frame 4); frame 5 both hang on their strings again."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from anim import *
import pxkit, mocker_branch as MB, magician_branch as GB, pickpocket_branch as PB
from _props_helpers import frame_of, string_lines
from pxkit import line

L_BASE = [(23, 35), (17, 32), (12, 27)]
R_BASE = [(41, 35), (48, 33), (53, 29)]


def draw(larm=L_BASE, rarm=R_BASE, lbar=(11, 23), rbar=(54, 25), fd=0):
    """puppeteer_s3 without the puppets and strings; fd = head turned fd px to the right"""
    s = Sprite()
    s.add('red', poly([(18, 34), (46, 34), (49, 58), (15, 58)]))
    s.add('suit', poly([(18, 34), (22, 34), (19, 58), (15, 58)]) | poly([(42, 34), (46, 34), (49, 58), (45, 58)]))
    MB.stage_legs(s)
    s.add(diamonds('white', 'black', 3), poly([(27, 33), (37, 33), (36, 47), (28, 47)]))
    s.add('suit', poly([(21, 33), (28, 33), (29, 50), (22, 50)]) | poly([(36, 33), (43, 33), (42, 50), (35, 50)]))
    pxkit.arm(s, 'suit', larm, 'white')
    pxkit.arm(s, 'suit', rarm, 'white')
    MB.cross_bar(s, *lbar); MB.cross_bar(s, *rbar)
    s.add('white', ellipse(32, 32.5, 6.5, 2.5))
    head_parts(s, fd)
    return s


def head_parts(s, fd=0):
    f = MB.face_std(s, eye='open', mth='grin', x=33 + fd, y=23)
    s.add('dhair', ellipse(25 + fd, 21, 2.3, 3.5) | ellipse(41 + fd, 21, 2.3, 3.5))
    MB.tophat(s, 33 + fd, 16, 13, 'gold')
    MB.face_finish(s, f)
    s.dots('dhair', [(30 + fd, 28), (31 + fd, 28), (35 + fd, 28), (36 + fd, 28)], 1)


def behind_head(man, strings, B, fd):
    """strings over the coat but behind the head and hat"""
    out = over(man, strings)
    mask = move(fx(lambda s: head_parts(s, fd)), B[0], B[1])
    m, o, k = man.load(), out.load(), mask.load()
    for x in range(W):
        for y in range(H):
            if k[x, y][3] and m[x, y][3]:
                o[x, y] = m[x, y]
    return out


# ---------------------------------------------------------------- puppets in motion
def mpuppet(s, kind, x, yb, mode='run', ph=0):
    """knight / archer marionette facing right. mode: hang, crouch, run (ph 0/1), strike.
    returns string anchors (back hand, head top, front hand)"""
    if mode == 'hang':
        r = (MB.knight_puppet if kind == 'knight' else MB.archer_puppet)(s, x, yb)
        return r[1], r[0], r[2]
    knight = kind == 'knight'
    legm, cloth = ('blue', 'blue') if knight else ('brown', 'grn')
    up = 2 if mode == 'crouch' else (1 if mode == 'run' and ph == 1 else 0)
    lean = {'crouch': 2, 'run': 1, 'strike': 2}[mode]
    Y = yb + up                                       # upper body base (lower = crouched)
    if mode == 'crouch':
        legs = ([(x - 1, Y - 6), (x - 4, Y - 3), (x - 3, yb)], [(x + 1, Y - 6), (x + 3, Y - 3), (x + 3, yb)])
    elif mode == 'strike':
        legs = ([(x - 1, Y - 6), (x - 5, yb)], [(x + 1, Y - 6), (x + 4, Y - 3), (x + 5, yb)])
    elif ph == 0:
        legs = ([(x - 1, Y - 6), (x - 4, yb - 1)], [(x + 1, Y - 6), (x + 4, yb)])
    else:
        legs = ([(x - 1, Y - 6), (x - 3, Y - 3), (x - 5, Y - 4)], [(x + 1, Y - 6), (x + 1, yb)])
    for p in legs:
        pxkit.leg(s, legm, p, (1.2, 1.0))
    hx0, hx1 = x - 2 + lean, x + 2 + lean               # shoulders
    w = 2.5 if knight else 3
    s.add(cloth, poly([(x - w + lean, Y - 12), (x + w + lean, Y - 12), (x + w + .5, Y - 5), (x - w - .5, Y - 5)]))
    if mode == 'strike':
        back, front = ((x - 4, Y - 8), (x + 7, Y - 11)) if knight else ((x + 2, Y - 10), (x + 6, Y - 11))
    elif mode == 'crouch':
        back, front = (x - 4, Y - 9), (x + 5, Y - 8)
    elif ph == 0:
        back, front = (x - 4 + lean, Y - 8), (x + 5 + lean, Y - 10)
    else:
        back, front = (x + lean, Y - 7), (x + 3 + lean, Y - 7)
    pxkit.arm(s, cloth, [(hx0, Y - 11), back], 'tan', (1.1, 1.0), 1.4)
    pxkit.arm(s, cloth, [(hx1, Y - 11), front], 'tan', (1.1, 1.0), 1.4)
    hx = x + lean
    s.add('tan', ellipse(hx, Y - 15, 2.6))
    if knight:
        s.add('grey', ellipse(hx, Y - 16.5, 3, 2) | {(hx, Y - 19)})
    else:
        s.add(cloth, ellipse(hx, Y - 16.5, 3.1, 2.4) | {(hx - 2, Y - 19), (hx - 3, Y - 18)})
    s.dots('eye', [(hx, Y - 15), (hx + 2, Y - 15)])
    fx_, fy = front
    if knight:                                        # sword in the front hand
        if mode == 'strike':
            s.thin('silver', line(fx_ + 1, fy, fx_ + 9, fy))
        else:
            s.thin('silver', line(fx_ + 1, fy - 1, fx_ + 4, fy - 8))
    else:                                             # bow
        if mode == 'strike':                          # point-blank shot: bow held out in front, arrow away
            s.thin('brown', [(fx_ + 1, fy - 5), (fx_ + 1, fy + 5)] + [(fx_ + 2, fy + i) for i in range(-4, 5)])
            s.thin('white', [(fx_ + 1, fy + i) for i in (-4, -3, 3, 4)])
            s.thin('silver', [(fx_ + 4 + i, fy) for i in range(4)])
        else:
            bx, by = back
            s.thin('brown', [(bx - 1, by - 7 + i) for i in range(1, 8)] + [(bx, by - 7), (bx, by + 1)])
            s.thin('white', [(bx + 1, by - 6 + i) for i in range(6)])
    return back, (hx, Y - 19), front


def puppet_fx(kind, x, yb, mode='run', ph=0):
    out = {}
    def d(s):
        out['a'] = mpuppet(s, kind, x, yb, mode, ph)
    im = fx(d)
    return im, out['a']


def attack(u):
    # (body offset, leg offsets, left arm, left bar, right arm, right bar, archer (x, yb, mode, ph), knight (x, yb, mode, ph))
    keys = [
        ((-4, 0), (-5, -3), L_BASE, (11, 23), [(41, 35), (46, 38), (50, 41)], (51, 37),
         (49, 62, 'crouch', 0), (5, 62, 'hang', 0)),                       # steps back, turns, lowers the archer
        ((-4, 0), (-4, -4), [(23, 35), (18, 37), (14, 41)], (13, 37), [(41, 35), (48, 34), (53, 32)], (54, 28),
         (51, 62, 'run', 0), (9, 62, 'crouch', 0)),                        # archer runs, knight lowered
        ((-4, 0), (-4, -4), [(23, 35), (17, 28), (19, 17)], (19, 13), [(41, 35), (49, 33), (55, 30)], (56, 26),
         (54, 62, 'run', 1), (22, 62, 'run', 0)),                          # both run
        ((-3, 0), (-3, -3), [(23, 35), (17, 27), (20, 15)], (20, 11), [(41, 35), (49, 32), (56, 28)], (57, 24),
         (52, 62, 'strike', 0), (36, 62, 'run', 1)),                       # archer hits (damage frame)
        ((-2, 0), (-2, -2), [(23, 35), (17, 27), (21, 15)], (21, 11), [(41, 35), (47, 29), (51, 23)], (52, 19),
         (54, 47, 'hang', 0), (48, 62, 'strike', 0)),                      # knight hits, archer pulled back up
    ]
    fr = []
    for i, (B, (ll, lr), la, lb, ra, rb, ap, kp) in enumerate(keys):
        pose = {'body': B, 'leg_l': (ll, 0), 'leg_r': (lr, 0)}
        man = frame_of(u, draw(la, ra, lb, rb, fd=1), pose)
        ai, aa = puppet_fx('archer', *ap)
        ki, ka = puppet_fx('knight', *kp)
        LB = (lb[0] + B[0], lb[1] + B[1]); RB = (rb[0] + B[0], rb[1] + B[1])
        im = over(behind_head(man, over(string_lines(RB, aa), string_lines(LB, ka)), B, 1), ai, ki)
        if i == 3:
            im = over(im, impact(61, 51, True))
        if i == 4:
            im = over(im, impact(60, 51, False))
        fr.append(im)
    fr.append(u.frame({}))                                                 # back in place, both on their strings
    return fr
