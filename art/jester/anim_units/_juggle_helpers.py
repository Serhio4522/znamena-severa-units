"""Shared bits for the 'juggle' group (zhonglyor, zhonglyor_klinkov, shtorm_klinkov, ogneglotatel, feyerverker).

Importing this first makes `from anim import *` reuse the already running anim.py (run as __main__)
instead of importing it a second time: a second import would patch Sprite.add twice and every
layer would get two tags, which breaks the per-part animation of sprites built afterwards."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import __main__
if os.path.basename(getattr(__main__, '__file__', '') or '') == 'anim.py' and 'anim' not in sys.modules:
    sys.modules['anim'] = __main__
from anim import *
import pxkit
import magician_branch as GB
import mocker_branch as MB


def img(sprite):
    """static redrawn pose -> RGBA frame (outline recomputed)"""
    return sprite.build()


def tagged(s, tag, fn, *a, **k):
    """draw with a given part tag (so render() moves it with that part)"""
    old = getattr(s, '_tag', 'body'); s._tag = tag
    r = fn(*a, **k); s._tag = old
    return r


def club_at(s, hx, hy, ang, L=11):
    """club held by its knob at (hx, hy), body pointing along ang"""
    c = (hx + math.cos(ang) * (L / 2 + .8), hy + math.sin(ang) * (L / 2 + .8))
    spin_club(s, c[0], c[1], ang, L)


def knife_in_hand(s, hx, hy, ang, L=9):
    """kunai held by the grip at (hx, hy), blade along ang"""
    GB.big_knife(s, hx, hy, math.cos(ang), math.sin(ang), L)


def spinning_knife(x, y, ang, L=9):
    return fx(lambda s: spin_knife(s, x, y, ang, L))


def spark_bits(pts, mat='glow'):
    return fx(lambda s: [GB.sparkle(s, x, y, mat) for x, y in pts])


def streak(cx, cy, rx, ry, a0, a1, mat='white', step=.12):
    """thin dotted arc (motion line) on an ellipse"""
    pts = []
    a = a0
    while a <= a1:
        pts.append((round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a))))
        a += step
    return fx(lambda s: s.thin(mat, pts))


def fix_tags(s):
    """If some other override already imported anim a second time, Sprite.add is patched twice and each layer
    got its tag appended twice ([t0, t0, t1, t1, ...]). Keep one tag per layer so u.frame(pose) moves the right parts."""
    n = len(s.layers)
    t = getattr(s, 'tags', None)
    if t and n and len(t) >= 2 * n and len(t) % n == 0:
        s.tags = t[::len(t) // n]
    return s
