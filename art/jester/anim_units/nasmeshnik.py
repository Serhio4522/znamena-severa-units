"""Насмешник (bully_2, acrobat jester on his hands).
The figure is redrawn from its costume parts in a rotatable body frame (pxkit masks, outline recomputed):
idle = one-hand handstand with a small wobble, walk = cartwheel (hand, hand, foot, foot) rolling on the spot."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_m = sys.modules.get('__main__')          # anim.py run as a script: reuse it, do not import (and patch) it twice
if _m is not None and os.path.basename(getattr(_m, '__file__', '') or '') == 'anim.py':
    sys.modules.setdefault('anim', _m)
import math
from anim import *
import pxkit
from pxkit import Sprite, ellipse, poly, limb, capsule

GROUND = 61          # last row of the outline under the contact limb


def _dir(t):
    r = math.radians(t)
    return math.sin(r), math.cos(r)        # local (a = body right, b = body up), t clockwise from body up


class Body:
    """local body frame -> screen. phi: clockwise angle of the body's up axis from screen up."""
    def __init__(self, hub, phi):
        self.hx, self.hy = hub
        r = math.radians(phi); self.c, self.s = math.cos(r), math.sin(r)

    def __call__(self, a, b):
        return (self.hx + a * self.c + b * self.s, self.hy + a * self.s - b * self.c)

    def local(self, x, y):
        X, Y = x + .5 - self.hx, y + .5 - self.hy
        return X * self.c + Y * self.s, X * self.s - Y * self.c


def _pt(p, t, L):
    dx, dy = _dir(t)
    return (p[0] + dx * L, p[1] + dy * L)


HIP = {'A': (3.5, -7.5), 'B': (-3.5, -7.5)}
SHO = {'A': (6.0, 6.0), 'B': (-6.0, 6.0)}
LEG_L, ARM_L = 15.0, 13.5


def extremity(limb_, t, pose=None):
    """local point of the far end of a limb (toe bell / hand)"""
    pose = pose or {}
    if limb_ in ('A', 'B'):                                   # legs
        side = -1 if limb_ == 'A' else 1
        foot = _pt(HIP[limb_], t, pose.get('ll', LEG_L))
        return _pt(foot, t + 30 * side, 7.5)
    return _pt(SHO[limb_[1]], t, pose.get('al' + limb_[1].lower(), ARM_L) + 1.5)   # arms 'aA', 'aB'


def draw(pose, hub):
    """pose: phi, la, lb (leg angles), aa, ab (arm angles), head (head angle), all in degrees, body frame"""
    T = Body(hub, pose['phi'])
    s = Sprite()

    def loc_diamonds(x, y):
        a, b = T.local(x, y)
        a, b = math.floor(a), math.floor(b)
        return 'red' if ((a + b) // 3 + (a - b + 400) // 3) % 2 == 0 else 'black'

    def loc_halves(x, y):
        return 'purple' if T.local(x, y)[0] >= 0 else 'red'

    # legs: A = diamond leg with purple shoe, B = purple leg with red shoe; bells on the toes
    for k, mat, shoe_m in (('A', loc_diamonds, 'purple'), ('B', 'purple', 'red')):
        t = pose['l' + k.lower()]; side = -1 if k == 'A' else 1
        LL = pose.get('ll', LEG_L)
        hip = HIP[k]; foot = _pt(hip, t, LL)
        s.add(mat, limb([T(*hip), T(*_pt(hip, t, LL * .5)), T(*foot)], 3.2, 2.8))
        toe = _pt(foot, t + 30 * side, 5.0)
        s.add(shoe_m, capsule(*T(*_pt(foot, t, -1.0)), *T(*toe), 2.7, 1.7))
        s.add('gold', ellipse(*T(*_pt(foot, t + 30 * side, 7.3)), 1.6))
    # arms: purple sleeves, yellow cuffs, bare hands
    arms = []
    for k in ('A', 'B'):
        t = pose['a' + k.lower()]; sh = SHO[k]
        arms.append((sh, t, pose.get('al' + k.lower(), ARM_L)))
    # torso (split purple / red along the body axis), bells at the hips
    s.add(loc_halves, poly([T(*p) for p in [(-6.5, -9), (6.5, -9), (7.5, 5), (5.5, 8.5), (-5.5, 8.5), (-7.5, 5)]]))
    for k in ('A', 'B'):
        s.add('gold', ellipse(*T(HIP[k][0] * 1.85, -8.5), 1.6))
    for sh, t, AL in arms:
        wr = _pt(sh, t, AL - 3.5)
        s.add('purple', limb([T(*sh), T(*_pt(sh, t, AL * .45)), T(*wr)], 2.8, 2.4))
        s.add('skin', ellipse(*T(*_pt(sh, t, AL)), 2.4))
        s.add('yel', capsule(*T(*_pt(sh, t, AL - 4.6)), *T(*_pt(sh, t, AL - 3.4)), 2.6))
    # head on the neck: diamond cap with a red horn and bell, white clown face
    th = pose['head']; neck = (0, 8.0)
    def H(e, c):
        p = _pt(neck, th, c); return T(*_pt(p, th + 90, e))
    s.add(loc_diamonds, ellipse(*H(0, 8.5), 7.2))
    hp = pose.get('horn', [(-3.5, 13.5), (-8, 15.5), (-12, 12.5), (-12.8, 10.6)])
    s.add('red', limb([H(*p) for p in hp[:3]], 2.6, 1.3))
    s.add('gold', ellipse(*H(*hp[3]), 1.6))
    s.add('white', ellipse(*H(0, 5.8), 5.6))
    # face features: drawn at the nearest quarter turn around the face centre, so they stay crisp
    fc = H(0, 5.8); fx0, fy0 = math.floor(fc[0]), math.floor(fc[1])
    q = round((pose['phi'] + th) / 90) % 4
    def F(e, c):            # e right, c up in the face's own frame, upright face = q 0
        for _ in range(q):
            e, c = c, -e    # clockwise quarter turn
        return (fx0 + e, fy0 - c)
    s.dots('eye', [F(e, c) for e in (-3, 2) for c in (1, 0)])
    s.dots('mouth', [F(-2, -3), F(-1, -4), F(0, -4), F(1, -3)])
    s.add('nose', ellipse(F(0, -1)[0] + .5, F(0, -1)[1] + .5, 1.3))
    return s


def place(pose, fix=None, hub=(32.0, 30.0)):
    """build the pose so its lowest outline row is GROUND; fix=(limb, x) keeps that limb's end at screen x"""
    T = Body(hub, pose['phi'])
    dx = 0
    if fix:
        lim, x = fix
        e = T(*extremity(lim, pose['l' + lim.lower()] if lim in 'AB' else pose['a' + lim[1].lower()], pose))
        dx = round(x - e[0])
    img = draw(pose, hub).build()
    dy = GROUND - (img.getbbox()[3] - 1)
    return draw(pose, (hub[0] + dx, hub[1] + dy))


# ---------------- idle: one-hand stand, legs up in a V, small balance wobble ----------------
IDLE = dict(phi=180, la=138, lb=222, aa=6, ab=-104, head=-52, ll=19, ala=14.5, alb=17,
            horn=[(3.5, 13.5), (8, 15.5), (12, 12.5), (12.8, 10.6)])


def idle_pose(k):
    w = [0, 3, 0, -3][k]
    return dict(IDLE, phi=180 + w, la=IDLE['la'] - w * 1.5, lb=IDLE['lb'] - w * 1.5,
                ab=IDLE['ab'] - w * 4, head=IDLE['head'] - w)


def build():
    return place(idle_pose(0), fix=('aA', 30))


def idle(u):
    return [place(idle_pose(k), fix=('aA', 30)).build() for k in range(4)]


# ---------------- walk: cartwheel rolling on the spot ----------------
WHEEL = dict(la=145, lb=215, aa=40, ab=-40, head=0, ll=16.5, ala=15, alb=15)


def contact(lim):
    t = WHEEL['l' + lim.lower()] if lim in 'AB' else WHEEL['a' + lim[1].lower()]
    a, b = extremity(lim, t, WHEEL)
    return 180 - math.degrees(math.atan2(a, b))


def walk(u):
    # rolling to the right = clockwise: foot B, foot A, (wheel), hand A, hand B, (wheel), back to foot B
    fb, fa, ha, hb = contact('B'), contact('A'), contact('aA'), contact('aB')
    while fa < fb: fa += 360
    while ha < fa: ha += 360
    while hb < ha: hb += 360
    fb2 = fb + 360
    while fb2 < hb: fb2 += 360
    phis = [fb, fa, (fa + ha) / 2, ha, hb, (hb + fb2) / 2]
    fr = []
    for k, ph in enumerate(phis):
        im = place(dict(WHEEL, phi=ph), hub=(32.0, 30.0)).build()
        fr.append(im)
    return fr
