"""Shared helpers for the thieves group (karmannik, plut, master_vor, korol_vorov)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import math
from anim import *
import pxkit, mocker_branch as MB, magician_branch as GB, pickpocket_branch as PB


def frame_of(u, sprite, pose=None):
    """render a redrawn sprite of unit u with the same engine (outline, tags, ground)"""
    v = Unit(u.uid, u.name, u.skill_name, lambda: sprite, u.attack, u.skill)
    return v.frame(pose or {})


def tagged(s, tag, fn, *a, **k):
    old = getattr(s, '_tag', 'body'); s._tag = tag
    r = fn(s, *a, **k)
    s._tag = old
    return r


def held_knife(s, hx, hy, ang, L=6, off=1.6):
    """small knife held in a hand at (hx,hy), pointing at angle ang (radians, 0 = right)"""
    dx, dy = math.cos(ang), math.sin(ang)
    GB.knife(s, hx + dx * off, hy + dy * off, dx, dy, L)


def sabre(s, gx, gy, ang, L=12, bend=.3, grip=3.5):
    """scimitar: guard at (gx,gy), blade pointing at angle ang and curving to the back edge;
    grip and pommel stick out on the other side of the guard"""
    def P(pts):
        return rot_pts(gx, gy, pts, ang)
    # grip + pommel
    g = P([(-grip, 0), (-.6, 0)])
    s.add('leather', capsule(g[0][0], g[0][1], g[1][0], g[1][1], .9), flat=True)
    pm = P([(-grip - .9, 0)])[0]
    s.add('gold', ellipse(pm[0], pm[1], 1.2))
    # curved blade (spine on the 'up' side, curving back near the tip)
    up, lo = [], []
    n = 8
    for i in range(n + 1):
        t = i / n
        x = .8 + t * L
        c = -bend * L * t * t              # curve towards -y (local)
        w = 1.7 + 1.0 * math.sin(math.pi * min(1, t * 1.15)) if t < .85 else 2.6 * (1 - t) / .15
        up.append((x, c - w * .45)); lo.append((x, c + w * .55))
    tip = (.8 + L + .6, -bend * L - .3)
    s.add('silver', poly(P(up + [tip] + lo[::-1])))
    # guard (crossbar)
    q = P([(.4, -2.3), (.4, 2.3)])
    s.add('gold', capsule(q[0][0], q[0][1], q[1][0], q[1][1], .8), flat=True)


def loot_sack(s, x, y, r=6, mat='tan', open_coins=True):
    PB.sack(s, x, y, mat, r)
    if open_coins:
        PB.coins(s, [(x - 4, y - r - 1), (x + 4, y - r - 1), (x, y - r - 3)], 1.6)


def necklace(s, x, y, lying=False):
    """the stolen gold necklace with the ruby; (x,y) = top of the chain"""
    if lying:
        pts = [(x + 6 * math.cos(a / 5), y + 1.6 * math.sin(a / 5)) for a in range(0, 32, 3)]
        for px_, py_ in pts:
            s.add('gold', ellipse(px_, py_, .9), flat=True)
        s.add('gold', ellipse(x + 7.5, y + .5, 2.4)); s.add('red', ellipse(x + 7.5, y + .5, 1.5))
        return
    chain = [(0, 0), (-1, 2), (-1, 4), (0, 6), (1, 8), (3, 8.5), (5, 8), (6, 6), (6, 4), (5, 2), (4, 0)]
    for cx, cy in chain:
        s.add('gold', ellipse(x + cx, y + cy, .9), flat=True)
    s.add('gold', ellipse(x + 3, y + 12, 3.2)); s.add('red', ellipse(x + 3, y + 12, 2.1))
    s.dots('shine', [(int(x + 2), int(y + 11))])


def inner_ink(s, first, last=None, mat='eye'):
    """ink line where layers [first, last) meet other (non-empty) layers, so a limb drawn over a
    same-coloured coat still reads. Call right after drawing the limb, before later layers."""
    last = len(s.layers) if last is None else last
    owner = {}
    for i, (m, S, f) in enumerate(s.layers):
        for p in S:
            if 0 <= p[0] < W and 0 <= p[1] < H:
                owner[p] = i
    A = set(range(first, last))
    pts = []
    for p, i in owner.items():
        if i not in A:
            continue
        x, y = p
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            j = owner.get(q)
            if j is not None and j not in A:
                pts.append(p); break
    s.dots(mat, pts, 1)
