"""Канатоходец (rope_1, striped tightrope walker with a long balancing pole).
attack = he winds up and hits with the pole: pole tilts back over his head, swings forward,
strikes the enemy on frame 3 (impact), follows through and comes back to balance. No dagger.
The pole and both arms are redrawn per frame with pxkit geometry (rod + hands), not image rotation."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_m = sys.modules.get('__main__')          # anim.py run as a script: reuse it, do not import (and patch) it twice
if _m is not None and os.path.basename(getattr(_m, '__file__', '') or '') == 'anim.py':
    sys.modules.setdefault('anim', _m)
import math
from anim import *
import anim, pxkit, mocker_branch as MB, pickpocket_branch as PB
from pxkit import Sprite, ellipse, capsule

POLE_L = 60
SH_L, SH_R = (23, 36), (41, 36)          # shoulders of rope_1


def body_only():
    """rope_1 without the arms and the balancing pole (rope is a ground detail, drawn by u.ground).
    Tags are set here explicitly, so they do not depend on the engine's tagging."""
    s = Sprite()
    s.add('white', pxkit.limb([(31, 46), (31, 53), (31, 58)], 3.4, 3.0)); tags = ['leg_l']
    n = len(s.layers); pxkit.shoe(s, 'red', 31, 61, 1, False); tags += ['leg_l'] * (len(s.layers) - n)
    n = len(s.layers); s.add('white', pxkit.limb([(36, 46), (43, 48), (49, 46)], 3.4, 3.0))
    pxkit.shoe(s, 'red', 50, 47, 1, False); tags += ['leg_r'] * (len(s.layers) - n)
    n = len(s.layers)
    s.add(pxkit.vstripes(['red', 'white'], 3), pxkit.poly(PB.TORSO))
    f = MB.face_std(s, eye='open', mth='grin', x=33, y=24)
    s.add('dhair', ellipse(33, 16.5, 9, 4) | ellipse(25, 19, 2.2, 3.4))
    s.add('black', ellipse(33, 12, 4.5, 3) | pxkit.poly([(27, 14), (39, 14), (39, 15.5), (27, 15.5)]))
    MB.face_finish(s, f)
    s.dots('dhair', [(30, 28), (31, 29), (35, 29), (36, 28)], 1)
    s.tags = tags + ['body'] * (len(s.layers) - n)
    return s


def pole_arms(lean, G, ang, Lf):
    """overlays: back arm, pole through the grip G (front end at angle ang, Lf ahead of G), front arm"""
    a = math.radians(ang); d = (math.cos(a), math.sin(a))
    front = (G[0] + d[0] * Lf, G[1] + d[1] * Lf)
    back = (G[0] - d[0] * (POLE_L - Lf), G[1] - d[1] * (POLE_L - Lf))
    h2 = (G[0] - d[0] * 6, G[1] - d[1] * 6)                     # left hand a bit behind on the pole
    shl = (SH_L[0] + lean, SH_L[1]); shr = (SH_R[0] + lean, SH_R[1])

    def arm(s, sh, h):
        el = ((sh[0] + h[0]) / 2, (sh[1] + h[1]) / 2 + 2)
        s.add('red', pxkit.limb([sh, el, h], 2.6, 2.2)); s.add('skin', ellipse(h[0], h[1], 2.5))

    def pole(s):
        s.add('brown', capsule(back[0], back[1], front[0], front[1], .9), flat=True)
        s.add('red', ellipse(*back, 1.8)); s.add('red', ellipse(*front, 1.8))
    return fx(lambda s: arm(s, shl, h2)), fx(pole), fx(lambda s: arm(s, shr, G)), front


def attack(u):
    sb = body_only()
    # (lean, grip, front-end angle in degrees, length ahead of the grip)
    poses = [(-1, (40, 37), -18, 21, False),        # gathers the pole
             (-2, (42, 26), -115, 24, True),        # wind-up: pole tilted back behind his head
             (0, (43, 29), -52, 27, True),          # swing forward
             (1, (43, 36), 8, 18, False),           # strike into the enemy
             (1, (42, 38), 20, 19, False)]          # follow-through, pole low
    fr, tips = [], []
    for lean, G, ang, Lf, behind in poses:
        body = anim.render(sb, {'body': (lean, 0)})
        la, po, ra, tip = pole_arms(lean, G, ang, Lf)
        fr.append(over(u.ground, po, body, la, ra) if behind else over(u.ground, body, la, po, ra)); tips.append(tip)
    fr.append(u.frame({}))                   # back to balance
    # swing trail on the way down and the hit
    G = poses[3][1]
    fr[2] = over(fr[2], slash(poses[2][1][0], poses[2][1][1], 24, math.radians(-115), math.radians(-60)))
    fr[3] = over(fr[3], slash(G[0], G[1], 16, math.radians(-50), math.radians(4)),
                 impact(round(tips[3][0]) - 1, round(tips[3][1]), True))
    return fr
