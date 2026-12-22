import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from anim_units._magic_helpers import *


def attack(u):
    """grabs a cream pie, winds up, hurls it: the pie tumbles end over end and splats on the enemy on frame 3"""
    hx, hy = u.hand
    poses = [{'body': (-1, 0), 'arm_r': (-3, -2)}, {'body': (-2, 0), 'arm_r': (-5, -4)}, {'body': (1, 0), 'arm_r': (2, 0)},
             {'body': (2, 0), 'arm_r': (3, 0)}, {'body': (1, 0), 'arm_r': (1, 0)}, {}]
    fr = [u.frame(p) for p in poses]
    def hand(i):
        b = poses[i].get('body', (0, 0)); a = poses[i].get('arm_r', (0, 0))
        return hx + b[0] + a[0], hy + b[1] + a[1]
    x0, y0 = hand(0); x1, y1 = hand(1)
    fr[0] = over(fr[0], fx(lambda s: pie(s, x0, y0 - 4, 0)))                 # pie on the palm
    fr[1] = over(fr[1], fx(lambda s: pie(s, x1 - 1, y1 - 4, -.35)))          # cocked back
    fr[2] = over(fr[2], fx(lambda s: (pie_trail(s, [(x1 + 2, y1 - 8), (x1 + 4, y1 - 9)]), pie(s, 57, hy - 7, 1.9), spin_arcs(s, 57, hy - 7, 6.5, -2.4))))   # tumbling
    fr[3] = over(fr[3], splat(59, hy - 4, 0))
    fr[4] = over(fr[4], splat(59, hy - 4, 1))
    return fr
