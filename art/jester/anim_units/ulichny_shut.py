import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from anim_units._magic_helpers import *

# street_b layers: 11 finger stub, 12 blue ball held above the right hand


def attack(u):
    """default throw of the blue ball he holds up: it leaves the hand, spins in flight, hits on frame 3 and bounces off"""
    empty = edit(u.s, drop=lambda i, m, S, t: i in (11, 12))
    return throw_spin(u, 'blue', 3.2, 'white', sprite=empty)
