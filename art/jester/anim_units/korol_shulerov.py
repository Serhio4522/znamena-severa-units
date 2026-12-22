"""Король шулеров (sharp_2): man in a black suit springing an arc of cards from hand to hand over his head.
attack: the arc collapses into one bunch over his head, then he flings it as a spray of spinning cards in
several directions (four towards the enemy, one back over the shoulder); hit on frame 3.
skill: the cards run along the arc from the left hand to the right one, spinning as they fly, the clock ticks."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from anim import *
import magician_branch as GB
import _cards_helpers as CH

CW, CHH = 5, 7                                       # card size used by sharp_2


def arc_pt(t):
    """point on the arc of sharp_2, t = 0 at the left hand, 1 at the right hand"""
    a = math.pi * (1 - t)
    return 32 + 22 * math.cos(a), 22 - 14 * math.sin(a)


ARC = [arc_pt(k / 6) for k in range(7)]
SUIT = lambda k: 'red' if k % 2 else 'black'


def no_arc(u):
    return CH.strip(u.s, [(math.floor(x - 3), math.floor(y - 4), math.ceil(x + 3), math.ceil(y + 4)) for x, y in ARC])


def attack(u):
    """f0 the arc closes in, f1 bunched over the head (wind-up), f2 the spray leaves, f3 cards hit (impacts),
    f4 new cards spring into both hands, f5 rest pose with the full arc"""
    s = no_arc(u)
    poses = [{'body': (0, 1), 'arm_l': (2, 1), 'arm_r': (-2, 1)},
             {'body': (-1, 1), 'arm_l': (3, 2), 'arm_r': (-1, 2)},
             {'body': (1, 0), 'arm_l': (-1, 0), 'arm_r': (2, 0)},
             {'body': (2, 0), 'arm_l': (-1, 0), 'arm_r': (2, 1)},
             {'body': (1, 0)}]
    fr = [render(s, p) for p in poses] + [u.frame({})]
    # f0, f1: cards slide along to a bunch above the head, spinning
    for i, (k_, mix, c) in enumerate(((0, .55, (33, 11)), (1, .9, (36, 10)))):
        cards = []
        for k, (x, y) in enumerate(ARC):
            cards.append((round(x + (c[0] - x) * mix), round(y + (c[1] - y) * mix), (k + i) * CH.STEP, SUIT(k), CW, CHH))
        fr[i] = over(fr[i], CH.cards_fx(cards))
    # f2, f3: the spray; (angle, distance on f2, distance on f3)
    O = (38, 10)
    spray = [(-.28, 10, 18), (.12, 11, 21), (.52, 11, 21), (.95, 10, 19), (-2.85, 9, 16)]
    for i, fi in enumerate((2, 3)):
        cards = []
        for k, (a, d2, d3) in enumerate(spray):
            r = (d2, d3)[i]
            cards.append((round(O[0] + r * math.cos(a)), round(O[1] + r * math.sin(a)), (k + 2 * fi) * CH.STEP, SUIT(k), CW, CHH))
        fr[fi] = over(fr[fi], CH.cards_fx(cards))
        if fi == 2:
            fr[fi] = over(fr[fi], fx(lambda s_, c=cards: [s_.thin('smoke', [(x - 5, y), (x - 6, y + 1)]) for x, y, *_ in c[:4]]))
    fr[3] = over(fr[3], impact(57, 12, True), impact(56, 23))
    # f4: fresh cards spring from the hands
    hl, hr = arc_pt(0), arc_pt(1)
    fr[4] = over(fr[4], CH.cards_fx([(round(hl[0]) + 1, round(hl[1]), 0, 'black', CW, CHH), (round(arc_pt(1 / 6)[0]) + 1, round(arc_pt(1 / 6)[1]), CH.STEP, 'red', CW, CHH),
                                     (round(hr[0]) + 1, round(hr[1]), 0, 'black', CW, CHH)]))
    return fr


def skill(u):
    """cards run along the arc left hand -> right hand, spinning (angle follows the travel), and come back to the
    rest arc on the last frame; clock below the right hand; sparkles over the arc on the main frame 4"""
    s = no_arc(u)
    out = []
    for k in range(8):
        lift = [0, -1, -2, -2, -3, -1, 0, 0][k]
        im = render(s, {'arm_l': (0, lift), 'arm_r': (0, lift), 'body': (0, 1 if k in (2, 3) else 0)})
        ph = 2 * k / 7                                     # two card-steps over the skill: frame 7 = rest arc
        cards = []
        for i in range(-2, 7):
            t = (i + ph) / 6
            if -0.02 <= t <= 1.02:
                x, y = arc_pt(min(1, max(0, t)))
                cards.append((round(x), round(y) + (lift if t < .1 or t > .9 else 0), (1 if i % 2 else -1) * ph * math.pi, SUIT(i), CW, CHH))
        e = [CH.cards_fx(cards)]
        if k >= 1:
            e.append(clock_icon(56, 42, k))
        if k == 4:
            e.append(fx(lambda s_: [GB.sparkle(s_, round(arc_pt(t)[0]), round(arc_pt(t)[1]) - 6, 'white') for t in (.3, .5, .7)]))
        if k in (2, 3, 4):
            e.append(glow_dots(k))
        out.append(over(im, *e))
    return out
