"""Shared helpers for the 'magic' group of unit animations (fokusnik, mirage, king jester, pie and ball throwers)."""
import sys, os, math, copy
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# When anim.py runs as a script it lives in sys.modules as __main__. A plain `import anim` would execute it a second
# time and patch Sprite.add twice (every layer would get two tags). Reuse the running module instead.
_m = sys.modules.get('__main__')
if 'anim' not in sys.modules and _m is not None and hasattr(_m, 'build_unit') and hasattr(_m, 'render'):
    sys.modules['anim'] = _m
import anim as A
from anim import *
import pxkit
from pxkit import Sprite, ellipse, poly, limb, capsule
import magician_branch as GB


# ------------------------------------------------------------ sprite editing
def edit(s, drop=None, retag=None, drop_post=None):
    """copy of a sprite with some layers dropped / retagged. drop(i, mat, S, tag) -> bool; retag(i, mat, S, tag) -> tag or None;
    drop_post(mat, pts) -> bool. Dots that sat on dropped layers are dropped too."""
    base = A.owner_map(s, lambda t: (0, 0))
    gone = set()
    c = copy.copy(s)
    c.__dict__.pop('_base_owner', None)
    layers, tags = [], []
    for i, ((m, S, f), t) in enumerate(zip(s.layers, s.tags)):
        if drop and drop(i, m, S, t):
            gone.add(i); continue
        nt = retag(i, m, S, t) if retag else None
        layers.append((m, S, f)); tags.append(nt or t)
    c.layers, c.tags = layers, tags
    c.dotq = [(m, [p for p in P if base.get(tuple(p)) not in gone], sh) for m, P, sh in s.dotq]
    c.post = [(m, P) for m, P in s.post if not (drop_post and drop_post(m, P))]
    c.hands = dict(getattr(s, 'hands', {}))
    return c


def insert(c, at, draw, tag='body'):
    """draw(t) on a fresh sprite, splice its layers into c at layer index `at` (None = on top) with the given tag
    (layers drawn by the wrapped arm/leg helpers keep their own tags)."""
    t = Sprite(); t.tags = []; t._tag = tag
    draw(t)
    n = len(t.layers)
    tg = (t.tags + [tag] * n)[:n]
    at = len(c.layers) if at is None else at
    c.layers = c.layers[:at] + t.layers + c.layers[at:]
    c.tags = c.tags[:at] + tg + c.tags[at:]
    c.dotq = c.dotq + t.dotq
    c.post = c.post + t.post
    c.__dict__.pop('_base_owner', None)
    return c


def rframe(u, s, pose=None):
    """like u.frame(pose) but for an edited copy of the sprite"""
    im = A.render(s, pose or {})
    if u.shift:
        im = move(im, u.shift, 0)
    if u.ghost:
        offs, t, a, ms = u.ghost
        im = over(ghosts(im, offs, t, a * .9), move(im, ms, 0))
    return over(u.ground, im)


# ------------------------------------------------------------ geometry
def epoly(cx, cy, rx, ry, ang, ox=0, oy=0, n=20):
    """ellipse centred at local (cx,cy) rotated by ang around local origin, placed at (ox,oy)"""
    pts = [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return poly(rot_pts(ox, oy, pts, ang))


def rp(ox, oy, x, y, ang):
    return rot_pts(ox, oy, [(x, y)], ang)[0]


# ------------------------------------------------------------ spinning ball
def spin_ball(s, mat, x, y, ang, r=3.2, stripe='white', streak=True):
    """ball with an off-centre stripe and a spot that turn with ang: reads as a spinning ball"""
    E = ellipse(x, y, r)
    s.add(mat, E)
    c, sn = math.cos(ang), math.sin(ang)
    band = {(px, py) for (px, py) in E
            if abs((px + .5 - x) * sn - (py + .5 - y) * c - r * .3) < .75 and math.hypot(px + .5 - x, py + .5 - y) < r - .4}
    s.dots(stripe, sorted(band), 1)
    sx, sy = rp(x, y, 0, -r * .55, ang + math.pi)
    s.dots(stripe, [(int(sx), int(sy))], 2)
    if streak:
        s.thin('white', [(int(x - r - 2), int(y)), (int(x - r - 3), int(y)), (int(x - r - 2), int(y - 2)), (int(x - r - 4), int(y + 2))])


# ------------------------------------------------------------ cream pie
def pie(s, x, y, ang, crust='tan', cream='white', cherry='red', sc=1.0):
    """tumbling cream pie: crust/plate under a cream dome with a cherry, rotated by ang"""
    s.add(crust, epoly(0, 1.2 * sc, 4.6 * sc, 2.0 * sc, ang, x, y))
    s.add(cream, epoly(0, -.6 * sc, 3.9 * sc, 2.4 * sc, ang, x, y))
    cx, cy = rp(x, y, .5 * sc, -2.9 * sc, ang)
    s.add(cherry, ellipse(cx, cy, 1.2))


def pie_trail(s, pts):
    s.thin('white', [(round(px), round(py)) for px, py in pts])


def spin_arcs(s, x, y, r=6.5, ang=0.0):
    """two short curved streaks around a tumbling object (rotation cue)"""
    for a0 in (ang, ang + math.pi):
        s.thin('white', [(round(x + r * math.cos(a0 + i * .22)), round(y + r * math.sin(a0 + i * .22))) for i in range(5)])


def splat(x, y, k, crust='tan'):
    """cream splash on the target at (x,y): k=0 hit (spiky splash, crumbs and cherry fly off), k=1 cream slides down and drips"""
    def d(s):
        if k == 0:
            rs = [8, 4, 7, 3.6, 8.5, 4, 6.5, 3.4, 7.5, 4.2, 6, 3.5]
            pts = [(x + r * math.cos(i * math.pi / 6 + .2) * (.55 if math.cos(i * math.pi / 6 + .2) > 0 else 1), y + r * 1.1 * math.sin(i * math.pi / 6 + .2)) for i, r in enumerate(rs)]
            s.add('white', poly(pts) | ellipse(x, y, 3.4, 4.2))
            s.dots('white', [(x - 1, y - 1), (x, y - 1), (x - 1, y), (x + 1, y + 1)], 0)
            for dx, dy, r0 in ((-11, -6, 1.5), (-12, 4, 1.3), (-9, 10, 1.1), (-8, -11, 1.1)):
                s.add('white', ellipse(x + dx, y + dy, r0))
            s.add(crust, ellipse(x - 7, y + 7, 1.5, 1) | ellipse(x - 9, y - 2, 1.3, .9))
            s.add('red', ellipse(x - 6, y - 9, 1.3))                                   # the cherry flies off
            s.thin('shine', [(x - 3, y - 4), (x - 2, y - 4)])
        else:
            s.add('white', ellipse(x + 1, y, 3, 4.2) | ellipse(x - 2, y - 2, 1.8) | ellipse(x - 1.5, y + 3, 1.8) |
                  capsule(x - 2.5, y + 3, x - 2.5, y + 8, .8) | capsule(x + 1, y + 4, x + 1, y + 12, .8) | capsule(x + 3.5, y + 3, x + 3.5, y + 6, .8))
            s.add('white', ellipse(x - 2.5, y + 9, 1.3) | ellipse(x + 1, y + 13, 1.3) | ellipse(x + 3.5, y + 7, 1.1))
            for dx, dy, r0 in ((-12, 2, 1.1), (-13, 10, 1.0), (-9, 15, 1.0)):
                s.add('white', ellipse(x + dx, y + dy, r0))
            s.add(crust, ellipse(x - 8, y + 13, 1.3, .9) | ellipse(x - 11, y + 5, 1.1, .8))
            s.add('red', ellipse(x - 8, y - 4, 1.2))
    return fx(d)


# ------------------------------------------------------------ magic
def star(s, x, y, mat='glow', big=False):
    pts = [(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
    if big:
        pts += [(x - 2, y), (x + 2, y), (x, y - 2), (x, y + 2)]
    s.thin(mat, pts)


def big_poof(cx, cy, k):
    """smoke poof: k=0 full cloud, k=1 thinning, k=2 wisps"""
    def d(s):
        if k == 0:
            blobs = [(cx, cy, 8.5), (cx - 9, cy + 6, 6), (cx + 9, cy + 6, 6), (cx - 8, cy - 7, 6), (cx + 8, cy - 7, 6),
                     (cx, cy - 13, 6.5), (cx, cy + 14, 6.5), (cx - 13, cy, 5), (cx + 13, cy, 5), (cx - 5, cy + 20, 4.5), (cx + 6, cy + 20, 4.5)]
        elif k == 1:
            blobs = [(cx - 15, cy + 14, 4.5), (cx + 16, cy + 14, 4.5), (cx - 19, cy - 6, 4), (cx + 20, cy - 6, 4), (cx - 13, cy - 21, 3.5),
                     (cx + 14, cy - 21, 3.5), (cx - 8, cy + 21, 3.2), (cx + 9, cy + 21, 3.2)]
        else:
            blobs = [(cx - 21, cy + 9, 2.7), (cx + 22, cy + 9, 2.7), (cx - 14, cy - 26, 2.7), (cx + 15, cy - 26, 2.7)]
        for x, y, r in blobs:
            s.add('smoke', ellipse(x, y, r))
    return fx(d)


# ------------------------------------------------------------ default throw with a spinning ball
def throw_spin(u, mat='red', r=3.0, stripe='white', sprite=None, hand_sprite=None):
    """default throw poses; the ball spins in flight (stripe turns every frame), hits on frame 3 and bounces off on 4.
    sprite: edited sprite used while the ball is out of the hand (frames 2-4), hand_sprite: frames 0-1"""
    hx, hy = u.hand
    poses = [{'body': (-1, 0), 'arm_r': (-2, -1)}, {'body': (-1, 0), 'arm_r': (-3, -2)}, {'body': (1, 0), 'arm_r': (2, 0)},
             {'body': (2, 0), 'arm_r': (3, 0)}, {'body': (1, 0), 'arm_r': (1, 0)}, {}]
    fr = []
    for i, p in enumerate(poses):
        s = sprite if (sprite is not None and 2 <= i <= 4) else hand_sprite if (hand_sprite is not None and i < 2) else None
        fr.append(rframe(u, s, p) if s is not None else u.frame(p))
    x2 = min(57, hx + 7)
    path = {2: (x2, hy - 2, 0.0), 3: (59, hy - 2, 1.6), 4: (55, hy + 5, 3.2)}
    for i, (x, y, a) in path.items():
        fr[i] = over(fr[i], fx(lambda s, x=x, y=y, a=a, i=i: spin_ball(s, mat, x, y, a, r, stripe, streak=(i == 2))))
    fr[3] = over(fr[3], impact(61, hy - 2, True))
    fr[4] = over(fr[4], fx(lambda s: (star(s, 61, hy - 6, 'white'), star(s, 60, hy + 2, 'glow'))))
    return fr
