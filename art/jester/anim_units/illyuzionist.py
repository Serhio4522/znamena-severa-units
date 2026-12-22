"""Иллюзионист (illusionist_2: purple top hat, hand mirror).
attack: the default card throw, but the card spins in flight (45 degrees a frame) and hits on frame 3."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
import _cards_helpers as CH


def attack(u):
    """f0-f1 wind-up (card appears between the fingers on f1), f2 card leaves turned 45 degrees,
    f3 card hits turned 90 degrees with an impact, f4 a spark, f5 rest"""
    return CH.spin_throw(u)
