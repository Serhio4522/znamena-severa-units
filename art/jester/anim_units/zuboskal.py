import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from anim_units._magic_helpers import *

# grinner_3 layers: 12 plate (grey), 13 cream (white), 14 cherry (red) of the pie held high in the left hand


def attack(u):
    """swings the pie he holds overhead and hurls it: it tumbles in an arc and splats on the enemy on frame 3"""
    hx, hy = u.hand_l if hasattr(u, 'hand_l') else u.s.hands['arm_l']
    held = lambda i, m, S, t: i in (12, 13, 14)
    c_pie = edit(u.s, retag=lambda i, m, S, t: 'arm_l' if held(i, m, S, t) else None)
    c_empty = edit(u.s, drop=held)
    fr = [rframe(u, c_pie, {'arm_l': (-1, -1), 'body': (-1, 0)}),                       # 0 lifts the pie
          rframe(u, c_pie, {'arm_l': (-3, -3), 'body': (-2, 0), 'leg_l': (-1, 0)}),     # 1 cocks it back
          rframe(u, c_empty, {'arm_l': (3, -2), 'body': (1, 0)}),                       # 2 throws: pie tumbling over his head
          rframe(u, c_empty, {'arm_l': (4, 0), 'body': (2, 0), 'leg_r': (1, 0)}),       # 3 splat on the enemy (hit)
          rframe(u, c_empty, {'arm_l': (2, 0), 'body': (1, 0)}),                        # 4 cream drips
          u.frame({})]                                                                 # 5 a fresh pie in hand
    fr[2] = over(fr[2], fx(lambda s: (pie_trail(s, [(18, 12), (22, 8), (27, 6)]),
                                      pie(s, 48, 9, 2.4, crust='grey', sc=1.1), spin_arcs(s, 48, 9, 7, -2.0))))
    fr[3] = over(fr[3], splat(59, 26, 0, crust='grey'))
    fr[4] = over(fr[4], splat(59, 26, 1, crust='grey'))
    return fr
