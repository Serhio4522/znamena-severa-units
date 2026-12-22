import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from anim_units._magic_helpers import *

# magician_1 layers: 9 hat (navy), 10 hat band, 11 rabbit (white), 12 wand (black), 13 wand tip (white)
WAND_LEN = 14


def _no_wand(u):
    """sprite without the wand and its sparkles"""
    return edit(u.s, drop=lambda i, m, S, t: i in (12, 13), drop_post=lambda m, P: min(p[0] for p in P) >= 50)


def _with_wand(u, ang, arm=(0, 0)):
    """wand redrawn at angle ang (radians, 0 = pointing right) from the right hand; arm = hand offset"""
    c = _no_wand(u)
    hx, hy = u.hand
    hx += arm[0]; hy += arm[1]
    tx, ty = hx + WAND_LEN * math.cos(ang), hy + WAND_LEN * math.sin(ang)
    def d(s):
        GB.rod(s, 'black', hx - math.cos(ang), hy - math.sin(ang), tx, ty)
        s.add('white', ellipse(tx, ty, 1.2), flat=True)
    # under the arm layers (index 12 = where the old wand was), so the glove grips it
    insert(c, 12, lambda s: (setattr(s, '_tag', 'wand'), d(s)), 'wand')
    return c, (round(tx), round(ty))


def attack(u):
    hx, hy = u.hand
    # 0 wand raised back, 1 flick forward with charge, 2 point and shoot, 3 hit, 4 sparkles fade, 5 idle
    angs = [-1.62, -1.0, -0.25, -0.15, -0.5]
    arms = [(-1, -3), (1, -2), (2, -1), (2, 0), (1, 0)]
    bodies = [(-1, 0), (0, 0), (1, 0), (1, 0), (0, 0)]
    fr = []
    for k in range(5):
        c, (tx, ty) = _with_wand(u, angs[k], (0, 0))
        b = bodies[k]; a = arms[k]
        im = rframe(u, c, {'body': b, 'arm_r': a, 'wand': (a[0], a[1])})
        tx += b[0] + a[0]; ty += b[1] + a[1]
        e = []
        if k == 0:     # tiny glint while winding up
            e.append(fx(lambda s: (star(s, tx, ty - 2, 'white'), s.thin('glow', [(tx + 2, ty + 1)]))))
        elif k == 1:   # swish arc + charge gathering at the tip
            e.append(fx(lambda s: (
                s.thin('white', [(round(hx + 16 * math.cos(a)), round(hy - 2 + 16 * math.sin(a))) for a in [-1.75 + i * .1 for i in range(6)]]),
                s.add('glow', ellipse(tx + .5, ty + .5, 2.2), flat=True), s.add('white', ellipse(tx + .5, ty + .5, 1), flat=True),
                star(s, tx + 4, ty - 3, 'glow'), star(s, tx - 3, ty - 4, 'white'), star(s, tx + 3, ty + 4, 'white'))))
        elif k == 2:   # bolt leaves the tip with a sparkle trail
            bx, by = min(60, tx + 7), ty
            e.append(fx(lambda s: (
                s.add('blue', ellipse(bx, by, 3), flat=True), s.add('glow', ellipse(bx, by, 2), flat=True), s.add('white', ellipse(bx, by, 1), flat=True),
                s.thin('glow', [(x, by + (1 if (x // 2) % 2 else -1)) for x in range(tx + 1, bx - 3)]),
                star(s, tx + 2, by - 3, 'white'), star(s, tx + 4, by + 3, 'glow'))))
        elif k == 3:   # hit: starburst on the enemy
            ix, iy = 59, ty
            e.append(fx(lambda s: (
                s.add('blue', ellipse(ix, iy, 3.4), flat=True), s.add('glow', ellipse(ix, iy, 2.2), flat=True), s.add('white', ellipse(ix, iy, 1.1), flat=True),
                s.thin('glow', [(x, iy) for x in range(tx + 1, ix - 4, 2)]),
                GB.burst(s, ix, iy, 6, ('glow', 'white', 'blue')))))
        elif k == 4:
            iy = ty + 3
            e.append(fx(lambda s: [star(s, x, y, m) for x, y, m in ((58, iy - 6, 'glow'), (61, iy + 3, 'white'), (55, iy + 6, 'glow'), (55, iy - 2, 'white'))]))
        fr.append(over(im, *e))
    fr.append(u.frame({}))
    return fr


def _rabbit_sprite(u, dy, show=True):
    """hat and rabbit: the rabbit is redrawn behind the hat brim and can pop up (dy>0) or hide (dy<0)"""
    c = edit(u.s, drop=lambda i, m, S, t: i == 11)
    if not show:
        return c
    def d(s):
        x, y = 11, 37 - dy
        clip = lambda S: {p for p in S if p[1] < 44}
        s.add('white', clip(ellipse(x, y + 3.5, 3.2, 3.3)))                          # body, lower part hidden by the brim
        s.add('white', clip(limb([(x - 2, y - 0.5), (x - 3, y - 7)], 1.5) | limb([(x + 2, y - 0.5), (x + 3, y - 7)], 1.5) | ellipse(x, y, 3.2, 2.4)))
        s.dots('red', [(x - 3, y - 5), (x + 3, y - 5)], 2)
        s.dots('eye', [(x - 1, y - 1), (x + 1, y - 1)])
        s.dots('red', [(x, y + 1)], 1)
    insert(c, 9, d, 'rab')       # under the hat layers so the brim covers its bottom
    return c


def skill(u):
    fr = []
    # 0 idle, 1-2 rabbit pops up high, 3 rabbit dives back, 4 poof (gone), 5 reappears in smoke, 6 wisps, 7 idle
    for k in range(8):
        e = []
        if k == 0:
            im = u.frame({})
        elif k in (1, 2):
            dy = [0, 5, 9][k]
            im = rframe(u, _rabbit_sprite(u, dy), {'arm_l': (0, -1 - k), 'rab': (0, -1 - k), 'body': (0, -1 if k == 2 else 0)})
            if k == 2:
                e.append(fx(lambda s: (star(s, 4, 22, 'glow', True), star(s, 19, 24, 'white'), star(s, 15, 17, 'glow'))))
        elif k == 3:
            im = rframe(u, _rabbit_sprite(u, -5), {'arm_l': (0, -1), 'rab': (0, -1)})
            e.append(fx(lambda s: (star(s, 5, 31, 'white'), star(s, 18, 30, 'glow'), star(s, 22, 52, 'white'), star(s, 46, 50, 'glow'))))
        elif k == 4:
            im = blank()
            e.append(big_poof(32, 38, 0))
            e.append(fx(lambda s: (star(s, 10, 14, 'glow', True), star(s, 54, 18, 'white', True), star(s, 52, 58, 'glow'), star(s, 12, 58, 'white'))))
        elif k == 5:
            im = fade(u.frame({}), .55)
            e.append(big_poof(32, 38, 1))
        elif k == 6:
            im = u.frame({'body': (0, -1)})
            e.append(fx(lambda s: [GB.smoke(s, x, y, 2.2) for x, y in ((10, 50), (54, 48), (14, 14), (51, 12))]))
            e.append(fx(lambda s: (star(s, 8, 20, 'white'), star(s, 56, 30, 'glow'))))
        else:
            im = u.frame({})
        fr.append(over(im, *e))
    return fr
