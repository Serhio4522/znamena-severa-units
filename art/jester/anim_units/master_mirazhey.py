import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from anim_units._magic_helpers import *


SHADE = (170, 150, 255)          # same violet as his Мираж doubles


def _shadow(img, dx, alpha, dy=0):
    """translucent violet double of him shifted right; it thins into streaks as it flies"""
    out = blank(); o = out.load(); m = img.load()
    for x in range(W):
        for y in range(H):
            r, g, b, a = m[x, y]
            X, Y = x + dx, y + dy
            if a and 0 <= X < W and 0 <= Y < H:
                lum = (r + g + b) / 765
                o[X, Y] = tuple(int(c * (.4 + .6 * lum)) for c in SHADE) + (int(255 * alpha),)
    return out


def _dissolve(x, y, k):
    """violet motes where a shadow breaks up on the enemy"""
    def d(s):
        for i in range(7):
            a = i * .9 + k
            r = 5 + 3 * k + (i % 3)
            s.thin('lav' if i % 2 else 'purple', [(round(x + r * .6 * math.cos(a)), round(y + r * math.sin(a)))])
    return fx(d)


def _streaks(x, y0, n=3, L=6):
    return fx(lambda s: [s.thin('lav', [(x - i, y0 + j * 9) for i in range(L)]) for j in range(n)])


def attack(u):
    """his illusion shadows peel off his body and rush at the enemy one after another; the first hits on frame 3"""
    poses = [{'arm_l': (0, -1), 'arm_r': (1, -2)}, {'arm_l': (0, -2), 'arm_r': (2, -3), 'body': (0, -1)},
             {'arm_r': (2, -1), 'body': (1, 0)}, {'arm_r': (2, 0), 'body': (1, 0)}, {'arm_r': (1, 0)}, {}]
    src = u.bare({'arm_l': (0, -1), 'arm_r': (2, -2)})
    # offsets (dx, alpha) of shadows 1..3 per frame; None = not there
    plan = [[(4, .6), None, None],
            [(13, .7), (4, .55), None],
            [(22, .7), (12, .6), (4, .5)],
            [(28, .45), (20, .65), (11, .6)],
            [None, (28, .35), (20, .55)],
            [None, None, (28, .25)]]
    fr = []
    for k, p in enumerate(poses):
        im = u.frame(p) if k < 5 else u.frame({})
        back, front = [], []
        for j, st in enumerate(plan[k]):
            if not st:
                continue
            dx, al = st
            g = _shadow(src, dx, al, -1 if dx > 8 else 0)
            if dx > 9:
                back.append(_streaks(32 + dx - 17, 20, 4, 3 + dx // 5))
            back.append(g)
        e = []
        if k == 0:
            e.append(fx(lambda s: star(s, 32, 9, 'lav', True)))
        if k == 3:
            e.append(impact(59, 32, True)); e.append(fx(lambda s: GB.burst(s, 59, 32, 7, ('lav', 'white', 'purple')))); e.append(_dissolve(58, 34, 0))
        if k == 4:
            e.append(_dissolve(58, 34, 1)); e.append(impact(60, 30, False))
        if k == 5:
            e.append(_dissolve(59, 34, 2))
        fr.append(over(*back, im, *front, *e))
    return fr
