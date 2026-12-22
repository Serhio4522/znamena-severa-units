import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from anim_units._magic_helpers import *


def attack(u):
    """default throw, the red ball spins in flight (white stripe turns), hits on frame 3 and bounces off"""
    return throw_spin(u, 'red', 3.0, 'white')
