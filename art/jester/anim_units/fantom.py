"""Фантом (phantom_1, wrapped as Ghosted: half-masked phantom with two translucent doubles at x-12 and x+12).
walk: he changes places with his shadows - the solid figure stands at the left double, then the middle,
then the right double, then the middle again (the other two spots show the translucent doubles), 6 frames.
attack: the two shadow doubles detach and rush the enemy one after the other, first hit on frame 3."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from pxkit import Sprite
from anim import *
import magician_branch as GB
import _cards_helpers as CH

SPOTS = (-12, 0, 12)
SEQ = (-12, -12, 0, 12, 12, 0)                 # where the solid figure stands on walk frames 0..5


def phantom(larm=((23, 35), (15, 33), (10, 28))):
    """phantom_1_base with the raised left arm along `larm`"""
    s = Sprite()
    GB.cape(s, 'suit', 'red', 20, 40, 32, 59)
    GB.legs_std(s, 'suit', 'suit', 'black', curl=False)
    s.add('white', poly([(27, 33), (37, 33), (36, 47), (28, 47)]))
    s.add('suit', poly([(21, 33), (28, 33), (29, 48), (22, 47)]) | poly([(36, 33), (43, 33), (42, 47), (35, 48)]))
    GB.arm(s, 'suit', [tuple(p) for p in larm], 'white')
    GB.arm(s, 'suit', [(41, 36), (45, 41), (39, 44)], 'white')
    f = GB.face_std(s, eye='open', mth='smirk', x=33, y=23); GB.hair_sides(s, 'dhair')
    s.add('dhair', ellipse(33, 17, 8, 3))
    GB.face_finish(s, f)
    s.add('white', poly([(33, 16), (41, 17), (41, 26), (36, 30), (33, 28)]))
    s.dots('eye', [(36, 23), (37, 23)])
    s.dots('white', [(35, 27), (36, 28)], 0)
    GB.bowtie(s, 33, 31, 'red')
    return CH.prep(s)


def walk(u):
    """f0-f1 solid at the left double, f2 middle, f3-f4 right double, f5 middle; legs keep stepping.
    During the walk the left hand is raised higher (cape-flourish) so the figure on the left spot stays
    inside the frame (the rest-pose hand would stick out 6 px past the left edge)."""
    offs, tnt, alpha, _ = u.ghost
    s = phantom([(23, 35), (17, 30), (16, 24)])
    out = []
    for k in range(6):
        ph = math.sin(k / 6 * 2 * math.pi)
        L = round(2 * ph)
        base = render(s, {'body': (0, -1 if k in (1, 4) else 0), 'leg_l': (L, -max(0, L)), 'leg_r': (-L, -max(0, -L)),
                          'arm_r': (round(ph), 0)})
        solid = SEQ[k]
        im = over(ghosts(base, [o for o in SPOTS if o != solid], tnt, alpha * .9), move(base, solid, 0))
        out.append(im)
    return out


def attack(u):
    """the two shadow doubles rush the enemy one after the other:
    f0 he flings the left arm up, doubles brighten at their spots; f1 right double leaps forward, left one slides in
    behind him; f2 right double rushes (with an after-image), left one passes through him; f3 right double hits the
    enemy (impact) while the left one rushes; f4 left double hits (second impact), the right one re-forms faintly at
    his side; f5 rest pose with both doubles back at -12 / +12.
    The doubles run out through the right frame edge at the moment they hit, like a projectile reaching the enemy."""
    offs, tnt, alpha, _ = u.ghost
    a = alpha * .9                                     # strength of the doubles in idle
    B = render(u.s, {})
    G = lambda dx, al: ghosts(B, [dx], tnt, al)
    def lines(x0, x1, ys):                             # speed lines behind a rushing double
        return fx(lambda s: [s.thin('lav', [(x, y) for x in range(max(0, x0), min(63, x1))]) for y in ys])
    mains = [{'body': (-1, 0), 'arm_l': (-1, -3)}, {'body': (1, 0), 'arm_l': (1, -1)}, {'body': (1, 0)},
             {'body': (1, 0)}, {}]
    # doubles (offset, alpha), all drawn behind the solid figure so he stays crisp; after-images are the faint ones
    dbl = [[(-12, a * 1.4), (12, a * 1.4)], [(-6, .6), (19, .75)], [(5, .65), (23, .3), (29, .8)],
           [(16, .75), (36, .85)], [(12, .18), (30, .3), (37, .85)]]
    fx_ = [[], [lines(20, 30, (30, 44))], [lines(22, 38, (28, 40, 50)), lines(2, 10, (34, 46))],
           [lines(42, 50, (26, 38, 48)), lines(8, 20, (30, 44))], [lines(40, 52, (28, 42))]]
    fr = []
    for k in range(5):
        main = render(u.s, mains[k])
        fr.append(over(*fx_[k], *[G(dx, al) for dx, al in dbl[k]], main))
    fr[3] = over(fr[3], impact(58, 34, True))
    fr[4] = over(fr[4], impact(58, 30))
    fr.append(u.frame({}))
    return fr
