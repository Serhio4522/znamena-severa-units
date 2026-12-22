import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from anim_units._magic_helpers import *

# shell_1 layer 10 = the little white ball in his fingers


def attack(u):
    """default throw of the shell-game ball: it leaves his fingers, spins in flight (red stripe turns), hits on frame 3"""
    empty = edit(u.s, drop=lambda i, m, S, t: i == 10)
    return throw_spin(u, 'white', 2.6, 'red', sprite=empty)
