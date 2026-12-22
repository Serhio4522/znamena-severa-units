"""Shared helpers for the props group (kukolnik, medvezhatnik)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import math
from anim import *
from pxkit import line
import pxkit, mocker_branch as MB, magician_branch as GB, pickpocket_branch as PB


def frame_of(u, sprite, pose=None):
    """render a redrawn sprite of unit u with the same engine (outline, tags, ground)"""
    v = Unit(u.uid, u.name, u.skill_name, lambda: sprite, u.attack, u.skill)
    return v.frame(pose or {})


def rpoly(cx, cy, pts, ang):
    """polygon mask of local points rotated by ang around (cx, cy)"""
    return poly(rot_pts(cx, cy, pts, ang))


def rpt(cx, cy, p, ang):
    return rot_pts(cx, cy, [p], ang)[0]


def string_lines(bar, targets, mat='string'):
    """overlay: thin strings from a cross-bar (bx, by) = bar centre to target points"""
    bx, by = bar
    def d(s):
        n = len(targets)
        for i, t in enumerate(targets):
            sx = bx - 4 + 8 * i / max(1, n - 1)
            s.thin(mat, line(round(sx), by + 3, round(t[0]), round(t[1]) - 1))
    return fx(d)
