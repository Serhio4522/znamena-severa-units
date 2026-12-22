"""Shared helpers for the card-throwing units (group 'cards'): spinning cards, sprite layer stripping."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import copy, math
from anim import *
import magician_branch as GB

STEP = math.pi / 4          # spin per frame: 45 degrees, so 4 consecutive frames all differ


def strip(s, boxes):
    """copy of sprite s without the layers lying entirely inside any of the boxes (x0, y0, x1, y1),
    and without dots/thin pixels inside them (used to take a card out of the static drawing)"""
    inb = lambda p: any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for x0, y0, x1, y1 in boxes)
    c = copy.copy(s)
    keep = [i for i, (m, S, f) in enumerate(s.layers) if not (S and all(inb(p) for p in S))]
    c.layers = [s.layers[i] for i in keep]
    c.tags = [s.tags[i] for i in keep]
    c.dotq = [(m, [p for p in P if not inb(p)], sh) for m, P, sh in s.dotq]
    c.post = [(m, [p for p in P if not inb(p)]) for m, P in s.post]
    c.__dict__.pop('_base_owner', None)
    return c


def draw_card(s, x, y, ang, suit='red', w=4, h=6):
    """playing card rotated by ang (radians) in the picture plane, two suit pips along its long axis.
    The angle snaps to 45 degree steps: other angles turn a 4x6 card into a shapeless blob."""
    ang = round(ang / STEP) * STEP
    s.add('white', poly(rot_pts(x, y, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], ang)), flat=True)
    pips = {(round(px), round(py)) for px, py in rot_pts(x - .5, y - .5, [(0, -.5), (0, .5)], ang)}
    s.dots('red' if suit == 'red' else 'black', sorted(pips), 1)


def card_fx(x, y, ang, suit='red', w=4, h=6, trail=0):
    """one spinning card as an outlined overlay; trail>0 adds a short whoosh behind it (towards -x)"""
    def d(s):
        draw_card(s, x, y, ang, suit, w, h)
        if trail:
            r = max(w, h) / 2 + 2
            s.thin('smoke', [(round(x - r - i), round(y + (i % 2))) for i in range(trail)])
    return fx(d)


def prep(s):
    """make a hand-built Sprite renderable with anim.render (tags, props on hands)"""
    attach_props(s)
    return s


def cards_fx(cards):
    """several cards, each with its own outline so overlapping cards stay apart: list of (x, y, ang, suit, w, h)"""
    return over(*[card_fx(*c) for c in cards])


def spin_throw(u, start=None, hit_y=None, ready=(1, -2)):
    """default throw poses; card flashes in the hand on f1 (ready = offset from the f1 hand), flies spinning on f2
    (start = its centre), hits on f3 with an impact at (60, hit_y), spark on f4"""
    hx, hy = u.hand
    poses = [{'body': (-1, 0), 'arm_r': (-2, -1)}, {'body': (-1, 0), 'arm_r': (-3, -2)}, {'body': (1, 0), 'arm_r': (2, 0)},
             {'body': (2, 0), 'arm_r': (3, 0)}, {'body': (1, 0), 'arm_r': (1, 0)}, {}]
    fr = [u.frame(p) for p in poses]
    hy2 = hit_y if hit_y is not None else hy - 2
    x0, y0 = start if start else (hx + 5, hy - 1)
    fr[1] = over(fr[1], card_fx(hx - 4 + ready[0], hy - 2 + ready[1], 0, 'red'))        # f1 hand is at (hx-4, hy-2)
    fr[2] = over(fr[2], card_fx(x0, y0, 1 * STEP, 'red', trail=3))
    fr[3] = over(fr[3], impact(60, hy2), card_fx(59, hy2, 2 * STEP, 'red', trail=2))
    fr[4] = over(fr[4], fx(lambda s: GB.sparkle(s, 60, hy2, 'white')))
    return fr
